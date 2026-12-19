"""One Excel template for the list to classify and the reference answers; offer its answers on the GT page."""

from __future__ import annotations

import io
import sys
import unittest
from pathlib import Path

from openpyxl import load_workbook

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))

from fastapi.testclient import TestClient  # noqa: E402

import batch_classification as bc  # noqa: E402
import chat_workbench as w  # noqa: E402
import evaluation as ev  # noqa: E402
import excel_template  # noqa: E402
from fixture_support import FixtureEnvironment  # noqa: E402


class ExcelTemplate(unittest.TestCase):
    def setUp(self):
        self.fixture = FixtureEnvironment().__enter__()
        self.addCleanup(self.fixture.__exit__, None, None, None)
        self.client = TestClient(w.app, raise_server_exceptions=False)
        self.addCleanup(self.client.close)
        self.root = self.fixture.root

    def download(self, lang="en") -> Path:
        response = self.client.get("/api/template.xlsx", params={"lang": lang})
        self.assertEqual(response.status_code, 200, response.text)
        self.assertIn(excel_template.FILE_NAME, response.headers["content-disposition"])
        path = self.root / f"template_{lang}.xlsx"
        path.write_bytes(response.content)
        return path

    def test_layout_drop_down_and_help_language(self):
        book = load_workbook(io.BytesIO(self.download("zh").read_bytes()))
        self.assertEqual(book.sheetnames, ["Experiment_Dataset", "说明"])  # data first: GT import reads sheet 1
        data = book["Experiment_Dataset"]
        self.assertEqual([c.value for c in data[1]], list(excel_template.COLUMNS))
        self.assertEqual(data.max_row, 1 + len(excel_template.EXAMPLES))
        [rule] = data.data_validations.dataValidation
        self.assertEqual(str(rule.sqref), "F2:F2000")
        self.assertEqual(rule.formula1.strip('"').split(","), list(ev.CLASSES))
        self.assertIn("Ground Truth 不会发给模型", book["说明"]["A1"].value)
        self.assertEqual(load_workbook(self.download("de")).sheetnames[1], "Hilfe")
        self.assertEqual(load_workbook(self.download("xx")).sheetnames[1], "Help")

    def test_filled_template_works_for_batch_and_ground_truth(self):
        path = self.download()
        rows = bc.select_rows(bc.load_dataset(path, "Experiment_Dataset"), "all", None)
        self.assertEqual([r["SAP-Nummer"] for r in rows], ["0804AA0001", "0804AA0002"])
        for row in rows:  # the answer never reaches the model
            question = bc.build_question("pdf", row)
            self.assertNotIn(row["Ground Truth"], question)
            self.assertIn(row["Benennung (D)"], question)
        gt, _ = ev.gt_rows(path)
        self.assertEqual([(r["primary"], r["allowed"]) for r in gt],
                         [("Greifer", ["Greifer"]), ("Lineareinheit", ["Lineareinheit", "Rotationseinheit"])])

    def test_list_status_offers_answers_once(self):
        path = self.download()
        status = self.client.post("/api/eval/gt/list-status", json={"path": str(path)}).json()
        self.assertEqual((status["available"], status["rows"], status["imported_as"]), (True, 2, ""))
        info = self.client.post("/api/eval/gt/import", json={"path": status["path"], "name": ""}).json()
        self.assertEqual(info["name"], "template_en")
        status = self.client.post("/api/eval/gt/list-status", json={"path": str(path)}).json()
        self.assertEqual(status["imported_as"], "template_en")
        # nothing to offer: no file, no Ground Truth column, or the column is empty
        for other in ("", str(self.root / "missing.xlsx")):
            self.assertFalse(self.client.post("/api/eval/gt/list-status", json={"path": other}).json()["available"])
        book = load_workbook(path)
        sheet = book.active
        for row in sheet.iter_rows(min_row=2):
            row[5].value = None
        sheet.title = "Experiment_Dataset"
        empty = self.root / "empty_gt.xlsx"
        book.save(empty)
        self.assertFalse(self.client.post("/api/eval/gt/list-status", json={"path": str(empty)}).json()["available"])
        sheet.delete_cols(6, 2)
        no_column = self.root / "no_column.xlsx"
        book.save(no_column)
        self.assertFalse(self.client.post("/api/eval/gt/list-status",
                                          json={"path": str(no_column)}).json()["available"])


if __name__ == "__main__":
    unittest.main()
