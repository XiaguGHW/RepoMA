"""The program evaluation gives the thesis numbers (scripts/17_pdf_metrics/evaluate_r1.py).

Synthetic predictions for the real R1 Baugruppen (115 main + 70 supplement, 10 runs; a second model
with 3 runs of the main dataset only, a third with one run) are evaluated by the thesis script and by
evaluation.py; every number, every bootstrap value, the draws and the confusion matrices must agree.
"""

from __future__ import annotations

import contextlib
import io
import random
import sys
import tempfile
import unittest
import warnings
from pathlib import Path

import numpy as np
from openpyxl import Workbook

HERE = Path(__file__).resolve().parent
APP = HERE.parent
REPO = APP.parent
SCRIPTS = REPO / "scripts" / "17_pdf_metrics"
R1 = REPO / "thesis" / "R1.md"
sys.path.insert(0, str(APP))

import evaluation as ev  # noqa: E402

try:
    import pandas  # noqa: F401
    HAVE_THESIS = SCRIPTS.exists() and R1.exists()
except ImportError:
    HAVE_THESIS = False

VARIANTS = {"Multi-Achs-System (Gantry)": "[A] gantry", "Keine der verfügbaren Klassen": "Keine der verfügbaren Klassen.",
            "Lineareinheit": "linear unit", "Kombinierte Einheit": "Umsetzeinheit"}


def write_run(path: Path, rows: list[tuple[str, str, str]], model: str) -> None:
    book = Workbook()
    ws = book.active
    ws.title = "Sheet1"
    ws.append(["SAP-Nummer", "Teamcenter", "Predicted_Label", "Run_Model", "Prompt_Config", "Data_Folder_Path"])
    for sap, tc, prediction in rows:
        ws.append([sap or None, tc or None, prediction or None, model, "P3", f"C:\\BG\\{sap or tc}"])
    path.parent.mkdir(parents=True, exist_ok=True)
    book.save(path)


def simulate(rng: random.Random, keys: list[str], gt: ev.GroundTruth, skill: float) -> dict[str, str]:
    out = {}
    for key in keys:
        r = rng.random()
        allowed = sorted(gt.labels[key][1])
        if r < skill:
            label = rng.choice(allowed)
        elif r < 0.95:
            label = rng.choice(ev.CLASSES)
        elif r < 0.97:
            label = ""
        elif r < 0.98:
            label = "Foo bar"
        else:
            label = rng.choice(allowed)
            label = VARIANTS.get(label, label.upper())
        out[key] = label
    return out


@unittest.skipUnless(HAVE_THESIS, "thesis scripts, R1.md or pandas not available")
class ThesisParity(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        warnings.simplefilter("ignore", ResourceWarning)  # pandas.ExcelFile in the thesis script
        sys.path.insert(0, str(SCRIPTS))
        with contextlib.redirect_stdout(io.StringIO()):
            import evaluate_r1 as thesis  # type: ignore[import-not-found]
        cls.T = thesis
        cls.tmp = Path(tempfile.mkdtemp(prefix="parity "))
        gt = ev.load_gt(R1)
        tc = {}
        for row in ev._table_rows(R1):
            sap, team = row.get("SAP-Nummer", ""), row.get("Teamcenter", "")
            tc[sap if sap else "TC:" + team] = team
        main_set = set(thesis.cm.MAIN_115)
        main = sorted(k for k in gt.labels if k in main_set)
        supp = sorted(k for k in gt.labels if k not in main_set)
        assert len(main) == 115 and len(supp) == 70
        rng = random.Random(7)
        root = cls.tmp / "results"
        plan = [("gemini-2.5-pro", "gemini-2.5-pro_pdf_P3_10_runs", main, 10, 0.80),
                ("gemini-2.5-pro", "gemini-2.5-pro_pdf_P3_70BG_10_runs", supp, 10, 0.80),
                ("claude-haiku-4-5", "claude-haiku-4-5_pdf_P3", main, 3, 0.70),
                ("gemini-2.5-flash", "gemini-2.5-flash_pdf_P3_single", main + supp, 1, 0.75)]
        for model, folder, keys, runs, skill in plan:
            for run in range(1, runs + 1):
                preds = simulate(rng, keys, gt, skill)
                rows = [("" if k.startswith("TC:") else k, tc[k], preds[k]) for k in keys]
                rng.shuffle(rows)
                write_run(root / folder / f"prompt_development_P3_{model}_pdf_only_run{run:02d}_2026.xlsx", rows,
                          model)
        cls.gt = gt
        out_thesis = cls.tmp / "out_thesis"
        with contextlib.redirect_stdout(io.StringIO()):
            tgt, pe, _ = thesis.load_gt(R1)
            issues: list = []
            cls.data, _ = thesis.collect([str(root)], "Sheet1", tgt, pe, issues)
            draws = thesis.BC.get_draws(tgt, pe, main_set, out_thesis, "R1")
        cls.tgt = tgt
        cls.thesis = {m: {"115": thesis.evaluate(tgt, d["main"], d["supp"], "115", draws) if d["main"] else None,
                          "185": thesis.evaluate(tgt, d["main"], d["supp"], "185", draws)
                          if d["main"] and d["supp"] else None}
                      for m, d in cls.data.items()}
        cls.thesis_draws = (out_thesis / "Bootstrap_Ziehungen_R1.csv").read_text(encoding="utf-8").splitlines()
        cls.ev = ev.evaluate(gt, [root], cls.tmp / "out", labels="de", matrix="both")

    def compare(self, thesis_row, row):
        for t_key, key in (("alle", "all"), ("eindeutig", "unambiguous"), ("mehrdeutig", "ambiguous")):
            a, b = thesis_row[t_key], row[key]
            for name in ("n", "runs", "acc", "sd", "ci_lo", "ci_hi", "p_lo", "p_hi", "acc_bg", "prec", "rec", "f1"):
                if name in a:
                    with self.subTest(subset=key, value=name):
                        self.assertTrue(np.isclose(a[name], b[name], rtol=0, atol=1e-12, equal_nan=True),
                                        f"{name}: thesis {a[name]} program {b[name]}")
            with self.subTest(subset=key, value="boots"):
                self.assertTrue(np.allclose(np.asarray(a["boots"]), np.asarray(b["boots"]), rtol=0, atol=1e-12,
                                            equal_nan=True))

    def test_groups_batches_and_statistic(self):
        groups = {g.name: g for g in self.ev.groups}
        self.assertEqual(sorted(groups), ["claude-haiku-4-5 | P3 | pdf", "gemini-2.5-flash | P3 | pdf",
                                          "gemini-2.5-pro | P3 | pdf"])
        pro = groups["gemini-2.5-pro | P3 | pdf"]
        self.assertEqual([(len(b.keys), len(b.files)) for b in pro.batches], [(115, 10), (70, 10)])
        self.assertEqual(pro.statistic, "per_run")

    def test_draws_are_the_thesis_draws(self):
        mine = self.ev.draws
        self.assertEqual([len(s) for s in mine.strata], [115, 70])
        thesis_rows = [line.split(",")[1:] for line in self.thesis_draws[1:]]
        self.assertEqual(len(thesis_rows), ev.B)
        self.assertEqual(thesis_rows, [[mine.keys[i] for i in row] for row in mine.D])

    def test_numbers_two_batches(self):
        res = self.ev.results["gemini-2.5-pro | P3 | pdf"]
        self.compare(self.thesis["Gemini 2.5 Pro"]["185"], res["overall"])
        self.compare(self.thesis["Gemini 2.5 Pro"]["115"], res["batches"][0])

    def test_numbers_one_batch_three_runs(self):
        res = self.ev.results["claude-haiku-4-5 | P3 | pdf"]
        self.compare(self.thesis["Claude Haiku 4.5"]["115"], res["overall"])

    def test_numbers_single_run_both_datasets(self):
        # thesis: one file with both datasets is split into 115 + 70 and paired again for 185
        res = self.ev.results["gemini-2.5-flash | P3 | pdf"]
        self.compare(self.thesis["Gemini 2.5 Flash"]["185"], res["overall"])

    def test_confusion_matrices(self):
        group = {g.name: g for g in self.ev.groups}["gemini-2.5-pro | P3 | pdf"]
        d = self.data["Gemini 2.5 Pro"]
        runs = self.T.build_runs(d["main"], d["supp"], "185")
        for total in (False, True):
            t_unamb, t_amb = self.T.confusion_data(self.tgt, runs, total)
            unamb, amb = ev.confusion_data(self.gt, group.predictions_per_bg(), total, "de")
            self.assertEqual([c for c, _ in t_unamb], [c for c, _ in unamb])
            self.assertEqual([a for a, _ in t_amb], [a for a, _ in amb])
            for (_, a), (_, b) in zip(t_unamb + t_amb, unamb + amb):
                self.assertEqual(a["cnt"], b["cnt"])
                self.assertEqual((a["inv"], a["miss"], a["n"], a["korrekt"]),
                                 (b["inv"], b["miss"], b["n"], b["correct"]))

    def test_outputs_written(self):
        files = self.ev.files
        from openpyxl import load_workbook
        book = load_workbook(files["excel"])
        self.assertEqual(book.sheetnames[:5], ["Übersicht", "Werte", "Läufe", "Stabilität", "Prüfungen"])
        self.assertIn("KM_gemini-2.5-pro_P3_pdf", book.sheetnames)
        self.assertIn("KMS_gemini-2.5-pro_P3_pdf", book.sheetnames)
        checks = [[c.value for c in row] for row in book["Prüfungen"].iter_rows(min_row=2)]
        self.assertTrue(any(r[1] == "empty" and r[5].startswith("C:\\BG\\") for r in checks))
        self.assertTrue(files["svg"].read_text(encoding="utf-8").startswith("<svg"))
        self.assertTrue(files["draws"].name.startswith("Bootstrap_Ziehungen_R1_185BG_"))


if __name__ == "__main__":
    unittest.main()
