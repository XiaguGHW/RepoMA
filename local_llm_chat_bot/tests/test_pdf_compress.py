"""Large PDFs are made smaller before pages are left out."""
from __future__ import annotations

import base64
import io
import json
import sys
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))

import fitz  # noqa: E402
import requests  # noqa: E402
from PIL import Image  # noqa: E402

import batch_classification as bc  # noqa: E402
import batch_requests as br  # noqa: E402
import pdf_compress  # noqa: E402
import test_batch_edge_cases as edge  # noqa: E402

GOOD = edge.GOOD


class Compress(edge.Base):
    def scan(self, path: Path, pages: int, size=(1860, 2631)) -> Path:
        """Pages like a 150 to 300 dpi scan (noisy paper) with a line of real text."""
        path.parent.mkdir(parents=True, exist_ok=True)
        with fitz.open() as document:
            for number in range(pages):
                data = io.BytesIO()
                Image.effect_noise(size, 14).convert("RGB").save(data, "JPEG", quality=92)
                page = document.new_page(width=595, height=842)
                page.insert_image(page.rect, stream=data.getvalue())
                page.insert_text((50, 50), f"Seite {number + 1} Führungszylinder R412.019.211")
            document.save(path)
        return path

    def farm(self, limit: int):
        """An HTTP Farm that refuses requests above this size; returns the accepted and refused bodies."""
        accepted, refused = [], []

        def post(_url, data=None, **_kwargs):
            reply = requests.Response()
            if len(data) > limit:
                refused.append(len(data))
                reply.status_code, reply._content = 413, b"Request Entity Too Large"
            else:
                accepted.append(json.loads(data))
                reply.status_code = 200
                reply._content = json.dumps({"candidates": [{"content": {"parts": [{"text": GOOD}]}}],
                                             "content": [{"type": "text", "text": GOOD}]}).encode()
            return reply
        patch = mock.patch.object(br.requests, "post", post)
        patch.start()
        self.addCleanup(patch.stop)
        br.BatchConnector.refused_sizes.clear()
        self.addCleanup(br.BatchConnector.refused_sizes.clear)
        return accepted, refused

    def classify(self, folder: Path, model: str, mode: str = "pdf"):
        job = self.job(GOOD, model=model, mode=mode, input_excel=self.excel(1, folder))
        job.connector_factory = br.BatchConnector
        return self.rows(bc.run_batch(job)[0])[0]

    def test_smaller_copy_keeps_pages_and_text(self):
        source = self.scan(self.tmp / "a.pdf", 3)
        target = self.tmp / "b.pdf"
        self.assertTrue(pdf_compress.smaller_copy(str(source), str(target)))
        self.assertLess(target.stat().st_size, source.stat().st_size / 2)
        with fitz.open(target) as document:
            self.assertEqual(len(document), 3)
            self.assertIn("R412.019.211", document[2].get_text())
        (self.tmp / "broken.pdf").write_bytes(b"%PDF-1.4 broken")
        self.assertFalse(pdf_compress.smaller_copy(str(self.tmp / "broken.pdf"), str(self.tmp / "c.pdf")))

    def test_pages_that_share_one_picture_stay_small(self):
        data = io.BytesIO()
        Image.effect_noise((1860, 2631), 40).convert("RGB").save(data, "JPEG", quality=92)
        with fitz.open() as document:
            for _ in range(4):
                document.new_page().insert_image(fitz.Rect(0, 0, 595, 842), stream=data.getvalue())
            document.save(self.tmp / "a.pdf", garbage=4)
        self.assertTrue(pdf_compress.smaller_copy(str(self.tmp / "a.pdf"), str(self.tmp / "b.pdf")))

    def test_heavy_page_becomes_a_picture_with_readable_text(self):
        source, target = self.scan(self.tmp / "a.pdf", 1), self.tmp / "b.pdf"
        with mock.patch.object(pdf_compress, "HEAVY_PAGE_BYTES", 1), mock.patch.object(pdf_compress, "IMAGE_QUALITY", 40):
            pdf_compress.compress(str(source), str(target))
        with fitz.open(target) as document:
            self.assertIn("R412.019.211", document[0].get_text())
            self.assertEqual(tuple(document[0].rect)[2:], (595, 842))

    def test_gemini_gets_all_pages_compressed_instead_of_fewer(self):
        source = self.scan(self.tmp / "bg" / "a.pdf", 8)
        pdf_compress.smaller_copy(str(source), str(self.tmp / "probe.pdf"))  # what 12 compressed pages need
        accepted, refused = self.farm(int((self.tmp / "probe.pdf").stat().st_size * 4 / 3 * 1.1))
        row = self.classify(self.tmp / "bg", "gemini-2.5-pro")
        self.assertEqual((row["Predicted_Label"], row["Files_Used"], row["Pages_Sent_Status"]),
                         ("Greifer", "a.pdf", "Full Document; compressed (a.pdf)"))
        self.assertEqual((len(accepted), len(refused)), (1, 1))
        sent = base64.b64decode(accepted[0]["contents"][0]["parts"][0]["inlineData"]["data"])
        with fitz.open(stream=sent, filetype="pdf") as document:
            self.assertEqual(len(document), 8)

    def test_pages_are_left_out_only_after_compressing(self):
        source = self.scan(self.tmp / "bg" / "a.pdf", 8)
        pdf_compress.smaller_copy(str(source), str(self.tmp / "probe.pdf"))
        with fitz.open(self.tmp / "probe.pdf") as document:
            self.assertEqual(len(document), 8)
        self.farm(int((self.tmp / "probe.pdf").stat().st_size * 4 / 3 * 0.75))
        row = self.classify(self.tmp / "bg", "gemini-2.5-pro")
        self.assertEqual(row["Predicted_Label"], "Greifer")
        self.assertIn("compressed (a.pdf)", row["Pages_Sent_Status"])
        self.assertRegex(row["Files_Used"], r"a\.pdf \(Reduced to first \d+/8 pages\)")

    def test_claude_gets_large_pdfs_compressed_before_they_are_cut(self):
        self.scan(self.tmp / "bg" / "a.pdf", 11)
        accepted, _refused = self.farm(10 ** 9)
        with mock.patch.object(bc, "CLAUDE_RAW_PDF_LIMIT_MB", 1.0):
            row = self.classify(self.tmp / "bg", "claude-haiku-4-5")
        self.assertEqual(row["Files_Used"], "a.pdf")
        self.assertIn("compressed (a.pdf)", row["Pages_Sent_Status"])
        data = base64.b64decode(accepted[0]["messages"][0]["content"][0]["source"]["data"])
        with fitz.open(stream=data, filetype="pdf") as document:
            self.assertEqual(len(document), 11)

    def test_image_mode_sends_smaller_pictures_before_fewer(self):
        (self.tmp / "bg").mkdir()
        for number in range(3):
            Image.effect_noise((2000, 1500), 60).convert("RGB").save(self.tmp / "bg" / f"{number}.png")
        connector = br.BatchConnector("gemini-2.5-pro", "k")
        normal = len(connector._read_and_optimize_file(str(self.tmp / "bg" / "0.png"))[0])
        accepted, _refused = self.farm(int(normal * 4 / 3 * 2))
        row = self.classify(self.tmp / "bg", "gemini-2.5-pro", "image")
        self.assertEqual(row["Pages_Sent_Status"], "Full Document; pictures compressed")
        self.assertEqual(len(accepted[0]["contents"][0]["parts"]), 4)

    def test_openai_models_get_smaller_pictures_before_fewer_pages(self):
        path = str(self.scan(self.tmp / "bg" / "a.pdf", 8))
        connector = br.BatchConnector("gpt-4o", "k")
        asked = []

        def request(paths, _question, _system, _config, max_pages):
            asked.append((max_pages, connector.compact))
            connector._refused = connector._refused_size = len(asked) < 3
            return "Error: 413" if len(asked) < 3 else GOOD
        with mock.patch.object(connector, "_openai_request", request):
            self.assertEqual(connector.ask_about_files([path], "q"), GOOD)
        self.assertEqual(asked, [(10, False), (10, True), (4, True)])


if __name__ == "__main__":
    unittest.main()
