"""Codebook (classification rule) preparation: observability, bounded output
recovery, TXT rule files and closing every failure path (synthetic data only).

The loopback mock never contacts Bosch.  A Claude model ID makes the mock
answer in Claude's shape, so ``finishReason: MAX_TOKENS`` reaches the
connector as the real ``stop_reason: max_tokens``.
"""

import json
import os
from pathlib import Path
import sys
import threading
import time
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from fastapi.testclient import TestClient  # noqa: E402
import chat_workbench as w  # noqa: E402
import workbench_rules  # noqa: E402
from fixture_support import FixtureEnvironment  # noqa: E402
from workbench_i18n import UIMessage, localize_message, runtime_messages  # noqa: E402

CLAUDE = "claude-haiku-5-5"
RULE_TEXT = ("Rotationseinheit: Die Hauptfunktion ist die Drehung des Objekts um eine Achse. "
             "Größe, Übersetzung und Schwenkwinkel sind Hinweise. Regel rotation-1 gilt.")


def make_pdf(path, pages):
    import fitz
    with fitz.open() as pdf:
        for text in pages:
            page = pdf.new_page()
            page.insert_textbox(fitz.Rect(40, 40, 560, 800), text, fontsize=7)
        pdf.save(path)
    return path


def long_page(label, words=260):
    return f"{label}: " + " ".join(f"Regel{index} Rotationseinheit Drehung" for index in range(words))


class CodebookPreparation(unittest.TestCase):
    def setUp(self):
        self.f = FixtureEnvironment().__enter__()
        self.addCleanup(self.f.__exit__, None, None, None)
        self.client = TestClient(w.app, raise_server_exceptions=False)
        self.addCleanup(self.client.close)
        with w.CODEBOOK_JOB_GUARD:
            w.CODEBOOK_JOB.clear()
        self.post("/api/setup", {"workspace": str(self.f.workspace), "model": "gemini-2.5-pro", "language": "en"})

    def post(self, path, body, status=200):
        response = self.client.post(path, json=body)
        self.assertEqual(response.status_code, status, response.text)
        return response.json()

    def task(self):
        response = self.client.get("/api/codebook/task")
        self.assertEqual(response.status_code, 200, response.text)
        return response.json()["task"]

    def wait_task(self, timeout=20):
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            task = self.task()
            if task and task["state"] != "running":
                return task
            time.sleep(.05)
        self.fail("Codebook preparation did not finish")

    def keys(self, task):
        return [entry["message"]["message_key"] for entry in task["log"]]

    def english(self, payload):
        return str(localize_message(UIMessage(payload["message_key"], "zh", **{
            key: (UIMessage(value["message_key"], "zh", **value.get("params", {})) if isinstance(value, dict) else value)
            for key, value in payload.get("params", {}).items()}), "en"))

    def assert_closed(self):
        self.assertFalse(w.MODEL_WORK_IN_PROGRESS.is_set())
        self.assertFalse(self.client.get("/api/codebook/task").json()["running"])

    # 1. PDF: background job, visible stages, view, lock, restore after a restart
    def test_pdf_background_job_reports_stages_then_view_lock_and_restore(self):
        path = make_pdf(self.f.root / "Codebook 3 Seiten.pdf", [RULE_TEXT, "Gantry: zwei Achsen.", "Greifer: greift."])
        started = self.client.post("/api/codebook/prepare", json={"path": str(path), "model": CLAUDE,
                                                                  "request_id": "c" * 32, "background": True})
        self.assertEqual(started.status_code, 202, started.text)
        self.assertEqual(started.json()["task"]["state"], "running")
        self.assertEqual(started.json()["task"]["model"], CLAUDE)
        task = self.wait_task()
        self.assertEqual(task["state"], "succeeded", task.get("failure"))
        self.assertEqual(task["source"], {"path": str(path), "name": path.name, "type": "pdf", "bytes": path.stat().st_size})
        self.assertEqual((task["result"]["page_count"], task["result"]["unit_count"]), (3, 3))
        self.assertTrue(task["finished_at"])
        keys = self.keys(task)
        for key in ["rulejob.log.started", "rulejob.stage.extracting_pdf", "rulejob.stage.classes",
                    "rulejob.stage.saving", "rulejob.log.succeeded"]:
            self.assertIn(key, keys)
        self.assertTrue(all(call["path"].endswith((":rawPredict", ":streamRawPredict")) for call in self.f.calls))
        self.assertEqual(len(self.f.calls), 1)  # the class list is the only model request
        profile = self.client.get("/api/codebook").json()
        self.assertEqual((profile["status"], profile["source_type"], profile["requested_model"]), ("draft", "pdf", CLAUDE))
        self.assertEqual(task["result"]["profile_version"], profile["version"])
        self.assertEqual(task["context_after"], w.context_token(w.ACTIVE))
        self.assertEqual(self.post("/api/codebook/lock", {})["status"], "locked")
        # A restarted program has no live job: the persisted final state is shown.
        with w.CODEBOOK_JOB_GUARD:
            w.CODEBOOK_JOB.clear()
        restored = self.client.get("/api/codebook/task").json()
        self.assertEqual(restored["task"]["state"], "succeeded")
        self.assertEqual(restored["task"]["task_id"], task["task_id"])
        self.assertEqual(restored["default_model"], CLAUDE)
        self.assert_closed()

    # 2. The original text, in numbered passages; the model only lists the classes
    def classes_answer(self, classes, none_class=None):
        def answer(response, prompt, system):
            if "list the classes" in system:
                response["candidates"][0]["content"]["parts"][0]["text"] = json.dumps(
                    {"classes": classes, "none_class": none_class}, ensure_ascii=False)
            return response
        self.f.response_transform = answer

    def test_word_file_keeps_its_text_order_and_numbering(self):
        from docx import Document
        document = Document()
        document.add_paragraph("1 Greifer")
        document.add_paragraph("Ein Greifer hält ein Objekt. " + "Er hat Backen. " * 30)
        table = document.add_table(rows=1, cols=2)
        table.rows[0].cells[0].text, table.rows[0].cells[1].text = "Backen", "Greifer"
        document.add_paragraph("2 Rotationseinheit")
        document.add_paragraph(RULE_TEXT)
        path = self.f.root / "Regeln.docx"
        document.save(path)
        self.classes_answer([{"name": "Greifer", "quote": "Ein Greifer hält ein Objekt."},
                             {"name": "Rotationseinheit", "quote": ""}, {"name": "Schwenker", "quote": ""}])
        profile = self.post("/api/codebook/prepare", {"path": str(path)})
        self.assertEqual((profile["unit_kind"], profile["rules_text"]), ("block", "original"))
        passages = profile["draft"]["global_rules"]
        self.assertEqual([item["id"] for item in passages], [f"A{n}" for n in range(1, len(passages) + 1)])
        import rule_files
        self.assertEqual("\n".join(item["text"] for item in passages), rule_files.read_rule_text(path))  # as in the batch
        classes = {item["name"]: item for item in profile["draft"]["classes"]}
        self.assertEqual(classes["Greifer"]["definition"], "Ein Greifer hält ein Objekt.")
        self.assertEqual(classes["Greifer"]["evidence_blocks"], [1])
        self.assertEqual(classes["Rotationseinheit"]["evidence_blocks"], [2])
        self.assertEqual(profile["classes_not_in_text"], ["Schwenker"])
        self.assertEqual(len(self.f.calls), 1)
        self.assertIn("rulejob.stage.extracting_docx", self.keys(self.task()))

    def test_pdf_passages_carry_their_page_and_classification_cites_them(self):
        path = make_pdf(self.f.root / "Codebook.pdf", ["Einleitung.", RULE_TEXT + "\n" + long_page("Mehr")])
        profile = self.post("/api/codebook/prepare", {"path": str(path), "model": CLAUDE})
        passages = profile["draft"]["global_rules"]
        self.assertEqual((passages[0]["id"], passages[0]["pages"]), ("S1-1", [1]))
        self.assertEqual((passages[1]["id"], passages[1]["pages"]), ("S2-1", [2]))
        self.assertGreater(len(passages), 3)  # the long page has several passages
        self.assertEqual(profile["draft"]["classes"][0]["evidence_pages"], [2])
        self.post("/api/codebook/lock", {})
        self.post("/api/target", {"target": str(self.f.bg_a), "selected_paths": ["facts.txt"]})
        before = len(self.f.calls)
        result = self.post("/api/chat", {"question": "Classify this Baugruppe"})
        self.assertEqual((result["classification"]["codebook_rule_ids"], result["classification"]["codebook_rule_pages"]),
                         (["S1-1"], [1]))
        prompt = json.dumps([call["body"] for call in self.f.calls[before:]], ensure_ascii=False)
        self.assertIn("Schwenkwinkel sind Hinweise", prompt.replace("\\\\n", " "))  # the original wording is sent

    def test_flow_chart_is_described_once_and_an_unread_picture_is_named(self):
        import fitz
        from PIL import Image
        picture = self.f.root / "chart.png"
        Image.effect_noise((300, 200), 90).save(picture)
        path = self.f.root / "Codebook Bild.pdf"
        with fitz.open() as pdf:
            page = pdf.new_page()
            page.insert_textbox(fitz.Rect(40, 40, 560, 200), RULE_TEXT, fontsize=9)
            page.insert_image(fitz.Rect(40, 300, 340, 500), filename=str(picture))
            pdf.save(path)

        def described(profile):
            return any("Dreht das Objekt -> Rotationseinheit" in item["text"] for item in profile["draft"]["global_rules"])
        library = type(w.ACTIVE["documents"])
        with patch.object(library, "ocr_runtime_status", return_value={"available": True, "status": "ok"}), \
                patch.object(library, "_ocr_page_image", return_value=("", "ok")):
            self.f.response_transform = lambda response, prompt, system: (
                response["candidates"][0].update(finishReason="SAFETY") or response if "flow chart" in system else response)
            failed = self.post("/api/codebook/prepare", {"path": str(path)})
            self.assertEqual((failed["status"], failed["unread_pictures"]), ("draft", [{"id": 1, "page": 1}]))
            self.assertFalse(described(failed))
            self.f.response_transform = None
            read = self.post("/api/codebook/prepare", {"path": str(path)})
            self.assertEqual((described(read), read["unread_pictures"]), (True, []))
            before = len(self.f.calls)
            self.assertTrue(described(self.post("/api/codebook/prepare", {"path": str(path)})))
            self.assertEqual(len(self.f.calls) - before, 1)  # the picture is not paid for again
        self.assertIn("rulejob.stage.picture", self.keys(self.task()))

    def test_no_classes_or_no_json_fails_and_saves_nothing(self):
        for text, reason in ((json.dumps({"classes": []}), "no_rules"), ("Sorry, prose.", "invalid_json")):
            with self.subTest(reason=reason):
                def answer(response, prompt, system, text=text):
                    response["candidates"][0]["content"]["parts"][0]["text"] = text
                    return response
                self.f.response_transform = answer
                response = self.client.post("/api/codebook/prepare", json={"path": str(self.f.rules)})
                self.assertEqual(response.status_code, 400, response.text)
                self.assertEqual((self.task()["failure"]["reason"], self.task()["failure"]["stage"]), (reason, "parsing"))
                self.assertEqual(w.load_codebook_profile(), {})
                self.assert_closed()

    def test_class_list_cut_by_the_proxy_is_named(self):
        def cut(_data, _connector, _task, **_options):
            raise w.StructuredCallError("proxy_idle", params={"seconds": 30},
                                        technical="Error: no data for 30 s, closed by the local proxy")
        with patch.object(w, "call_model_text", cut):
            response = self.client.post("/api/codebook/prepare", json={"path": str(self.f.rules)})
        self.assertEqual(response.status_code, 400, response.text)
        self.assertEqual(self.task()["failure"]["reason"], "proxy_idle")
        self.assertIn("no data for 30 seconds", self.english(self.task()["failure"]["message"]))

    def test_passages_lose_nothing_and_stay_few(self):
        text = "\n".join(f"{n}. Regel {n}: " + "Wort " * (n % 40) + "Ende." for n in range(1, 3000))
        passages = workbench_rules.rule_passages(text, False)
        self.assertEqual("\n".join(item["text"] for item in passages), "\n".join(line.rstrip() for line in text.splitlines()))
        self.assertLessEqual(len(passages), workbench_rules.MAX_PASSAGES)
        named = workbench_rules.rule_passages("Greifer: hält. " + "x " * 60 + "\nRoboter: bewegt. " + "x " * 60, False, ["Greifer", "Roboter"])
        self.assertEqual([item["text"].split(":")[0] for item in named], ["Greifer", "Roboter"])
        paged = workbench_rules.rule_passages("--- Seite 1 ---\nA.\n\n--- Seite 2 ---\n\n--- Seite 3 ---\nB.", True)
        self.assertEqual([(item["id"], item["pages"]) for item in paged], [("S1-1", [1]), ("S3-1", [3])])

    # 2b. A class definition is one passage and carries the class name
    NAMES = ["Lineareinheit", "Gantry", "Greifer", "Kombinierte Einheit"]

    def sections(self, text, paged=False, names=None):
        passages = workbench_rules.rule_passages(text, paged, names or self.NAMES)
        lines = [line.rstrip() for line in text.splitlines() if line.strip() and not line.startswith("--- Seite")]
        self.assertEqual([line for item in passages for line in item["text"].splitlines() if line.strip()], lines)
        return [(item.get("class", ""), item["text"]) for item in passages]

    def test_each_class_section_is_a_passage_of_its_own(self):
        text = ("3 Übersicht\nKlasse 1: Lineareinheit\nKlasse 2: Gantry\nKlasse 3: Greifer\nKlasse 4: Kombinierte Einheit\n"
                "4 Entscheidung\nalle Fragen JA → KLASSE 2 Gantry\nmindestens eines NEIN → KLASSE 4 Kombinierte Einheit\n"
                "5  Klassendefinitionen\nDie Tabelle in Abschnitt 4 entscheidet.\n"
                "Klasse 1:  Lineareinheit\tR = 0 · T = 1\nHauptfunktion. Transport in einer Richtung.\n• Führung oder Schlitten\n"
                "Klasse 2:  Gantry\tR = 0 · T ≥ 2 · Gantry-Test bestanden\nHauptfunktion. Arbeitsraum.\n1. Beidseitig geführt\n2. Großer Bauraum\n"
                "Klasse 3:  Greifer\tR = 0 · T = 0\nHauptfunktion. Greifen.\n"
                "Klasse 4:  Kombinierte Einheit T ≥ 1 · R + T ≥ 2 · kein Gantry\nHauptfunktion. Umsetzen.\n"
                "6 Grenzfälle\n6.1 Greifer als Endeffektor\nWird der Greifer bewegt, entscheiden R und T.")
        found = self.sections(text)
        self.assertEqual([name for name, _text in found if name], self.NAMES)
        by_name = dict(found)
        self.assertTrue(by_name["Lineareinheit"].endswith("Schlitten"))
        self.assertTrue(by_name["Gantry"].startswith("Klasse 2:") and by_name["Gantry"].endswith("Großer Bauraum"))
        self.assertTrue(by_name["Kombinierte Einheit"].endswith("Umsetzen."))
        self.assertTrue(found[-1][0] == "" and found[-1][1].startswith("6 Grenzfälle"))

    def test_other_class_headings_and_text_without_headings(self):
        numbered = self.sections("5 Klassen\n5.1 Gantry\nPortal.\n5.1.1 Merkmale\nBrücke.\n5.2 Greifer\nBacken.\n6 Ablauf\nLesen.")
        self.assertEqual([name for name, _text in numbered], ["", "Gantry", "Greifer", ""])
        self.assertIn("Brücke.", numbered[1][1])
        plain = self.sections("Gantry: bewegt in zwei Achsen.\nGreifer: hält ein Objekt.\nImmer zuerst die Stückliste lesen.")
        self.assertEqual([name for name, _text in plain], ["Gantry", "Greifer", ""])
        prose = self.sections("Gantry liegt vor, wenn zwei Achsen da sind.\nKlasse 2 Gantry gilt nur mit Portal.\nGreifer | Backen | R = 0")
        self.assertEqual({name for name, _text in prose}, {""})

    def test_long_class_section_is_cut_and_every_part_is_marked(self):
        points = "\n".join(f"• Merkmal {n} " + "Wort " * 20 for n in range(15))
        found = self.sections(f"--- Seite 1 ---\nKlasse 1:\nGreifer\nHält.\n\n--- Seite 2 ---\n{points}\n2 Ablauf\nLesen.", paged=True)
        self.assertEqual([name for name, _text in found], ["Greifer", "Greifer", "Greifer", ""])
        self.assertTrue(found[0][1].startswith("Klasse 1:\nGreifer"))
        self.assertTrue(found[2][1].startswith("•"))

    def test_class_of_a_passage_survives_editing_and_is_sent_to_the_model(self):
        path = self.f.root / "Klassen.txt"
        path.write_text("1 Klassen\nKlasse 1: Greifer\nHält ein Objekt.\nKlasse 2: Gantry\nPortal mit zwei Achsen.\n2 Ablauf\nLesen.", encoding="utf-8")
        self.classes_answer([{"name": "Greifer", "quote": ""}, {"name": "Gantry", "quote": "Portal mit zwei Achsen."}])
        profile = self.post("/api/codebook/prepare", {"path": str(path)})
        marks = [item.get("class") for item in profile["draft"]["global_rules"]]
        self.assertEqual(marks, [None, "Greifer", "Gantry", None])
        self.assertEqual([item["evidence_blocks"] for item in profile["draft"]["classes"]], [[2], [3]])
        version = self.client.get("/api/codebook").json()["version"]
        edited = self.post("/api/codebook/edit", {"draft": profile["draft"], "confirmed": True, "profile_version": version})
        self.assertEqual([item.get("class") for item in edited["draft"]["global_rules"]], marks)
        self.post("/api/codebook/lock", {})
        self.post("/api/target", {"target": str(self.f.bg_a), "selected_paths": ["facts.txt"]})
        before = len(self.f.calls)
        self.post("/api/chat", {"question": "Classify this Baugruppe"})
        prompt = json.dumps([call["body"] for call in self.f.calls[before:]], ensure_ascii=False).replace("\\", "")
        self.assertIn('"class": "Gantry"', prompt)

    def test_first_rule_model_is_one_the_menu_offers(self):
        def first(*gone):
            menu = [{"group": "g", "label": "G", "models": [model for model in group["models"] if model["id"] not in gone]}
                    for group in w.farm_models.menu()]
            with patch.object(w.farm_models, "menu", return_value=menu):
                return self.client.get("/api/codebook/task").json()["first_model"]
        self.assertEqual(first(), "claude-sonnet-5-5")
        self.assertEqual(first("claude-sonnet-5-5"), "claude-haiku-5-5")
        self.assertEqual(first("claude-sonnet-5-5", "claude-haiku-5-5"), "")  # the page takes the chat model

    # 3. TXT: common encodings, upper-case suffix, local reading only
    def test_txt_rule_files_decode_common_encodings_locally(self):
        cases = [("utf-8", "utf-8", ".txt"), ("utf-8-sig", "utf-8-sig", ".TXT"),
                 ("utf-16", "utf-16", ".txt"), ("cp1252", "cp1252", ".Txt")]
        text = RULE_TEXT + "\n\nGantry: Bewegung über zwei translatorische Achsen.\n\n" + "Grenzfall: " + "Prüfung " * 40
        for encoding, expected, suffix in cases:
            with self.subTest(encoding=encoding):
                path = self.f.root / f"Regeln {encoding}{suffix}"
                path.write_bytes((text + encoding).encode(encoding))  # another text each time: no saved class list
                before = len(self.f.calls)
                profile = self.post("/api/codebook/prepare", {"path": str(path)})
                self.assertEqual((profile["status"], profile["source_type"], profile["source_encoding"]), ("draft", "txt", expected))
                self.assertEqual(profile["ocr_runtime"]["status"], "not applicable to TXT")
                calls = self.f.calls[before:]
                prompts = json.dumps([call["body"] for call in calls], ensure_ascii=False)
                self.assertIn("Größe, Übersetzung", prompts)  # decoded, not mojibake
                self.assertNotIn("inline_data", prompts)  # no page images for TXT
                task = self.task()
                self.assertEqual(task["result"]["encoding"], expected)
                self.assertIn("rulejob.stage.extracting_txt", self.keys(task))
                self.assertIn("rulejob.stage.classes", self.keys(task))
                self.assertEqual(profile["draft"]["global_rules"][0]["text"].splitlines()[0], RULE_TEXT)

    def test_txt_empty_binary_and_unknown_encoding_fail_clearly_without_model_calls(self):
        cases = {"empty": (b"", "empty_file"), "blank": (b"\r\n  \n", "empty_file"),
                 "binary": (b"\x00\x01\x02 PK\x03\x04" * 80, "binary"),
                 "unknown": (b"\x81\x8d\x8f\x90\x9d rules " * 30, "encoding")}
        for name, (raw, reason) in cases.items():
            with self.subTest(case=name):
                path = self.f.root / f"rules {name}.txt"
                path.write_bytes(raw)
                before = len(self.f.calls)
                response = self.client.post("/api/codebook/prepare", json={"path": str(path)})
                self.assertEqual(response.status_code, 400, response.text)
                failure = response.json()["failure"]
                self.assertEqual((failure["reason"], failure["stage"]), (reason, "extracting"))
                self.assertEqual(len(self.f.calls), before)
                self.assertEqual(w.load_codebook_profile(), {})
                self.assertNotRegex(self.english(failure["message"]), r"[一-鿿]|\{\w+\}")
                self.assert_closed()

    def test_file_type_whitelist_is_case_insensitive(self):
        for name in ["rules.rtf", "rules.doc", "rules"]:
            path = self.f.root / name
            path.write_text("x", encoding="utf-8")
            response = self.client.post("/api/codebook/prepare", json={"path": str(path)})
            self.assertEqual(response.status_code, 400)
            self.assertEqual(response.json()["message_key"], "error.rules_format")
        upper = self.f.root / "RULES.DOCX"
        upper.write_bytes(self.f.rules.read_bytes())
        self.assertEqual(self.post("/api/codebook/prepare", {"path": str(upper)})["source_type"], "docx")

    def test_connection_setup_timeout_is_reported_as_unsent_and_retryable(self):
        reason, _params = w.classify_model_failure(
            "Error after 3 attempts: ConnectTimeout (connection or proxy tunnel setup took longer than 15 s).")
        self.assertEqual(reason, "connect_timeout")
        full, short = w.CodebookPrepareError("connect_timeout", "merging").messages()
        self.assertIn("the request was not sent and costs nothing", str(localize_message(full, "en")))
        self.assertIn("WORKBENCH_CONNECT_TIMEOUT_SECONDS", str(localize_message(full, "de")))
        self.assertEqual(str(localize_message(short, "zh")), "检查规则：连接超时（网络或代理）")
        # A genuine read timeout still means "maybe generating": not this reason.
        self.assertEqual(w.classify_model_failure("Error: no complete response within 300 s (ReadTimeout)")[0], "timeout")

    def test_proxy_interruption_is_reported_as_such(self):
        reason, _params = w.classify_model_failure("Error after 3 attempts: ProxyError")
        self.assertEqual(reason, "proxy")
        full, short = w.CodebookPrepareError("proxy", "merging").messages()
        self.assertIn("network proxy interrupted", str(localize_message(full, "en")))
        self.assertEqual(str(localize_message(short, "zh")), "检查规则：被网络代理中断")

    def txt_rules(self):
        path = self.f.root / "Regeln Leiter.txt"
        blocks = [RULE_TEXT] + [f"Grenzfall {n}: " + "Die Größe ist kein Kriterium. " * 12 for n in range(1, 4)]
        path.write_text("\n\n".join(blocks), encoding="utf-8")
        return path

    # 5. A failed new preparation keeps the previously locked rules usable
    def test_failed_new_rules_keep_old_locked_rules_in_effect(self):
        self.post("/api/codebook/prepare", {"path": str(self.f.rules)})
        locked = self.post("/api/codebook/lock", {})
        path = make_pdf(self.f.root / "Neue Regeln.pdf", [RULE_TEXT, "Gantry.", long_page("Seite drei")])
        self.f.response_transform = lambda response, prompt, system: (
            response["candidates"][0].update(finishReason="MAX_TOKENS") or response
            if "list the classes" in system else response)
        response = self.client.post("/api/codebook/prepare", json={"path": str(path), "model": CLAUDE})
        self.assertEqual(response.status_code, 400)
        self.f.response_transform = None
        task = self.task()
        self.assertEqual(task["state"], "failed")
        self.assertEqual(task["previous_profile"]["status"], "locked")
        self.assertEqual(task["previous_profile"]["source_name"], self.f.rules.name)
        current = self.client.get("/api/codebook").json()
        self.assertEqual((current["status"], current["version"], current["source_path"]),
                         ("locked", locked["version"], str(self.f.rules)))
        self.post("/api/target", {"target": str(self.f.bg_a), "selected_paths": ["facts.txt"]})
        result = self.post("/api/chat", {"question": "Classify this Baugruppe"})
        self.assertEqual(result["classification"]["label"], "Rotationseinheit")

    # 6. Network, timeout, invalid JSON and cancellation all close the job
    def test_network_failure_closes_job(self):
        with patch.dict(os.environ, {"BOSCH_FARM_BASE_URL": "http://127.0.0.1:9/api", "WORKBENCH_MAX_ATTEMPTS": "1",
                                     "WORKBENCH_RETRY_BACKOFF_SECONDS": "0"}):
            response = self.client.post("/api/codebook/prepare", json={"path": str(self.f.rules)})
        self.assertEqual(response.status_code, 400, response.text)
        failure = self.task()["failure"]
        self.assertEqual((failure["reason"], failure["unit"]), ("network", None))
        self.assertIn("Bosch Farm could not be reached", self.english(failure["message"]))
        self.assert_closed()
        self.assertEqual(self.post("/api/codebook/prepare", {"path": str(self.f.rules)})["status"], "draft")

    def test_model_timeout_closes_job(self):
        def slow(response, prompt, system):
            time.sleep(.6)
            return response
        self.f.response_transform = slow
        with patch.dict(os.environ, {"WORKBENCH_RESPONSE_TIMEOUT_SECONDS": ".2", "WORKBENCH_RETRY_BACKOFF_SECONDS": "0"}):
            response = self.client.post("/api/codebook/prepare", json={"path": str(self.f.rules)})
        self.assertEqual(response.status_code, 400, response.text)
        self.assertEqual(self.task()["failure"]["reason"], "timeout")
        self.assertEqual(w.load_codebook_profile(), {})
        time.sleep(.7)
        self.assert_closed()

    def test_user_cancel_of_background_job_is_recorded_and_saves_nothing(self):
        from docx import Document
        document = Document()
        for index in range(12):
            document.add_paragraph(f"Regelabschnitt {index}: " + "Detail " * 520)
        path = self.f.root / "Abbruch.docx"
        document.save(path)
        gate = threading.Event()
        self.addCleanup(gate.set)

        def slow(response, prompt, system):
            gate.wait(1)
            return response
        self.f.response_transform = slow
        request_id = "d" * 32
        started = self.client.post("/api/codebook/prepare", json={"path": str(path), "request_id": request_id, "background": True})
        self.assertEqual(started.status_code, 202)
        busy = self.client.post("/api/codebook/prepare", json={"path": str(self.f.rules), "background": True})
        self.assertEqual(busy.status_code, 409)  # no second job while one runs
        self.assertEqual(self.client.delete("/api/codebook").status_code, 409)  # no file change meanwhile
        deadline = time.monotonic() + 5
        while not self.f.calls and time.monotonic() < deadline:
            time.sleep(.02)
        self.assertTrue(self.post("/api/operation/cancel", {"request_id": request_id})["cancelled"])
        task = self.wait_task()
        self.assertEqual((task["state"], task["failure"]["reason"]), ("cancelled", "cancelled"))
        self.assertEqual(w.load_codebook_profile(), {})
        self.assertEqual(len(self.f.calls), 1)
        self.assert_closed()
        self.f.response_transform = None
        self.assertEqual(self.post("/api/codebook/prepare", {"path": str(self.f.rules)})["status"], "draft")

    def test_interrupted_running_record_is_closed_after_restart(self):
        record = {"task_id": "x", "state": "running", "stage": "parsing", "source": {"name": "a.pdf"}, "log": [],
                  "updated_at": "2026-10-25T10:00:00+01:00"}
        w.write_json_atomically(w.codebook_job_path(), record)
        task = self.task()
        self.assertEqual((task["state"], task["failure"]["reason"]), ("failed", "interrupted"))
        self.assertEqual(json.loads(w.codebook_job_path().read_text(encoding="utf-8"))["state"], "failed")

    def test_invalid_model_is_rejected_before_any_job(self):
        for model in ["not a model", "unknown-family-1", "claude?x"]:
            response = self.client.post("/api/codebook/prepare", json={"path": str(self.f.rules), "model": model,
                                                                       "background": True})
            self.assertEqual(response.status_code, 400, response.text)
            self.assertEqual(response.json()["message_key"], "rulejob.model_invalid")
        self.assertIsNone(self.task())
        self.assertEqual(self.f.calls, [])
        self.assert_closed()

    # 10. Every new message is complete in all three languages
    def test_every_failure_message_is_complete_in_three_languages(self):
        messages = runtime_messages()
        for reason in sorted(workbench_rules.CODEBOOK_FAILURE_REASONS):
            for unit in [None, {"kind": "page", "number": 3}, {"kind": "blocks", "first": 4, "last": 6}]:
                error = w.CodebookPrepareError(reason, "parsing", unit=unit, attempts=4,
                                               params={"status": "503", "seconds": 30, "detail": UIMessage("rules.classes_empty")})
                for message in error.messages():
                    for language in ["zh", "en", "de"]:
                        text = str(localize_message(message, language))
                        self.assertNotRegex(text, r"\{\w+\}", (reason, language, text))
                        if language != "zh":
                            self.assertNotRegex(text, r"[一-鿿]", (reason, language, text))
        for key in messages["zh"]:
            if key.startswith(("rulejob.", "answer.", "confirm.")):
                self.assertTrue(all(messages[language][key].strip() for language in ["en", "de"]), key)

    def test_frontend_has_no_native_model_prompt_or_dead_mode_dropdown(self):
        source = w.HTML
        prepare = source[source.index("async function prepareCodebook()"):source.index("function retryCodebookPreparation()")]
        self.assertNotIn("prompt(", prepare)
        self.assertNotIn("alert(", prepare)
        for name in ["lockCodebook", "removeCodebook"]:
            body = source[source.index(f"async function {name}("):]
            body = body[:body.index("\n")]
            self.assertNotIn("confirm(t(", body.replace("appConfirm(t(", ""))
        # No answer-mode switch any more; the composer offers a question-scope bar.
        self.assertNotIn("answermode", source)
        self.assertIn("bar.id='scopebar'", source)
        self.assertNotRegex(source, r"rulews\.model_prompt")



class FinishedJobWhileFileLags(unittest.TestCase):
    """publish() updates the in-memory record before it writes the file."""

    def test_a_finished_job_is_not_read_as_interrupted_in_that_moment(self):
        with tempfile.TemporaryDirectory() as folder, \
                patch.object(w, "app_state_home", return_value=Path(folder)):
            running = {"task_id": "t1", "state": "running", "stage": "saving", "updated_at": "x", "log": []}
            w.write_json_atomically(w.codebook_job_path(), w.state_files.encode(w.state_files.CODEBOOK_JOB, running))
            before = w.codebook_job_path().read_bytes()
            finished = dict(running, state="succeeded", finished_at="y")
            self.assertFalse(w.MODEL_WORK_IN_PROGRESS.is_set())
            with w.CODEBOOK_JOB_GUARD:
                saved = dict(w.CODEBOOK_JOB)
                w.CODEBOOK_JOB.clear()
                w.CODEBOOK_JOB.update(home=str(Path(folder)), record=finished)
            try:
                self.assertEqual(w.load_codebook_job()["state"], "succeeded")
                self.assertEqual(w.codebook_job_path().read_bytes(), before)  # not rewritten as interrupted
            finally:
                with w.CODEBOOK_JOB_GUARD:
                    w.CODEBOOK_JOB.clear()
                    w.CODEBOOK_JOB.update(saved)
            # After a restart (no record in memory) a running file still means interrupted.
            self.assertEqual(w.load_codebook_job()["failure"]["reason"], "interrupted")

if __name__ == "__main__":
    unittest.main(verbosity=2)
