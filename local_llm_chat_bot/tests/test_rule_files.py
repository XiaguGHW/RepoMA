"""Rule files for batch classification: formats, answer format, class detection."""

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import rule_files  # noqa: E402
from batch_classification import read_prompt  # noqa: E402

THESIS = ("Du bist Experte.\nKlassen: Lineareinheit, Greifer, Roboter.\n"
          'Antworte als JSON: {"class_label": "...", "reasoning": "...", "confidence_percent": 0}\n')
CODEBOOK = ("Codebook Baugruppen\n1. Linearachse – eine Achse, die linear verfährt.\n"
            "2. Drehteller – dreht Werkstücke.\n3. Sonstiges – keine der genannten Klassen.\n")


class RuleFiles(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def write(self, name, text):
        path = self.tmp / name
        path.write_text(text, encoding="utf-8")
        return path

    def test_thesis_prompt_is_sent_exactly_as_before(self):
        path = self.write("P3.txt", "\n" + THESIS + "\n\n")
        text = rule_files.read_rule_text(path)
        self.assertTrue(rule_files.has_answer_format(text))
        self.assertEqual(rule_files.system_prompt(text, ["Andere"]), read_prompt(path))

    def test_codebook_gets_the_answer_format_with_the_classes(self):
        text = rule_files.read_rule_text(self.write("codebook.md", CODEBOOK))
        self.assertFalse(rule_files.has_answer_format(text))
        prompt = rule_files.system_prompt(text, ["Linearachse", "Drehteller", "Sonstiges"])
        self.assertTrue(prompt.startswith(CODEBOOK.strip()))
        self.assertIn("- Drehteller\n", prompt)
        self.assertIn('"class_label"', prompt)
        with self.assertLogs(level="WARNING"):
            self.assertEqual(rule_files.system_prompt(text, None), text)

    def test_word_file_keeps_paragraphs_and_tables_in_order(self):
        try:
            from docx import Document
        except ImportError:
            self.skipTest("python-docx not installed")
        document = Document()
        document.add_paragraph("Regeln")
        table = document.add_table(rows=2, cols=2)
        table.cell(0, 0).text, table.cell(0, 1).text = "Klasse", "Merkmal"
        table.cell(1, 0).text, table.cell(1, 1).text = "Greifer", "Backen"
        document.add_paragraph("Ende")
        document.save(self.tmp / "rules.docx")
        self.assertEqual(rule_files.read_rule_text(self.tmp / "rules.docx"),
                         "Regeln\nKlasse | Merkmal\nGreifer | Backen\nEnde")

    def test_pdf_text_layer(self):
        try:
            import fitz
        except ImportError:
            self.skipTest("PyMuPDF not installed")
        document = fitz.open()
        document.new_page().insert_text((72, 72), "Klasse Greifer")
        document.save(self.tmp / "rules.pdf")
        self.assertIn("Klasse Greifer", rule_files.read_rule_text(self.tmp / "rules.pdf"))
        empty = fitz.open()
        empty.new_page()
        empty.save(self.tmp / "scan.pdf")
        with self.assertRaisesRegex(ValueError, "no readable text"):
            rule_files.read_rule_text(self.tmp / "scan.pdf")

    def test_unsupported_or_missing_files(self):
        with self.assertRaisesRegex(ValueError, "Rule file: use"):
            rule_files.read_rule_text(self.write("rules.xlsx", "x"))
        with self.assertRaises(FileNotFoundError):
            rule_files.read_rule_text(self.tmp / "nope.txt")

    def test_detected_names_must_occur_in_the_rules_and_are_cached(self):
        answers = []

        def ask(system, question):
            answers.append(question)
            self.assertIn(CODEBOOK.strip(), question)
            return "```json\n" + json.dumps({"classes": [
                {"name": "Linearachse", "quote": "1. Linearachse"}, {"name": "drehteller", "quote": "2."},
                {"name": "Portal", "quote": "-"}, {"name": "Linearachse"}, {"name": "Sonstiges"}],
                "none_class": "Sonstiges"}) + "\n```"

        cache = self.tmp / "cache"
        found = rule_files.detect_classes(CODEBOOK.strip(), ask, cache)
        self.assertEqual([(c["name"], c["in_text"]) for c in found["classes"]],
                         [("Linearachse", True), ("drehteller", True), ("Portal", False), ("Sonstiges", True)])
        self.assertEqual((found["none_class"], found["cached"]), ("Sonstiges", False))
        again = rule_files.detect_classes(CODEBOOK.strip(), ask, cache)
        self.assertTrue(again["cached"])
        self.assertEqual(len(answers), 1)
        rule_files.detect_classes(CODEBOOK.strip(), ask, cache, refresh=True)
        self.assertEqual(len(answers), 2)

    def test_unreadable_or_empty_detection(self):
        with self.assertRaisesRegex(ValueError, "no readable class list"):
            rule_files.detect_classes(CODEBOOK, lambda s, q: "Error: 404", None)
        with self.assertRaisesRegex(ValueError, "enter them by hand"):
            rule_files.detect_classes(CODEBOOK, lambda s, q: '{"classes": []}', None)

    def test_clean_classes(self):
        self.assertEqual(rule_files.clean_classes([" Greifer ", "", "greifer", "Roboter"]), ["Greifer", "Roboter"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
