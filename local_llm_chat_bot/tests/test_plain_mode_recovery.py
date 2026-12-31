"""F-09 plain answers survive a stray classification; F-05 removing rules allows reconfirmation."""

import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from fastapi.testclient import TestClient
import chat_workbench as w
from fixture_support import FixtureEnvironment


class Base(unittest.TestCase):
    def setUp(self):
        self.f = FixtureEnvironment().__enter__()
        self.addCleanup(self.f.__exit__, None, None, None)
        self.client = TestClient(w.app, raise_server_exceptions=False)
        self.addCleanup(self.client.close)
        self.post("/api/setup", {"workspace": str(self.f.workspace), "model": "gemini-2.5-pro", "language": "en"})

    def post(self, path, body):
        response = self.client.post(path, json=body)
        self.assertEqual(response.status_code, 200, response.text)
        return response.json()


class PlainMode(Base):
    def test_stray_classification_is_ignored_with_a_localized_notice(self):
        for stray in ({}, "", "text", []):
            with self.subTest(stray=stray):
                action = {"answer": "Plain answer", "classification": stray, "changes": [], "read_files": []}
                with patch.object(w.ACTIVE["llm"], "ask_about_files", return_value=json.dumps(action)):
                    result = self.post("/api/chat", {"question": "Explain the workspace"})
                self.assertEqual(result["answer"], "Plain answer")
                self.assertIsNone(result["classification"])
                self.assertIn("notice.classification_ignored",
                              [item.get("message_key") for item in result["notice_messages"]])
                self.assertEqual(w.ACTIVE["state"].data["history"][-1]["content"], "Plain answer")

    def test_real_classification_object_is_still_rejected_outside_bg_mode(self):
        action = {"answer": "x", "classification": {"label": "Anything"}, "changes": [], "read_files": []}
        with patch.object(w.ACTIVE["llm"], "ask_about_files", return_value=json.dumps(action)):
            response = self.client.post("/api/chat", json={"question": "Explain the workspace"})
        self.assertEqual(response.status_code, 400, response.text)
        self.assertEqual(w.ACTIVE["state"].data["history"], [])

    def test_bg_mode_still_validates_every_returned_classification(self):
        self.post("/api/codebook/prepare", {"path": str(self.f.rules)})
        self.post("/api/codebook/lock", {})
        self.post("/api/target", {"target": str(self.f.bg_a), "selected_paths": ["facts.txt"]})
        action = {"answer": "x", "classification": {}, "changes": [], "read_files": []}
        with patch.object(w.ACTIVE["llm"], "ask_about_files", return_value=json.dumps(action)):
            response = self.client.post("/api/chat", json={"question": "Explain only", "require_classification": False})
        self.assertEqual(response.status_code, 400, response.text)


class RuleRemoval(Base):
    def test_removed_rules_leave_a_chat_with_ordinary_questions(self):
        self.post("/api/codebook/prepare", {"path": str(self.f.rules)})
        self.post("/api/codebook/lock", {})
        self.post("/api/target", {"target": str(self.f.bg_a), "selected_paths": ["facts.txt"]})
        self.assertEqual(self.client.delete("/api/codebook").status_code, 200)
        self.assertEqual(w.ACTIVE["state"].data["context_issue"], "")
        self.assertIsNone(w.ACTIVE["state"].data.get("bg_context"))
        answer = self.post("/api/chat", {"question": "Explain facts"})
        self.assertIsNone(answer["classification"])

    def test_materials_first_then_rules_needs_no_second_confirmation(self):
        self.post("/api/target", {"target": str(self.f.bg_a), "selected_paths": ["facts.txt"]})
        self.post("/api/chat", {"question": "Explain facts"})
        self.post("/api/codebook/prepare", {"path": str(self.f.rules)})
        # Rules that are only being prepared do not disturb an ordinary chat.
        self.assertEqual(self.client.get("/api/status").json()["context_issue"], "")
        self.post("/api/chat", {"question": "Explain more"})
        self.post("/api/codebook/lock", {})
        status = self.client.get("/api/status").json()
        self.assertEqual((status["context_issue"], status["materials"]), ("", {"name": "BG_A", "count": 1}))
        self.assertEqual(status["bg_context"]["folder"], str(self.f.bg_a))
        self.assertEqual([item["role"] for item in self.client.get("/api/history").json()["history"]],
                         ["user", "assistant", "user", "assistant", "divider"])
        answer = self.post("/api/chat", {"question": "classify"})
        self.assertEqual(answer["classification"]["label"], "Rotationseinheit")
        self.assertNotIn("Explain facts", json.dumps(self.f.calls[-1]))  # answered without rules, not sent again
        exported = self.post("/api/export/session", {})["content"]
        self.assertIn("Explain facts", exported)

    def test_titles_follow_materials_and_result_and_tell_twins_apart(self):
        def titles():
            return {item["name"]: item["title"] for item in self.client.get("/api/sessions").json()["sessions"]}
        self.post("/api/chat", {"question": "What can you do?"})
        self.assertEqual(titles()["default"], "What can you do?")
        self.post("/api/codebook/prepare", {"path": str(self.f.rules)})
        self.post("/api/codebook/lock", {})
        target = {"target": str(self.f.bg_a), "selected_paths": ["facts.txt"]}
        self.post("/api/target", target)
        self.assertEqual(titles()["default"], "BG_A")
        self.post("/api/chat", {"question": "classify"})
        self.assertEqual(titles()["default"], "BG_A · Rotationseinheit")
        (self.f.bg_a / "more.txt").write_text("FIXTURE more facts.", encoding="utf-8")
        self.post("/api/target", {**target, "selected_paths": ["facts.txt", "more.txt"]})  # the old result no longer counts
        self.post("/api/session/new", {})
        self.post("/api/target", target)
        twins = titles()
        self.assertEqual(len(set(twins.values())), 2)
        for title in twins.values():
            self.assertRegex(title, r"^BG_A · \d\d\.\d\d\. \d\d:\d\d( \(2\))?$")
        self.post("/api/session/rename", {"name": "Station 20", "source": "default"})
        self.assertIn("Station 20", titles().values())

    def test_changed_but_unlocked_rules_still_require_locking(self):
        self.post("/api/codebook/prepare", {"path": str(self.f.rules)})
        self.post("/api/codebook/lock", {})
        self.post("/api/target", {"target": str(self.f.bg_a), "selected_paths": ["facts.txt"]})
        self.post("/api/codebook/prepare", {"path": str(self.f.rules)})  # new draft, not locked
        response = self.client.post("/api/target", json={"target": str(self.f.bg_a), "selected_paths": ["facts.txt"]})
        self.assertEqual(response.status_code, 409, response.text)
        self.assertEqual(response.json()["message_key"], "error.rules_lock")


if __name__ == "__main__":
    unittest.main(verbosity=2)
