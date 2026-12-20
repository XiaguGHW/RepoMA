"""Rule preview: Word/PDF as the model gets them, pictures read by OCR or described, saved versions."""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))

from PIL import Image, ImageDraw  # noqa: E402

import rule_documents  # noqa: E402
import rule_files  # noqa: E402
import test_evaluation_page as tep  # noqa: E402
FakeFarm = tep.FakeFarm
import evaluation_page as ep  # noqa: E402


def picture(path: Path, size=(400, 200), mark=0) -> Path:
    image = Image.new("RGB", size, "white")
    ImageDraw.Draw(image).rectangle([10 + mark, 10, size[0] - 10, size[1] - 10], outline="black")
    image.save(path)
    return path


def fake_ocr(path: Path) -> tuple[str, str]:
    """Picture 1 has a table of rules; everything else has no readable text."""
    return ("Greifer: Backen oder Sauger, ohne eigene Achse", "ok") if path.name.startswith("bild_1.") else ("", "ok")


def word_file(folder: Path) -> Path:
    from docx import Document
    from docx.shared import Inches
    document = Document()
    document.add_paragraph("Allgemeine Regeln", style="List Number")
    document.add_paragraph("Klassen", style="List Number")
    document.add_picture(str(picture(folder / "table.png")), width=Inches(3))
    document.add_paragraph("Ablauf:")
    document.add_picture(str(picture(folder / "flow.png", mark=30)), width=Inches(3))
    document.add_picture(str(picture(folder / "icon.png", size=(40, 40))), width=Inches(0.3))  # an icon: skipped
    document.save(folder / "Codebook.docx")
    return folder / "Codebook.docx"


def pdf_file(folder: Path) -> Path:
    import fitz
    document = fitz.open()
    page = document.new_page()
    page.insert_text((72, 72), "Seite eins: Regeln")
    table = picture(folder / "table.png")
    page.insert_image(fitz.Rect(72, 100, 400, 260), filename=str(table))
    page.insert_image(fitz.Rect(72, 300, 400, 460), filename=str(table))  # the same picture again
    document.new_page().insert_image(fitz.Rect(72, 72, 400, 260), filename=str(picture(folder / "scan.png", mark=60)))
    document.save(folder / "Codebook.pdf")
    return folder / "Codebook.pdf"


class Base(unittest.TestCase):
    """The batch page fixture (temp folder, fake Farm), without its tests."""
    setUp = tep.BatchPage.setUp
    wait = tep.BatchPage.wait
    wait_idle = tep.BatchPage.wait_idle


class Conversion(Base):
    def test_word_numbering_is_written_out_and_pictures_are_read_or_marked(self):
        path = word_file(self.tmp)
        self.assertEqual(rule_files.read_rule_text(path), "1. Allgemeine Regeln\n2. Klassen\nAblauf:")
        result = rule_documents.convert(path, self.tmp / "cache", fake_ocr)
        self.assertEqual(result["base_text"], "1. Allgemeine Regeln\n2. Klassen\nAblauf:")
        self.assertIn("2. Klassen\n[Bild 1 – OCR]\nGreifer: Backen oder Sauger, ohne eigene Achse\n[Ende Bild 1]\nAblauf:",
                      result["text"])
        self.assertIn("[Bild 2 – kein Text erkannt, bitte beschreiben]", result["text"])
        report = result["report"]
        self.assertEqual((report["pictures"], report["read"], report["describe"], report["skipped_small"]), (2, 1, 1, 1))
        self.assertEqual(report["numbered"], 2)
        # Without OCR the pictures are marked as not read, and nothing is cached.
        result = rule_documents.convert(path, self.tmp / "cache_none", None)
        self.assertIn("[Bild 1 – nicht gelesen: OCR fehlt]", result["text"])
        self.assertFalse(result["report"]["ocr_available"])
        self.assertFalse(any((self.tmp / "cache_none").rglob("conversion.json")))

    def test_pdf_pages_are_headed_and_a_page_without_text_is_read_by_ocr(self):
        path = pdf_file(self.tmp)
        self.assertEqual(rule_files.read_rule_text(path), "--- Seite 1 ---\nSeite eins: Regeln\n\n--- Seite 2 ---")
        result = rule_documents.convert(path, self.tmp / "cache", fake_ocr)
        self.assertEqual(result["report"]["pages_without_text"], [2])
        self.assertEqual(result["report"]["duplicates"], 1)
        self.assertIn("[Bild 1 auf Seite 1 – OCR]", result["text"])
        self.assertIn("[Seite 2 (ganze Seite) – kein Text erkannt, bitte beschreiben]", result["text"])

    def test_a_scan_has_no_fixed_text_but_ocr_can_read_it(self):
        import fitz
        document = fitz.open()
        document.new_page().insert_image(fitz.Rect(72, 72, 400, 260), filename=str(picture(self.tmp / "s.png")))
        document.save(self.tmp / "Scan.pdf")
        with self.assertRaisesRegex(ValueError, "no readable text"):
            rule_files.read_rule_text(self.tmp / "Scan.pdf")
        result = rule_documents.convert(self.tmp / "Scan.pdf", self.tmp / "cache",
                                        lambda path: ("Klasse Greifer: Backen und Finger", "ok"))
        self.assertEqual(result["base_text"], "")
        self.assertIn("Klasse Greifer: Backen und Finger", result["text"])

    def test_a_text_file_is_sent_exactly_as_written(self):
        text = (self.tmp / "P1.txt").read_text(encoding="utf-8")
        result = rule_documents.convert(self.tmp / "P1.txt", self.tmp / "cache", fake_ocr)
        self.assertEqual((result["text"], result["base_text"]), (text, text))

    def test_versions_keep_the_original_and_the_answer_format(self):
        original = self.tmp / "P1.txt"
        folder = self.tmp / "versions"
        first = rule_documents.save_version(original, "Neue Regel. class_label", folder, original.read_text(encoding="utf-8"))
        self.assertEqual(first.name, "P1_v2.txt")
        self.assertEqual(rule_documents.version_source(first), original)
        second = rule_documents.save_version(first, "Noch eine Regel. class_label", folder, "class_label")
        self.assertEqual(second.name, "P1_v3.txt")
        self.assertEqual(rule_documents.version_source(second), original)
        with self.assertRaisesRegex(ValueError, "rule_format_removed"):
            rule_documents.save_version(original, "ohne Format", folder, "class_label")
        with self.assertRaisesRegex(ValueError, "rule_text_empty"):
            rule_documents.save_version(original, "  ", folder, "")
        self.assertIn('{"class_label": "..."}', original.read_text(encoding="utf-8"))  # never changed


class PreviewApi(Base):
    def setUp(self):
        super().setUp()
        patcher = mock.patch.object(ep, "RULE_OCR", fake_ocr)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_document_picture_description_and_version(self):
        path = word_file(self.tmp)
        doc = self.client.post("/api/batch/rules/document", json={"rule_file": str(path)}, headers={"X-Workbench-Language": "en"}).json()
        self.assertTrue(doc["converted"])
        self.assertEqual([p["state"] for p in doc["pictures"]], ["ocr", "describe"])
        self.assertIn("Klassifiziere die beigefügte Baugruppe", doc["question"])
        self.assertIn("- {CLASSES}", doc["format_template"])
        image = self.client.get("/api/batch/rules/picture", params={"rule_file": str(path), "image": 2})
        self.assertEqual(image.status_code, 200)
        self.assertEqual(self.client.get("/api/batch/rules/picture", params={"rule_file": str(path), "image": 9}).status_code, 404)

        class Describer(FakeFarm):
            def ask_about_files(self, file_paths, question, system_prompt=None, generation_config=None):
                assert file_paths and file_paths[0].endswith("bild_2.png") and "picture" in system_prompt
                return "Hat eine Achse -> Lineareinheit"
        with mock.patch.object(ep, "BATCH_CONNECTOR", Describer):
            described = self.client.post("/api/batch/rules/describe",
                                         json={"rule_file": str(path), "image": 2, "model": "claude-haiku-5-5"}).json()
        self.assertEqual(described["text"], "Hat eine Achse -> Lineareinheit")

        class Broken(FakeFarm):
            def ask_about_files(self, *args, **kwargs):
                raise OSError("proxy 407")
        with mock.patch.object(ep, "BATCH_CONNECTOR", Broken):
            failed = self.client.post("/api/batch/rules/describe", json={"rule_file": str(path), "image": 2, "model": "m"},
                                      headers={"X-Workbench-Language": "en"})
        self.assertEqual(failed.status_code, 502)
        self.assertIn("could not describe", failed.json()["detail"])

        text = doc["text"].replace(doc["pictures"][1]["marker"], "[Bild 2 – vom Modell beschrieben, bitte prüfen]\nRegel\n[Ende Bild 2]")
        saved = self.client.post("/api/batch/rules/save", json={"rule_file": str(path), "text": text}).json()
        self.assertEqual(saved["name"], "Codebook_v2.txt")
        version = Path(saved["path"])
        self.assertEqual(rule_files.read_rule_text(version), text.strip())  # the batch sends this text
        again = self.client.post("/api/batch/rules/document", json={"rule_file": str(version)}).json()
        self.assertFalse(again["converted"])
        self.assertEqual(Path(again["version_of"]), path)

    def test_saving_without_the_answer_format_is_refused(self):
        refused = self.client.post("/api/batch/rules/save", json={"rule_file": str(self.tmp / "P1.txt"), "text": "Nur Regeln"},
                                   headers={"X-Workbench-Language": "en"})
        self.assertEqual(refused.status_code, 400)
        self.assertIn("class_label", refused.json()["detail"])

    def test_result_files_name_their_rule_text_and_a_resume_with_other_rules_is_flagged(self):
        started = self.client.post("/api/batch/start", json={**self.body, "runs": 1})
        self.assertEqual(started.status_code, 200, started.text)
        state = self.wait()
        result = Path(state["files"][0])
        info = json.loads(result.with_suffix(".rules.json").read_text(encoding="utf-8"))
        self.assertEqual(info["rule_file"], self.body["prompt_file"])
        self.assertEqual(len(info["rules_sha256"]), 64)
        same = self.client.post("/api/batch/start", json={**self.body, "runs": 1, "resume": str(result)}).json()
        self.assertFalse(same["rule_changed"])
        self.wait()
        (self.tmp / "P2.txt").write_text('Andere Regeln. {"class_label": "..."}', encoding="utf-8")
        other = self.client.post("/api/batch/start", json={**self.body, "runs": 1, "resume": str(result),
                                                           "prompt_file": str(self.tmp / "P2.txt")}).json()
        self.assertTrue(other["rule_changed"])
        self.wait()


class ChangedAfterLock(Base):
    def test_a_rule_file_changed_after_locking_stops_the_start_and_is_named(self):
        rules = self.tmp / "P1.txt"
        lock = self.client.post("/api/batch/rules/lock", json={"rule_file": str(rules), "classes": ["Greifer"], "locked": True}).json()
        self.assertEqual(len(lock["rules_sha256"]), 64)
        info = self.client.post("/api/batch/rules", json={"rule_file": str(rules)}).json()
        self.assertEqual((info["locked_classes"], info["changed_since_lock"]), (["Greifer"], False))
        rules.write_text('Geänderte Regeln. {"class_label": "..."}', encoding="utf-8")  # edited on disk
        stopped = self.client.post("/api/batch/start", json={**self.body, "runs": 1, "classes": ["Greifer"],
                                                             "rules_sha256": lock["rules_sha256"]},
                                   headers={"X-Workbench-Language": "en"})
        self.assertEqual(stopped.status_code, 412)
        self.assertIn("changed after locking", stopped.json()["detail"])
        info = self.client.post("/api/batch/rules", json={"rule_file": str(rules)}).json()
        self.assertNotIn("locked_classes", info)
        self.assertTrue(info["changed_since_lock"])
        relock = self.client.post("/api/batch/rules/lock", json={"rule_file": str(rules), "classes": ["Greifer"], "locked": True}).json()
        self.assertFalse(self.client.post("/api/batch/rules", json={"rule_file": str(rules)}).json()["changed_since_lock"])
        started = self.client.post("/api/batch/start", json={**self.body, "runs": 1, "classes": ["Greifer"],
                                                             "rules_sha256": relock["rules_sha256"]})
        self.assertEqual(started.status_code, 200, started.text)
        self.wait()


if __name__ == "__main__":
    unittest.main()
