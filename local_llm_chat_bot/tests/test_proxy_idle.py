"""A local proxy (Px) closes a connection after 30 s without data; models that think first are silent.

The test proxy closes the connection after a short silence, the limit is lowered to match."""

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import sys
import tempfile
import threading
import time
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import batch_classification as bc  # noqa: E402
import evaluation_page  # noqa: E402
import farm_models  # noqa: E402
import llm_connector_with_prompt_caching as chat  # noqa: E402
import request_runtime  # noqa: E402
from batch_requests import BatchConnector  # noqa: E402
from request_runtime import RequestControl, RequestPolicy, proxy_idle_seconds, proxy_idle_text  # noqa: E402
from workbench_model_calls import connector_failure, model_request_failed  # noqa: E402
from workbench_rules import CodebookPrepareError, classify_model_failure  # noqa: E402

ANSWER = {"id": "x", "object": "chat.completion", "created": 1, "model": "gpt-5.5",
          "choices": [{"index": 0, "finish_reason": "stop", "message": {"role": "assistant", "content": "done"}}],
          "usage": {"prompt_tokens": 1, "completion_tokens": 1, "total_tokens": 2},
          # The same answer in the shapes of Claude and Gemini.
          "content": [{"type": "text", "text": "done"}], "stop_reason": "end_turn",
          "candidates": [{"content": {"parts": [{"text": "done"}]}, "finishReason": "STOP"}]}


class IdleProxy:
    """HTTP proxy that closes silent connections; ``answers(body)`` decides which requests are answered."""

    def __init__(self, silence=0.5, answers=lambda _body: False, first_bytes=b"", refuses=lambda _body: False):
        self.refuses = refuses
        self.silence, self.answers, self.first_bytes, self.bodies = silence, answers, first_bytes, []

    def __enter__(self):
        outer = self

        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                outer.bodies.append(body)
                if outer.answers(body) or outer.refuses(body):
                    data = json.dumps({"error": "refused"} if outer.refuses(body) else ANSWER).encode()
                    self.send_response(400 if outer.refuses(body) else 200)
                    self.send_header("Content-Type", "application/json")
                    self.send_header("Content-Length", str(len(data)))
                    self.end_headers()
                    self.wfile.write(data)
                    return
                if outer.first_bytes:
                    self.send_response(200)
                    self.send_header("Content-Type", "text/event-stream")
                    self.send_header("Content-Length", "100000")
                    self.end_headers()
                    self.wfile.write(outer.first_bytes)
                    self.wfile.flush()
                time.sleep(outer.silence)
                self.close_connection = True

            def log_message(self, *_args):
                pass

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        address = f"http://127.0.0.1:{self.server.server_port}"
        self.patches = [patch.dict(os.environ, {"WORKBENCH_PROXY": address, "BOSCH_FARM_BASE_URL": "http://farm.example.invalid/api"}),
                        patch.object(request_runtime, "PROXY_IDLE_SECONDS", 0.3)]
        for item in self.patches:
            item.start()
        return self

    def __exit__(self, *_args):
        for item in self.patches:
            item.stop()
        self.server.shutdown()
        self.server.server_close()


class ProxyIdle(unittest.TestCase):
    def chat(self, model):
        connector = chat.LLMConnector(model, "offline-test-key")
        connector.request_control = RequestControl(RequestPolicy(attempts=3, backoff=0))
        return connector

    def test_models_without_a_faster_setting_are_not_sent_again(self):
        for model in ("claude-haiku-5-5", "claude-opus-4-8", "gemini-4-hydrogen", "gemini-3.5-flash-lite"):
            for stream in (False, True):
                with self.subTest(model=model, stream=stream), IdleProxy() as proxy:
                    answer = self.chat(model).ask_about_files([], "question", stream=stream)
                    self.assertIn("closed by the local proxy", answer)
                    self.assertEqual(len(proxy.bodies), 1)

    def test_a_stream_that_goes_silent_is_recognised(self):
        with IdleProxy(first_bytes=b": waiting\n\n") as proxy:
            answer = self.chat("claude-haiku-5-5").ask_about_files([], "question", stream=True)
        self.assertIn("closed by the local proxy", answer)
        self.assertEqual(len(proxy.bodies), 1)

    def test_fast_setting_per_model(self):
        for model, expected in {
                "gpt-5.5-2026-04-24": {"reasoning_effort": "none"}, "gpt-5.6-sol-2026-07-09": {"reasoning_effort": "none"},
                "gpt-6-luna-2026-09-22": {"reasoning_effort": "none"}, "gpt-6-astra-2026-09-03": {"reasoning_effort": "low"},
                "gpt-6.1-sol": {"reasoning_effort": "low"}, "gpt-4.1": {},
                "claude-sonnet-5-5": {"thinking": {"type": "between_tools"}},
                "claude-opus-5-5": {"output_config": {"effort": "low"}}, "claude-opus-5": {}, "claude-sonnet-4-6": {},
                "gemini-4-carbon": {"thinkingConfig": {"thinkingLevel": "LOW"}},
                "gemini-3.7-flash": {"thinkingConfig": {"thinkingLevel": "LOW"}},
                "gemini-3.5-flash": {"thinkingConfig": {"thinkingLevel": "MINIMAL"}},
                "gemini-4-hydrogen": {}, "glm-5.3-flash": {"chat_template_kwargs": {"enable_thinking": False}},
                "deepseek-v4.1-flash": {}, "llama-3.3-70b-instruct": {}}.items():
            with self.subTest(model=model):
                self.assertEqual(farm_models.fast_setting(farm_models.resolve(model)), expected)

    def test_sent_once_more_with_less_thinking_then_at_once(self):
        cases = {"gpt-5.5-2026-04-24": lambda body: body.get("reasoning_effort") == "none",
                 "glm-5.3-flash": lambda body: body.get("chat_template_kwargs") == {"enable_thinking": False},
                 "claude-sonnet-5-5": lambda body: body.get("thinking") == {"type": "between_tools"},
                 "claude-opus-5-5": lambda body: body.get("output_config") == {"effort": "low"},
                 "gemini-4-carbon": lambda body: "thinkingConfig" in body.get("generationConfig", {})}
        for model, fast in cases.items():
            seen = []
            with self.subTest(model=model), IdleProxy(answers=fast) as proxy, \
                    patch.object(chat, "proxy_idle_text", lambda _seconds: proxy_idle_text(30)):
                connector = self.chat(model)

                def ask(target):
                    return target.ask_about_files([], "question", generation_config={"maxOutputTokens": 50},
                                                  event_handler=lambda kind, _text: seen.append(kind))
                self.assertEqual(ask(connector), "done")
                self.assertEqual([fast(body) for body in proxy.bodies], [False, True])
                self.assertEqual([kind for kind in seen if kind in ("retry", "fast")], ["retry", "fast"])
                self.assertEqual(len(connector.usage_attempts), 2)  # both requests are in the ledger
                # The same chat asks this model with less thinking at once, also through another connector.
                again = self.chat(model)
                again.slow_models = connector.slow_models
                self.assertEqual(ask(again), "done")
                self.assertEqual([fast(body) for body in proxy.bodies], [False, True, True])
                self.assertEqual([kind for kind in seen if kind in ("retry", "fast")], ["retry", "fast", "fast"])
                self.assertTrue(all(body.get("max_tokens", body.get("max_completion_tokens", 50)) == 50 for body in proxy.bodies))

    def test_cut_twice_and_models_without_the_setting_stop(self):
        with patch.object(chat, "proxy_idle_text", lambda _seconds: proxy_idle_text(30)):
            for model, requests_sent in (("gpt-5.5-2026-04-24", 2), ("gemini-4-neon", 2), ("gpt-4.1", 1)):
                seen = []
                with self.subTest(model=model), IdleProxy() as proxy:
                    answer = self.chat(model).ask_about_files([], "question", event_handler=lambda kind, _t: seen.append(kind))
                    self.assertEqual(proxy_idle_seconds(answer), 30)
                    self.assertEqual(len(proxy.bodies), requests_sent)
                    self.assertNotIn("fast", seen)

    def test_a_refused_setting_keeps_the_timeout_message(self):
        with IdleProxy(refuses=lambda body: "thinking" in body) as proxy, \
                patch.object(chat, "proxy_idle_text", lambda _seconds: proxy_idle_text(30)):
            connector = self.chat("claude-sonnet-5-5")
            self.assertIn("closed by the local proxy", connector.ask_about_files([], "question"))
        self.assertEqual(len(proxy.bodies), 2)
        self.assertEqual(connector.slow_models, set())

    def test_claude_models_without_forced_tools_get_no_schema(self):
        schema = {"type": "object", "properties": {"answer": {"type": "string"}}, "required": ["answer"]}
        for model, forced in (("claude-sonnet-5-5", False), ("claude-opus-5-5", False), ("claude-haiku-5-5", True)):
            with self.subTest(model=model), IdleProxy(answers=lambda _body: True) as proxy:
                self.chat(model).ask_about_files([], "question", response_schema=schema)
                self.assertEqual(["tool_choice" in body for body in proxy.bodies], [forced])

    def test_a_quick_break_or_another_proxy_is_an_ordinary_connection_error(self):
        with IdleProxy(silence=0) as proxy:
            answer = self.chat("claude-haiku-5-5").ask_about_files([], "question")
        self.assertTrue(answer.startswith("Error after 3 attempts"), answer)
        self.assertEqual(len(proxy.bodies), 3)
        with IdleProxy(), patch.object(chat, "active_proxy_is_local", return_value=False):
            answer = self.chat("claude-haiku-5-5").ask_about_files([], "question")
        self.assertTrue(answer.startswith("Error after 3 attempts"), answer)

    def test_batch_sends_once_and_keeps_the_model_settings(self):
        for model in ("gpt-5.5-2026-04-24", "claude-haiku-5-5"):
            with self.subTest(model=model), IdleProxy() as proxy:
                answer = BatchConnector(model, "offline-test-key").ask_about_files([], "question")
                self.assertIn("closed by the local proxy", answer)
                self.assertEqual(len(proxy.bodies), 1)
                self.assertNotIn("reasoning_effort", proxy.bodies[0])  # all rows of a run alike

    def test_batch_still_retries_a_passing_gpt_error(self):
        with IdleProxy(silence=0) as proxy, patch("batch_requests.openai_retry_wait",
                                                  side_effect=lambda _exc, attempt: 0.0 if attempt < 3 else None):
            answer = BatchConnector("gpt-5.5-2026-04-24", "offline-test-key").ask_about_files([], "question")
        self.assertTrue(answer.startswith("Error: "), answer)
        self.assertEqual(len(proxy.bodies), 3)

    def test_messages_in_chat_rules_and_batch(self):
        raw = proxy_idle_text(30.4)
        failure = connector_failure(raw)
        self.assertEqual((failure.message_key, failure.params), ("model.proxy_idle", {"seconds": 30}))
        for value in (raw, failure, model_request_failed(failure)):
            self.assertEqual(classify_model_failure(value), ("proxy_idle", {"seconds": 30}))
        full, short = CodebookPrepareError("proxy_idle", "merging", params={"seconds": 30}).messages()
        self.assertEqual((full.message_key, full.params["seconds"]), ("rulejob.reason.proxy_idle", 30))
        self.assertEqual(short.message_key, "rulejob.short.proxy_idle")
        page = evaluation_page.engine_message(ValueError(f"The model gave no readable class list: {raw}"))
        self.assertEqual((page.message_key, page.params["seconds"]), ("eval_page.proxy_idle", "30"))
        self.assertEqual(classify_model_failure("Error: Connection error.")[0], "network")

    def test_result_file_names_it(self):
        from openpyxl import Workbook
        with tempfile.TemporaryDirectory() as folder:
            for text, seconds in ((f"ERROR: {proxy_idle_text(31)}", 31), ("ERROR: Error: Connection error.", 0)):
                book = Workbook()
                book.active.title = "Sheet1"
                book.active.append(["SAP-Nummer", "Teamcenter", "Predicted_Label", "Processing_Status", "Run_Model"])
                book.active.append(["1", "T1", None, text, "gpt-5.5"])
                path = Path(folder) / f"r{seconds}.xlsx"
                book.save(path)
                self.assertEqual(bc.result_file_status(path)["proxy_idle"], seconds)


if __name__ == "__main__":
    unittest.main(verbosity=2)
