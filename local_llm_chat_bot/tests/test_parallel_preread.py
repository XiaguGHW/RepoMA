"""Parallel pre-read (WORKBENCH_PREREAD_PARALLEL): the same requests, notes,
failures, retries and summaries as reading one request after another - only
sent several at a time."""

from pathlib import Path
import sys

APP = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(APP), str(APP / "tests")]

import json  # noqa: E402
import os  # noqa: E402
import threading  # noqa: E402
import time  # noqa: E402
import unittest  # noqa: E402
from unittest.mock import patch  # noqa: E402

from fastapi.testclient import TestClient  # noqa: E402

import chat_workbench as w  # noqa: E402
from fixture_support import FixtureEnvironment  # noqa: E402

GROUP_SYSTEM = "careful technical evidence extractor"
VOLATILE = {"created_at", "context_revision"}


def multi_file_text(name: str) -> str:
    return "\n\n".join(f"{name} Abschnitt {index}: Motor treibt die Drehachse an. " + "Detail " * 400
                       for index in range(18))


class ParallelPreread(unittest.TestCase):
    def run_scan(self, workers: int, transform=None) -> tuple[dict, list[str], dict]:
        with patch.dict(os.environ, {"WORKBENCH_PREREAD_PARALLEL": str(workers)}), FixtureEnvironment() as fixture:
            client = TestClient(w.app, raise_server_exceptions=False)
            try:
                self.post(client, "/api/setup", {"workspace": str(fixture.workspace), "model": "gemini-2.5-pro",
                                                 "language": "en"})
                for name in ("alpha", "beta", "gamma"):
                    (fixture.bg_a / f"{name}.txt").write_text(multi_file_text(name), encoding="utf-8")
                self.post(client, "/api/target", {"target": str(fixture.bg_a),
                                                  "selected_paths": ["alpha.txt", "beta.txt", "gamma.txt"]})
                fixture.response_transform = transform
                start = len(fixture.calls)
                report = self.post(client, "/api/coverage", {})
                requests = sorted(json.dumps(call["body"], sort_keys=True, ensure_ascii=False)
                                  for call in fixture.calls[start:])
                usage = dict(w.ACTIVE["state"].data["usage"])
            finally:
                client.close()
        return {key: value for key, value in report.items() if key not in VOLATILE}, requests, usage

    @staticmethod
    def post(client, path, body):
        response = client.post(path, json=body)
        assert response.status_code == 200, response.text
        return response.json()

    def assert_same_as_sequential(self, transform_factory=None):
        one = self.run_scan(1, transform_factory() if transform_factory else None)
        three = self.run_scan(3, transform_factory() if transform_factory else None)
        self.assertEqual(one[1], three[1], "the same requests are sent")
        self.assertEqual(normalise(one[0]), normalise(three[0]), "the same report")
        self.assertEqual(one[2]["requests"], three[2]["requests"])
        self.assertAlmostEqual(one[2]["estimated_cost_usd"], three[2]["estimated_cost_usd"], places=9)
        return one, three

    def test_plain_scan_of_several_multi_group_files(self):
        self.maxDiff = None
        one, _ = self.assert_same_as_sequential()
        self.assertTrue(one[0]["complete"])
        self.assertGreaterEqual(one[0]["model_calls"], 9)

    def test_a_failed_group_is_reported_in_the_same_place(self):
        def factory():
            def transform(response, prompt, system):
                if GROUP_SYSTEM in system and "beta" in prompt and "这是第 2/" in prompt:
                    response["candidates"][0]["finishReason"] = "SAFETY"
                return response
            return transform
        one, _ = self.assert_same_as_sequential(factory)
        beta = next(item for item in one[0]["files"] if item["name"] == "beta.txt")
        self.assertEqual(beta["failure_messages"][0]["message_key"], "reading.group_failed")

    def test_a_cut_group_is_split_in_halves_after_the_parallel_pass(self):
        def factory():
            def transform(response, prompt, system):
                if (GROUP_SYSTEM in system and "gamma" in prompt and "这是第 1/" in prompt
                        and "部分。" not in prompt):
                    response["candidates"][0]["finishReason"] = "MAX_TOKENS"
                return response
            return transform
        one, _ = self.assert_same_as_sequential(factory)
        self.assertEqual(one[0]["retry_calls"], 2)
        self.assertTrue(one[0]["complete"])

    def test_requests_really_overlap(self):
        state = {"now": 0, "most": 0}
        guard = threading.Lock()

        def slow(response, prompt, system):
            with guard:
                state["now"] += 1
                state["most"] = max(state["most"], state["now"])
            time.sleep(0.15)
            with guard:
                state["now"] -= 1
            return response
        self.run_scan(3, slow)
        self.assertEqual(state["most"], 3)
        state["most"] = 0
        self.run_scan(1, slow)
        self.assertEqual(state["most"], 1)

    def test_setting_is_bounded(self):
        for value, expected in (("", 3), ("1", 1), ("4", 4), ("9", 4), ("0", 1), ("x", 3)):
            with self.subTest(value=value), patch.dict(os.environ, {"WORKBENCH_PREREAD_PARALLEL": value}):
                if not value:
                    os.environ.pop("WORKBENCH_PREREAD_PARALLEL")
                self.assertEqual(w.preread_workers(), expected)


def normalise(report: dict) -> dict:
    """Paths of temporary fixture folders differ between the two runs."""
    text = json.dumps(report, sort_keys=True, ensure_ascii=False)
    import re
    text = re.sub(r"(Prüfung |tmp)[a-z0-9_]{8}", r"\1X", text)
    return json.loads(re.sub(r"\b[0-9a-f]{8,}\b", "<id>", text))


if __name__ == "__main__":
    unittest.main()
