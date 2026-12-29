"""How materials are cut into excerpts, and which excerpts a question gets."""
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import lexical_search  # noqa: E402
from local_document_library import CONTEXT_EXCERPTS, MAX_CHUNK_CHARS, LocalDocumentLibrary  # noqa: E402

HEAD = ["Pos", "Teilenummer", "Benennung", "Menge"]
ROWS = [[str(n), f"0 842 {100000 + n}", f"Führungswagen Größe {n} mit Zubehör", str(n % 7 + 1)] for n in range(1, 301)]


class Excerpts(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        self.library = LocalDocumentLibrary(self.root / "index.json")

    def check_table(self, path):
        chunks = self.library.add(str(path))["chunks"]
        self.assertGreater(len(chunks), 1)
        self.assertEqual(len({chunk["label"] for chunk in chunks}), len(chunks))
        for row in ROWS:
            self.assertEqual(sum(" | ".join(row) in chunk["text"] for chunk in chunks), 1, row)
        for chunk in chunks:
            self.assertLessEqual(len(chunk["text"]), MAX_CHUNK_CHARS)
            self.assertIn(" | ".join(HEAD), lexical_search.excerpt(chunk))
        self.assertEqual(sum(" | ".join(HEAD) in chunk["text"] for chunk in chunks), 1)  # nothing is read twice
        found = [item["text"] for item in self.library.search("Welche Menge hat 0 842 100250?")]
        self.assertTrue(any(" | ".join(HEAD) in text and " | ".join(ROWS[249]) in text for text in found))
        return chunks

    def test_excel_rows_stay_whole_below_a_title(self):
        from openpyxl import Workbook
        book = Workbook()
        for row in [["Stückliste Station 20"], HEAD, *ROWS]:
            book.active.append(row)
        book.save(self.root / "s.xlsx")
        for chunk in self.check_table(self.root / "s.xlsx"):
            first, last = chunk["visual"]["start_row"], chunk["visual"]["end_row"]
            self.assertTrue(chunk["label"].endswith(f"rows {first}-{last}"))
            self.assertTrue(chunk["text"].startswith(f"Row {first}: "))
            self.assertIn(f"\nRow {last}: ", chunk["text"])

    def test_word_table_rows_stay_whole(self):
        from docx import Document
        document = Document()
        document.add_paragraph("Stückliste")
        table = document.add_table(rows=0, cols=4)
        for row in [HEAD, *ROWS]:
            for cell, value in zip(table.add_row().cells, row):
                cell.text = value
        document.save(self.root / "w.docx")
        self.check_table(self.root / "w.docx")

    def test_german_csv_with_semicolons_and_windows_letters(self):
        (self.root / "c.csv").write_bytes("\r\n".join(";".join(row) for row in [HEAD, *ROWS]).encode("cp1252"))
        self.check_table(self.root / "c.csv")
        (self.root / "comma.csv").write_text("\n".join(",".join(row) for row in [HEAD, *ROWS]), encoding="utf-8")
        self.check_table(self.root / "comma.csv")

    def test_table_without_column_names_gets_none(self):
        (self.root / "n.csv").write_text("\n".join(f"{n},{n * 3},{'9' * 60}" for n in range(200)), encoding="utf-8")
        self.assertFalse(any("lead" in chunk for chunk in self.library.add(str(self.root / "n.csv"))["chunks"]))

    def test_long_text_is_cut_between_sentences_and_nothing_is_lost(self):
        sentences = [f"Schritt {n} dreht die Achse um {n} Grad und meldet das Ergebnis an die Steuerung." for n in range(200)]
        (self.root / "t.txt").write_text(" ".join(sentences), encoding="utf-8")
        chunks = self.library.add(str(self.root / "t.txt"))["chunks"]
        self.assertEqual(" ".join(chunk["text"] for chunk in chunks), " ".join(sentences))
        for before, chunk in zip(chunks, chunks[1:]):
            self.assertTrue(before["text"].endswith("Steuerung."))
            self.assertTrue(chunk["lead"].startswith("… Schritt"))
            self.assertTrue(before["text"].endswith(chunk["lead"][2:]))

    def test_text_without_any_border(self):
        (self.root / "x.txt").write_text("x" * 9000, encoding="utf-8")
        self.assertEqual("".join(chunk["text"] for chunk in self.library.add(str(self.root / "x.txt"))["chunks"]), "x" * 9000)


class Choice(unittest.TestCase):
    def library(self, texts):
        root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, root, ignore_errors=True)
        library = LocalDocumentLibrary(root / "index.json")
        library.data["documents"] = [{"id": "a", "name": "a", "chunks": [{"label": str(n), "text": text} for n, text in enumerate(texts)]}]
        return library

    def test_six_places_and_the_neighbours_of_the_best(self):
        texts = ["Montage"] * 40
        for times, place in enumerate((35, 30, 25, 20, 15, 5), 1):
            texts[place] = "Achse " * times
        labels = [int(item["label"]) for item in self.library(texts).search("Achse")]
        self.assertTrue({5, 15, 20, 25, 30, 35} <= set(labels))
        self.assertEqual(len(labels), 6 + CONTEXT_EXCERPTS)
        self.assertEqual(len(labels), len(set(labels)))
        self.assertEqual(labels[:3], [4, 5, 6])

    def test_a_small_selection_is_sent_whole(self):
        labels = [item["label"] for item in self.library(["Montage", "x", "y", "z", "Achse"]).search("Achse")]
        self.assertEqual((labels[0], len(labels)), ("4", 5))


if __name__ == "__main__":
    unittest.main()
