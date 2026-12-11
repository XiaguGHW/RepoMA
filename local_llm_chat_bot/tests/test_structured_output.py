"""Native structured output (WORKBENCH_STRUCTURED_OUTPUT): on by default (0 turns it off),
provider-specific request shapes when on, automatic fallback when an
endpoint refuses the schema."""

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
from fixture_support import PROFILE, FixtureEnvironment  # noqa: E402
from llm_connector_with_prompt_caching import SCHEMA_TOOL, gemini_schema  # noqa: E402
from workbench_schemas import answer_schema, locked_vocabulary, structured_output_enabled  # noqa: E402

ANSWER_SYSTEM = "You are the Bosch Assembly Assistant"
CLASSIFY = "根据分类规则判断当前Baugruppe类别"


class Schemas(unittest.TestCase):
    def test_switch_is_on_unless_explicitly_off(self):
        for value, expected in (("", True), ("0", False), ("off", False), (" No ", False), ("1", True), ("true", True), (" ON ", True)):
            with self.subTest(value=value):
                self.assertIs(structured_output_enabled({"WORKBENCH_STRUCTURED_OUTPUT": value}), expected)
        self.assertTrue(structured_output_enabled({}))

    def test_answer_schema_fixes_the_locked_vocabulary(self):
        schema = answer_schema(PROFILE, classification_required=True)
        self.assertEqual(list(schema["properties"]), ["answer", "classification"])
        classification = schema["properties"]["classification"]
        self.assertEqual(classification["type"], "object")
        self.assertEqual(classification["properties"]["label"]["enum"], ["Rotationseinheit"])
        self.assertEqual(classification["properties"]["codebook_rule_ids"]["items"]["enum"], ["rotation-1"])
        self.assertEqual(classification["properties"]["confidence"]["enum"], ["high", "medium", "low"])
        self.assertEqual(set(classification["required"]), set(classification["properties"]))

    def test_optional_classification_may_be_null_and_large_vocabularies_stay_free(self):
        profile = {"classes": [{"name": f"C{i}", "decision_rules": [{"id": f"r{i}"}]} for i in range(250)]}
        schema = answer_schema(profile, classification_required=False)
        classification = schema["properties"]["classification"]
        self.assertEqual(classification["type"], ["object", "null"])
        self.assertNotIn("enum", classification["properties"]["label"])
        self.assertEqual(locked_vocabulary(None), ([], []))

    def test_gemini_schema_is_openapi_style_and_keeps_order(self):
        converted = gemini_schema(answer_schema(PROFILE, classification_required=False))
        self.assertEqual(converted["type"], "OBJECT")
        self.assertEqual(converted["propertyOrdering"], ["answer", "classification"])
        classification = converted["properties"]["classification"]
        self.assertEqual((classification["type"], classification["nullable"]), ("OBJECT", True))
        self.assertEqual(classification["properties"]["codebook_rule_pages"]["items"], {"type": "INTEGER"})
        self.assertEqual(classification["properties"]["label"]["enum"], ["Rotationseinheit"])


class StructuredAnswers(unittest.TestCase):
    model = "gemini-2.5-pro"

    def setUp(self):
        self.f = FixtureEnvironment().__enter__()
        self.addCleanup(self.f.__exit__, None, None, None)
        environment = patch.dict(os.environ)  # complete responses; restored afterwards
        environment.start()
        self.addCleanup(environment.stop)
        os.environ["WORKBENCH_FARM_STREAMING"] = "0"
        self.client = TestClient(w.app, raise_server_exceptions=False)
        self.addCleanup(self.client.close)
        self.post("/api/setup", {"workspace": str(self.f.workspace), "model": self.model, "language": "zh"})
        self.post("/api/codebook/prepare", {"path": str(self.f.rules)})
        self.post("/api/codebook/lock", {})
        self.post("/api/target", {"target": str(self.f.bg_a), "selected_paths": ["facts.txt"]})
        self.post("/api/coverage", {})

    def post(self, path, body):
        response = self.client.post(path, json=body)
        self.assertEqual(response.status_code, 200, response.text)
        return response.json()

    def switch(self, value="1"):
        environment = patch.dict(os.environ, {"WORKBENCH_STRUCTURED_OUTPUT": value})
        environment.start()
        self.addCleanup(environment.stop)

    def answer_calls(self, start=0):
        return [call["body"] for call in self.f.calls[start:] if ANSWER_SYSTEM in json.dumps(call["body"])]

    def schema_of(self, body):
        if "tools" in body:
            return body["tools"][0]["input_schema"]
        return body.get("generationConfig", {}).get("responseSchema")

    def test_switched_off_no_request_carries_a_schema(self):
        os.environ["WORKBENCH_STRUCTURED_OUTPUT"] = "0"
        start = len(self.f.calls)
        self.post("/api/chat", {"question": CLASSIFY})
        self.assertTrue(self.answer_calls(start))
        for call in self.f.calls:
            self.assertIsNone(self.schema_of(call["body"]))
            self.assertNotIn("responseMimeType", call["body"].get("generationConfig", {}))

    def test_on_only_answer_requests_carry_the_schema_and_the_answer_is_committed(self):
        self.switch()
        start = len(self.f.calls)
        result = self.post("/api/chat", {"question": CLASSIFY})
        answers = self.answer_calls(start)
        self.assertEqual(len(answers), 1)
        schema = self.schema_of(answers[0])
        self.assertIsNotNone(schema)
        self.check_schema(answers[0], schema)
        self.assertEqual(result["classification"]["label"], "Rotationseinheit")
        others = [call["body"] for call in self.f.calls if ANSWER_SYSTEM not in json.dumps(call["body"])]
        self.assertTrue(others)  # Codebook and pre-read requests ran in setUp, without a schema
        self.assertTrue(all(self.schema_of(body) is None for body in others))

    def check_schema(self, body, schema):
        self.assertEqual(body["generationConfig"]["responseMimeType"], "application/json")
        self.assertEqual(schema["propertyOrdering"], ["answer", "classification"])
        self.assertEqual(schema["properties"]["classification"]["properties"]["label"]["enum"], ["Rotationseinheit"])

    def test_explanation_allows_a_null_classification(self):
        self.switch()
        self.post("/api/chat", {"question": CLASSIFY})
        start = len(self.f.calls)
        self.post("/api/chat", {"question": "Explain the motor", "require_classification": False})
        classification = self.schema_of(self.answer_calls(start)[0])["properties"]["classification"]
        self.assertTrue(classification.get("nullable") or "null" in classification.get("type", []))

    def test_refused_schema_falls_back_once_and_is_not_tried_again(self):
        self.switch()
        self.f.refuse_schema = True
        start = len(self.f.calls)
        result = self.post("/api/chat", {"question": CLASSIFY})
        answers = self.answer_calls(start)
        self.assertEqual([self.schema_of(body) is not None for body in answers], [True, False])
        self.assertEqual(result["classification"]["label"], "Rotationseinheit")
        self.assertIn("notice.schema_fallback", json.dumps(result, ensure_ascii=False) + self.notice_keys(result))
        start = len(self.f.calls)
        self.post("/api/chat", {"question": "Explain the motor", "require_classification": False})
        self.assertEqual([self.schema_of(body) is not None for body in self.answer_calls(start)], [False])

    def notice_keys(self, result):
        return json.dumps([item.get("message_key") for item in result.get("notice_messages", []) if isinstance(item, dict)])

    def test_comparison_requests_carry_a_required_classification(self):
        self.switch()
        self.post("/api/chat", {"question": CLASSIFY})
        start = len(self.f.calls)
        result = self.post("/api/compare", {"question": "classify", "models": ["gemini-2.5-flash", "claude-haiku-5-5"]})
        self.assertTrue(all(entry["ok"] for entry in result["results"]), result)
        answers = self.answer_calls(start)
        self.assertEqual(len(answers), 2)
        gemini, claude = answers
        self.assertEqual(self.schema_of(gemini)["properties"]["classification"]["type"], "OBJECT")
        self.assertNotIn("nullable", self.schema_of(gemini)["properties"]["classification"])
        self.assertEqual(self.schema_of(claude)["properties"]["classification"]["type"], "object")
        self.assertEqual(claude["tool_choice"], {"type": "tool", "name": SCHEMA_TOOL})


class StructuredClaudeAnswers(StructuredAnswers):
    model = "claude-haiku-5-5"

    def check_schema(self, body, schema):
        self.assertEqual(body["tool_choice"], {"type": "tool", "name": SCHEMA_TOOL})
        self.assertEqual(list(schema["properties"]), ["answer", "classification"])
        self.assertEqual(schema["properties"]["classification"]["properties"]["label"]["enum"], ["Rotationseinheit"])

    test_comparison_requests_carry_a_required_classification = None  # covered once above


class ModelTestReportsStructuredOutput(unittest.TestCase):
    def setUp(self):
        self.f = FixtureEnvironment().__enter__()
        self.addCleanup(self.f.__exit__, None, None, None)
        self.client = TestClient(w.app, raise_server_exceptions=False)
        self.addCleanup(self.client.close)
        environment = patch.dict(os.environ)
        environment.start()
        self.addCleanup(environment.stop)
        os.environ["WORKBENCH_STRUCTURED_OUTPUT"] = "0"
        os.environ["WORKBENCH_FARM_STREAMING"] = "0"
        response = self.client.post("/api/setup", json={"workspace": str(self.f.workspace), "model": "gemini-2.5-pro"})
        self.assertEqual(response.status_code, 200, response.text)

    def model_test(self, model):
        start = len(self.f.calls)
        result = self.client.post("/api/model-test", json={"model": model}).json()
        self.assertTrue(result["ok"], result)
        return result, self.f.calls[start:]

    def test_switch_off_sends_one_request_and_reports_nothing_new(self):
        result, calls = self.model_test("gemini-2.5-pro")
        self.assertEqual(len(calls), 1)
        self.assertNotIn("structured_message", result)

    def test_switch_on_reports_native_support_per_family(self):
        os.environ["WORKBENCH_STRUCTURED_OUTPUT"] = "1"
        for model in ("gemini-2.5-pro", "claude-haiku-5-5"):
            with self.subTest(model=model):
                self.f.response_transform = lambda response, prompt, system: (
                    response["candidates"][0]["content"]["parts"][0].update(text='{"ok": true}') or response
                    if "ok set to true" in prompt else response)
                result, calls = self.model_test(model)
                self.assertEqual(len(calls), 2)
                self.assertIsNotNone(self.schema(calls[1]["body"]))
                self.assertEqual(result["structured_message"]["message_key"], "model.structured_native")

    def test_switch_on_reports_a_refusal(self):
        os.environ["WORKBENCH_STRUCTURED_OUTPUT"] = "1"
        self.f.refuse_schema = True
        result, calls = self.model_test("gemini-2.5-pro")
        self.assertEqual(len(calls), 3)
        self.assertEqual(result["structured_message"]["message_key"], "model.structured_refused")
        saved = self.client.get("/api/model-tests").json()["tests"]["gemini-2.5-pro"]
        self.assertEqual(saved["structured_message"]["message_key"], "model.structured_refused")

    @staticmethod
    def schema(body):
        return body["tools"][0]["input_schema"] if "tools" in body else body.get("generationConfig", {}).get("responseSchema")


class OpenAICompatibleSchema(unittest.TestCase):
    """The real OpenAI SDK against a local mock transport."""

    def setUp(self):
        import llm_connector_with_prompt_caching as connector
        from openai import OpenAI
        from test_stream_progress import complete, httpx
        self.complete, self.httpx = complete, httpx
        self.requests, self.responses = [], []

        def make_client(**kwargs):
            def handle(request):
                self.requests.append(json.loads(request.content))
                return self.responses.pop(0)
            kwargs.setdefault("max_retries", 0)
            return OpenAI(**kwargs, http_client=httpx.Client(transport=httpx.MockTransport(handle)))
        patcher = patch.object(connector, "OpenAI", make_client)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.llm = connector.LLMConnector("gpt-5-mini", "offline-test-only")
        self.schema = answer_schema(PROFILE, classification_required=True)

    def test_schema_becomes_a_json_schema_response_format(self):
        self.responses = [self.httpx.Response(200, json=self.complete('{"answer":"ok","classification":null}', None))]
        self.llm.ask_about_files([], "q", response_schema=self.schema)
        self.assertEqual(self.requests[0]["response_format"],
                         {"type": "json_schema", "json_schema": {"name": SCHEMA_TOOL, "schema": self.schema, "strict": False}})

    def test_refused_schema_is_sent_once_more_without_it_and_remembered(self):
        notices = []
        self.responses = [self.httpx.Response(400, json={"error": {"message": "response_format json_schema unsupported"}}),
                          self.httpx.Response(200, json=self.complete("{}", None)),
                          self.httpx.Response(200, json=self.complete("{}", None))]
        self.assertEqual(self.llm.ask_about_files([], "q", response_schema=self.schema,
                                                  event_handler=lambda kind, text: notices.append((kind, text))), "{}")
        self.llm.ask_about_files([], "q2", response_schema=self.schema)
        self.assertEqual(["response_format" in body for body in self.requests], [True, False, False])
        self.assertEqual([getattr(text, "message_key", "") for kind, text in notices if kind == "notice"],
                         ["notice.schema_fallback"])

    def test_a_request_error_unrelated_to_the_schema_is_not_blamed_on_it(self):
        self.responses = [self.httpx.Response(400, json={"error": {"message": "prompt too long"}}),
                          self.httpx.Response(400, json={"error": {"message": "prompt too long"}}),
                          self.httpx.Response(200, json=self.complete("{}", None))]
        self.assertTrue(self.llm.ask_about_files([], "q", response_schema=self.schema).startswith("Error:"))
        self.assertFalse(self.llm._schema_rejected)
        self.llm.ask_about_files([], "q2", response_schema=self.schema)
        self.assertEqual(["response_format" in body for body in self.requests], [True, False, True])

    def test_without_a_schema_nothing_changes(self):
        self.responses = [self.httpx.Response(200, json=self.complete("text", None))]
        self.llm.ask_about_files([], "q")
        self.assertNotIn("response_format", self.requests[0])


if __name__ == "__main__":
    unittest.main()
