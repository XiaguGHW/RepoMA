"""Evaluation cases beyond the thesis: per-BG statistic, single runs, overlaps, labels, files."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
from openpyxl import Workbook, load_workbook

APP = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(APP))

import evaluation as ev  # noqa: E402

G, L, R = "Greifer", "Lineareinheit", "Roboter"
GT_ROWS = [  # SAP, Teamcenter, GT, further allowed, prompt_engineering
    ("0804AA0001", "AS1", G, "", ""), ("0804AA0002", "AS2", L, "", ""), ("0804AA0003", "AS3", R, "Greifer", ""),
    ("0804AA0004", "AS4", G, "", ""), ("", "AS5", L, "", ""), ("0804AA0006", "AS6", R, "", "yes"),
]


def write_gt(path: Path) -> Path:
    book = Workbook()
    ws = book.active
    ws.append(["SAP-Nummer", "Teamcenter", "Ground Truth", "Weitere zulässige Ground Truth", "prompt_engineering"])
    for row in GT_ROWS:
        ws.append([cell or None for cell in row])
    book.save(path)
    return path


def write_run(path: Path, predictions: dict[str, str], model: str = "gemini-2.5-pro") -> Path:
    book = Workbook()
    ws = book.active
    ws.title = "Sheet1"
    ws.append(["SAP-Nummer", "Teamcenter", "Benennung (D)", "Predicted_Label", "Run_Model", "Prompt_Config",
               "Data_Folder_Path", "Processing_Status"])
    for key, label in predictions.items():
        sap, tc = ("", key[3:]) if key.startswith("TC:") else (key, "")
        ws.append([sap or None, tc or None, f"Name {key}", label or None, model, "P1", f"D:\\{key}",
                   "SUCCESS" if label else "ERROR: HTTP error 500"])
    path.parent.mkdir(parents=True, exist_ok=True)
    book.save(path)
    return path


class Evaluation(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="eval "))
        self.gt = ev.load_gt(write_gt(self.tmp / "R2_gt.xlsx"))
        self.res = self.tmp / "results"

    def run_file(self, name: str, predictions: dict[str, str], model: str = "gemini-2.5-pro") -> Path:
        return write_run(self.res / f"prompt_development_P1_{model}_image_only_{name}.xlsx", predictions, model)

    def test_ground_truth_from_excel(self):
        self.assertEqual(self.gt.name, "R2")
        self.assertEqual(sorted(self.gt.labels), ["0804AA0001", "0804AA0002", "0804AA0003", "0804AA0004", "TC:AS5"])
        self.assertEqual(self.gt.excluded, {"0804AA0006"})
        self.assertEqual(self.gt.labels["0804AA0003"], (R, frozenset({R, G})))
        self.assertEqual(self.gt.match("804AA0001 "), "0804AA0001")      # leading zeros, spaces
        self.assertEqual(self.gt.match(None, "AS5"), "TC:AS5")
        self.assertEqual(self.gt.match("unknown", "AS2"), "0804AA0002")  # SAP unknown -> Teamcenter

    def test_single_run(self):
        self.run_file("run01", {"0804AA0001": G, "0804AA0002": "Roboter", "0804AA0003": "gripper",
                                "0804AA0004": "", "TC:AS5": "Foo"})
        e = ev.evaluate(self.gt, [self.res], self.tmp / "out")
        x = e.results["gemini-2.5-pro | P1 | image"]["overall"]["all"]
        self.assertEqual((x["n"], x["runs"], x["statistic"]), (4, 1, "per_run"))
        self.assertAlmostEqual(x["acc"], 2 / 4)                       # empty left out, "Foo" wrong
        self.assertTrue(np.isnan(x["sd"]))
        self.assertFalse(np.isnan(x["ci_lo"]))
        types = sorted(i["type"] for i in e.issues)
        self.assertEqual(types, ["empty", "invalid"])
        empty = next(i for i in e.issues if i["type"] == "empty")
        self.assertEqual((empty["bg"], empty["folder"], empty["status"]),
                         ("0804AA0004", "D:\\0804AA0004", "ERROR: HTTP error 500"))

    def test_batches_with_different_run_counts_use_per_bg(self):
        first = {"0804AA0001": G, "0804AA0002": L, "0804AA0003": G}
        for run, label in enumerate([G, L, L], start=1):    # batch 1: 3 runs; BG 1 correct 1 of 3
            self.run_file(f"a_run{run:02d}", {**first, "0804AA0001": label})
        self.run_file("b_run01", {"0804AA0004": G, "TC:AS5": R})  # batch 2: 1 run
        e = ev.evaluate(self.gt, [self.res], self.tmp / "out")
        group = e.groups[0]
        self.assertEqual(group.statistic, "per_bg")
        self.assertEqual([[len(b.keys), len(b.files)] for b in group.batches], [[3, 3], [2, 1]])
        self.assertEqual(e.draws.strata, [["0804AA0001", "0804AA0002", "0804AA0003"], ["0804AA0004", "TC:AS5"]])
        res = e.results[group.name]
        overall = res["overall"]["all"]
        self.assertAlmostEqual(overall["acc"], np.mean([1 / 3, 1, 1, 1, 0]))
        self.assertEqual(overall["runs"], "1–3")
        self.assertAlmostEqual(res["batches"][0]["all"]["acc"], np.mean([1, 2 / 3, 2 / 3]))  # per run
        self.assertAlmostEqual(res["batches"][1]["all"]["acc"], 0.5)
        unamb, amb = ev.confusion_data(self.gt, group.predictions_per_bg(), labels="en")
        rows = dict(unamb)
        self.assertAlmostEqual(rows[G]["cnt"][G], 1 / 3 + 1)   # each BG counts 1, split over its runs
        self.assertAlmostEqual(rows[G]["cnt"][L], 2 / 3)
        self.assertEqual(ev.set_label(amb[0][0], "en"), "{RO, GR}")
        self.assertEqual(ev.set_label(amb[0][0], "de"), "{GR, RO}")

    def test_partial_file_joins_its_batch_and_overlap_pools(self):
        full = {"0804AA0001": G, "0804AA0002": L, "0804AA0003": R}
        self.run_file("run01", full)
        self.run_file("run02", {"0804AA0001": G, "0804AA0002": L})
        self.run_file("x_run01", {"0804AA0003": G, "0804AA0004": G}, model="claude-haiku-4-5")
        self.run_file("x_run02", {"0804AA0003": R, "0804AA0001": G}, model="claude-haiku-4-5")
        e = ev.evaluate(self.gt, [self.res], self.tmp / "out")
        pro = next(g for g in e.groups if g.name.startswith("gemini"))
        self.assertEqual(len(pro.batches), 1)
        self.assertIn("only 2 of 3", pro.notes[0])
        haiku = next(g for g in e.groups if g.name.startswith("claude"))
        self.assertEqual((len(haiku.batches), haiku.statistic), (2, "per_bg"))
        self.assertIn("1 Baugruppen are in more than one batch", haiku.notes[0])
        shares = haiku.predictions_per_bg()
        self.assertEqual(shares["0804AA0003"], [R, G])           # pooled over both batches
        self.assertAlmostEqual(e.results[haiku.name]["overall"]["all"]["acc"], np.mean([1, 1, 1]))

    def test_draws_saved_and_reused_and_no_stratify(self):
        self.run_file("run01", {"0804AA0001": G, "0804AA0002": L})
        out = self.tmp / "out"
        first = ev.evaluate(self.gt, [self.res], out)
        stamp = first.draws.path.stat().st_mtime_ns
        second = ev.evaluate(self.gt, [self.res], out)
        self.assertEqual(second.draws.path, first.draws.path)
        self.assertEqual(second.draws.path.stat().st_mtime_ns, stamp)
        self.assertTrue(np.array_equal(first.draws.D, second.draws.D))
        self.run_file("b_run01", {"0804AA0004": G})
        flat = ev.evaluate(self.gt, [self.res], out, stratify=False)
        self.assertEqual(len(flat.draws.strata), 1)

    def test_outputs_in_english_and_own_files_skipped(self):
        self.run_file("run01", {"0804AA0001": G, "0804AA0002": "Roboter", "0804AA0003": R})
        self.run_file("run02", {"0804AA0001": L, "0804AA0002": L, "0804AA0003": R})
        out = self.res / "out"   # inside the results folder: own outputs must be skipped next time
        e = ev.evaluate(self.gt, [self.res], out, labels="en", matrix="both")
        e = ev.evaluate(self.gt, [self.res], out, labels="en", matrix="both")
        self.assertEqual(len(e.groups[0].batches[0].files), 2)
        book = load_workbook(e.files["excel"])
        self.assertEqual(book.sheetnames, ["Overview", "Values", "Runs", "Stability", "Checks",
                                           "KM_gemini-2.5-pro_P1_image", "KMS_gemini-2.5-pro_P1_image"])
        stability = [[c.value for c in row] for row in book["Stability"].iter_rows(min_row=2)]
        self.assertEqual([(r[1], r[2], r[4]) for r in stability],
                         [("0804AA0001", "Name 0804AA0001", "1/2"), ("0804AA0002", "Name 0804AA0002", "1/2")])
        km = [[c.value for c in row] for row in book["KM_gemini-2.5-pro_P1_image"].iter_rows(min_row=3, max_row=3)]
        self.assertEqual(km[0][1:8], ["MAS", "RU", "RO", "GR", "LU", "CU", "NC"])
        svg = e.files["svg"].read_text(encoding="utf-8")
        self.assertIn("MAS = Multi-Achs-System (Gantry)", svg)
        self.assertIn("mean of 2 runs, n = 3", svg)
        values = e.files["bootstrap"].read_text(encoding="utf-8-sig").splitlines()
        self.assertEqual(len(values), 1 + 5 + ev.B)

    def test_cli(self):
        self.run_file("run01", {"0804AA0001": G, "0804AA0002": ""})
        code = ev.main(["--gt", str(self.tmp / "R2_gt.xlsx"), "--results", str(self.res), "--out",
                        str(self.tmp / "cli"), "--labels", "de", "--matrix", "none"])
        self.assertEqual(code, 0)
        book = load_workbook(self.tmp / "cli" / "Evaluation_R2.xlsx")
        self.assertEqual(book.sheetnames, ["Übersicht", "Werte", "Läufe", "Stabilität", "Prüfungen"])


if __name__ == "__main__":
    unittest.main()
