"""Vectors beside BM25: merging, storage, failures, and that BM25 alone stays exactly as it was."""
import json
import shutil
import sys
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))
import chat_workbench as w  # noqa: E402
import vector_search as v  # noqa: E402
from fixture_support import FixtureEnvironment, fixture_vector  # noqa: E402
from local_document_library import LocalDocumentLibrary  # noqa: E402


class FakeFarm(v.FarmEmbedder):
    """Counts requests; answers from the words of the text."""

    def __init__(self, model=v.MODELS[0], refuse_pictures=0, refuse_texts=0, gate=None):
        super().__init__("k" * 12, "http://farm", model)
        self.sent, self.refuse_pictures, self.refuse_texts, self.gate = [], refuse_pictures, refuse_texts, gate

    def _post(self, method, payload, timeout, attempts):
        if self.gate:
            self.gate.wait(10)
        self.sent.append(payload)
        parts = payload.get("content", {}).get("parts") or [{"text": payload["instances"][0]["content"]}]
        status = self.refuse_pictures if any("inlineData" in part for part in parts) else self.refuse_texts
        if status:
            raise v.EmbeddingError(status)
        values = fixture_vector(parts[0]["text"] + " x")
        return {"embedding": {"values": values}, "predictions": [{"embeddings": {"values": values}}]}


class Base(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        self.library = LocalDocumentLibrary(self.root / "documents.json")

    def add(self, *texts, name="a"):
        self.library.data["documents"].append({
            "id": name, "name": f"{name}.txt", "sha256": name * 64, "label_version": 3,
            "chunks": [{"label": f"{name}.txt - {n}", "text": text} for n, text in enumerate(texts)]})
        return name

    def index(self, embedder, ids=("a",)):
        index = v.VectorIndex(lambda key, base: embedder)
        self.addCleanup(index.stop)
        self.prepare(index, ids)
        return index

    def prepare(self, index, ids=("a",), **options):
        index.prepare(self.library, ids, self.root / "vectors", "key", "http://farm", **options)
        index.wait()


FILLER = [f"Abschnitt {number} beschreibt Rahmen und Gestell" for number in range(8)]


class Ranking(unittest.TestCase):
    def test_an_excerpt_found_by_both_rankings_wins(self):
        scores = v.fuse([3.0, 2.0, 0.0], [None, 0.4, 0.9], [False] * 3)
        self.assertEqual(max(range(3), key=scores.__getitem__), 1)
        self.assertGreater(scores[0], 0)

    def test_an_exact_part_number_stays_first(self):
        texts = ["Pos. 7 | 8MR-2211.04 | Drehmodul", "Pos. 8 | 8MR-2211.05 | Drehmodul"]
        numbers = v.pinned_numbers("Was ist 8MR-2211.04?")
        pinned = [v.has_number(text, numbers) for text in texts]
        self.assertEqual(pinned, [True, False])
        scores = v.fuse([1.0, 2.0], [0.1, 0.9], pinned)
        self.assertGreater(scores[0], scores[1])

    def test_ordinary_numbers_are_not_part_numbers(self):
        self.assertEqual(v.pinned_numbers("Sind 6 bar und 2000 mm zulässig?"), set())
        self.assertEqual(v.pinned_numbers("Was ist 0842900300?"), {"0842900300"})

    def test_vectors_are_shortened_and_normalized(self):
        vector = v.normalized([2.0] * 3072)
        self.assertEqual(vector.shape, (v.DIMENSIONS,))
        self.assertAlmostEqual(float(np.linalg.norm(vector)), 1.0, places=5)
        for wrong in ([], [0.0] * 3072, [float("nan")] * 3072, [1.0] * 10):
            with self.assertRaises(v.EmbeddingError):
                v.normalized(wrong)


class Preparing(Base):
    def test_finds_other_words_and_keeps_bm25_unchanged(self):
        self.add(*FILLER, "Abdichtung am Kolben erneuern")
        question = "Welche Manschette?"
        alone = self.library.search(question)
        self.assertNotIn("Abdichtung", " ".join(item["text"] for item in alone[:3]))
        similarity, reason = self.index(FakeFarm()).similarity(question, self.library, ["a"])
        self.assertEqual(reason, "")
        self.assertIn("Abdichtung", self.library.search(question, similarity=similarity)[0]["text"])
        self.assertEqual(self.library.search(question), alone)
        self.assertEqual(self.library.search(question, similarity=None), alone)

    def test_a_file_is_sent_once(self):
        self.add(*FILLER)
        first = FakeFarm()
        self.assertEqual(self.index(first).status()["state"], "ready")
        self.assertEqual(len(first.sent), 8)
        second = FakeFarm()
        self.assertEqual(self.index(second).status()["state"], "ready")
        self.assertEqual(second.sent, [])

    def test_changed_content_is_sent_again(self):
        self.add(*FILLER)
        self.index(FakeFarm())
        self.library.data["documents"][0]["sha256"] = "b" * 64
        farm = FakeFarm()
        self.index(farm)
        self.assertEqual(len(farm.sent), 8)

    def test_a_damaged_vector_file_is_created_again(self):
        self.add(*FILLER)
        self.index(FakeFarm())
        path, = (self.root / "vectors").glob("*.npz")
        path.write_bytes(b"broken")
        farm = FakeFarm()
        self.assertEqual(self.index(farm).status()["state"], "ready")
        self.assertEqual(len(farm.sent), 8)

    def test_little_material_is_not_sent(self):
        self.add("Greifer", "Achse")
        farm = FakeFarm()
        index = self.index(farm)
        self.assertEqual((index.status()["state"], farm.sent), ("not_needed", []))
        self.assertEqual(index.similarity("Greifer", self.library, ["a"]), (None, ""))
        self.prepare(index, ())
        self.assertEqual(index.status()["state"], "no_material")

    def test_while_preparing_bm25_works_alone_and_progress_is_kept(self):
        self.add(*FILLER)
        gate = threading.Event()
        index = v.VectorIndex(lambda key, base: FakeFarm(gate=gate))
        index.prepare(self.library, ["a"], self.root / "vectors", "key", "http://farm")
        self.assertEqual(index.similarity("Greifer", self.library, ["a"]), (None, "preparing"))
        index.stop()
        gate.set()
        index.wait()
        self.assertEqual(index.status()["state"], "off")

    def test_a_refusing_farm_is_not_asked_again_by_questions(self):
        self.add(*FILLER)
        farm = FakeFarm(refuse_texts=403)
        index = self.index(farm)
        self.assertEqual((index.status()["state"], index.status()["error_status"]), ("failed", 403))
        self.assertEqual(index.similarity("Greifer", self.library, ["a"]), (None, "failed"))
        sent = len(farm.sent)
        self.prepare(index)
        self.assertEqual(len(farm.sent), sent)
        farm.refuse_texts = 0
        self.prepare(index, retry=True)
        self.assertEqual(index.status()["state"], "ready")

    def test_an_old_run_does_not_remove_newer_vectors(self):
        self.add(*FILLER)
        document = self.library.list()[0]
        store = v.VectorStore(self.root / "vectors")
        one = v.normalized([1.0] * 768)
        store.save(document, "m", {(0, "text"): one, (1, "text"): one})
        store.save(document, "m", {(2, "text"): one})
        self.assertEqual(sorted(v.VectorStore(self.root / "vectors").load(document, "m")), [(n, "text") for n in range(3)])


class Pictures(Base):
    def setUp(self):
        super().setUp()
        import fitz
        path = self.root / "Zeichnung 1.pdf"
        with fitz.open() as document:
            for number in range(8):
                page = document.new_page()
                page.draw_rect(fitz.Rect(50, 50, 300, 300))
                if number:
                    page.insert_textbox(fitz.Rect(50, 320, 550, 800), f"Seite {number} " + "Beschreibung der Baugruppe " * 20)
            document.save(path)
        self.document = self.library.add(str(path))

    def test_a_page_without_text_is_compared_as_picture_and_title_block(self):
        kinds = [kind for index, kind in v.plan(self.document, True) if index == 0]
        self.assertEqual(kinds, ["picture", "title_block"])
        self.assertEqual({kind for index, kind in v.plan(self.document, True) if index}, {"text"})
        farm = FakeFarm()
        index = self.index(farm, [self.document["id"]])
        self.assertEqual((index.status()["state"], index.status()["failed"]), ("ready", 0))
        self.assertEqual(sum(len(item["content"]["parts"]) == 2 for item in farm.sent), 2)

    def test_when_pictures_are_refused_texts_still_work(self):
        index = self.index(FakeFarm(refuse_pictures=403), [self.document["id"]])
        self.assertEqual((index.status()["state"], index.status()["failed"]), ("ready", 2))
        similarity, reason = index.similarity("Baugruppe", self.library, [self.document["id"]])
        self.assertEqual((len(similarity), reason), (7, ""))

    def test_the_text_model_gets_no_pictures(self):
        farm = FakeFarm("gemini-embedding-001")
        index = self.index(farm, [self.document["id"]])
        self.assertEqual((index.status()["failed"], len(farm.sent)), (0, 7))


class Requests(unittest.TestCase):
    """Real HTTP requests to the mock Farm."""

    def setUp(self):
        self.f = FixtureEnvironment().__enter__()
        self.addCleanup(self.f.__exit__, None, None, None)
        self.base = "http://127.0.0.1:%d/api" % self.f.server.server_address[1]
        self.key = "SECRET-FARM-KEY-123"

    def test_request_shape_and_no_key_in_the_text(self):
        embedder = v.available_embedder(self.key, self.base)
        embedder.question(f"Druck? {self.key}")
        call = self.f.calls[-1]
        self.assertTrue(call["path"].endswith("/google/v1/publishers/google/models/gemini-embedding-2:embedContent"))
        self.assertEqual(call["body"]["embedContentConfig"], {"outputDimensionality": 768})
        self.assertTrue(call["body"]["content"]["parts"][0]["text"].startswith("task: search result | query: Druck?"))
        self.assertNotIn(self.key, json.dumps(self.f.calls))
        self.assertEqual(embedder.tokens, 14)

    def test_the_second_model_is_used_when_the_first_is_not_offered(self):
        answer = self.f.answer_embedding
        def only_text_model(handler, body):
            self.f.embedding_status = 404 if "embedding-2" in handler.path else 200
            answer(handler, body)
        with patch.object(self.f, "answer_embedding", only_text_model):
            embedder = v.available_embedder(self.key, self.base)
        self.assertEqual(embedder.model, "gemini-embedding-001")
        self.assertEqual(self.f.calls[-1]["body"]["instances"][0]["task_type"], "RETRIEVAL_DOCUMENT")

    def test_no_model_offered(self):
        self.f.embedding_status = 403
        with self.assertRaises(v.EmbeddingError) as caught:
            v.available_embedder(self.key, self.base)
        self.assertEqual(caught.exception.status, 403)

    def test_check_by_hand_never_prints_the_key(self):
        with patch("builtins.print") as shown:
            self.assertEqual(v.check(self.key, self.base), 0)
        text = " ".join(str(call.args) for call in shown.call_args_list)
        self.assertIn("can be used", text)
        self.assertNotIn(self.key, text)


class Program(unittest.TestCase):
    """The switch, the notices under an answer and the default, through the real endpoints."""

    def setUp(self):
        self.f = FixtureEnvironment().__enter__()
        self.addCleanup(self.f.__exit__, None, None, None)
        from fastapi.testclient import TestClient
        self.client = TestClient(w.app, base_url="http://127.0.0.1")
        text = "\n\n".join(f"Abschnitt {n} " + "Rahmen und Gestell " * 170 for n in range(8))
        (self.f.bg_a / "lang.txt").write_text(text + "\n\nAbdichtung am Kolben erneuern", encoding="utf-8")
        self.post("/api/setup", {"workspace": str(self.f.workspace), "session": "s", "model": "gemini-2.5-pro",
                                 "language": "de"})
        self.post("/api/target", {"target": str(self.f.bg_a), "selected_paths": ["lang.txt"]})

    def post(self, url, body):
        response = self.client.post(url, json=body)
        self.assertEqual(response.status_code, 200, response.text)
        return response.json()

    def ask(self, question):
        answer = self.post("/api/chat", {"question": question})
        return [item.get("message_key") for item in answer.get("notice_messages", [])], answer

    def embeddings(self):
        return [call for call in self.f.calls if call["path"].endswith(":embedContent")]

    def test_bm25_is_the_default_and_sends_nothing(self):
        self.assertEqual(self.client.get("/api/retrieval").json()["mode"], "bm25")
        self.ask("Welche Manschette?")
        self.assertEqual(self.embeddings(), [])

    def test_switch_on_ask_and_switch_off(self):
        self.assertEqual(self.post("/api/retrieval", {"mode": "hybrid"})["state"], "preparing")
        w.VECTORS.wait()
        self.assertEqual(self.client.get("/api/retrieval").json()["state"], "ready")
        keys, _answer = self.ask("Welche Manschette?")
        self.assertFalse([key for key in keys if key and key.startswith("notice.vectors")])
        self.assertIn("Welche Manschette?", json.dumps(self.embeddings()[-1]["body"], ensure_ascii=False))
        prompts = [json.dumps(call["body"], ensure_ascii=False) for call in self.f.calls if call not in self.embeddings()]
        self.assertIn("Abdichtung am Kolben", prompts[-1])
        # The choice survives a language change and a restart.
        self.post("/api/language", {"language": "en"})
        self.assertEqual(w.load_workbench_settings()["retrieval"], "hybrid")
        self.assertEqual(self.post("/api/retrieval", {"mode": "bm25"})["state"], "off")
        sent = len(self.embeddings())
        self.ask("Welche Manschette?")
        self.assertEqual(len(self.embeddings()), sent)

    def test_the_question_is_answered_when_the_farm_refuses_vectors(self):
        self.f.embedding_status = 403
        self.post("/api/retrieval", {"mode": "hybrid"})
        w.VECTORS.wait()
        status = self.client.get("/api/retrieval").json()
        self.assertEqual((status["state"], status["error_status"]), ("failed", 403))
        keys, answer = self.ask("Welche Manschette?")
        self.assertIn("notice.vectors_failed", keys)
        self.assertTrue(answer["answer"])

    def test_a_question_while_preparing_says_so(self):
        self.f.embedding_gate = threading.Event()
        self.addCleanup(self.f.embedding_gate.set)
        self.post("/api/retrieval", {"mode": "hybrid"})
        keys, _answer = self.ask("Welche Manschette?")
        self.assertIn("notice.vectors_preparing", keys)

    def test_an_unknown_mode_is_refused(self):
        self.assertEqual(self.client.post("/api/retrieval", json={"mode": "x"}).status_code, 400)


if __name__ == "__main__":
    unittest.main()
