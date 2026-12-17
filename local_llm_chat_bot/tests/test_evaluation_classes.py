"""Evaluation with other classes than the thesis classes: scheme from the GT, abbreviations, full names."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

from openpyxl import Workbook, load_workbook

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import evaluation as ev  # noqa: E402
from test_evaluation import write_gt, write_run  # noqa: E402

LA, DT, SO = "Linearachse mit Riemenantrieb", "Drehteller", "Sonstiges"


def write_custom_gt(path: Path) -> Path:
    book = Workbook()
    ws = book.active
    ws.append(["SAP-Nummer", "Ground Truth", "Weitere zulässige Ground Truth"])
    for row in (("1", LA, ""), ("2", DT, ""), ("3", "[A] drehteller", "Sonstiges"), ("4", SO, ""), ("5", LA, "")):
        ws.append(list(row))
    book.save(path)
    return path


class OtherClasses(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="classes "))

    def test_thesis_gt_keeps_the_thesis_scheme(self):
        self.assertIs(ev.scheme_for_gt_file(write_gt(self.tmp / "R1.xlsx")), ev.THESIS_SCHEME)

    def test_custom_gt_brings_its_classes_and_evaluates(self):
        path = write_custom_gt(self.tmp / "Team.xlsx")
        scheme = ev.scheme_for_gt_file(path)
        self.assertFalse(scheme.thesis)
        self.assertEqual(scheme.classes, (LA, DT, SO))
        self.assertEqual(scheme.table("de")["abbr"], {LA: "LMR", DT: "DR", SO: "SO"})
        self.assertEqual(ev.auto_abbr(("Greifer", "Roboter")), {"Greifer": "Greifer", "Roboter": "Roboter"})
        with ev.using(scheme):
            rows, issues = ev.gt_rows(path)
            self.assertEqual(issues, [])
            gt = ev.gt_from_rows("Team", rows)
            self.assertEqual(gt.labels["3"], (DT, frozenset({DT, SO})))
            run = write_run(self.tmp / "res" / "prompt_development_Regeln_gemini_pdf_only_1.xlsx",
                            {"1": "linearachse mit riemenantrieb", "2": "Sonstiges", "3": "Sonstiges",
                             "4": "Greifer", "5": LA})
            evaluation = ev.evaluate(gt, [run], self.tmp / "out", draws_dir=self.tmp / "draws")
            result = evaluation.results[evaluation.groups[0].name]["overall"]["all"]
            self.assertAlmostEqual(result["acc"], 3 / 5)  # 1, 3 (allowed) and 5 correct; "Greifer" not a class
            checks = ev.checks_rows(gt, evaluation.groups, evaluation.issues)
            self.assertTrue(any("Greifer" in str(row) for row in checks))
            svg = ev.evaluation_svg(evaluation, "de")
            self.assertIn("LMR = " + LA, svg)
            book = load_workbook(evaluation.files["excel"])
            self.assertTrue(any(name.startswith("KM") for name in book.sheetnames))
        with ev.using(ev.ClassScheme(scheme.classes, ((LA, "LA"),), full_names=True)):
            svg = ev.evaluation_svg(evaluation, "de")
            self.assertIn(">" + LA + "<", svg)  # full names in the matrix
            self.assertNotIn(" = " + LA, svg)  # no legend
            self.assertIn("rotate(-50", svg)  # long column labels slanted
        self.assertEqual(ev.canon(LA), ev.INVALID + LA)  # outside: thesis classes again

    def test_abbreviation_checks_and_storage(self):
        scheme = ev.ClassScheme(("Alpha Beta Gamma", "Alpha Beta Gamma Delta", "X"), (("X", "ABG"),))
        self.assertEqual(ev.check_abbreviations(scheme), ["X: abbreviation ABG also used for Alpha Beta Gamma"])
        self.assertEqual(ev.check_abbreviations(ev.ClassScheme(scheme.classes, scheme.abbr, full_names=True)), [])
        again = ev.scheme_from_data(ev.scheme_data(scheme))
        self.assertEqual(again, scheme)
        self.assertIs(ev.scheme_from_data(None), ev.THESIS_SCHEME)
        names = ("Kugelgewindetrieb", "Kugelgewindespindel", "Linear axis long name")
        abbr = ev.auto_abbr(names)
        self.assertEqual(len(set(abbr.values())), 3)
        self.assertEqual(abbr["Linear axis long name"], "LALN")
        self.assertEqual(ev.figure_language(ev.ClassScheme(("Linearachse", "Drehteller", "Greifer"))), "de")
        self.assertEqual(ev.figure_language(ev.ClassScheme(("Linear axis", "Rotary table", "Gripper"))), "en")
        self.assertEqual(ev.figure_labels(ev.ClassScheme(("Linear axis", "Gripper")), "de"), "en")
        self.assertEqual(ev.figure_labels(ev.THESIS_SCHEME, "de"), "de")
        view = ev.scheme_view(ev.THESIS_SCHEME)
        self.assertEqual([c["abbr_de"] for c in view["classes"]][:2], ["LE", "RE"])
        self.assertEqual(view["order"]["en"][0], ev.GANTRY)


if __name__ == "__main__":
    unittest.main(verbosity=2)
