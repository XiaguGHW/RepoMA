"""Batch classification: same requests and result sheet as the thesis scripts."""

from pathlib import Path
import sys

APP = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(APP), str(APP / "tests")]

import base64  # noqa: E402
import io  # noqa: E402
import json  # noqa: E402
import os  # noqa: E402
import tempfile  # noqa: E402
import threading  # noqa: E402
import unittest  # noqa: E402
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer  # noqa: E402
from unittest import mock  # noqa: E402

from openpyxl import Workbook, load_workbook  # noqa: E402
from PIL import Image  # noqa: E402

import batch_classification as bc  # noqa: E402
import batch_requests as br  # noqa: E402
import llm_connector_with_prompt_caching as connector_module  # noqa: E402

try:
    import fitz  # type: ignore[import-not-found]  # noqa: F401
    HAVE_FITZ = True
except ImportError:
    HAVE_FITZ = False

ANSWER = {"class_label": "Gantry", "reasoning": "X/Y portal", "confidence_percent": 90,
          "possible_classes_if_ambiguous": ["Lineareinheit"]}
GEMINI_OK = {"candidates": [{"content": {"parts": [{"text": json.dumps(ANSWER)}]}, "finishReason": "STOP"}],
             "usageMetadata": {"promptTokenCount": 10, "candidatesTokenCount": 5, "totalTokenCount": 15}}
CLAUDE_OK = {"content": [{"type": "text", "text": "```json\n" + json.dumps(ANSWER) + "\n```"}],
             "usage": {"input_tokens": 10, "output_tokens": 5, "cache_read_input_tokens": 3}}


class Farm(BaseHTTPRequestHandler):
    calls: list[dict] = []
    replies: list[tuple[int, object]] = []
    lock = threading.Lock()

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
        with Farm.lock:
            Farm.calls.append({"path": self.path, "headers": dict(self.headers), "body": body})
            status, reply = Farm.replies.pop(0) if Farm.replies else (200, GEMINI_OK)
        data = reply.encode() if isinstance(reply, str) else json.dumps(reply).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *args):
        pass


def write_image(path: Path, size=(40, 30), mode="RGB"):
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.new(mode, size, (200, 10, 10, 128) if mode == "RGBA" else (200, 10, 10)).save(path)


def write_dataset(path: Path, rows: list[dict]):
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Experiment_Dataset"
    columns = ["prompt_engineering", "SAP-Nummer", "Teamcenter", "Benennung (E)", "Benennung (D)", "Ground Truth",
               "Register", "Weitere zulässige Ground Truth", "Data_Folder_Path", "Extra"]
    sheet.append(columns)
    for row in rows:
        sheet.append([row.get(column) for column in columns])
    workbook.save(path)


class BatchBase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), Farm)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.base = f"http://127.0.0.1:{cls.server.server_port}/api"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def setUp(self):
        Farm.calls, Farm.replies = [], []
        br.NO_TEMPERATURE.clear()
        self.tmp = Path(tempfile.mkdtemp(prefix="batch "))
        env = mock.patch.dict(os.environ, {"BOSCH_FARM_BASE_URL": self.base, "WORKBENCH_PROXY": ""})
        env.start()
        self.addCleanup(env.stop)
        for name in ("HTTPS_PROXY", "HTTP_PROXY", "https_proxy", "http_proxy"):
            os.environ.pop(name, None)
        connector_module._local_proxy.clear()
        sleep = mock.patch.object(br.time, "sleep")
        sleep.start()
        self.addCleanup(sleep.stop)
        self.prompt = self.tmp / "P1.txt"
        self.prompt.write_text("  System rules for the codebook.\n", encoding="utf-8")

    def job(self, mode="image", **changes):
        settings = dict(mode=mode, input_excel=self.tmp / "dataset.xlsx", prompt_file=self.prompt,
                        model="gemini-2.5-pro", output_dir=self.tmp / "out", api_key="secret", max_workers=1)
        settings.update(changes)
        return bc.BatchJob(**settings)

    def bg_folder(self, name="BG1"):
        folder = self.tmp / name
        write_image(folder / "foto 2.png", mode="RGBA")
        write_image(folder / "foto 10.png")
        write_image(folder / "converted_pdf_images" / "Spec" / "page_2.png")
        write_image(folder / "converted_pdf_images" / "Spec" / "page_10.png")
        write_image(folder / "converted_pdf_images" / "page_1.png")
        return folder


class Helpers(unittest.TestCase):
    def test_label_collection_splits_on_separators_only(self):
        self.assertEqual(bc.canonicalize_label_collection("Lineareinheit; Gantry"), {"Lineareinheit", "Gantry"})
        self.assertEqual(bc.canonicalize_label_collection("Rotationseinheit\nKeine der verfügbaren Klassen"),
                         {"Rotationseinheit", "Keine der verfügbaren Klassen"})
        self.assertEqual(bc.canonicalize_label_collection("Umsetzeinheit/Kombinierte Einheit, Greifer"),
                         {"Umsetzeinheit"})
        self.assertEqual(bc.parse_possible_classes('["Gantry", "Roboter"]'), {"Gantry", "Roboter"})
        self.assertEqual(bc.parse_possible_classes("n/a"), set())
        self.assertEqual(bc.canonical_class_label("Multi-Achs-System (Gantry)"), "Gantry")
        self.assertEqual(bc.canonical_class_label("Unbekannt"), "")

    def test_json_parsing(self):
        self.assertEqual(bc.parse_json_response('```json\n{"a": 1}\n```'), ({"a": 1}, "SUCCESS"))
        self.assertEqual(bc.parse_json_response('Answer: {"a": 1} done'), ({"a": 1}, "SUCCESS"))
        self.assertEqual(bc.parse_json_response("[1, 2]"), (None, "JSON_IS_NOT_OBJECT"))
        self.assertEqual(bc.parse_json_response("HTTP error 500"), (None, "INVALID_JSON"))
        self.assertEqual(bc.json_value({"Class": "X", "Konfidenz": 5}, "class_label", "class"), "X")
        self.assertIsNone(bc.json_value(None, "class"))

    def test_questions_use_real_line_breaks(self):
        row = {"Benennung (E)": "Portal", "Benennung (D)": None}
        self.assertEqual(bc.build_question("pdf", row),
                         "Klassifiziere die beigefügte Baugruppe gemäß den Systemanweisungen.\n"
                         "Benennung (E): Portal\nBenennung (D): \n\n"
                         "Berücksichtige alle beigefügten technischen Dateien. "
                         "Gib ausschließlich das angeforderte JSON-Objekt zurück.")
        self.assertEqual(bc.build_question("image", row), bc.build_question("pdf", row))
        text = bc.build_question("text", row, "Hub 200 mm")
        self.assertIn("\n\n--- START OF BAUGRUPPE TECHNICAL TEXT ---\nHub 200 mm\n"
                      "--- END OF BAUGRUPPE TECHNICAL TEXT ---\n\nBerücksichtige alle bereitgestellten technischen "
                      "Informationen. Gib ausschließlich das angeforderte JSON-Objekt zurück.", text)

    def test_family_detection(self):
        self.assertEqual(br.detect_family("gemini-2.5-flash"), "gemini")
        self.assertEqual(br.detect_family("claude-haiku-4-5@20251001"), "claude")
        for name in ("gpt-5.5-2026-04-24", "askbosch-prod-farm-openai-gpt-4o-2024-11-20",
                     "deepseek-ai/deepseek-r1-0528-maas", "meta/llama-3.3-70b-instruct-maas"):
            self.assertEqual(br.detect_family(name), "openai")
        with self.assertRaisesRegex(ValueError, "Supported prefixes"):
            br.detect_family("mistral-large")


class Discovery(BatchBase):
    def test_image_groups_like_the_scripts(self):
        groups = bc.collect_image_doc_groups(self.bg_folder())
        self.assertEqual([(group.doc_name, [Path(p).name for p in group.pages]) for group in groups], [
            ("page_1.png", ["page_1.png"]),
            ("Spec", ["page_2.png", "page_10.png"]),
            ("foto 2.png", ["foto 2.png"]),
            ("foto 10.png", ["foto 10.png"]),
        ])

    def test_row_selection(self):
        write_dataset(self.tmp / "d.xlsx", [
            {"prompt_engineering": "Yes ", "SAP-Nummer": 1, "Data_Folder_Path": "a"},
            {"prompt_engineering": "no", "SAP-Nummer": 2, "Data_Folder_Path": "b"},
            {"prompt_engineering": None, "SAP-Nummer": 3, "Data_Folder_Path": "c"}])
        data = bc.load_dataset(self.tmp / "d.xlsx")
        self.assertEqual([r["SAP-Nummer"] for r in bc.select_rows(data)], ["1", "2", "3"])  # default: all
        self.assertEqual([r["SAP-Nummer"] for r in bc.select_rows(data, "prompt_engineering")], ["1"])
        self.assertEqual([r["SAP-Nummer"] for r in bc.select_rows(data, "exclude_prompt_engineering")], ["2", "3"])
        self.assertEqual(len(bc.select_rows(data, "all", max_rows=2)), 2)
        with self.assertRaisesRegex(ValueError, "Column 'Data_Folder_Path' is missing"):
            bc.select_rows(bc.Dataset(["prompt_engineering"], []))
        plain = bc.Dataset(["SAP-Nummer", "Data_Folder_Path"], [{"SAP-Nummer": "9", "Data_Folder_Path": "x"}])
        self.assertEqual(len(bc.select_rows(plain)), 1)  # no prompt_engineering column needed
        with self.assertRaisesRegex(ValueError, "Column 'prompt_engineering' is missing"):
            bc.select_rows(plain, "prompt_engineering")


class ImageRun(BatchBase):
    def test_request_and_result_sheet(self):
        folder = self.bg_folder()
        write_dataset(self.tmp / "dataset.xlsx", [
            {"prompt_engineering": "yes", "SAP-Nummer": 4711, "Teamcenter": "TC1", "Benennung (E)": "Portal",
             "Benennung (D)": "Portal DE", "Ground Truth": "Gantry", "Register": "E1",
             "Data_Folder_Path": str(folder), "Extra": "x"},
            {"prompt_engineering": "yes", "SAP-Nummer": 4712, "Data_Folder_Path": str(self.tmp / "missing")}])
        paths = bc.run_batch(self.job(temperature=0.0, max_output_tokens=10000))
        self.assertEqual(len(Farm.calls), 1)
        call = Farm.calls[0]
        self.assertEqual(call["path"], "/api/google/v1/publishers/google/models/gemini-2.5-pro:generateContent")
        self.assertEqual(call["headers"]["genaiplatform-farm-subscription-key"], "secret")
        self.assertTrue(call["headers"]["X-SESSION-ID"])
        body = call["body"]
        self.assertEqual(body["system_instruction"], {"parts": [{"text": "System rules for the codebook."}]})
        self.assertEqual(body["generationConfig"],
                         {"temperature": 0.0, "topP": 0.95, "candidateCount": 1, "maxOutputTokens": 10000})
        parts = body["contents"][0]["parts"]
        self.assertEqual(len(parts), 6)  # 5 images, then the text
        self.assertTrue(all(part["inlineData"]["mimeType"] == "image/jpeg" for part in parts[:5]))
        self.assertTrue(parts[5]["text"].startswith("Klassifiziere"))
        jpeg = Image.open(io.BytesIO(base64.b64decode(parts[0]["inlineData"]["data"])))
        self.assertEqual((jpeg.format, jpeg.mode), ("JPEG", "RGB"))

        sheet = load_workbook(paths[0])["Sheet1"]
        header = [cell.value for cell in sheet[1]]
        self.assertEqual(header[:17], list(bc.PREFERRED_ORDER))
        self.assertEqual(header[17:], sorted(["Data_Folder_Path", "Extra", "File_Count", "Prompt_Config",
                                              "Prompt_File", "Raw_Model_Response", "Retry_Round", "Run_Model",
                                              "Run_Timestamp",
                                              "Temperature", "Token_Usage_JSON"]))
        values = {name: sheet.cell(row=2, column=i + 1).value for i, name in enumerate(header)}
        self.assertEqual(values["Predicted_Label"], "Gantry")
        self.assertEqual(values["Possible_Classes_If_Ambiguous"], '["Lineareinheit"]')
        self.assertEqual((values["Processing_Status"], values["JSON_Parse_Status"]), ("SUCCESS", "SUCCESS"))
        self.assertEqual(values["Pages_Sent_Status"], "Full Document")
        self.assertEqual(values["Files_Used"], "page_1.png | Spec | foto 2.png | foto 10.png")
        self.assertEqual((values["File_Count"], values["Prompt_Config"], values["Run_Model"]),
                         (5, "P1", "gemini-2.5-pro"))
        self.assertEqual(json.loads(values["Token_Usage_JSON"])["input_tokens"], 10)
        skipped = {name: sheet.cell(row=3, column=i + 1).value for i, name in enumerate(header)}
        self.assertEqual((skipped["Processing_Status"], skipped["File_Count"], skipped["Session_ID"]),
                         ("SKIPPED: no supported image files", 0, None))
        self.assertEqual(sheet.freeze_panes, "A2")
        self.assertEqual(sheet["A1"].fill.fgColor.rgb[-6:], "1F4E78")
        self.assertEqual(sheet.cell(row=1, column=header.index("Predicted_Label") + 1).fill.fgColor.rgb[-6:],
                         "2F75B5")
        self.assertEqual(sheet.column_dimensions["J"].width, 55)  # Reasoning
        self.assertTrue(paths[0].name.startswith("BG_Klassifikation_P1_gemini-2.5-pro_image_only_"))
        missing = load_workbook(paths[0])["Missing_Labels"]
        self.assertEqual([c.value for c in missing[2]][:1] + [c.value for c in missing[2]][4:6],
                         ["4712", str(self.tmp / "missing"), "SKIPPED: no supported image files"])

    def test_oversized_request_steps_down_like_the_script(self):
        folder = self.tmp / "Big"
        for doc in ("A", "B"):
            for page in range(1, 8):
                write_image(folder / doc / f"p{page}.png", size=(60 if doc == "A" else 40, 30))
        units = [bc.Unit(g.doc_name, g.pages, len(g.pages), g.orig_size)
                 for g in bc.collect_image_doc_groups(folder)]
        sent = []

        def ask(files):
            sent.append(len(files))
            return "HTTP error 413: Request Entity Too Large" if len(files) > 10 else json.dumps(ANSWER)

        reducer = bc.Reducer("image", units, ask, None)
        response = reducer.run()
        self.assertEqual(json.loads(response)["class_label"], "Gantry")
        self.assertEqual(sent, [14, 13, 12, 11, 10])  # group A (bigger) steps 6, 5, 4; then B to 6
        self.assertEqual(reducer.pages_sent_status, "Step-down reduced (A:4/7p, B:6/7p)")
        self.assertEqual(reducer.files_used,
                         "A (Reduced to first 4/7 pages) | B (Reduced to first 6/7 pages)")

    def test_precap_status_stays_when_the_first_call_succeeds(self):
        folder = self.tmp / "Many"
        for page in range(1, 12):
            write_image(folder / "A" / f"p{page}.png")
        for page in range(1, 100):
            write_image(folder / "B" / f"p{page}.png", size=(4, 4))
        units = [bc.Unit(g.doc_name, g.pages, len(g.pages), g.orig_size)
                 for g in bc.collect_image_doc_groups(folder)]
        reducer = bc.Reducer("image", units, lambda files: json.dumps(ANSWER), None)
        reducer.run()
        self.assertEqual(reducer.pages_sent_status,
                         "Pre-capped folders to 89 pages, 100 in total (B->89p)")

    def test_drop_largest_group_when_still_too_large(self):
        folder = self.tmp / "Huge"
        write_image(folder / "A" / "p1.png", size=(300, 300))
        write_image(folder / "B" / "p1.png")
        units = [bc.Unit(g.doc_name, g.pages, len(g.pages), g.orig_size)
                 for g in bc.collect_image_doc_groups(folder)]
        responses = iter(["HTTP error 413", json.dumps(ANSWER)])
        reducer = bc.Reducer("image", units, lambda files: next(responses), None)
        reducer.run()
        self.assertEqual(reducer.pages_sent_status, "Dropped largest folder (A); sent remaining files.")
        self.assertEqual(reducer.files_used, "A (DROPPED) | B")

    def test_failed_when_nothing_helps(self):
        folder = self.tmp / "One"
        write_image(folder / "p1.png")
        units = [bc.Unit(g.doc_name, g.pages, len(g.pages), g.orig_size)
                 for g in bc.collect_image_doc_groups(folder)]
        reducer = bc.Reducer("image", units, lambda files: "HTTP error 413", None)
        self.assertTrue(bc.request_is_too_large(reducer.run(), "image"))
        self.assertEqual(reducer.pages_sent_status,
                         "Dropped largest folder (p1.png); no other files remaining to send.")

    def test_runs_and_resume(self):
        folder = self.bg_folder()
        write_dataset(self.tmp / "dataset.xlsx", [
            {"prompt_engineering": "yes", "SAP-Nummer": n, "Data_Folder_Path": str(folder)} for n in (1, 2)])
        paths = bc.run_batch(self.job(runs=2))
        self.assertEqual([p.name.split("_run")[1][:2] for p in paths], ["01", "02"])
        sessions = {call["headers"]["X-SESSION-ID"] for call in Farm.calls}
        self.assertEqual(len(sessions), 2)  # one session per run, shared by its rows

        Farm.calls, Farm.replies = [], [(400, {"error": {"message": "bad"}}), (200, GEMINI_OK)]
        first = bc.run_batch(self.job(retry_rounds=0))[0]
        statuses = [load_workbook(first)["Sheet1"].cell(row=r, column=13).value for r in (2, 3)]
        self.assertEqual(sorted(statuses), ['ERROR: HTTP error 400: {"error": {"message": "bad"}}', "SUCCESS"])
        Farm.calls, Farm.replies = [], [(200, {"candidates": [{"content": {"parts": [{"text": "no json"}]}}]})]
        bc.run_batch(self.job(resume=first, retry_rounds=0))
        self.assertEqual(len(Farm.calls), 1)  # only the failed row is sent again
        statuses = [load_workbook(first)["Sheet1"].cell(row=r, column=13).value for r in (2, 3)]
        self.assertEqual(sorted(statuses), ["CHECK: invalid JSON response", "SUCCESS"])
        Farm.calls = []
        bc.run_batch(self.job(resume=first, retry_rounds=0))
        self.assertEqual(len(Farm.calls), 1)  # a row without a label is sent again
        statuses = [load_workbook(first)["Sheet1"].cell(row=r, column=13).value for r in (2, 3)]
        self.assertEqual(statuses, ["SUCCESS", "SUCCESS"])
        self.assertNotIn("Missing_Labels", load_workbook(first).sheetnames)
        Farm.calls = []
        bc.run_batch(self.job(resume=first))
        self.assertEqual(len(Farm.calls), 0)  # rows with a label are never repeated

    def test_retry_rounds_and_missing_list(self):
        folder = self.bg_folder()
        write_dataset(self.tmp / "dataset.xlsx", [
            {"SAP-Nummer": 1, "Data_Folder_Path": str(folder)},
            {"SAP-Nummer": 2, "Data_Folder_Path": str(folder)},
            {"SAP-Nummer": 3, "Data_Folder_Path": str(self.tmp / "empty")}])
        no_json = (200, {"candidates": [{"content": {"parts": [{"text": "no json"}]}}]})
        no_label = (200, {"candidates": [{"content": {"parts": [{"text": json.dumps({"reasoning": "?"})}]}}]})
        Farm.replies = [(400, {"error": {"message": "bad"}}), no_json,   # first pass: rows 1, 2
                        no_json, (200, GEMINI_OK),                       # retry round 1: rows 1, 2
                        no_label]                                        # retry round 2: row 1
        reported = []
        path = bc.run_batch(self.job(), on_missing=lambda run, p, rows: reported.append((run, rows)))[0]
        self.assertEqual(len(Farm.calls), 5)
        book = load_workbook(path)
        sheet = book["Sheet1"]
        header = [cell.value for cell in sheet[1]]
        rows = [{name: sheet.cell(row=r, column=i + 1).value for i, name in enumerate(header)} for r in (2, 3, 4)]
        self.assertEqual([(r["Processing_Status"], r["Retry_Round"]) for r in rows],
                         [("CHECK: answer has no class label", 2), ("SUCCESS", 1),
                          ("SKIPPED: no supported image files", 0)])
        self.assertEqual([(run, [row["SAP-Nummer"] for row in missing]) for run, missing in reported],
                         [(1, ["1", "3"])])
        missing = [[cell.value for cell in row] for row in book["Missing_Labels"].iter_rows()]
        self.assertEqual(missing[0], list(bc.MISSING_COLUMNS))
        self.assertEqual([(m[0], m[4], m[6]) for m in missing[1:]],
                         [("1", str(folder), 2), ("3", str(self.tmp / "empty"), 0)])

    def test_retry_and_error_strings(self):
        connector = br.BatchConnector("gemini-2.5-flash", "secret", session_id="s1")
        Farm.replies = [(503, "busy"), (200, GEMINI_OK)]
        self.assertIn("Gantry", connector.ask_about_files([], "q", "sys", {"temperature": 0}))
        Farm.replies = [(400, {"error": {"code": 400, "message": "Ungültig"}})]
        self.assertEqual(connector.ask_about_files([], "q"),
                         'HTTP error 400: {"error": {"code": 400, "message": "Ungültig"}}')
        Farm.replies = [(500, "")] * 4
        self.assertEqual(connector.ask_about_files([], "q"), "HTTP error 500")
        self.assertEqual(len(Farm.calls), 2 + 1 + 4)


class TextAndClaude(BatchBase):
    def test_text_mode_with_text_folder(self):
        texts = self.tmp / "texts"
        texts.mkdir()
        (texts / "TC9.txt").write_text("  Hub 200 mm\n", encoding="utf-8")
        write_dataset(self.tmp / "dataset.xlsx", [
            {"prompt_engineering": "yes", "SAP-Nummer": 9, "Teamcenter": "TC9", "Benennung (E)": "Axis",
             "Benennung (D)": "Achse", "Data_Folder_Path": str(self.tmp)},
            {"prompt_engineering": "yes", "SAP-Nummer": 10, "Data_Folder_Path": str(self.tmp)}])
        Farm.replies = [(200, CLAUDE_OK)]
        path = bc.run_batch(self.job("text", model="claude-haiku-4-5@20251001", text_input_dir=texts,
                                     temperature=0.0, max_output_tokens=50000))[0]
        call = Farm.calls[0]
        self.assertEqual(call["path"],
                         "/api/google/v1/publishers/anthropic/models/claude-haiku-4-5@20251001:rawPredict")
        self.assertEqual(call["headers"]["Authorization"], "Bearer secret")
        # The scripts set X-SESSION-ID and X-Session-ID; requests sends them as one header.
        self.assertTrue(call["headers"]["X-Session-ID"])
        body = call["body"]
        self.assertEqual(body["temperature"], 0.0)  # without it Claude would use 1
        self.assertEqual(body["max_tokens"], 32000)
        self.assertEqual(body["system"][0]["cache_control"], {"type": "ephemeral"})
        content = body["messages"][0]["content"]
        self.assertEqual(len(content), 1)
        self.assertIn("--- START OF BAUGRUPPE TECHNICAL TEXT ---\nHub 200 mm\n", content[0]["text"])
        sheet = load_workbook(path)["Sheet1"]
        header = [cell.value for cell in sheet[1]]
        row = {name: sheet.cell(row=2, column=i + 1).value for i, name in enumerate(header)}
        self.assertEqual((row["Files_Used"], row["File_Count"], row["Pages_Sent_Status"], row["Predicted_Label"]),
                         ("TC9.txt", 1, "Text Document Only", "Gantry"))
        missing = {name: sheet.cell(row=3, column=i + 1).value for i, name in enumerate(header)}
        self.assertEqual(missing["Processing_Status"], "SKIPPED: Text file 10.txt not found")

    def test_claude_model_that_takes_no_temperature_gets_the_request_without_it(self):
        Farm.replies = [(400, {"error": {"message": "temperature is not supported"}}), (200, CLAUDE_OK)]
        answer = br.BatchConnector("claude-neo", "k", "s").ask_about_files([], "q", None, {"temperature": 0.0})
        self.assertIn("Gantry", answer)
        self.assertEqual(["temperature" in call["body"] for call in Farm.calls], [True, False])

    def test_which_models_take_a_temperature(self):
        for model in ("claude-opus-4-6", "claude-sonnet-4-6", "claude-haiku-4-5@20251001", "claude-sonnet-4-20250514",
                      "claude-3-5-sonnet-20241022", "gemini-3.5-flash", "gpt-4.1", "glm-5.2", "claude-neo", ""):
            self.assertTrue(br.takes_temperature(model), model)
        for model in ("claude-opus-4-7", "claude-opus-4-8", "claude-opus-5", "claude-sonnet-5-5", "claude-haiku-5-5",
                      "claude-haiku-5-5@20261001", "Claude-Fable-5", "gpt-5.5-2026-04-24", "gpt-6-sol-2026-09-22"):
            self.assertFalse(br.takes_temperature(model), model)

    def test_claude_4_6_gets_temperature_0_and_haiku_5_5_none(self):
        Farm.replies = [(200, CLAUDE_OK)] * 2
        for model in ("claude-opus-4-6", "claude-haiku-5-5"):
            br.BatchConnector(model, "k", "s").ask_about_files([], "q", None, {"temperature": 0.0})
        self.assertEqual([call["body"].get("temperature") for call in Farm.calls], [0.0, None])

    def test_a_refused_temperature_is_remembered_and_the_result_file_says_so(self):
        folders = []
        for number in (1, 2, 3):
            folder = self.tmp / f"bg{number}"
            folder.mkdir()
            Image.new("RGB", (40, 40)).save(folder / "a.png")
            folders.append(folder)
        write_dataset(self.tmp / "dataset.xlsx", [
            {"prompt_engineering": "yes", "SAP-Nummer": n, "Data_Folder_Path": str(folder)} for n, folder in enumerate(folders, 1)])
        Farm.replies = [(400, {"error": {"message": "`temperature` is deprecated for this model."}})] + [(200, CLAUDE_OK)] * 3
        path = bc.run_batch(self.job("image", model="claude-neo"))[0]
        self.assertEqual(["temperature" in call["body"] for call in Farm.calls], [True, False, False, False])
        sheet = load_workbook(path)["Sheet1"]
        column = [cell.value for cell in sheet[1]].index("Temperature")
        self.assertEqual([row[column].value for row in list(sheet.rows)[1:]], ["model default"] * 3)

    def test_claude_temperature_above_zero_and_thinking_models(self):
        Farm.replies = [(200, CLAUDE_OK), (200, CLAUDE_OK)]
        br.BatchConnector("claude-haiku-4-5", "k", "s").ask_about_files([], "q", None, {"temperature": 0.5})
        br.BatchConnector("claude-sonnet-5", "k", "s").ask_about_files([], "q", None, {"temperature": 0.5})
        self.assertEqual(Farm.calls[0]["body"]["temperature"], 0.5)
        self.assertNotIn("temperature", Farm.calls[1]["body"])
        self.assertNotIn("system", Farm.calls[0]["body"])

    def test_text_mode_payload_too_large(self):
        texts = self.tmp / "texts"
        texts.mkdir()
        (texts / "1.txt").write_text("x", encoding="utf-8")
        write_dataset(self.tmp / "dataset.xlsx", [
            {"prompt_engineering": "yes", "SAP-Nummer": 1, "Data_Folder_Path": str(self.tmp)}])
        Farm.replies = [(413, "Request Entity Too Large")]
        path = bc.run_batch(self.job("text", text_input_dir=texts))[0]
        sheet = load_workbook(path)["Sheet1"]
        self.assertEqual((sheet["M2"].value, sheet["N2"].value),
                         ("ERROR: HTTP 413 - Text content is too large.", "REQUEST_TOO_LARGE"))
        self.assertEqual(len(Farm.calls), 1)


@unittest.skipUnless(HAVE_FITZ, "PyMuPDF missing")
class PdfMode(BatchBase):
    def pdf(self, path: Path, pages: int):
        import fitz
        path.parent.mkdir(parents=True, exist_ok=True)
        document = fitz.open()
        for index in range(pages):
            document.new_page().insert_text((72, 72), f"page {index + 1}")
        document.save(str(path))

    def test_precap_and_step_down(self):
        folder = self.tmp / "BG"
        self.pdf(folder / "big.pdf", 120)
        self.pdf(folder / "sub" / "small.pdf", 6)
        write_dataset(self.tmp / "dataset.xlsx", [
            {"prompt_engineering": "yes", "SAP-Nummer": 1, "Data_Folder_Path": str(folder)}])
        Farm.replies = [(413, "Request Entity Too Large")] * 6 + [(200, GEMINI_OK)]
        path = bc.run_batch(self.job("pdf"))[0]
        page_counts = []
        for call in Farm.calls:
            counts = []
            for part in call["body"]["contents"][0]["parts"][:-1]:
                import fitz
                with fitz.open(stream=base64.b64decode(part["inlineData"]["data"]), filetype="pdf") as doc:
                    counts.append(len(doc))
            page_counts.append(counts)
        self.assertEqual(page_counts, [[94, 6], [50, 6], [25, 6], [10, 6], [9, 6], [8, 6], [7, 6]])
        sheet = load_workbook(path)["Sheet1"]
        header = [cell.value for cell in sheet[1]]
        row = {name: sheet.cell(row=2, column=i + 1).value for i, name in enumerate(header)}
        # Each successful stage overwrites the status (as in the script).
        self.assertEqual(row["Pages_Sent_Status"], "Step-down reduced (big.pdf:7/120p)")
        self.assertEqual(row["Files_Used"], "big.pdf (Reduced to first 7/120 pages) | small.pdf")
        self.assertTrue(path.name.startswith("BG_Klassifikation_P1_gemini-2.5-pro_pdf_only_"))

    def test_openai_gets_first_ten_pages_as_images_and_says_so(self):
        folder = self.tmp / "BG"
        self.pdf(folder / "a.pdf", 12)
        self.pdf(folder / "b.pdf", 6)
        connector = br.BatchConnector("gpt-4o", "k", "s")
        self.assertEqual([len(connector._file_to_openai_images(str(folder / name))) for name in ("a.pdf", "b.pdf")], [10, 6])
        self.assertEqual(connector.shortened, {str(folder / "a.pdf"): (10, 12)})
        self.assertEqual(len(connector._file_to_openai_images(str(folder / "a.pdf"), 4)), 4)


class OpenAIRequests(BatchBase):
    def test_request_arguments(self):
        captured = []

        class FakeCompletions:
            def create(self, **kwargs):
                captured.append(kwargs)
                usage = mock.Mock()
                usage.model_dump.return_value = {"prompt_tokens": 3, "completion_tokens": 2, "total_tokens": 5,
                                                 "completion_tokens_details": {"reasoning_tokens": 1}}
                message = mock.Mock(content=" {\"class_label\": \"Greifer\"} ")
                return mock.Mock(usage=usage, choices=[mock.Mock(message=message)])

        class FakeOpenAI:
            def __init__(self, **kwargs):
                captured.append(kwargs)
                self.chat = mock.Mock(completions=FakeCompletions())

            def close(self):
                pass

        fake_module = mock.Mock(OpenAI=FakeOpenAI)
        image = self.tmp / "a.png"
        write_image(image)
        with mock.patch.dict(sys.modules, {"openai": fake_module}):
            gpt4 = br.BatchConnector("askbosch-prod-farm-openai-gpt-4o-2024-11-20", "k", "s")
            answer = gpt4.ask_about_files([str(image)], "q", "sys", {"temperature": 0.0, "maxOutputTokens": 9})
            br.BatchConnector("gpt-5.5-2026-04-24", "k", "s").ask_about_files([], "q", None, {"temperature": 0.0})
            br.BatchConnector("deepseek-ai/deepseek-r1-0528-maas", "k", "s").ask_about_files([], "q", None, {})
        self.assertEqual(answer, '{"class_label": "Greifer"}')
        self.assertEqual(gpt4.get_last_token_usage()["reasoning_tokens"], 1)
        client, request = captured[0], captured[1]
        self.assertEqual(client["base_url"],
                         f"{self.base}/openai/deployments/askbosch-prod-farm-openai-gpt-4o-2024-11-20")
        self.assertEqual(client["default_headers"], {"X-SESSION-ID": "s", "genaiplatform-farm-subscription-key": "k"})
        self.assertEqual(request["temperature"], 0.0)
        self.assertEqual(request["max_tokens"], 9)
        self.assertEqual(request["timeout"], 300)
        self.assertEqual(request["extra_query"], {"api-version": "2024-08-01-preview"})
        self.assertEqual([m["role"] for m in request["messages"]], ["system", "user"])
        content = request["messages"][1]["content"]
        self.assertEqual(content[0], {"type": "text", "text": "q"})
        self.assertTrue(content[1]["image_url"]["url"].startswith("data:image/jpeg;base64,"))
        gpt5 = captured[3]
        self.assertNotIn("temperature", gpt5)
        self.assertEqual(gpt5["max_completion_tokens"], 4096)
        self.assertEqual(captured[4]["base_url"], f"{self.base}/google/v1/endpoints/deepseek-r1-0528-maas/openapi")
        self.assertEqual(captured[5]["extra_query"], {})

    def test_gpt_runs_with_the_packages_of_requirements_txt_only(self):
        """The current OpenAI SDK brings httpx2; httpx itself is not installed at a colleague's."""
        import os
        Farm.replies = [(200, {"id": "1", "object": "chat.completion", "created": 1, "model": "gpt", "choices": [
            {"index": 0, "finish_reason": "stop", "message": {"role": "assistant", "content": '{"class_label": "Greifer"}'}}]})]
        from openai import _base_client
        blocked = {} if getattr(_base_client, "httpx2", None) is None else {"httpx": None}
        with mock.patch.dict(sys.modules, blocked), mock.patch.dict(os.environ, {"WORKBENCH_PROXY": "direct"}):
            answer = br.BatchConnector("gpt-5.5-2026-04-24", "k", "s").ask_about_files([], "q", None, {"temperature": 0.0})
        self.assertIn("Greifer", answer)

    def test_a_model_that_refuses_the_temperature_is_asked_once(self):
        sent = []

        class Refused(Exception):
            status_code = 400

        class Completions:
            def create(self, **kwargs):
                sent.append("temperature" in kwargs)
                if "temperature" in kwargs:
                    raise Refused("Unsupported value: 'temperature' does not support 0.0 with this model.")
                message = mock.Mock(content='{"class_label": "Greifer"}')
                return mock.Mock(usage=None, choices=[mock.Mock(message=message, finish_reason="stop")])

        fake = mock.Mock(OpenAI=lambda **kwargs: mock.Mock(chat=mock.Mock(completions=Completions())))
        with mock.patch.dict(sys.modules, {"openai": fake}):
            for _ in range(2):
                llm = br.BatchConnector("gpt-9-new", "k", "s")
                self.assertIn("Greifer", llm.ask_about_files([], "q", None, {"temperature": 0.0}))
                self.assertTrue(llm.temperature_left_out)
        self.assertEqual(sent, [True, False, False])


class StopBatch(unittest.TestCase):
    def test_stop_keeps_finished_rows_and_lists_the_rest(self):
        tmp = Path(tempfile.mkdtemp(prefix="batch stop "))
        rows = []
        for number in range(1, 6):
            write_image(tmp / f"BG{number}" / "a.png")
            rows.append({"SAP-Nummer": str(number), "Data_Folder_Path": str(tmp / f"BG{number}")})
        write_dataset(tmp / "dataset.xlsx", rows)
        (tmp / "P1.txt").write_text("Classify.", encoding="utf-8")
        stop = threading.Event()

        class Connector:
            def __init__(self, *args, **kwargs):
                pass

            def ask_about_files(self, *args, **kwargs):
                stop.set()  # the user presses Stop during the first request
                return json.dumps(ANSWER)

            def get_last_token_usage(self):
                return None

        job = bc.BatchJob(mode="image", input_excel=tmp / "dataset.xlsx", prompt_file=tmp / "P1.txt", model="m",
                          output_dir=tmp / "out", api_key="k", max_workers=1, runs=3, connector_factory=Connector)
        missing = []
        paths = bc.run_batch(job, stop=stop, on_missing=lambda run, path, rows: missing.extend(rows))
        self.assertEqual(len(paths), 1)  # no further runs after a stop
        labels = [row.get("Predicted_Label") for row in bc.load_dataset(paths[0], "Sheet1").rows]
        self.assertTrue(labels[0])
        self.assertEqual(len(missing), labels.count(None))
        self.assertGreater(len(missing), 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
