"""Evaluation page API: ground-truth versions (import, edit, log, export) and evaluation runs."""

from __future__ import annotations

import io
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

from openpyxl import load_workbook

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))

from fastapi.testclient import TestClient  # noqa: E402

import chat_workbench as w  # noqa: E402
import evaluation as ev  # noqa: E402
from fixture_support import FixtureEnvironment  # noqa: E402
from test_evaluation import G, L, R, write_gt, write_run  # noqa: E402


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

    def test_page_and_main_page_link(self):
        page = self.client.get("/evaluation")
        self.assertEqual(page.status_code, 200)
        self.assertIn("/api/eval/run", page.text)
        self.assertIn('href="/evaluation"', self.client.get("/").text)

    def test_import_edit_log_and_export(self):
        info = self.import_gt()
        self.assertEqual((info["name"], info["rows"], info["active"], info["ambiguous"], info["excluded"]),
                         ("R2", 6, 5, 1, 1))
        self.post("/api/eval/gt/import", {"path": str(self.gt_file), "name": ""}, 409)
        self.post("/api/eval/gt/import", {"path": str(self.gt_file), "name": "../bad"}, 400)
        self.post("/api/eval/gt/import", {"path": str(self.root / "missing.md"), "name": "X"}, 400)
        self.assertEqual([v["name"] for v in self.client.get("/api/eval/gt").json()], ["R2"])

        change = {"key": "0804AA0001", "primary": R, "allowed": [G], "excluded": False}
        info = self.post("/api/eval/gt/save", {"base": "R2", "name": "R2", "note": "check", "changes": [change]})
        self.assertEqual((info["changes"], info["ambiguous"]), (1, 2))
        version = self.client.get("/api/eval/gt/version", params={"name": "R2"}).json()
        row = next(r for r in version["rows"] if r["key"] == "0804AA0001")
        self.assertEqual((row["primary"], row["allowed"]), (R, [G, R]))
        self.assertEqual({k: version["log"][-1][k] for k in ("action", "key", "before", "after", "note")},
                         {"action": "edit", "key": "0804AA0001", "before": G, "after": f"{R} (+ {G})",
                          "note": "check"})
        unchanged = {"key": "0804AA0002", "primary": L, "allowed": [], "excluded": False}
        info = self.post("/api/eval/gt/save", {"base": "R2", "name": "R2", "changes": [unchanged]})
        self.assertEqual(info["changes"], 1)  # no log entry without a real change

        info = self.post("/api/eval/gt/save", {"base": "R2", "name": "R2 strict", "note": "",
                                               "changes": [{"key": "0804AA0002", "primary": "", "allowed": [],
                                                            "excluded": True}]})
        self.assertEqual((info["name"], info["excluded"]), ("R2 strict", 2))
        self.post("/api/eval/gt/save", {"base": "R2", "name": "R2 strict", "changes": []}, 409)
        self.post("/api/eval/gt/save", {"base": "R2", "name": "R2", "changes": [
            {"key": "0804AA0004", "primary": "", "allowed": [], "excluded": False}]}, 400)
        self.post("/api/eval/gt/save", {"base": "R2", "name": "R2", "changes": [
            {"key": "0804AA0004", "primary": "Schraube", "allowed": [], "excluded": False}]}, 400)
        self.post("/api/eval/gt/save", {"base": "R2", "name": "R2", "changes": [
            {"key": "nope", "primary": G, "allowed": [], "excluded": False}]}, 400)

        md = self.client.get("/api/eval/gt/export", params={"name": "R2", "format": "md"})
        self.assertEqual(md.status_code, 200)
        exported = self.root / "R2_export.md"
        exported.write_bytes(md.content)
        gt = ev.load_gt(exported, "R2")
        self.assertEqual(gt.labels["0804AA0001"], (R, frozenset({R, G})))
        self.assertEqual(gt.excluded, {"0804AA0006"})
        self.assertIn("## Änderungen / Changes", md.text)
        xlsx = self.client.get("/api/eval/gt/export", params={"name": "R2", "format": "xlsx"})
        self.assertEqual(xlsx.status_code, 200)
        book = load_workbook(io.BytesIO(xlsx.content))
        self.assertEqual(book.sheetnames, ["R2", "Changes"])

        self.post("/api/eval/gt/delete", {"name": "R2 strict"})
        self.assertEqual([v["name"] for v in self.client.get("/api/eval/gt").json()], ["R2"])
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

    @unittest.skipUnless(shutil.which("node"), "Node.js required for JavaScript checks")
    def test_page_script_syntax(self):
        page = (HERE.parent / "static" / "evaluation.html").read_text(encoding="utf-8")
        script = page.split("<script>", 1)[1].split("</script>", 1)[0]
        subprocess.run(["node", "--check"], input=script, text=True, check=True, capture_output=True)
        for language in ("en", "de", "zh"):
            self.assertIn(f"\n{language}:{{", "\n" + script.split("const T={", 1)[1])


if __name__ == "__main__":
    unittest.main()
