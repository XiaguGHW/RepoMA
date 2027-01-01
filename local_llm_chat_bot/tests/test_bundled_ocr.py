"""The portable Tesseract in ocr\\ next to the program is found first, with its own language data."""
from pathlib import Path
import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import local_document_library as library  # noqa: E402
import chat_workbench as w  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


class BundledOcr(unittest.TestCase):
    def test_bundled_tesseract_is_used_first(self):
        with tempfile.TemporaryDirectory() as folder:
            program = Path(folder)
            (program / "ocr" / "tessdata").mkdir(parents=True)
            (program / "ocr" / "tesseract.exe").write_bytes(b"")
            import pytesseract
            env = {key: value for key, value in os.environ.items() if key != "TESSDATA_PREFIX"}
            with mock.patch.object(library, "__file__", str(program / "local_document_library.py")), \
                    mock.patch.dict(os.environ, env, clear=True), \
                    mock.patch.object(pytesseract, "get_tesseract_version", return_value="5.5.3"), \
                    mock.patch.object(pytesseract, "get_languages", return_value=["deu", "eng"]):
                status = library.LocalDocumentLibrary(program / "index.json").ocr_runtime_status()
                self.assertTrue(status["available"])
                self.assertTrue(status["bundled"])
                self.assertEqual(Path(status["command"]), program / "ocr" / "tesseract.exe")
                self.assertEqual(os.environ["TESSDATA_PREFIX"], str(program / "ocr" / "tessdata"))

    def test_startup_line_says_whether_pictures_are_read(self):
        with mock.patch.object(library.LocalDocumentLibrary, "ocr_runtime_status",
                               return_value={"available": True, "bundled": True, "version": "5.5.3", "german_available": True}):
            self.assertEqual(w.ocr_startup_line(), "OCR: Tesseract 5.5.3 (bundled with the program, German ok)")
        with mock.patch.object(library.LocalDocumentLibrary, "ocr_runtime_status", return_value={"available": False}):
            self.assertIn("not found", w.ocr_startup_line())

    def test_package_fetch_is_pinned_and_ocr_is_never_committed(self):
        script = (ROOT / "tools" / "fetch_tesseract.py").read_text(encoding="utf-8")
        self.assertEqual(script.count('"8'), 2)  # both language files pinned
        self.assertIn("bee9e3434bd94fd65387d9be28cd467a41f61b1275383b55b0f59a1331270ae4", script)
        workflow = (ROOT.parent / ".github" / "workflows" / "package_local_llm_chat_bot.yml").read_text(encoding="utf-8")
        self.assertIn("tools/fetch_tesseract.py Bosch_Assembly_Assistant/program/ocr", workflow)
        self.assertIn("ocr/", (ROOT / ".gitignore").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
