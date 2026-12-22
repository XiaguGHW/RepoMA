"""Chat without locked rules: pictures reach the model, a classification request is explained."""
from pathlib import Path
import json
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from PIL import Image, ImageDraw  # noqa: E402
import chat_workbench as w  # noqa: E402
from local_document_library import LocalDocumentLibrary  # noqa: E402
from workbench_classification import ClassificationValidationError, validated_model_action  # noqa: E402


class ChatWithoutRules(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root, True)

    def picture(self, name: str) -> Path:
        image = Image.new("RGB", (1400, 900), "white")
        draw = ImageDraw.Draw(image)
        for i in range(6):
            draw.rectangle([50 + i * 40, 50 + i * 120, 600 + i * 40, 120 + i * 120], outline="black")
        path = self.root / "bg" / name
        path.parent.mkdir(parents=True, exist_ok=True)
        image.save(path)
        return path

    def test_a_small_structure_picture_is_sent_whole_in_normal_chat(self):
        library = LocalDocumentLibrary(self.root / "lib.json")
        library.add(str(self.picture("0804LH2249_DFC_Struktur.png")))
        ids = [item["id"] for item in library.list()]
        evidence = library.search("分析这个结构", preferred_ids=ids, classification=False, allowed_ids=ids)
        evidence = library.ensure_ocr_for_snippets(evidence, "分析这个结构", classification=False)
        visuals = library.visual_paths(evidence, self.root / "visual_cache")
        self.assertEqual(len(visuals), 1)
        self.assertEqual(library.last_visual_report["dfc"][0]["segments_used"], [1])

    def test_first_snippets_give_one_excerpt_per_file(self):
        library = LocalDocumentLibrary(self.root / "lib.json")
        for name in ("a.png", "b.png", "c.png"):
            library.add(str(self.picture(name)))
        ids = [item["id"] for item in library.list()]
        snippets = library.first_snippets(ids[1:] + ["missing"])
        self.assertEqual([item["id"] for item in snippets], ids[1:])
        self.assertTrue(all(item["visual"]["kind"] == "image" for item in snippets))
        visuals = library.visual_paths(snippets, self.root / "visual_cache", first_per_file_ids=set(ids))
        self.assertEqual(len(visuals), 2)
        self.assertEqual(w.SMALL_SELECTION_FILES, 10)

    def test_a_classification_without_locked_rules_says_what_to_do(self):
        raw = json.dumps({"answer": "Klasse A", "classification": {"label": "A", "confidence": "high"}})
        with self.assertRaises(ClassificationValidationError) as caught:
            validated_model_action(raw, "prompt", evidence=[], scope=None, validation={"required": False, "repairs": 0},
                                   repair=lambda prompt: raw, notices=[], language="de")
        message = caught.exception.ui_message
        self.assertEqual(message.message_key, "error.rules_not_locked")
        self.assertIn("Klassifikationsregeln", str(message))


class ErrorText(unittest.TestCase):
    def test_a_check_error_without_its_own_message_shows_the_reason(self):
        error = ClassificationValidationError("Classification/action validation failed: no class")
        self.assertIn("no class", str(w.error_copy(error, {"language": "de"})))


if __name__ == "__main__":
    unittest.main()
