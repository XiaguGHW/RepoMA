"""Chat: model change, damaged pictures, Excel values, failed multi-model answers, long questions."""
from __future__ import annotations

import io
import sys
import time
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))

import openpyxl  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from PIL import Image  # noqa: E402

import chat_workbench as w  # noqa: E402
import lexical_search  # noqa: E402
from fixture_support import FixtureEnvironment  # noqa: E402
from local_document_library import LocalDocumentLibrary  # noqa: E402


class Chat(unittest.TestCase):
    def setUp(self):
        self.f = self.enterContext(FixtureEnvironment())
        self.client = TestClient(w.app)
        self.post("/api/setup", {"workspace": "", "model": "gemini-2.5-pro", "session": "default", "language": "en"})

    def post(self, path, body, status=200):
        response = self.client.post(path, json=body)
        self.assertEqual(response.status_code, status, response.text)
        return response

    def picture(self, size=(1600, 1200)):
        data = io.BytesIO()
        Image.effect_noise(size, 80).convert("RGB").save(data, "JPEG")
        return data.getvalue()

    def test_changing_the_model_keeps_conversation_and_materials(self):
        self.post("/api/target", {"target": str(self.f.bg_a), "selected_paths": ["facts.txt"]})
        self.post("/api/chat", {"question": "What moves?"})
        before = self.client.get("/api/history").json()["history"]
        self.post("/api/model", {"model": "gemini-2.5-flash"})
        self.assertEqual(self.client.get("/api/history").json()["history"], before)
        self.assertEqual(len(before), 2)
        self.assertEqual([item["name"] for item in self.client.get("/api/documents").json()], ["facts.txt"])
        self.post("/api/chat", {"question": "And why?"})
        self.assertIn("What moves?", str(self.f.calls[-1]["body"]))

    def test_a_damaged_picture_does_not_stop_the_question(self):
        for count in (2, 6):
            folder = self.f.root / f"BG{count}" / "Bilder"
            folder.mkdir(parents=True)
            good = self.picture()
            for number in range(count):
                (folder / f"{number}.jpg").write_bytes(good[:len(good) // 3] if number == count // 2 - (count == 6) else good)
            self.post("/api/target", {"target": str(folder.parent), "selected_paths": ["."]})
            answer = self.post("/api/chat", {"question": "What is shown?"}).json()
            self.assertTrue(answer["answer"])
            self.assertIn("notice.visual_skipped", [item["message_key"] for item in answer["notice_messages"]])
            self.assertTrue(answer["visuals"])

    def test_every_model_failing_says_why(self):
        self.f.response_transform = lambda response, _prompt, system: (
            {"candidates": [{"content": {"parts": []}, "finishReason": "SAFETY"}]} if "Bosch Assembly" in system else response)
        text = self.post("/api/chat/stream", {"question": "Hello?", "models": ["gemini-2.5-pro", "gemini-2.5-flash"]}).text
        self.assertIn("multi.all_failed", text)
        self.assertIn("gemini-2.5-flash: ", text)
        self.assertIn("SAFETY", text)


class Materials(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(FixtureEnvironment()).root)
        self.library = LocalDocumentLibrary(self.root / "index.json")

    def test_transparent_pictures_get_a_white_background(self):
        source = self.root / "cad.png"
        image = Image.new("RGBA", (300, 200), (0, 0, 0, 0))
        image.paste((0, 0, 0, 255), (100, 80, 200, 120))
        image.save(source)
        with Image.open(self.library._prepare_image(source, self.root / "cache")) as sent:
            self.assertGreater(min(sent.getpixel((5, 5))), 240)
            self.assertLess(max(sent.getpixel((150, 100))), 30)

    def workbook(self, amount):
        """Like Excel saves it: a formula with its last result (openpyxl cannot write both)."""
        path = self.root / "bom.xlsx"
        book = openpyxl.Workbook()
        book.active.append(["Greifer", amount, "=B1*3"])
        book.save(path)
        import zipfile
        with zipfile.ZipFile(path) as archive:
            parts = {name: archive.read(name) for name in archive.namelist()}
        sheet = "xl/worksheets/sheet1.xml"
        self.assertIn(b"<f>B1*3</f><v", parts[sheet])
        import re
        parts[sheet] = re.sub(rb"<f>B1\*3</f><v\s*/>|<f>B1\*3</f><v></v>", b"<f>B1*3</f><v>%d</v>" % (amount * 3), parts[sheet])
        with zipfile.ZipFile(path, "w") as archive:
            for name, data in parts.items():
                archive.writestr(name, data)
        return path

    def test_excel_values_not_formulas_and_a_new_picture_after_a_change(self):
        path = self.workbook(2)
        chunk = self.library._excel(path)[0]
        self.assertIn("Greifer | 2 | 6", chunk["text"])
        (self.root / "cache").mkdir()
        first = self.library._render_excel_range(path, chunk["visual"], self.root / "cache")
        time.sleep(0.02)
        path = self.workbook(0)
        self.assertIn("Greifer | 0 | 0", self.library._excel(path)[0]["text"])
        self.assertNotEqual(self.library._render_excel_range(path, chunk["visual"], self.root / "cache"), first)

    def test_a_formula_without_saved_result_stays_visible(self):
        path = self.root / "new.xlsx"
        book = openpyxl.Workbook()
        book.active.append(["Menge", "=1+1"])
        book.save(path)
        self.assertIn("Menge | =1+1", self.library._excel(path)[0]["text"])

    def test_a_very_long_question_uses_its_first_words(self):
        terms = {f"wort{number}": 1.0 for number in range(5000)}
        scores = lexical_search.bm25(["wort3 hier", "wort4999 hier"], terms)
        self.assertGreater(scores[0], 0)
        self.assertEqual(scores[1], 0)


if __name__ == "__main__":
    unittest.main()
