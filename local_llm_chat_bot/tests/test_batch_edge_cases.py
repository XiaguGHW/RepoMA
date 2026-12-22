"""Batch runs must survive unusual answers, a result file open in Excel and wrong inputs."""
from __future__ import annotations

import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))

import fitz  # noqa: E402
import openpyxl  # noqa: E402
from fastapi import HTTPException  # noqa: E402

import batch_classification as bc  # noqa: E402
import batch_requests as br  # noqa: E402
import evaluation_page as ep  # noqa: E402
import rule_documents  # noqa: E402
import rule_files  # noqa: E402

GOOD = json.dumps({"class_label": "Greifer", "reasoning": "Backen"})


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.prompt = self.tmp / "P1.txt"
        self.prompt.write_text("Regeln, class_label", encoding="utf-8")
        self.sent: list[list[str]] = []

    def pdf(self, path: Path, pages: int = 1) -> Path:
        path.parent.mkdir(parents=True, exist_ok=True)
        with fitz.open() as document:
            for _ in range(pages):
                document.new_page().insert_text((50, 50), path.parent.name)
            document.save(path)
        return path

    def excel(self, count: int = 4, folder: Path | None = None) -> Path:
        book = openpyxl.Workbook()
        sheet = book.active
        sheet.title = bc.DEFAULT_SHEET
        sheet.append(["SAP-Nummer", "Teamcenter", "Benennung (D)", "Data_Folder_Path"])
        for number in range(count):
            where = folder or self.pdf(self.tmp / f"bg{number}" / "a.pdf").parent
            sheet.append([f"S{number}", "", "Greifer", str(where)])
        path = self.tmp / f"list{count}.xlsx"
        book.save(path)
        return path

    def job(self, answer, **changes):
        outer = self

        class Farm:
            def __init__(self, *_args, **_kwargs):
                pass

            def ask_about_files(self, file_paths, question, **_kwargs):
                outer.sent.append(list(file_paths))
                return answer(file_paths, question) if callable(answer) else answer

            def get_last_token_usage(self):
                return {}
        values = dict(mode="pdf", input_excel=changes.pop("input_excel", None) or self.excel(), prompt_file=self.prompt,
                      model="gemini-x", output_dir=self.tmp / "out", api_key="k", connector_factory=Farm,
                      retry_rounds=0, max_workers=1)
        return bc.BatchJob(**{**values, **changes})

    def rows(self, path):
        return bc.load_dataset(path, "Sheet1").rows


class Answers(Base):
    def test_unusual_answers_do_not_end_the_run(self):
        for raw, reasoning in ((json.dumps({"class_label": ["Greifer"], "reasoning": "r"}), "r"),
                               (json.dumps({"class_label": "Greifer", "reasoning": {"a": 1}}), '{"a": 1}'),
                               (json.dumps({"class_label": "Greifer", "reasoning": "a\u0002b"}), "a b"),
                               (json.dumps({"class_label": "Greifer", "reasoning": "=Hub 10"}), "=Hub 10")):
            with self.subTest(raw=raw):
                rows = self.rows(bc.run_batch(self.job(raw))[0])
                self.assertEqual([(row["Predicted_Label"], row["Reasoning"]) for row in rows], [("Greifer", reasoning)] * 4)

    def test_413_in_a_part_number_is_not_a_too_large_request(self):
        answer = json.dumps({"class_label": "Greifer", "reasoning": "Zylinder AVENTICS R413.000.123"})
        row = self.rows(bc.run_batch(self.job(answer, max_rows=1))[0])[0]
        self.assertEqual((row["Predicted_Label"], row["Processing_Status"], len(self.sent)), ("Greifer", "SUCCESS", 1))
        self.assertTrue(bc.request_is_too_large('HTTP error 413: {"class_label": "x"}', "pdf"))
        self.assertTrue(bc.request_is_too_large("Request Entity Too Large", "pdf"))

    def test_shortened_pdfs_with_the_same_name_stay_apart(self):
        for name in ("A", "B"):
            self.pdf(self.tmp / "same" / name / "z.pdf", 60)
        seen = []

        def look(files, _question):
            for file in files:
                with fitz.open(file) as document:
                    seen.append((document[0].get_text().strip(), len(document)))
            return GOOD
        bc.run_batch(self.job(look, input_excel=self.excel(1, self.tmp / "same")))
        self.assertEqual(seen, [("A", 50), ("B", 50)])

    def test_text_files_from_older_windows_programs_are_read(self):
        (self.tmp / "txt").mkdir()
        (self.tmp / "txt" / "a.txt").write_bytes("Führung für Greifer".encode("cp1252"))
        questions = []
        bc.run_batch(self.job(lambda _files, question: questions.append(question) or GOOD, mode="text",
                              input_excel=self.excel(1, self.tmp / "txt")))
        self.assertIn("Führung für Greifer", questions[0])
        (self.tmp / "txt" / "b.txt").write_text("Zylinder ISO 21287", encoding="utf-8")
        bc.run_batch(self.job(lambda _files, question: questions.append(question) or GOOD, mode="text",
                              input_excel=self.excel(1, self.tmp / "txt")))
        self.assertIn("--- a.txt ---\nFührung für Greifer\n\n--- b.txt ---\nZylinder ISO 21287", questions[1])


class Improved(Base):
    """Better than the thesis scripts on purpose."""

    def test_transparent_and_turned_pictures(self):
        import io

        from PIL import Image
        clear = Image.new("RGBA", (300, 200), (0, 0, 0, 0))
        clear.save(self.tmp / "cad.png")
        turned = Image.new("RGB", (300, 200), "white")
        exif = Image.Exif()
        exif[0x0112] = 6  # the camera was held upright
        turned.save(self.tmp / "photo.jpg", exif=exif)
        connector = br.BatchConnector("gemini-2.5-pro", "k")
        data, _mime = connector._read_and_optimize_file(str(self.tmp / "cad.png"))
        self.assertGreater(min(Image.open(io.BytesIO(data)).getpixel((5, 5))), 240)
        data, _mime = connector._read_and_optimize_file(str(self.tmp / "photo.jpg"))
        self.assertEqual(Image.open(io.BytesIO(data)).size, (200, 300))

    def test_answers_in_several_parts_are_joined(self):
        connector = br.BatchConnector("gemini-2.5-pro", "k")
        parts = [{"text": "Gedanke", "thought": True}, {"text": '{"class_label": '}, {"text": '"Greifer"}'}]
        self.assertEqual(connector._extract_gemini_text({"candidates": [{"content": {"parts": parts}}]}),
                         '{"class_label": "Greifer"}')
        self.assertEqual(connector._extract_claude_text({"content": [{"type": "text", "text": "a"}, {"type": "text", "text": "b"}]}), "ab")

    def test_openai_model_that_refuses_many_pages_gets_four(self):
        self.pdf(self.tmp / "bg" / "a.pdf", 12)
        sent = []

        class Refused(Exception):
            status_code = 400

        class Client:
            def __init__(self, **_kwargs):
                self.chat = mock.Mock(completions=self)

            def create(self, **kwargs):
                sent.append(len(kwargs["messages"][-1]["content"]) - 1)
                if sent[-1] > 5:
                    raise Refused("At most 5 images")
                return mock.Mock(usage=None, choices=[mock.Mock(message=mock.Mock(content=GOOD), finish_reason="stop")])

            def close(self):
                pass
        with mock.patch.dict(sys.modules, {"openai": mock.Mock(OpenAI=Client)}):
            job = self.job(GOOD, model="gpt-4o", input_excel=self.excel(1, self.tmp / "bg"))
            job.connector_factory = br.BatchConnector
            row = self.rows(bc.run_batch(job)[0])[0]
        self.assertEqual(sent, [10, 4])
        self.assertEqual((row["Predicted_Label"], row["Pages_Sent_Status"], row["Files_Used"]),
                         ("Greifer", "Limit of this model: first pages only (a.pdf->4/12p)",
                          "a.pdf (Reduced to first 4/12 pages)"))

    def test_openai_pages_are_shared_out_to_fifty_pictures(self):
        files = [str(self.pdf(self.tmp / "gpt" / f"{number}.pdf", 12)) for number in range(8)]
        connector, asked = br.BatchConnector("gpt-4o", "k"), []

        def request(paths, _question, _system, _config, max_pages):
            asked.append(sum(len(connector._file_to_openai_images(path, max_pages)) for path in paths))
            return GOOD
        with mock.patch.object(connector, "_openai_request", request):
            connector.ask_about_files(files, "q")
        self.assertEqual(asked, [48])
        self.assertEqual(set(connector.shortened.values()), {(6, 12)})

    def test_too_large_requests_drop_more_than_one_file(self):
        units = [bc.Unit(name, [str(self.pdf(self.tmp / "many" / name))], 1, 1) for name in ("a.pdf", "b.pdf", "c.pdf")]
        reducer = bc.Reducer("pdf", units, lambda files: GOOD if len(files) == 1 else "HTTP error 413", self.tmp)
        self.assertEqual(reducer.run(), GOOD)
        self.assertEqual(sum(unit.dropped for unit in units), 2)

    def post(self, outcomes):
        """requests.post with one outcome per call: a status or an exception; keeps the body sizes."""
        import requests
        sizes = []

        def answer(_url, data=None, **_kwargs):
            sizes.append(len(data))
            outcome = outcomes(len(data))
            if isinstance(outcome, Exception):
                raise outcome
            reply = requests.Response()
            reply.status_code = outcome
            reply._content = b'{"candidates": [{"content": {"parts": [{"text": "ok"}]}}]}' if outcome == 200 else b"Too Large"
            return reply
        self.addCleanup(br.BatchConnector.refused_sizes.clear)
        patches = (mock.patch.object(br.requests, "post", answer), mock.patch.object(br.time, "sleep", lambda _s: None),
                   mock.patch.object(br, "switch_to_local_proxy", lambda _exc: False),
                   mock.patch.object(br, "local_proxy_hint", lambda _text: None))
        for patch in patches:
            patch.start()
            self.addCleanup(patch.stop)
        return sizes

    def test_a_closed_connection_with_a_large_request_leads_to_fewer_pages(self):
        import requests
        big = self.pdf(self.tmp / "bg" / "a.pdf", 60)
        with mock.patch.object(br, "LARGE_REQUEST_BYTES", 10_000):
            sizes = self.post(lambda size: requests.exceptions.ConnectionError("Connection aborted.", ConnectionResetError(10054))
                              if size > 12_000 else 200)
            connector = br.BatchConnector("gemini-2.5-pro", "k", base_url="https://farm.example.invalid/api")
            unit = bc.Unit("a.pdf", [str(big)], 60, big.stat().st_size)
            reducer = bc.Reducer("pdf", [unit], lambda files: connector.ask_about_files(files, "q"), self.tmp)
            self.assertEqual(reducer.run(), "ok")
        self.assertLess(unit.current_pages, 60)
        self.assertFalse(unit.dropped)
        self.assertEqual(len(sizes), len(set(sizes[:-1])) * 2 + 1)  # each refused size twice, not four times

    def test_a_server_that_closes_during_the_upload_is_recognised(self):
        import socket
        import threading

        import requests
        server = socket.socket()
        self.addCleanup(server.close)
        server.bind(("127.0.0.1", 0))
        server.listen(1)

        def close_early():
            connection, _address = server.accept()
            connection.recv(1000)
            connection.close()
        threading.Thread(target=close_early, daemon=True).start()
        session = requests.Session()
        session.trust_env = False
        self.addCleanup(session.close)
        with self.assertRaises(requests.exceptions.ConnectionError) as caught:
            session.post(f"http://127.0.0.1:{server.getsockname()[1]}/", data=b"1" * 20_000_000, timeout=10)
        self.assertTrue(br.closed_while_sending(caught.exception))
        with self.assertRaises(requests.exceptions.ConnectionError) as caught:
            session.post("http://127.0.0.1:9/", data=b"1", timeout=5)
        self.assertFalse(br.closed_while_sending(caught.exception))

    def test_no_network_is_not_taken_for_too_large(self):
        import requests
        self.post(lambda _size: requests.exceptions.ConnectionError("NewConnectionError: Failed to establish a new connection"))
        with mock.patch.object(br, "LARGE_REQUEST_BYTES", 1):
            answer = br.BatchConnector("gemini-2.5-pro", "k").ask_about_files([], "q")
        self.assertTrue(answer.startswith("Error after 4 attempts"))
        self.assertFalse(bc.request_is_too_large(answer, "pdf"))

    def test_a_refused_size_is_not_uploaded_again(self):
        sizes = self.post(lambda size: 413 if size > 5000 else 200)
        for text in ("x" * 9000, "y" * 9500, "z" * 100):
            answer = br.BatchConnector("gemini-2.5-pro", "k").ask_about_files([], text)
            self.assertEqual(bc.request_is_too_large(answer, "pdf"), len(text) > 5000)
        self.assertEqual(len(sizes), 2)

    def test_an_answer_cut_off_at_the_limit_is_named(self):
        job = self.job('{"class_label": "Gre', max_rows=1)
        job.connector_factory.cut_off = True
        self.assertIn("raise the output limit", self.rows(bc.run_batch(job)[0])[0]["Processing_Status"])

    def test_rows_without_files_are_found_after_the_files_were_added(self):
        (self.tmp / "later").mkdir()
        excel = self.excel(1, self.tmp / "later")
        path = bc.run_batch(self.job(GOOD, input_excel=excel))[0]
        status = bc.result_file_status(path)
        self.assertEqual((status["missing"], status["no_files"], status["unanswerable"], len(self.sent)), (0, 1, 0, 0))
        self.pdf(self.tmp / "later" / "a.pdf")
        bc.run_batch(self.job(GOOD, input_excel=excel, resume=path))
        self.assertEqual(self.rows(path)[0]["Predicted_Label"], "Greifer")


class LockedFile(Base):
    def run_locked(self, blocked):
        real, count = bc.os.replace, [0]

        def replace(source, target):
            if not Path(target).name.endswith("_run.xlsx") and str(target).endswith(".xlsx"):
                count[0] += 1
                if blocked(count[0], str(target)):
                    raise PermissionError(13, "Zugriff verweigert", str(target))
            return real(source, target)
        told = []
        with mock.patch.object(bc.os, "replace", replace), mock.patch.object(bc, "LOCKED_PAUSE", 0):
            path = bc.run_batch(self.job(GOOD), on_locked=told.append)[0]
        self.assertEqual([row["Predicted_Label"] for row in self.rows(path)], ["Greifer"] * 4)
        self.assertEqual(list((self.tmp / "out").glob("*.tmp*")), [])
        return path, told

    def test_the_run_goes_on_while_the_file_is_open_in_excel(self):
        path, told = self.run_locked(lambda number, _target: number in (2, 3))
        self.assertEqual(told, [str(path), ""])

    def test_a_file_that_stays_open_is_saved_under_another_name(self):
        first = []

        def blocked(number, target):
            first.append(target) if number == 1 else None
            return number > 1 and target == first[0]
        path, told = self.run_locked(blocked)
        self.assertNotEqual(str(path), first[0])
        self.assertEqual(told, [first[0], ""])


class Inputs(Base):
    def test_completing_a_file_with_another_list_is_refused(self):
        path = bc.run_batch(self.job(GOOD))[0]
        before = path.read_bytes()
        with self.assertRaisesRegex(ValueError, "2 finished rows"):
            bc.run_batch(self.job(GOOD, input_excel=self.excel(4), resume=path, max_rows=2))
        self.assertEqual(path.read_bytes(), before)
        self.assertEqual(ep.engine_message(ValueError("2 finished rows of a.xlsx are not in the chosen list.")).message_key,
                         "eval_page.resume_other_list")

    def request(self, **changes):
        values = dict(mode="pdf", input_excel=str(self.excel()), prompt_file=str(self.prompt), model="gemini-x",
                      output_dir=str(self.tmp / "out"))
        return ep.BatchRequest(**{**values, **changes})

    def refused(self, **changes):
        with mock.patch.object(ep, "_farm", lambda: ("k", "https://farm.example.invalid/api")), \
                self.assertRaises(HTTPException) as caught:
            ep.batch_job(self.request(**changes))
        return caught.exception.detail.message_key

    def test_wrong_files_and_folders_are_named_before_the_start(self):
        (self.tmp / "file").write_text("x", encoding="utf-8")
        self.assertEqual(self.refused(output_dir=str(self.tmp / "file" / "out")), "eval_page.output_dir")
        (self.tmp / "list.xls").write_bytes(b"\xd0\xcf\x11\xe0")
        self.assertEqual(self.refused(input_excel=str(self.tmp / "list.xls")), "eval_page.not_excel")
        (self.tmp / "locked.xlsx").write_bytes(b"\xd0\xcf\x11\xe0 encrypted")
        self.assertEqual(self.refused(input_excel=str(self.tmp / "locked.xlsx")), "eval_page.not_excel")

    def test_text_mode_without_a_text_folder_uses_the_bg_folders(self):
        with mock.patch.object(ep, "_farm", lambda: ("k", "https://farm.example.invalid/api")):
            self.assertIsNone(ep.batch_job(self.request(mode="text")).text_input_dir)

    def test_a_run_that_cannot_start_ends_with_an_error(self):
        (self.tmp / "file").write_text("x", encoding="utf-8")
        with mock.patch.object(ep.BATCH, "data", {"status": "running"}):
            ep._run_batch(self.job(GOOD, output_dir=self.tmp / "file" / "out"))
            self.assertEqual(ep.BATCH.snapshot()["status"], "error")


class Rules(Base):
    def test_a_failed_request_is_not_taken_for_rules_or_classes(self):
        failed = 'HTTP error 403: {"error": {"message": "no access"}}'
        with self.assertRaisesRegex(ValueError, "no access"):
            rule_files.detect_classes("Regeln", lambda _system, _question: failed)

        class Farm:
            def __init__(self, *_args, **_kwargs):
                pass

            def ask_about_files(self, **_kwargs):
                return failed
        with mock.patch.object(ep, "_farm", lambda: ("k", "u")), mock.patch.object(ep, "BATCH_CONNECTOR", Farm), \
                mock.patch.object(rule_documents, "picture_file", lambda *_args: self.prompt), \
                self.assertRaises(HTTPException) as caught:
            ep.rule_describe(ep.RuleTextRequest(rule_file=str(self.prompt), image=1, model="m"))
        self.assertEqual(caught.exception.status_code, 502)

    def test_a_rule_text_changed_since_it_was_shown_is_not_locked(self):
        with mock.patch.object(ep, "_state_home", lambda: self.tmp / "state"):
            shown = ep.rule_file_info(ep.RuleClassesRequest(rule_file=str(self.prompt)))["rules_sha256"]
            request = ep.RuleLockRequest(rule_file=str(self.prompt), classes=["A"], rules_sha256=shown)
            self.assertTrue(ep.rule_file_lock(request)["locked"])
            self.prompt.write_text("Andere Regeln, class_label", encoding="utf-8")
            with self.assertRaises(HTTPException) as caught:
                ep.rule_file_lock(request)
        self.assertEqual(caught.exception.status_code, 412)

    def test_word_rules_keep_columns_tracked_insertions_and_content_controls(self):
        from docx import Document
        from docx.oxml import parse_xml
        document = Document()
        table = document.add_table(rows=2, cols=4)
        for cell, text in zip(table.rows[0].cells, ("Greifer", "ja", "", "ja")):
            cell.text = text
        table.rows[1].cells[0].merge(table.rows[1].cells[1]).text = "Gantry"
        names = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
        body = document.element.body
        body.insert(0, parse_xml(f'<w:p {names}><w:r><w:t xml:space="preserve">Alt </w:t></w:r><w:ins w:id="1" w:author="a">'
                                 '<w:r><w:t>neu</w:t></w:r></w:ins><w:del w:id="2" w:author="a"><w:r><w:delText>weg'
                                 '</w:delText></w:r></w:del></w:p>'))
        body.insert(1, parse_xml(f'<w:sdt {names}><w:sdtContent><w:p><w:r><w:t>Im Steuerelement</w:t></w:r></w:p>'
                                 '</w:sdtContent></w:sdt>'))
        path = self.tmp / "r.docx"
        document.save(path)
        self.assertEqual(rule_documents.docx_text(path).splitlines(),
                         ["Alt neu", "Im Steuerelement", "Greifer | ja |  | ja", "Gantry |  | "])


if __name__ == "__main__":
    unittest.main()
