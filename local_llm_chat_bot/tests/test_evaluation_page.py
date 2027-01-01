"""Evaluation page API: ground-truth versions (import, edit, log, export) and evaluation runs."""

from __future__ import annotations

import io
import json
import shutil
import subprocess
import sys
import threading
import time
import unittest
from pathlib import Path
from unittest import mock

from openpyxl import load_workbook

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))

from fastapi.testclient import TestClient  # noqa: E402

import chat_workbench as w  # noqa: E402
import evaluation as ev  # noqa: E402
import evaluation_page as ep  # noqa: E402
from fixture_support import FixtureEnvironment  # noqa: E402
from test_batch_classification import write_dataset, write_image  # noqa: E402
from test_evaluation import G, L, R, write_gt, write_run  # noqa: E402


EN = {"X-Workbench-Language": "en"}


class EvaluationPage(unittest.TestCase):
    def setUp(self):
        self.fixture = FixtureEnvironment().__enter__()
        self.addCleanup(self.fixture.__exit__, None, None, None)
        self.client = TestClient(w.app, raise_server_exceptions=False)
        self.addCleanup(self.client.close)
        self.root = self.fixture.root
        self.gt_file = write_gt(self.root / "R2_gt.xlsx")

    def post(self, url, body, status=200):
        response = self.client.post(url, json=body)
        self.assertEqual(response.status_code, status, response.text)
        return response.json()

    def import_gt(self, name=""):
        return self.post("/api/eval/gt/import", {"path": str(self.gt_file), "name": name})

    def test_batch_check_names_every_problem_at_once_in_the_page_language(self):
        body = {"mode": "text", "input_excel": str(self.fixture.rules), "prompt_file": "", "model": "bad model",
                "text_input_dir": str(self.root / "none"), "runs": 0}
        result = self.client.post("/api/batch/check", json=body, headers={"X-Workbench-Language": "de"}).json()["problems"]
        self.assertEqual([item["fields"] for item in result], [["b_excel"], ["b_model"], ["b_prompt"], ["b_textdir"], ["b_runs"]])
        self.assertTrue(all(item["message"].strip() for item in result))
        self.assertIn("Regeldatei", result[2]["message"])
        write_dataset(self.root / "list.xlsx", [{"SAP-Nummer": "1", "Data_Folder_Path": str(self.root)}])
        (self.root / "P1.txt").write_text('Answer {"class_label": "..."}', encoding="utf-8")
        body = {"mode": "pdf", "input_excel": str(self.root / "list.xlsx"), "prompt_file": str(self.root / "P1.txt"),
                "model": "gemini-2.5-pro", "sheet_name": "Nope"}
        self.assertEqual([item["fields"] for item in self.post("/api/batch/check", body)["problems"]], [["b_sheet"]])
        self.assertEqual(self.post("/api/batch/check", {**body, "sheet_name": ""})["problems"], [])

    def test_page_and_main_page_link(self):
        page = self.client.get("/evaluation")
        self.assertEqual(page.status_code, 200)
        self.assertIn("/api/eval/run", page.text)
        self.assertIn('href="/evaluation"', self.client.get("/").text)

    def test_import_works_with_any_file_name(self):
        for stem, expected in (
                ("BG_Klassifikation_P3_original_gemini-3.5-flash_pdf_only_run01_2027-01-01_14-10-00",
                 "BG_Klassifikation_P3_original__2027-01-01_14-10-00"),
                ("prompt_development_P3_gemini-2.5-pro_caching_2026-09-11_01-12-45",
                 "prompt_development_P3_gemini-2_2026-09-11_01-12-45"),
                ("Prüfliste Süd (2)", "Pruefliste Sued _2"), ("参考标签", "Labels")):
            source = self.root / f"{stem}{self.gt_file.suffix}"
            source.write_bytes(self.gt_file.read_bytes())
            info = self.post("/api/eval/gt/import", {"path": str(source), "name": ""})
            self.assertEqual((info["name"], info["rows"]), (expected, 6))
            copy = self.post("/api/eval/gt/save", {"base": expected, "name": expected + "_v2", "changes": []})
            self.assertEqual(copy["name"], expected + "_v2")

    def test_import_edit_log_and_export(self):
        info = self.import_gt()
        self.assertEqual((info["name"], info["rows"], info["active"], info["ambiguous"], info["excluded"]),
                         ("R2", 6, 5, 1, 1))
        self.assertIn("prompt", info["exclusion_column"].lower())  # named in the import message
        self.post("/api/eval/gt/import", {"path": str(self.gt_file), "name": ""}, 409)
        self.post("/api/eval/gt/import", {"path": str(self.gt_file), "name": "../bad"}, 400)
        self.post("/api/eval/gt/import", {"path": str(self.root / "missing.md"), "name": "X"}, 400)
        self.assertEqual([v["name"] for v in self.client.get("/api/eval/gt").json()], ["R2"])

        change = {"key": "0804AA0001", "primary": R, "allowed": [G], "excluded": False}
        refused = self.client.post("/api/eval/gt/save", json={"base": "R2", "name": "R2", "changes": [change]},
                                   headers=EN)
        self.assertEqual(refused.status_code, 409)  # a saved version never changes
        self.assertIn("new version", refused.json()["detail"])
        info = self.post("/api/eval/gt/save", {"base": "R2", "name": "R2_v2", "note": "check", "changes": [change]})
        self.assertEqual((info["name"], info["changes"], info["ambiguous"]), ("R2_v2", 1, 2))
        original = self.client.get("/api/eval/gt/version", params={"name": "R2"}).json()
        self.assertEqual(next(r for r in original["rows"] if r["key"] == "0804AA0001")["primary"], G)
        version = self.client.get("/api/eval/gt/version", params={"name": "R2_v2"}).json()
        self.assertEqual(version["info"]["source"], str(self.gt_file))  # the file it comes from, for the page
        row = next(r for r in version["rows"] if r["key"] == "0804AA0001")
        self.assertEqual((row["primary"], row["allowed"]), (R, [G, R]))
        self.assertEqual({k: version["log"][-1][k] for k in ("action", "key", "before", "after", "note")},
                         {"action": "edit", "key": "0804AA0001", "before": G, "after": f"{R} (+ {G})",
                          "note": "check"})
        unchanged = {"key": "0804AA0002", "primary": L, "allowed": [], "excluded": False}
        info = self.post("/api/eval/gt/save", {"base": "R2_v2", "name": "R2_v3", "changes": [unchanged]})
        self.assertEqual(info["changes"], 1)  # no log entry without a real change

        info = self.post("/api/eval/gt/save", {"base": "R2", "name": "R2 strict", "note": "",
                                               "changes": [{"key": "0804AA0002", "primary": "", "allowed": [],
                                                            "excluded": True}]})
        self.assertEqual((info["name"], info["excluded"]), ("R2 strict", 2))
        self.post("/api/eval/gt/save", {"base": "R2", "name": "R2 strict", "changes": []}, 409)
        for bad in ({"key": "0804AA0004", "primary": "", "allowed": [], "excluded": False},
                    {"key": "0804AA0004", "primary": "Schraube", "allowed": [], "excluded": False},
                    {"key": "nope", "primary": G, "allowed": [], "excluded": False}):
            self.post("/api/eval/gt/save", {"base": "R2", "name": "R2_bad", "changes": [bad]}, 400)

        md = self.client.get("/api/eval/gt/export", params={"name": "R2_v2", "format": "md"})
        self.assertEqual(md.status_code, 200)
        exported = self.root / "R2_export.md"
        exported.write_bytes(md.content)
        gt = ev.load_gt(exported, "R2_v2")
        self.assertEqual(gt.labels["0804AA0001"], (R, frozenset({R, G})))
        self.assertEqual(gt.excluded, {"0804AA0006"})
        self.assertIn("## Änderungen / Changes", md.text)
        xlsx = self.client.get("/api/eval/gt/export", params={"name": "R2_v2", "format": "xlsx"})
        self.assertEqual(xlsx.status_code, 200)
        book = load_workbook(io.BytesIO(xlsx.content))
        self.assertEqual(book.sheetnames, ["R2_v2", "Changes"])

        self.post("/api/eval/gt/delete", {"name": "R2 strict"})
        self.assertEqual([v["name"] for v in self.client.get("/api/eval/gt").json()], ["R2", "R2_v2", "R2_v3"])
        self.post("/api/eval/gt/delete", {"name": "R2 strict"}, 404)

    def test_scan_run_and_files(self):
        self.import_gt()
        results = self.root / "results"
        write_run(results / "prompt_development_P1_gemini-2.5-pro_image_only_run01.xlsx",
                  {"0804AA0001": G, "0804AA0002": L, "0804AA0003": "", "TC:AS5": R})
        write_run(results / "prompt_development_P1_gemini-2.5-pro_image_only_run02.xlsx",
                  {"0804AA0001": R, "0804AA0002": L, "0804AA0003": G, "TC:AS5": L})
        body = {"gt": "R2", "results": [str(results)], "labels": "de", "matrix": "both"}
        scan = self.post("/api/eval/scan", body)
        self.assertEqual(scan["counts"]["empty"], 1)
        self.assertEqual(scan["empty"][0]["bg"], "0804AA0003")
        self.assertEqual(scan["empty"][0]["folder"], "D:\\0804AA0003")
        self.assertEqual(scan["groups"][0]["batches"], [{"n_bg": 4, "runs": 2, "files": [
            "prompt_development_P1_gemini-2.5-pro_image_only_run01.xlsx",
            "prompt_development_P1_gemini-2.5-pro_image_only_run02.xlsx"]}])

        result = self.post("/api/eval/run", body)
        overall = result["groups"][0]["scopes"][0]["subsets"]["all"]
        self.assertAlmostEqual(overall["acc"], (2 / 3 + 3 / 4) / 2)
        self.assertIn("<svg", result["svg"])
        self.assertIn("LE = Lineareinheit", result["svg"])
        self.assertEqual([f["kind"] for f in result["files"]], ["excel", "svg", "bootstrap"])
        self.assertEqual(len(result["stability"]), 2)
        self.assertTrue(result["draws"]["file"].startswith("Bootstrap_Ziehungen_R2_4BG_"))
        excel = self.client.get("/api/eval/file", params={"run": result["run"], "name": "Evaluation_R2.xlsx"})
        self.assertEqual(excel.status_code, 200)
        self.assertIn("KMS_gemini-2.5-pro_P1_image", load_workbook(io.BytesIO(excel.content)).sheetnames)
        for params, status in ((dict(run=result["run"], name="../x"), 400), (dict(run="..", name="a"), 400),
                               (dict(run=result["run"], name="nothing.csv"), 404)):
            self.assertEqual(self.client.get("/api/eval/file", params=params).status_code, status)
        again = self.post("/api/eval/run", body)
        self.assertNotEqual(again["run"], result["run"])
        self.assertEqual(again["draws"]["file"], result["draws"]["file"])  # draws reused

        self.post("/api/eval/run", {**body, "results": [str(self.root / "missing")]}, 400)
        self.post("/api/eval/run", {**body, "statistic": "median"}, 400)
        self.post("/api/eval/run", {**body, "gt": "R9"}, 404)
        self.post("/api/eval/run", {**body, "results": [str(self.fixture.bg_a)]}, 400)

    def test_ground_truth_with_other_classes(self):
        from test_evaluation_classes import DT, LA, SO, write_custom_gt
        write_custom_gt(self.root / "Team.xlsx")
        info = self.post("/api/eval/gt/import", {"path": str(self.root / "Team.xlsx"), "name": "Team"})
        self.assertEqual(info["excluded"], 0)
        self.assertNotIn("exclusion_column", info)  # no exclusion column, nothing to name
        version = self.client.get("/api/eval/gt/version", params={"name": "Team"}).json()
        self.assertEqual(version["classes"], [LA, DT, SO])
        self.assertFalse(version["scheme"]["thesis"])
        self.assertEqual(version["scheme"]["classes"][0]["abbr_de"], "LMR")
        thesis = self.import_gt()
        self.assertTrue(self.client.get("/api/eval/gt/version", params={"name": thesis["name"]}).json()["scheme"]["thesis"])
        # Abbreviations: duplicates refused; a class from the rule file can be added.
        self.post("/api/eval/gt/classes", {"name": "Team", "abbr": {LA: "DT", DT: "DT"}}, 400)
        saved = self.post("/api/eval/gt/classes", {"name": "Team", "abbr": {LA: "LA", DT: "DT"}, "add": ["Greifer"]})
        self.assertEqual([c["name"] for c in saved["classes"]], [LA, DT, SO, "Greifer"])
        self.post("/api/eval/gt/classes", {"name": thesis["name"], "add": ["Neu"]}, 400)
        # Editor saves use the version's classes.
        self.post("/api/eval/gt/save", {"base": "Team", "name": "Team_v2", "changes": [
            {"key": "4", "primary": "Greifer", "allowed": [], "excluded": False}]})
        self.post("/api/eval/gt/save", {"base": "Team", "name": "Team_v3", "changes": [
            {"key": "4", "primary": "Lineareinheit", "allowed": [], "excluded": False}]}, 400)
        results = self.root / "team_results"
        write_run(results / "BG_Klassifikation_Regeln_gemini_pdf_only_1.xlsx",
                  {"1": LA, "2": "drehteller", "3": SO, "4": "Greifer", "5": "Roboter"})
        result = self.post("/api/eval/run", {"gt": "Team_v2", "results": [str(results)], "labels": "de"})
        self.assertAlmostEqual(result["groups"][0]["scopes"][0]["subsets"]["all"]["acc"], 4 / 5)
        self.assertIn("LA = " + LA, result["svg"])
        self.post("/api/eval/gt/classes", {"name": "Team_v2", "full_names": True})
        result = self.post("/api/eval/run", {"gt": "Team_v2", "results": [str(results)], "labels": "de"})
        self.assertNotIn("LA = ", result["svg"])

    @unittest.skipUnless(shutil.which("node"), "Node.js required for JavaScript checks")
    def test_page_script_syntax(self):
        page = (HERE.parent / "static" / "evaluation.html").read_text(encoding="utf-8")
        scripts = [part.split("</script>", 1)[0] for part in page.split("<script>")[1:]]
        for code in scripts:  # theme set-up in <head>, page code at the end
            subprocess.run(["node", "--check"], input=code, text=True, check=True, capture_output=True)
        script = max(scripts, key=len)
        for language in ("en", "de", "zh"):
            self.assertIn(f"\n{language}:{{", "\n" + script.split("const T={", 1)[1])



class FakeFarm:
    """Stands in for batch_requests.BatchConnector."""
    calls: list[tuple[str, str, str | None, str | None]] = []
    systems: list[str] = []
    delay = 0.0
    gate: threading.Event | None = None

    def __init__(self, model, api_key, session_id=None, base_url=None):
        self.model, self.key, self.session, self.base = model, api_key, session_id, base_url

    def ask_about_files(self, file_paths, question, system_prompt=None, generation_config=None):
        FakeFarm.calls.append((self.model, self.key, self.session, self.base))
        FakeFarm.systems.append(system_prompt or "")
        if "list the classes" in (system_prompt or ""):
            return json.dumps({"classes": [{"name": "Greifer", "quote": "Greifer: Backen"},
                                           {"name": "Sonstiges", "quote": "Sonstiges"}], "none_class": "Sonstiges"})
        if FakeFarm.gate is not None:
            FakeFarm.gate.wait(10)
        time.sleep(FakeFarm.delay)
        return json.dumps({"class_label": "Greifer", "reasoning": "jaws", "confidence_percent": 80})

    def get_last_token_usage(self):
        return {"input_tokens": 3, "output_tokens": 2, "total_tokens": 5}


class BatchPage(unittest.TestCase):
    def setUp(self):
        self.fixture = FixtureEnvironment().__enter__()
        self.addCleanup(self.fixture.__exit__, None, None, None)
        self.client = TestClient(w.app, raise_server_exceptions=False)
        self.addCleanup(self.client.close)
        self.tmp = self.fixture.root
        FakeFarm.calls, FakeFarm.systems, FakeFarm.delay, FakeFarm.gate = [], [], 0.0, None
        for patcher in (mock.patch.object(ep, "BATCH_CONNECTOR", FakeFarm),
                        mock.patch.object(ep, "BATCH", ep.BatchState()),
                        mock.patch.object(ep, "_farm", lambda: ("page-key", "http://farm.test/api"))):
            patcher.start()
            self.addCleanup(patcher.stop)
        self.addCleanup(self.wait_idle)
        rows = []
        for number in range(1, 4):
            folder = self.tmp / f"BG{number}"
            if number < 3:
                write_image(folder / "foto.png")
            rows.append({"SAP-Nummer": str(number), "Teamcenter": f"AS{number}", "Data_Folder_Path": str(folder)})
        write_dataset(self.tmp / "dataset.xlsx", rows)
        (self.tmp / "P1.txt").write_text('Classify the Baugruppe. {"class_label": "..."}', encoding="utf-8")
        self.body = {"mode": "image", "input_excel": str(self.tmp / "dataset.xlsx"),
                     "prompt_file": str(self.tmp / "P1.txt"), "model": "gemini-2.5-pro",
                     "output_dir": str(self.tmp / "out"), "max_workers": 1, "runs": 2}

    def wait_idle(self):
        thread = ep.BATCH.thread
        if thread is not None:
            ep.BATCH.stop.set()
            if FakeFarm.gate is not None:
                FakeFarm.gate.set()
            thread.join(10)

    def wait(self, statuses=("done", "stopped", "error"), timeout=20.0):
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            state = self.client.get("/api/batch/status").json()
            if state["status"] in statuses:
                return state
            time.sleep(0.05)
        self.fail(f"batch did not finish: {state}")

    def test_farm_settings_come_from_the_active_env(self):
        key, base = w.batch_farm_settings()
        self.assertEqual(key, "offline-fixture-only")
        self.assertTrue(base.startswith("http://127.0.0.1:"))

    def test_only_a_result_file_of_this_job_can_be_opened(self):
        self.client.post("/api/batch/start", json={**self.body, "runs": 1})
        result, = self.wait()["files"]
        opened = []
        with mock.patch.object(ep.os, "startfile", opened.append, create=True):
            self.assertEqual(self.client.post("/api/batch/open", json={"path": result}).status_code, 200)
            other = self.client.post("/api/batch/open", json={"path": str(self.tmp / "dataset.xlsx")})
            self.assertEqual(other.status_code, 400)
        self.assertEqual(opened, [result])
        with mock.patch.object(ep.os, "startfile", mock.Mock(side_effect=OSError), create=True):  # no Excel
            answer = self.client.post("/api/batch/open", json={"path": result})
        self.assertEqual(answer.status_code, 400)
        self.assertIn(Path(result).name, answer.text)

    def test_runs_report_progress_missing_folders_and_files(self):
        self.assertEqual(self.client.get("/api/batch/status").json()["status"], "idle")
        started = self.client.post("/api/batch/start", json=self.body)
        self.assertEqual(started.status_code, 200, started.text)
        state = self.wait()
        self.assertEqual(state["status"], "done", state)
        self.assertEqual((state["run"], state["runs"], state["done"], state["total"]), (2, 2, 3, 3))
        self.assertEqual(len(state["files"]), 2)
        self.assertEqual(len(FakeFarm.calls), 4)
        self.assertEqual({(c[1], c[3]) for c in FakeFarm.calls}, {("page-key", "http://farm.test/api")})
        self.assertEqual([(m["run"], m["sap"], m["folder"]) for m in state["missing"]],
                         [(1, "3", str(self.tmp / "BG3")), (2, "3", str(self.tmp / "BG3"))])
        self.assertTrue(any("Run 1/2" in line for line in state["log"]))
        book = load_workbook(state["files"][0])
        sheet = book["Sheet1"]
        header = [c.value for c in sheet[1]]
        self.assertEqual(sheet.cell(row=2, column=header.index("Predicted_Label") + 1).value, "Greifer")
        self.assertIn("Missing_Labels", book.sheetnames)
        self.assertTrue(list((self.tmp / "out" / "logs").glob("batch_*.log")))

    def test_codebook_rule_file_classes_and_answer_format(self):
        codebook = self.tmp / "codebook.md"
        codebook.write_text("Greifer: Backen greifen Teile.\nSonstiges: alles andere.", encoding="utf-8")
        info = self.client.post("/api/batch/rules", json={"rule_file": str(codebook)}).json()
        self.assertEqual((info["has_format"], "classes" in info), (False, False))
        found = self.client.post("/api/batch/rules/classes",
                                 json={"rule_file": str(codebook), "model": "gemini-2.5-pro"})
        self.assertEqual(found.status_code, 200, found.text)
        self.assertEqual([c["name"] for c in found.json()["classes"]], ["Greifer", "Sonstiges"])
        info = self.client.post("/api/batch/rules", json={"rule_file": str(codebook)}).json()
        self.assertTrue(info["cached"])  # the page shows the classes again without a request
        self.assertEqual(len(FakeFarm.calls), 1)
        started = self.client.post("/api/batch/start", json={**self.body, "prompt_file": str(codebook), "runs": 1,
                                                            "classes": ["Greifer", "Sonstiges"]})
        self.assertEqual(started.status_code, 200, started.text)
        self.assertEqual(self.wait()["status"], "done")
        prompt = FakeFarm.systems[-1]
        self.assertTrue(prompt.startswith("Greifer: Backen"))
        self.assertIn("- Sonstiges", prompt)
        self.assertIn('"class_label"', prompt)
        refused = self.client.post("/api/batch/start", json={**self.body, "prompt_file": str(codebook)}, headers=EN)
        self.assertEqual(refused.status_code, 400)
        self.assertIn("confirm the classes", refused.json()["detail"])
        thesis = self.tmp / "P2.txt"
        thesis.write_text('Klassen ... {"class_label": "..."}', encoding="utf-8")
        self.assertTrue(self.client.post("/api/batch/rules", json={"rule_file": str(thesis)}).json()["has_format"])
        bad = self.client.post("/api/batch/rules", json={"rule_file": str(self.tmp / "dataset.xlsx")}, headers=EN)
        self.assertEqual(bad.status_code, 400)
        self.assertIn("Rule file", bad.json()["detail"])

    def test_locked_classes_are_kept_per_rule_text_and_check_the_answers(self):
        thesis = self.tmp / "P2.txt"
        thesis.write_text('Klassen ... {"class_label": "..."}', encoding="utf-8")
        empty = self.client.post("/api/batch/rules/lock", json={"rule_file": str(thesis), "classes": [" "]}, headers=EN)
        self.assertEqual(empty.status_code, 400)
        self.assertIn("class list is empty", empty.json()["detail"])
        locked = self.client.post("/api/batch/rules/lock", json={"rule_file": str(thesis), "classes": ["Roboter", "roboter", "Sonstiges"]})
        self.assertEqual(locked.json()["classes"], ["Roboter", "Sonstiges"])
        self.assertEqual(self.client.post("/api/batch/rules", json={"rule_file": str(thesis)}).json()["locked_classes"],
                         ["Roboter", "Sonstiges"])
        # Same text under another name: the same locked list; other text: none.
        copy = self.tmp / "P2_copy.txt"
        copy.write_text(thesis.read_text(encoding="utf-8"), encoding="utf-8")
        self.assertIn("locked_classes", self.client.post("/api/batch/rules", json={"rule_file": str(copy)}).json())
        thesis.write_text('Klassen neu {"class_label": "..."}', encoding="utf-8")
        self.assertNotIn("locked_classes", self.client.post("/api/batch/rules", json={"rule_file": str(thesis)}).json())
        self.client.post("/api/batch/rules/lock", json={"rule_file": str(copy), "locked": False})
        self.assertNotIn("locked_classes", self.client.post("/api/batch/rules", json={"rule_file": str(copy)}).json())
        # The file brings its format: sent as it is; answers outside the list are counted, the file stays unchanged.
        started = self.client.post("/api/batch/start", json={**self.body, "prompt_file": str(copy), "runs": 1,
                                                            "classes": ["Roboter", "Sonstiges"]})
        self.assertEqual(started.status_code, 200, started.text)
        done = self.wait()
        self.assertEqual(done["status"], "done")
        self.assertEqual(FakeFarm.systems[-1], copy.read_text(encoding="utf-8"))
        self.assertEqual(done["file_status"][0]["outside"], {"Greifer": 2})

    def test_invalid_input_is_refused(self):
        for change, text in (({"prompt_file": str(self.tmp / "nope.txt")}, "Rule file"),
                             ({"mode": "text", "text_input_dir": str(self.tmp / "nope")}, "Text folder"), ({"model": "bad model!"}, "Model"),
                             ({"runs": 0}, "runs 1–100"), ({"mode": "video"}, "Invalid option"),
                             ({"resume": str(self.tmp / "dataset.xlsx")}, "set runs to 1"),
                             ({"sheet_name": "Other"}, "Other")):
            response = self.client.post("/api/batch/start", json={**self.body, **change}, headers=EN)
            self.assertEqual(response.status_code, 400, (change, response.text))
            self.assertIn(text, response.json()["detail"])
        with mock.patch.object(ep, "_farm", side_effect=OSError("BOSCH_FARM_SUBSCRIPTION_KEY missing")):
            response = self.client.post("/api/batch/start", json=self.body)
        self.assertEqual(response.status_code, 400)
        self.assertIn("SUBSCRIPTION_KEY", response.json()["detail"])

    def test_messages_follow_the_page_language(self):
        """Every refusal of the batch/evaluation page reads in the reader's language."""
        cases = (({"input_excel": ""}, {"en": "List to classify (Excel): missing.",
                                         "de": "Liste der zu klassifizierenden Baugruppen (Excel): fehlt.",
                                         "zh": "待分类清单（Excel）：未填写。"}),
                 ({"prompt_file": str(self.tmp / "nope.txt")}, {"en": "Rule file: file not found", "de": "Regeldatei: Datei nicht gefunden",
                                                               "zh": "规则文件：找不到文件"}),
                 ({"sheet_name": "Other"}, {"en": "Sheet “Other” not found.", "de": "Blatt „Other“ nicht gefunden.",
                                            "zh": "找不到工作表“Other”。"}))
        for change, expected in cases:
            for language, text in expected.items():
                response = self.client.post("/api/batch/start", json={**self.body, **change},
                                            headers={"X-Workbench-Language": language})
                self.assertEqual(response.status_code, 400)
                self.assertIn(text, response.json()["detail"], (change, language))
        status = self.client.post("/api/batch/result-status", json={"path": str(self.tmp / "dataset.xlsx")},
                                  headers={"X-Workbench-Language": "de"})
        self.assertEqual(status.json()["detail"], "dataset.xlsx ist keine Ergebnisdatei der Batch-Klassifikation.")

    def test_stop_and_one_job_at_a_time(self):
        FakeFarm.gate = threading.Event()
        self.assertEqual(self.client.post("/api/batch/start", json={**self.body, "runs": 3}).status_code, 200)
        self.assertEqual(self.client.post("/api/batch/start", json=self.body).status_code, 409)
        self.assertEqual(self.client.post("/api/batch/stop", json={}).json()["status"], "stopping")
        FakeFarm.gate.set()
        state = self.wait()
        self.assertEqual(state["status"], "stopped")
        self.assertEqual(len(state["files"]), 1)

    def test_result_files_show_missing_rows_and_rerun_them(self):
        FakeFarm.gate = threading.Event()
        self.assertEqual(self.client.post("/api/batch/start", json={**self.body, "runs": 1}).status_code, 200)
        deadline = time.monotonic() + 10
        while not FakeFarm.calls and time.monotonic() < deadline:  # BG1 is being answered
            time.sleep(0.02)
        self.client.post("/api/batch/stop", json={})
        FakeFarm.gate.set()
        state = self.wait()
        self.assertEqual(state["status"], "stopped")
        self.assertNotIn("resume", state["request"])
        self.assertEqual(state["request"]["input_excel"], self.body["input_excel"])
        [status] = state["file_status"]
        self.assertEqual((status["rows"], status["missing"], status["unanswerable"], status["model"]),
                         (3, 2, 0, "gemini-2.5-pro"))
        # chosen by hand after a restart: same numbers
        by_hand = self.client.post("/api/batch/result-status", json={"path": status["path"]})
        self.assertEqual(by_hand.status_code, 200, by_hand.text)
        self.assertEqual(by_hand.json()["missing"], 2)
        # the page button sends the stored settings with resume = that file and one run
        calls = len(FakeFarm.calls)
        started = self.client.post("/api/batch/start", json={**state["request"], "runs": 1, "resume": status["path"]})
        self.assertEqual(started.status_code, 200, started.text)
        state = self.wait()
        self.assertEqual(state["status"], "done", state)
        self.assertEqual(state["files"], [status["path"]])
        self.assertEqual(len(FakeFarm.calls) - calls, 1)  # BG2 only; BG3 has no input files
        [after] = state["file_status"]
        self.assertEqual((after["missing"], after["no_files"], after["unanswerable"]), (0, 1, 0))
        missing_file = self.client.post("/api/batch/result-status", json={"path": str(self.tmp / "nope.xlsx")})
        self.assertEqual(missing_file.status_code, 400)
        not_a_result = self.client.post("/api/batch/result-status", json={"path": str(self.tmp / "P1.txt")})
        self.assertEqual(not_a_result.status_code, 400)


if __name__ == "__main__":
    unittest.main()
