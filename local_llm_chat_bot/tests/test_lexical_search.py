"""BM25 search for German material: compounds, part numbers, English and Chinese questions, no hits."""
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
import lexical_search as search  # noqa: E402
from local_document_library import LocalDocumentLibrary  # noqa: E402


def best(question, texts):
    scores = search.bm25(texts, search.question_terms(question))
    return max(range(len(texts)), key=scores.__getitem__)


class Scoring(unittest.TestCase):
    def test_a_rare_word_beats_common_words(self):
        texts = ["Die Baugruppe der Einheit ist mit der Einheit verbunden", "Greifer", "Die Baugruppe der Einheit"]
        self.assertEqual(best("Welche Einheit der Baugruppe hat den Greifer?", texts), 1)

    def test_part_of_a_compound_counts_but_less_than_the_word(self):
        scores = search.bm25(["Die Hubachse fährt", "Die Achse fährt", "Der Greifer fährt"], {"achse": 1.0})
        self.assertGreater(scores[1], scores[0])
        self.assertGreater(scores[0], 0)
        self.assertEqual(scores[2], 0)

    def test_a_whole_part_number_beats_its_neighbours(self):
        texts = ["Pos. 04 | 8MR-2211.05 | Blatt 04 | 2211 | 04", "Pos. 7 | 8MR-2211.04 | Drehmodul", "8MR-2204.11 04"]
        self.assertEqual(best("Was ist 8MR-2211.04?", texts), 1)

    def test_english_and_chinese_questions_find_german_text(self):
        texts = ["Vakuumejektor am Rahmen", "Zahnriemen treibt die Schwenkachse", "Der Greifer hat zwei Backen"]
        self.assertEqual(best("Which belt drives the swivel axis?", texts), 1)
        library = LocalDocumentLibrary(Path(self.enterContext(tempfile.TemporaryDirectory())) / "d.json")
        library.data["documents"] = [{"id": str(n), "name": f"{n}.txt", "chunks": [{"label": str(n), "text": text}]}
                                     for n, text in enumerate(texts)]
        self.assertEqual(library.search("夹爪有几个")[0]["text"], texts[2])

    def test_german_questions_find_english_manuals(self):
        texts = ["Nominal operating pressure 6 bar", "Replace the seals every year", "Die Baugruppe hat zwei Hubachsen"]
        self.assertEqual(best("Welcher Betriebsdruck gilt?", texts), 0)
        self.assertEqual(best("Wie tauscht man die Dichtungen aus?", texts), 1)
        self.assertEqual(best("Wie viele Achsen hat die Baugruppe?", texts), 2)

    def test_chinese_text_is_matched_by_pairs_of_characters(self):
        self.assertEqual(best("气缸的行程", ["导轨的长度", "这个气缸行程为100mm"]), 1)

    def test_scores_stay_positive_for_very_small_files(self):
        self.assertTrue(all(score > 0 for score in search.bm25(["Greifer A", "Greifer B"], {"greifer": 1.0})))
        self.assertEqual(search.bm25([], {"greifer": 1.0}), [])


class Search(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        self.library = LocalDocumentLibrary(self.root / "documents.json")

    def test_a_question_without_search_words_gets_the_beginning_of_every_file(self):
        self.library.data["documents"] = [
            {"id": name, "name": name, "chunks": [{"label": f"{name} {n}", "text": f"Inhalt {n}"} for n in range(1, 9)]}
            for name in ("a.pdf", "b.pdf", "c.pdf")]
        labels = [item["label"] for item in self.library.search("Fasse das zusammen")]
        self.assertEqual(len(labels), 6)
        self.assertTrue({"a.pdf 1", "b.pdf 1", "c.pdf 1"} <= set(labels))
        self.assertEqual(self.library.search("Fasse das zusammen", allowed_ids=[]), [])


class Evaluation(unittest.TestCase):
    def test_better_than_the_old_scoring_for_german_and_english(self):
        import eval_retrieval as tool
        if not tool.RECORDS.is_file():
            self.skipTest("evaluation texts are not in this checkout")
        questions, ranks = tool.evaluate()
        for language, least in (("de", 0.75), ("en", 0.55)):
            old, new = ([r for r, q in zip(ranks[key], questions) if q["lang"] == language] for key in ("old", "new"))
            self.assertGreater(tool.mrr(new), tool.mrr(old))
            self.assertGreaterEqual(tool.mrr(new), least)


if __name__ == "__main__":
    unittest.main()
