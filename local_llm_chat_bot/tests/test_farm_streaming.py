"""Gemini/Claude streaming (WORKBENCH_FARM_STREAMING): on by default (0 turns it off); when on,
every Gemini/Claude request uses the streaming endpoint, the answer preview
arrives in pieces, and refused or cut streams fail safely."""

from pathlib import Path
import sys

APP = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(APP), str(APP / "tests")]

import json  # noqa: E402
import os  # noqa: E402
import unittest  # noqa: E402
from unittest.mock import patch  # noqa: E402

from fastapi.testclient import TestClient  # noqa: E402

import chat_workbench as w  # noqa: E402
import llm_connector_with_prompt_caching as connector  # noqa: E402
from fixture_support import FixtureEnvironment  # noqa: E402
from request_runtime import RequestControl, ResponseLimitExceeded  # noqa: E402

ANSWER_SYSTEM = "You are the Bosch Assembly Assistant"
CLASSIFY = "根据分类规则判断当前Baugruppe类别"
STREAM_PATHS = (":streamGenerateContent?alt=sse", ":streamRawPredict")


class SseParsing(unittest.TestCase):
    class Raw:
        def __init__(self, *chunks):
            self.chunks = list(chunks)

        def read1(self, _size, decode_content=True):
            return self.chunks.pop(0) if self.chunks else b""

    class Response:
        def __init__(self, *chunks):
            self.raw = SseParsing.Raw(*chunks)

    def events(self, *chunks, limit=None):
        llm = connector.LLMConnector("gemini-2.5-pro", "offline-test-only")
        llm._control = RequestControl()
        if limit:
            llm._control.policy = llm._control.policy.__class__(**{**vars(llm._control.policy), "max_response_chars": limit})
        return list(llm._sse_events(self.Response(*chunks)))

    def test_events_split_across_chunks_crlf_multiline_and_unterminated_tail(self):
        self.assertEqual(self.events(b'data: {"a"', b':1}\r\n\r\n: comment\r\nevent: x\r\ndata: [1,\ndata: 2]\n\ndata: {"z":0}'),
                         ['{"a":1}', '[1,\n2]', '{"z":0}'])

    def test_a_long_gpt_answer_is_not_refused_for_its_wrapping(self):
        """Every GPT token comes in about 400 bytes of JSON: 8000 tokens are 3 MB for 40 000 characters."""
        from test_stream_progress import OpenAI, httpx as sdk_httpx
        event = {"id": "x" * 40, "object": "chat.completion.chunk", "created": 1, "model": "gpt-5.5", "note": "x" * 250,
                 "choices": [{"index": 0, "delta": {"content": "Wort "}, "finish_reason": None}]}
        last = {**event, "choices": [{"index": 0, "delta": {}, "finish_reason": "stop"}]}
        body = "".join(f"data: {json.dumps(item)}\n\n" for item in [event] * 8000 + [last]) + "data: [DONE]\n\n"
        self.assertGreater(len(body), 3_000_000)
        transport = sdk_httpx.MockTransport(lambda _request: sdk_httpx.Response(
            200, headers={"content-type": "text/event-stream"}, content=body.encode()))
        with patch.object(connector, "OpenAI", side_effect=lambda **kwargs: OpenAI(
                **{**kwargs, "http_client": sdk_httpx.Client(transport=transport, trust_env=False)})):
            answer = connector.LLMConnector("gpt-5.5-2026-04-24", "offline-test-only").ask_about_files([], "q", stream=True)
        self.assertEqual(len(answer.split()), 8000)

    def test_byte_limit_applies_while_reading(self):
        with patch.object(connector, "STREAM_RAW_FACTOR", 4), self.assertRaises(ResponseLimitExceeded):
            self.events(b"data: " + b"x" * 50, b"x" * 50, limit=20)


class FarmStreaming(unittest.TestCase):
    model = "gemini-2.5-pro"

    def setUp(self):
        self.f = FixtureEnvironment().__enter__()
        self.addCleanup(self.f.__exit__, None, None, None)
        self.client = TestClient(w.app, raise_server_exceptions=False)
        self.addCleanup(self.client.close)
        self.environment = {"WORKBENCH_FARM_STREAMING": "1"}
        switch = patch.dict(os.environ, self.environment)
        switch.start()
        self.addCleanup(switch.stop)
        self.post("/api/setup", {"workspace": str(self.f.workspace), "model": self.model, "language": "zh"})

    def post(self, path, body):
        response = self.client.post(path, json=body)
        self.assertEqual(response.status_code, 200, response.text)
        return response.json()

    def prepare(self):
        self.post("/api/codebook/prepare", {"path": str(self.f.rules)})
        self.post("/api/codebook/lock", {})
        self.post("/api/target", {"target": str(self.f.bg_a), "selected_paths": ["facts.txt"]})
        self.post("/api/coverage", {})

    def streamed(self, start=0):
        return [call["path"].endswith(STREAM_PATHS) for call in self.f.calls[start:]]

    def answer_calls(self, start=0):
        return [call for call in self.f.calls[start:] if ANSWER_SYSTEM in json.dumps(call["body"])]

    def long_answers(self):
        """A long answer, so a streamed answer needs several events."""
        def transform(response, prompt, system):
            if ANSWER_SYSTEM in system:
                part = response["candidates"][0]["content"]["parts"][0]
                action = json.loads(part["text"])
                action["answer"] = "测试装配体使对象旋转。" * 20
                part["text"] = json.dumps(action, ensure_ascii=False)
            return response
        self.f.response_transform = transform

    def stream_chat(self, question):
        with self.client.stream("POST", "/api/chat/stream", json={"question": question}) as response:
            self.assertEqual(response.status_code, 200)
            return [json.loads(line[6:]) for line in response.iter_lines() if line.startswith("data: ")]

    def test_every_request_streams_and_the_answer_arrives_in_pieces(self):
        self.prepare()
        self.long_answers()
        events = self.stream_chat(CLASSIFY)
        self.assertTrue(self.f.calls and all(self.streamed()))
        deltas = [event["text"] for event in events if event["type"] == "answer_delta"]
        self.assertGreater(len(deltas), 1)
        result = next(event for event in events if event["type"] == "result")["data"]
        self.assertEqual("".join(deltas), result["answer"])
        self.assertEqual(result["classification"]["label"], "Rotationseinheit")
        self.assertNotIn("notice.nonstream", json.dumps(result.get("notice_messages", [])))
        self.assertTrue(w.ACTIVE["state"].data["history"])
        self.assertEqual((result["turn_usage"]["total"], result["turn_usage"]["usage_complete"]), (30, True))

    def test_switch_off_keeps_complete_responses(self):
        os.environ["WORKBENCH_FARM_STREAMING"] = "0"
        self.prepare()
        self.post("/api/chat", {"question": CLASSIFY})
        self.assertFalse(any(self.streamed()))

    def test_refused_streaming_falls_back_once_and_is_remembered(self):
        self.prepare()
        self.f.refuse_stream = True
        start = len(self.f.calls)
        result = self.post("/api/chat", {"question": CLASSIFY})
        self.assertEqual(self.streamed(start), [True, False])
        self.assertIn("notice.stream_fallback", json.dumps(result["notice_messages"]))
        self.assertEqual(result["classification"]["label"], "Rotationseinheit")
        start = len(self.f.calls)
        self.post("/api/chat", {"question": "Explain the motor", "require_classification": False})
        self.assertEqual(self.streamed(start), [False])

    def test_a_cut_stream_commits_nothing_and_is_not_sent_again(self):
        self.prepare()
        history = list(w.ACTIVE["state"].data["history"])
        self.f.cut_stream = True
        start = len(self.f.calls)
        response = self.client.post("/api/chat", json={"question": CLASSIFY})
        self.assertEqual(response.status_code, 400, response.text)
        self.assertEqual(len(self.answer_calls(start)), 1)
        self.assertEqual(w.ACTIVE["state"].data["history"], history)

    def test_output_limit_in_a_stream_gets_the_shortened_retry(self):
        self.prepare()
        state = {"left": 1}

        def cut_first_answer(response, prompt, system):
            if ANSWER_SYSTEM in system and state["left"]:
                state["left"] -= 1
                response["candidates"][0]["finishReason"] = "MAX_TOKENS"
            return response
        self.f.response_transform = cut_first_answer
        start = len(self.f.calls)
        result = self.post("/api/chat", {"question": CLASSIFY})
        self.assertEqual(len(self.answer_calls(start)), 2)
        self.assertIn("notice.answer_shortened", json.dumps(result["notice_messages"]))


class ClaudeFarmStreaming(FarmStreaming):
    model = "claude-haiku-5-5"

    def test_structured_output_streams_the_forced_tool_input(self):
        os.environ["WORKBENCH_STRUCTURED_OUTPUT"] = "1"
        self.addCleanup(os.environ.pop, "WORKBENCH_STRUCTURED_OUTPUT", None)
        self.prepare()
        self.long_answers()
        start = len(self.f.calls)
        events = self.stream_chat(CLASSIFY)
        call = self.answer_calls(start)[0]
        self.assertTrue(call["path"].endswith(":streamRawPredict"))
        self.assertTrue(call["body"]["stream"])
        self.assertIn("tool_choice", call["body"])
        # Otherwise Claude buffers each tool value and the answer arrives in one piece.
        self.assertIs(call["body"]["tools"][0]["eager_input_streaming"], True)
        deltas = [event["text"] for event in events if event["type"] == "answer_delta"]
        result = next(event for event in events if event["type"] == "result")["data"]
        self.assertGreater(len(deltas), 1)
        self.assertEqual("".join(deltas), result["answer"])
        self.assertEqual(result["classification"]["label"], "Rotationseinheit")

    def test_refused_eager_streaming_still_streams_and_is_not_tried_again(self):
        os.environ["WORKBENCH_STRUCTURED_OUTPUT"] = "1"
        self.addCleanup(os.environ.pop, "WORKBENCH_STRUCTURED_OUTPUT", None)
        self.prepare()
        self.long_answers()
        self.f.refuse_eager = True
        for _ in range(2):
            start = len(self.f.calls)
            with self.assertLogs(level="INFO") as logs:
                events = self.stream_chat(CLASSIFY)
            calls = self.answer_calls(start)
            eager = [bool(call["body"]["tools"][0].get("eager_input_streaming")) for call in calls]
            self.assertTrue(all(call["path"].endswith(":streamRawPredict") for call in calls))
            result = next(event for event in events if event["type"] == "result")["data"]
            self.assertEqual(result["classification"]["label"], "Rotationseinheit")
            self.assertGreater(len([event for event in events if event["type"] == "answer_delta"]), 1)
            self.assertTrue(any("text pieces, first after" in line for line in logs.output))
            self.assertNotIn("notice.stream_fallback", json.dumps(result.get("notice_messages", [])))
            self.assertNotIn("notice.schema_fallback", json.dumps(result.get("notice_messages", [])))
            self.assertEqual(eager, [True, False] if _ == 0 else [False])


if __name__ == "__main__":
    unittest.main()
