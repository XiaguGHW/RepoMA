"""A classification that cites a supplied source in slightly different spelling
(dash, brackets, file name only, a row inside it) is corrected, not rejected."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from workbench_classification import canonicalize_citation_labels, validate_classification  # noqa: E402

IMAGE = "BOM_Screenshot 2026-12-15.png — image"
EVIDENCE = [{"id": "bg1", "label": IMAGE, "text": "Visual evidence"},
            {"id": "bg2", "label": "Liste.xlsx — sheet Stückliste, rows 1-40", "text": "..."},
            {"id": "bg2", "label": "Liste.xlsx — sheet Stückliste, rows 41-80", "text": "..."}]


def action(*labels):
    return {"classification": {"evidence_labels": list(labels), "bg_evidence_pages": list(labels),
                               "reasons": [{"text": "x", "evidence_labels": list(labels)}]}}


class CitationLabels(unittest.TestCase):
    def fixed(self, *labels):
        item = action(*labels)
        canonicalize_citation_labels(item, EVIDENCE)
        return item["classification"]

    def test_near_copies_of_one_label_are_corrected_everywhere(self):
        for cited in ("BOM_Screenshot 2026-12-15.png - image", "[BOM_Screenshot 2026-12-15.png — image]",
                      "bom_screenshot 2026-12-15.png – Image", "BOM_Screenshot 2026-12-15.png",
                      "BOM_Screenshot 2026-12-15.png — image, row 5", "„BOM_Screenshot  2026-12-15.png — image“"):
            result = self.fixed(cited)
            self.assertEqual(result["evidence_labels"], [IMAGE], cited)
            self.assertEqual(result["bg_evidence_pages"], [IMAGE], cited)
            self.assertEqual(result["reasons"][0]["evidence_labels"], [IMAGE], cited)

    def test_ambiguous_or_unknown_labels_stay_wrong(self):
        self.assertEqual(self.fixed("Liste.xlsx")["evidence_labels"], ["Liste.xlsx"])  # two labels of that file
        self.assertEqual(self.fixed("Codebook page 3")["evidence_labels"], ["Codebook page 3"])
        self.assertEqual(self.fixed("Liste.xlsx — sheet Stückliste, rows 41-80")["evidence_labels"],
                         ["Liste.xlsx — sheet Stückliste, rows 41-80"])

    def test_rejection_names_wrong_and_allowed_labels(self):
        problem = validate_classification(
            {"classification": {"label": "A", "confidence": "high", "evidence_labels": ["Bild 1"]}},
            EVIDENCE, "", {"classes": [{"name": "A"}]}, {})
        self.assertIn("evidence_labels must copy supplied evidence labels exactly", problem)
        self.assertIn('"Bild 1"', problem)
        self.assertIn(IMAGE, problem)


if __name__ == "__main__":
    unittest.main(verbosity=2)
