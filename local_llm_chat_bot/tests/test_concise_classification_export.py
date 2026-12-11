"""The Markdown export lists the concise classification first; older results
without reasons still export their evidence."""

from pathlib import Path
import sys

APP = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(APP), str(APP / "tests")]

import unittest  # noqa: E402

import chat_workbench as w  # noqa: E402
from workbench_messages import ui_message  # noqa: E402

BASE = {"label": "Gantry", "confidence": "medium", "alternative_label": "Linearachse",
        "codebook_rule_ids": ["r1"], "codebook_rule_pages": [4], "codebook_rule_refs": [],
        "evidence_labels": ["spec.pdf page 3", "bom.xlsx rows 2-18"], "bg_evidence_pages": ["spec.pdf page 3"],
        "uncertainties": ["load range unknown"]}


def copy(key, **params):
    return str(ui_message({"language": "en"}, key, **params))


class ConciseExport(unittest.TestCase):
    def test_concise_fields_come_first_and_evidence_is_listed_once(self):
        record = dict(BASE, reasons=[{"text": "Two driven axes in a portal", "evidence_labels": ["spec.pdf page 3"]}],
                      decisive_uncertainty="If Y is passive it is Linearachse", check_next=["Check the Y drive"],
                      decision_path="r1 applies")
        text = "\n".join(w.classification_export_lines(record, copy))
        order = [text.index(part) for part in ("Gantry", "1. Two driven axes in a portal [spec.pdf page 3]",
                                                "If Y is passive", "- Check the Y drive", "r1 applies")]
        self.assertEqual(order, sorted(order))
        self.assertEqual(text.count("- spec.pdf page 3"), 1)
        self.assertIn("- load range unknown", text)

    def test_older_result_without_reasons_lists_its_evidence(self):
        text = "\n".join(w.classification_export_lines(BASE, copy))
        self.assertIn("- bom.xlsx rows 2-18", text)
        self.assertNotIn("1. ", text)
        self.assertEqual(w.classification_export_lines(None, copy), [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
