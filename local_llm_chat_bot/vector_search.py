"""Second search for the chat: compares meanings (embedding vectors), merged with BM25 by rank.

Optional; the switch is "Search method" in the materials panel and BM25 alone is the default.

- Vectors come from an embedding model on Bosch Farm (MODELS, the first one that answers).
  gemini-embedding-2 also reads pictures, so drawing pages with hardly any text can be found.
- They are stored in ``AI_Bot_State/vectors``, one small file per material content.  A file is
  sent once; an interrupted run goes on where it stopped.
- The search multiplies numpy arrays.  A few thousand excerpts need no vector database.
- Whatever fails here, the question is still answered with BM25 alone.

Check the Farm access by hand:  python vector_search.py
"""
from __future__ import annotations

import base64
import hashlib
import json
import logging
import os
import tempfile
import threading
import time
from collections import deque
from concurrent.futures import FIRST_COMPLETED, Future, ThreadPoolExecutor, wait
from pathlib import Path
from typing import Any, Callable, Iterable, Sequence

import numpy as np
import requests

import lexical_search
import llm_connector_with_prompt_caching as farm
from release_safety import redact_secrets

MODELS = ("gemini-embedding-2", "gemini-embedding-001")
PICTURE_MODELS = frozenset({"gemini-embedding-2"})
DIMENSIONS = 768
FORMAT = 1                 # part of the file name: raise it when texts or pictures are prepared differently
MAX_TEXT_CHARS = 6000      # the models silently cut longer texts (2,048 tokens for gemini-embedding-001)
FEW_CHARS = 260            # a PDF page with less text than this is also compared as a picture
TITLE_BLOCK_CHARS = 260    # and gets its title block as a second picture when it is a technical drawing
PARALLEL_REQUESTS = 4
SAVE_EVERY = 60            # vectors between two saves of an unfinished file
FAILURES_IN_A_ROW = 5      # then the Farm is not usable now: stop instead of trying every excerpt
ALWAYS_SENT = 6            # so few excerpts all reach the model anyway

RRF_K = 60                 # Cormack et al. 2009
CANDIDATES = 50            # places of each ranking that count
MAX_PINNED = 3             # excerpts with the exact part number of the question go first

RETRY_STATUS = {429, 500, 502, 503, 504}
NO_ACCESS = {400, 401, 403, 404, 405, 501}  # this model or method is not offered; asking again does not help


class EmbeddingError(RuntimeError):
    """``status``: the HTTP status, or 0 when there was no usable answer."""

    def __init__(self, status: int, detail: str = ""):
        super().__init__(f"HTTP {status}" if status else detail or "no answer")
        self.status = status


# ---- ranking ----

def pinned_numbers(question: str) -> set[str]:
    """Part and type numbers in the question: joined ones ("8MR-2211.04") and long plain ones."""
    return {word for word in lexical_search.words(question)
            if any(char.isdigit() for char in word)
            and (any(char in ".-/" for char in word) or sum(char.isdigit() for char in word) >= 5)}


def has_number(text: str, numbers: set[str]) -> bool:
    return bool(numbers) and not numbers.isdisjoint(lexical_search.words(text))


def fuse(lexical: Sequence[float], similarity: Sequence[float | None], pinned: Sequence[bool]) -> list[float]:
    """One score per excerpt from both rankings (reciprocal rank fusion); 0.0 = in neither.

    Only places count, so BM25 points and cosine values need no common scale.  An excerpt
    without a vector (None) is ranked by BM25 alone.
    """
    scores = [0.0] * len(lexical)
    by_words = sorted((i for i, value in enumerate(lexical) if value > 0), key=lambda i: -lexical[i])
    by_meaning = sorted((i for i, value in enumerate(similarity) if value is not None),
                        key=lambda i: -(similarity[i] or 0.0))
    for ranking in (by_words, by_meaning):
        for place, index in enumerate(ranking[:CANDIDATES], start=1):
            scores[index] += 1 / (RRF_K + place)
    for index in [i for i in by_words if pinned[i]][:MAX_PINNED]:
        scores[index] += 1.0
    return scores


# ---- Bosch Farm ----

def normalized(values: Iterable[float]) -> np.ndarray:
    """The first DIMENSIONS values with length 1 (these models allow shortening)."""
    vector = np.asarray(list(values), dtype=np.float32)[:DIMENSIONS]
    length = float(np.linalg.norm(vector)) if vector.size else 0.0
    if vector.size < DIMENSIONS or not np.isfinite(length) or length == 0:
        raise EmbeddingError(0, "unexpected vector in the answer")
    return vector / length


class FarmEmbedder:
    """One embedding model on Bosch Farm.  Safe to use from several threads."""

    def __init__(self, key: str, base_url: str, model: str = MODELS[0]):
        self.key, self.base_url, self.model = key, base_url.rstrip("/"), model
        self.tokens = 0

    @property
    def pictures(self) -> bool:
        return self.model in PICTURE_MODELS

    def question(self, text: str, timeout: tuple[float, float] = (5, 10)) -> np.ndarray:
        return self._text(f"task: search result | query: {text}", text, "RETRIEVAL_QUERY", "", timeout, attempts=1)

    def passage(self, title: str, text: str) -> np.ndarray:
        return self._text(f"title: {title} | text: {text}", text, "RETRIEVAL_DOCUMENT", title, (15, 60), attempts=3)

    def picture(self, title: str, path: Path) -> np.ndarray:
        kind = "image/png" if path.suffix.lower() == ".png" else "image/jpeg"
        data = base64.b64encode(path.read_bytes()).decode("ascii")
        return self._parts([{"text": f"title: {title}"}, {"inlineData": {"mimeType": kind, "data": data}}], (15, 60), 3)

    def _text(self, with_task: str, plain: str, task: str, title: str, timeout, attempts: int) -> np.ndarray:
        # Defense in depth, as for every model call: the Farm key never leaves inside a text.
        with_task, plain = (str(redact_secrets(value, self.key))[:MAX_TEXT_CHARS] for value in (with_task, plain))
        if self.pictures:  # gemini-embedding-2 takes the task as words, not as a field
            return self._parts([{"text": with_task}], timeout, attempts)
        instance = {"content": plain, "task_type": task, **({"title": title} if title else {})}
        reply = self._post("predict", {"instances": [instance], "parameters": {"outputDimensionality": DIMENSIONS}},
                           timeout, attempts)
        return self._vector(lambda: reply["predictions"][0]["embeddings"]["values"])

    def _parts(self, parts: list[dict], timeout, attempts: int) -> np.ndarray:
        payload: dict[str, Any] = {"content": {"role": "user", "parts": parts}}
        try:
            reply = self._post("embedContent", {**payload, "embedContentConfig": {"outputDimensionality": DIMENSIONS}},
                               timeout, attempts)
        except EmbeddingError as error:
            if error.status != 400:
                raise
            # An older API version does not know the config object; the vector is shortened here instead.
            reply = self._post("embedContent", payload, timeout, attempts)
        return self._vector(lambda: reply["embedding"]["values"])

    @staticmethod
    def _vector(read: Callable[[], Any]) -> np.ndarray:
        try:
            return normalized(read())
        except (KeyError, IndexError, TypeError, ValueError):
            raise EmbeddingError(0, "no vector in the answer") from None

    def _post(self, method: str, payload: dict, timeout: tuple[float, float], attempts: int) -> dict:
        url = f"{self.base_url}/google/v1/publishers/google/models/{self.model}:{method}"
        headers = {"genaiplatform-farm-subscription-key": self.key, "Content-Type": "application/json"}
        switched, attempt = False, 0
        while True:
            attempt += 1
            status, detail = 0, ""
            try:
                response = requests.post(url, headers=headers, data=json.dumps(payload), timeout=timeout,
                                         proxies=farm.requests_proxies())
                status = response.status_code
                if response.ok:
                    reply = response.json()
                    if not isinstance(reply, dict):
                        raise ValueError("not an object")
                    self._count(reply)
                    return reply
                detail = str(redact_secrets(response.text[:300], self.key))
            except requests.RequestException as error:
                detail = type(error).__name__
                if not switched and farm.switch_to_local_proxy(error):
                    switched, attempt = True, attempt - 1
                    continue
            except ValueError:
                status, detail = 0, "unreadable answer"
            if status == 407 and not switched and farm.switch_to_local_proxy(RuntimeError("HTTP 407")):
                switched, attempt = True, attempt - 1
                continue
            if attempt < attempts and (status == 0 or status in RETRY_STATUS):
                time.sleep(2 ** (attempt - 1))
                continue
            logging.warning("Farm %s %s: %s %s", self.model, method, f"HTTP {status}" if status else "no answer", detail)
            raise EmbeddingError(status, detail)

    def _count(self, reply: dict) -> None:
        usage = reply.get("usageMetadata")
        if isinstance(usage, dict):
            count = usage.get("promptTokenCount") or usage.get("totalTokenCount") or 0
            self.tokens += count if isinstance(count, int) else 0


def available_embedder(key: str, base_url: str, make: Callable[..., FarmEmbedder] = FarmEmbedder) -> FarmEmbedder:
    """The first model of MODELS that answers on this Farm."""
    refused: EmbeddingError | None = None
    for model in MODELS:
        embedder = make(key, base_url, model)
        try:
            embedder.passage("test", "Greifer")
            return embedder
        except EmbeddingError as error:
            if error.status not in NO_ACCESS:
                raise  # network or overload: says nothing about this model
            refused = refused or error
    raise refused or EmbeddingError(0)


# ---- what is compared ----

def plan(document: dict, pictures: bool) -> list[tuple[int, str]]:
    """The vectors one material needs: (excerpt number, "text" / "picture" / "title_block")."""
    out: list[tuple[int, str]] = []
    pages = {item.get("page"): item for item in document.get("page_inventory") or [] if isinstance(item, dict)}
    seen = set()
    for index, chunk in enumerate(document.get("chunks", [])):
        visual = chunk.get("visual") or {}
        kind = visual.get("kind")
        if kind in {"image", "dfc_structure_screenshot"}:
            out.append((index, "picture" if pictures else "text"))
            continue
        page = visual.get("page")
        letters = pages.get(page, {}).get("native_chars", FEW_CHARS)
        if kind != "pdf_page" or letters > 0:
            out.append((index, "text"))
        if pictures and kind == "pdf_page" and page not in seen and letters < FEW_CHARS:
            seen.add(page)
            out.append((index, "picture"))
            if document.get("material_role") == "technical_drawing":
                out.append((index, "title_block"))
    return out


def picture_of(library: Any, chunk: dict, kind: str, folder: Path) -> Path | None:
    visual = chunk["visual"]
    path = Path(visual["path"])
    if visual["kind"] != "pdf_page":
        return library._prepare_image(path, folder, max_edge=1700)
    render = library._render_pdf_title_block if kind == "title_block" else library._render_pdf_page
    return render(path, visual["page"], folder)


# ---- storage ----

class VectorStore:
    """One .npz per material content, model and size: excerpt numbers, kinds, vectors (float16)."""

    KINDS = ("text", "picture", "title_block")

    def __init__(self, folder: Path):
        self.folder = folder
        self._cache: dict[str, dict[tuple[int, str], np.ndarray]] = {}
        self._lock = threading.Lock()

    def path(self, document: dict, model: str) -> Path:
        # The excerpt numbers belong to one way of cutting the text (label_version).
        cut = document.get("label_version", 0)
        return self.folder / f"{document['sha256'][:40]}_{cut}_{model}_{DIMENSIONS}_v{FORMAT}.npz"

    def load(self, document: dict, model: str) -> dict[tuple[int, str], np.ndarray]:
        path = self.path(document, model)
        with self._lock:
            if path.name in self._cache:
                return self._cache[path.name]
        found: dict[tuple[int, str], np.ndarray] = {}
        try:
            with np.load(path, allow_pickle=False) as data:
                vectors = data["vectors"].astype(np.float32)
                if vectors.ndim == 2 and vectors.shape[1] == DIMENSIONS and np.isfinite(vectors).all():
                    found = {(int(index), self.KINDS[int(kind)]): vector
                             for index, kind, vector in zip(data["excerpts"], data["kinds"], vectors)}
        except FileNotFoundError:
            pass
        except Exception as error:  # a damaged file is calculated again
            logging.warning("Vector file %s is not readable (%s); it is created again.", path.name, type(error).__name__)
        with self._lock:
            return self._cache.setdefault(path.name, found)

    def save(self, document: dict, model: str, vectors: dict[tuple[int, str], np.ndarray]) -> None:
        path = self.path(document, model)
        with self._lock:  # an older run that is just stopping must not remove newer vectors
            vectors = {**self._cache.get(path.name, {}), **vectors}
            self._cache[path.name] = vectors
        keys = sorted(vectors)
        self.folder.mkdir(parents=True, exist_ok=True)
        descriptor, name = tempfile.mkstemp(prefix=".vectors.", suffix=".tmp", dir=self.folder)
        try:
            with os.fdopen(descriptor, "wb") as handle:
                np.savez(handle, excerpts=np.array([index for index, _kind in keys], dtype=np.int32),
                         kinds=np.array([self.KINDS.index(kind) for _index, kind in keys], dtype=np.int8),
                         vectors=np.array([vectors[key] for key in keys], dtype=np.float16).reshape(-1, DIMENSIONS))
            os.replace(name, path)
        finally:
            Path(name).unlink(missing_ok=True)


# ---- the running program ----

class VectorIndex:
    """Calculates missing vectors in the background and answers "how similar is each excerpt?".

    States: off, no_material, not_needed (so little material that all of it is sent), preparing, ready, failed.
    """

    def __init__(self, make_embedder: Callable[[str, str], FarmEmbedder] = available_embedder):
        self._make = make_embedder
        self._guard = threading.RLock()
        self._run = 0                      # a newer run makes the older one stop
        self._thread: threading.Thread | None = None
        self._embedder: FarmEmbedder | None = None
        self._access: tuple[str, str] | None = None
        self._store: VectorStore | None = None
        self._scope: frozenset[str] = frozenset()
        self._questions: dict[tuple[str, str], np.ndarray] = {}
        self._status: dict[str, Any] = self._blank("off")

    @staticmethod
    def _blank(state: str) -> dict[str, Any]:
        return {"state": state, "done": 0, "total": 0, "failed": 0, "model": "", "error_status": None}

    def status(self) -> dict[str, Any]:
        with self._guard:
            return dict(self._status)

    def stop(self) -> None:
        with self._guard:
            self._run += 1
            self._scope = frozenset()
            self._embedder = None
            self._status = self._blank("off")

    def prepare(self, library: Any, ids: Iterable[str], folder: Path, key: str, base_url: str, retry: bool = False) -> None:
        """Make sure the vectors of these materials exist; returns at once.

        After a failure the same material is only tried again with ``retry`` (the user switched it on
        again or confirmed the materials), so that questions do not wait for a Farm that refuses."""
        wanted = set(ids)
        documents = [item for item in library.list() if item.get("id") in wanted]
        scope = frozenset(f"{item['id']}:{item.get('sha256')}" for item in documents)
        with self._guard:
            same = scope == self._scope and self._access == (key, base_url)
            if same and self._status["state"] != "off" and not (retry and self._status["state"] == "failed"):
                return
            self._run += 1
            self._scope, self._access = scope, (key, base_url)
            if self._store is None or self._store.folder != folder:
                self._store = VectorStore(folder)
            if sum(len(item.get("chunks", [])) for item in documents) <= ALWAYS_SENT:
                self._status = self._blank("not_needed" if documents else "no_material")
                return
            self._status = self._blank("preparing")
            self._thread = threading.Thread(target=self._work, args=(self._run, library, documents, self._store, key, base_url),
                                            name="vector-index", daemon=True)
            self._thread.start()

    def wait(self, seconds: float = 30) -> None:
        thread = self._thread
        if thread:
            thread.join(seconds)

    def _update(self, run: int, **values: Any) -> bool:
        with self._guard:
            if run != self._run:
                return False
            self._status.update(values)
            return True

    def _work(self, run: int, library: Any, documents: list[dict], store: VectorStore, key: str, base_url: str) -> None:
        started = time.monotonic()
        try:
            embedder = self._embedder or self._make(key, base_url)
            with self._guard:
                if run != self._run:
                    return
                self._embedder = embedder
            jobs = []
            for document in documents:
                have = store.load(document, embedder.model)
                jobs += [(document, index, kind) for index, kind in plan(document, embedder.pictures) if (index, kind) not in have]
            if not self._update(run, model=embedder.model, total=len(jobs)):
                return
            failed = self._calculate(run, library, jobs, store, embedder) if jobs else 0
            if self._update(run, state="ready", failed=failed) and jobs:
                logging.info("Vectors ready: %d new, %d failed, %d tokens, %.0f s (%s)", len(jobs) - failed, failed,
                             embedder.tokens, time.monotonic() - started, embedder.model)
        except EmbeddingError as error:
            self._update(run, state="failed", error_status=error.status)
        except Exception as error:  # never let the second search disturb the chat
            logging.error("Vectors not prepared: %s: %s", type(error).__name__, error)
            self._update(run, state="failed", error_status=0)

    def _calculate(self, run: int, library: Any, jobs: list[tuple[dict, int, str]], store: VectorStore,
                   embedder: FarmEmbedder) -> int:
        """Send every job, save in between, return how many excerpts failed."""
        failed = done = unsaved = 0
        in_a_row = {"text": 0, "picture": 0}
        no_pictures = False  # the Farm refuses pictures: go on with texts only
        fresh: dict[str, tuple[dict, dict]] = {}
        waiting: dict[Future, tuple[dict, int, str]] = {}
        queue = deque(jobs)

        def save() -> None:
            for document, vectors in fresh.values():
                store.save(document, embedder.model, vectors)

        with tempfile.TemporaryDirectory(prefix="baa_vectors_") as temporary, \
                ThreadPoolExecutor(max_workers=PARALLEL_REQUESTS) as pool:
            try:
                while queue or waiting:
                    if run != self._run:
                        break
                    while queue and len(waiting) < PARALLEL_REQUESTS:
                        job = queue.popleft()
                        if no_pictures and job[2] != "text":
                            failed, done = failed + 1, done + 1
                            continue
                        # Pages are drawn here, one after another: PyMuPDF does not support several threads.
                        waiting[pool.submit(*self._request(library, job, embedder, Path(temporary)))] = job
                    if not waiting:
                        break
                    finished, _open = wait(waiting, timeout=1, return_when=FIRST_COMPLETED)
                    for future in finished:
                        document, index, kind = waiting.pop(future)
                        group = "text" if kind == "text" else "picture"
                        try:
                            vector = future.result()
                        except Exception as error:
                            failed += 1
                            if isinstance(error, EmbeddingError):  # not: one damaged picture
                                in_a_row[group] += 1
                                if error.status in {401, 403, 404} or in_a_row[group] >= FAILURES_IN_A_ROW:
                                    if group == "text":
                                        raise
                                    no_pictures = True
                        else:
                            in_a_row[group], unsaved = 0, unsaved + 1
                            if document["id"] not in fresh:
                                fresh[document["id"]] = (document, dict(store.load(document, embedder.model)))
                            fresh[document["id"]][1][(index, kind)] = vector
                        done += 1
                    if finished and not self._update(run, done=done, failed=failed):
                        break
                    if unsaved >= SAVE_EVERY:
                        save()
                        unsaved = 0
            finally:
                for future in waiting:
                    future.cancel()
                save()
        return failed

    @staticmethod
    def _request(library: Any, job: tuple[dict, int, str], embedder: FarmEmbedder, temporary: Path) -> tuple:
        document, index, kind = job
        chunk = document["chunks"][index]
        title = str(chunk.get("label") or document.get("name", ""))
        if kind == "text":
            return embedder.passage, title, lexical_search.excerpt(chunk)

        def unreadable() -> np.ndarray:
            raise ValueError("picture could not be prepared")
        try:
            picture = picture_of(library, chunk, kind, temporary)
        except Exception:
            picture = None
        return (embedder.picture, title, picture) if picture else (unreadable,)

    def similarity(self, question: str, library: Any, ids: Iterable[str]) -> tuple[dict[tuple[str, int], float] | None, str]:
        """({(material id, excerpt number): similarity}, "") or (None, why BM25 works alone this time).

        Reasons: "" (not needed), "preparing", "failed"."""
        with self._guard:
            state, embedder, store = self._status["state"], self._embedder, self._store
        if state != "ready" or embedder is None or store is None:
            return None, state if state in {"preparing", "failed"} else ""
        text = " ".join(question.split())[:MAX_TEXT_CHARS]
        asked = (embedder.model, hashlib.sha256(text.encode()).hexdigest())
        vector = self._questions.get(asked)
        if vector is None:
            try:
                vector = embedder.question(text)
            except EmbeddingError:
                return None, "failed"
            if len(self._questions) > 50:
                self._questions.clear()
            self._questions[asked] = vector
        wanted = set(ids)
        out: dict[tuple[str, int], float] = {}
        for document in library.list():
            if document.get("id") not in wanted:
                continue
            stored = store.load(document, embedder.model)
            if not stored:
                continue
            keys = list(stored)
            for (index, _kind), value in zip(keys, np.stack([stored[key] for key in keys]) @ vector):
                place = (document["id"], index)
                out[place] = max(out.get(place, -1.0), float(value))
        return out, ""


# ---- check by hand ----

def check(key: str, base_url: str) -> int:
    """Try both models with a text and a picture; prints results, never the key."""
    from PIL import Image, ImageDraw
    usable = 0
    with tempfile.TemporaryDirectory() as folder:
        picture = Path(folder) / "drawing.png"
        image = Image.new("RGB", (640, 420), "white")
        draw = ImageDraw.Draw(image)
        draw.rectangle((60, 60, 420, 320), outline="black", width=4)
        draw.text((440, 360), "Greifer 8MR-2211.04", fill="black")
        image.save(picture)
        for model in MODELS:
            embedder = FarmEmbedder(key, base_url, model)
            print(f"\n{model}")
            try:
                started = time.monotonic()
                question = embedder.question("Welcher Betriebsdruck gilt?", timeout=(15, 60))
                print(f"  text:    OK, {time.monotonic() - started:.1f} s")
                right = float(question @ embedder.passage("Manual", "Nominal operating pressure: 6 bar"))
                wrong = float(question @ embedder.passage("Manual", "The gripper is painted blue"))
                print(f"  German question, English text: right {right:.2f}, wrong {wrong:.2f} -> {'OK' if right > wrong else 'NOT OK'}")
                usable += right > wrong
            except EmbeddingError as error:
                print(f"  text:    failed ({error})")
                continue
            if not embedder.pictures:
                continue
            try:
                started = time.monotonic()
                embedder.picture("Drawing", picture)
                print(f"  picture: OK, {time.monotonic() - started:.1f} s")
            except EmbeddingError as error:
                print(f"  picture: failed ({error})")
    print("\nResult: " + ("vector search can be used." if usable else "no embedding model can be used with this key."))
    return 0 if usable else 1


if __name__ == "__main__":
    from dotenv import load_dotenv
    from workbench_startup import FarmEnvironment, StartupError
    env = Path(__file__).resolve().parent / ".env"
    try:
        with FarmEnvironment().use(env, load_dotenv) as farm_key:
            raise SystemExit(check(farm_key, farm.farm_base_url()))
    except StartupError as problem:
        print(problem)
        raise SystemExit(1) from None
