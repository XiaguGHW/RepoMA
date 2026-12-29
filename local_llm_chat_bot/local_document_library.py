"""Local text extraction and lexical retrieval for terminal document chat."""
from __future__ import annotations

import csv
import builtins
import hashlib
import io
import json
import os
import re
import shutil
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import lexical_search
import vector_search

SUPPORTED_DOCUMENT_EXTENSIONS = {".pdf", ".docx", ".xlsx", ".xlsm", ".csv", ".txt", ".md", ".png", ".jpg", ".jpeg", ".webp"}
# The original 25 MB ceiling made a normal multi-page drawing package unusable.
# This remains a local index: files are never copied to the model merely because
# they are added.  Only retrieved text and a few selected visual pages are sent.
MAX_DOCUMENT_BYTES = 80 * 1024 * 1024
MAX_CHUNK_CHARS = 3500
MAX_CHUNKS_PER_DOCUMENT = 900
# Version 2: nonpaged text/DOCX chunks carry "section i/n", CSV chunks their row
# range. Version 4: tables are cut between rows, long text between sentences, and an excerpt
# knows its table header or the sentence before it ("lead").
# Older index records are re-extracted locally (no model call) on reuse.
LABEL_VERSION = 4
MAX_LEAD_CHARS = 400
CONTEXT_EXCERPTS = 4       # neighbours added to the excerpts found for a question without rules
MAX_EXCEL_ROWS_PER_SHEET = 2000
MAX_VISUALS_PER_REQUEST = 5
# Bosch Farm sends file attachments base64-encoded.  Keep the binary total
# below this conservative value so the JSON request stays well inside typical
# 4 MB gateway limits, even when the source drawing itself is tens of MB.
MAX_VISUAL_BYTES_PER_REQUEST = 2_400_000
MAX_VISUAL_BYTES_PER_FILE = 700_000
MAX_SHORT_PDF_PAGES = 5
MAX_IMAGE_GROUP_DETAIL_VIEWS = 3
MAX_DFC_SEGMENTS_PER_REQUEST = 4
# DFC exports are often one very tall Teamcenter hierarchy screenshot.  Keep
# the source untouched and cache readable, overlapping crops for a later
# structure-aware reading pass.
DFC_LONG_IMAGE_MIN_HEIGHT = 2400
DFC_LONG_IMAGE_MIN_ASPECT = 1.6
DFC_SEGMENT_MAX_HEIGHT = 2800
DFC_SEGMENT_MIN_HEIGHT = 1600
DFC_SEGMENT_OVERLAP = 240

QUERY_EXPANSIONS = {
    "rotation": ("rotation", "rotieren", "drehen", "dreh", "schwenk", "achse"),
    "旋转": ("rotation", "rotieren", "drehen", "dreh", "schwenk", "achse"),
    "linear": ("linear", "hub", "translator", "schlitten", "führung", "fuehrung"),
    "直线": ("linear", "hub", "translator", "schlitten", "führung", "fuehrung"),
    "greifer": ("greifer", "greif", "end-effektor", "endeffektor", "gripper"),
    "夹": ("greifer", "greif", "end-effektor", "endeffektor", "gripper"),
    "motor": ("motor", "servo", "antrieb", "getriebe", "pneumatik"),
    "驱动": ("motor", "servo", "antrieb", "getriebe", "pneumatik"),
    "interface": ("schnittstelle", "interface", "anschluss", "stecker", "io"),
    "接口": ("schnittstelle", "interface", "anschluss", "stecker", "io"),
}

MATERIAL_ROLE_LABELS = {
    "technical_drawing": "技术图纸",
    "bom": "BOM / 装配表",
    "datasheet": "数据表 / 目录",
    "dfc_structure": "DFC 结构图",
    "cad_screenshot": "CAD 截图",
    "derived_duplicate": "派生重复资料",
    "unsupported_drawing": "Inventor 源图（暂不支持）",
    "other": "其他资料",
}
MATERIAL_ROLE_PRIORITY = {
    "technical_drawing": 0, "dfc_structure": 0, "bom": 1,
    "datasheet": 2, "cad_screenshot": 3, "other": 4,
    "derived_duplicate": 99, "unsupported_drawing": 100,
}


class TextDecodingError(ValueError):
    """A local text file is empty, binary or in an unrecognised encoding.

    ``reason`` is a stable code ("empty", "binary" or "encoding") that callers
    map to user-facing copy; the message itself is technical detail only.
    """

    def __init__(self, reason: str, message: str):
        super().__init__(message)
        self.reason = reason


# Bytes 0x00-0x1F other than TAB/LF/CR/FF rarely occur in real text.  A legacy
# 8-bit fallback must not "decode" an arbitrary binary file into garbage.
_CONTROL_CHARACTERS = re.compile(r"[\x00-\x08\x0b\x0e-\x1f\x7f]")


def decode_text_bytes(raw: bytes) -> tuple[str, str]:
    """Decode local plain text, returning ``(text, encoding)``.

    Order: BOM (UTF-8, UTF-32, UTF-16), strict UTF-8, BOM-less UTF-16 when
    the NUL pattern of 16-bit text is unmistakable, then Windows-1252 if the
    result is plausibly text.  Anything else raises TextDecodingError instead
    of silently replacing characters.
    """
    if not raw.strip(b"\x00 \t\r\n\x0c\xef\xbb\xbf\xff\xfe"):
        raise TextDecodingError("empty", "The file contains no text")
    candidates: list[str] = []
    if raw.startswith(b"\xef\xbb\xbf"):
        candidates.append("utf-8-sig")
    elif raw.startswith((b"\xff\xfe\x00\x00", b"\x00\x00\xfe\xff")):
        candidates.append("utf-32")
    elif raw.startswith((b"\xff\xfe", b"\xfe\xff")):
        candidates.append("utf-16")
    else:
        candidates.append("utf-8")
        sample = raw[:4096]
        if len(sample) >= 4:
            even, odd = sample[0::2].count(0), sample[1::2].count(0)
            half = len(sample) / 2
            if odd > half * 0.3 and even < half * 0.05:
                candidates.append("utf-16-le")
            elif even > half * 0.3 and odd < half * 0.05:
                candidates.append("utf-16-be")
        candidates.append("cp1252")
    for encoding in candidates:
        try:
            text = raw.decode(encoding)
        except UnicodeDecodeError:
            continue
        controls = len(_CONTROL_CHARACTERS.findall(text))
        if controls and controls > max(2, len(text) // 200):
            continue  # Binary data that happened to decode.
        if not text.strip():
            raise TextDecodingError("empty", "The file contains no text")
        return text.replace("\r\n", "\n").replace("\r", "\n"), encoding
    if b"\x00" in raw[:4096]:
        raise TextDecodingError("binary", "The file looks like binary data, not plain text")
    raise TextDecodingError("encoding", "The text encoding is not UTF-8, UTF-16 or Windows-1252")


def read_local_text(path: Path) -> str:
    """Material reading: decode correctly where possible, never fail on bytes.

    Ordinary materials keep the historical lenient behaviour (replacement
    characters) when no encoding fits; Codebook preparation decodes strictly.
    """
    raw = path.read_bytes()
    try:
        return decode_text_bytes(raw)[0]
    except TextDecodingError:
        return raw.decode("utf-8", errors="replace")


def _path_text(path: Path) -> tuple[str, str]:
    text = " ".join(part.casefold() for part in path.parts)
    return text, re.sub(r"[^a-z0-9]+", "", text)


def has_dfc_structure_signal(path: Path) -> bool:
    """Require both DFC and a structural term; ATB names must not match."""
    text, compact = _path_text(path)
    structure_terms = ("struktur", "strucktur", "structure", "strukturbaum", "baugruppenstruktur")
    return ("dfc" in compact and any(term in text or term in compact for term in structure_terms)) or "strukturbaum" in compact or "baugruppenstruktur" in compact


def material_role(path: Path) -> str:
    """Classify material locally from stable file/folder naming conventions."""
    text, compact = _path_text(path)
    name = path.name.casefold()
    suffix = path.suffix.casefold()
    if "convertedpdfimages" in compact or "converted_pdf_images" in text or "visualcontext" in compact:
        return "derived_duplicate"
    if suffix in {".idw", ".dwg"}:
        return "unsupported_drawing"
    if suffix in {".png", ".jpg", ".jpeg", ".webp"} and has_dfc_structure_signal(path):
        return "dfc_structure"
    if any(term in name for term in ("atb", "stueckliste", "stückliste", "part list", "partslist", "parts_list")):
        return "bom"
    if any(term in name for term in ("datenblatt", "data sheet", "datasheet")) or re.search(r"(?:^|[_-])cat(?:[_-]|$)", name):
        return "datasheet"
    if suffix == ".pdf" and (path.with_suffix(".idw").is_file() or any(term in name for term in ("zeichnung", "drawing", "technische zeichnung"))):
        return "technical_drawing"
    if suffix in {".png", ".jpg", ".jpeg", ".webp"}:
        return "cad_screenshot"
    return "other"


def material_is_recommended(path: Path) -> bool:
    return material_role(path) not in {"derived_duplicate", "unsupported_drawing"}


def material_role_label(role: str) -> str:
    return MATERIAL_ROLE_LABELS.get(role, MATERIAL_ROLE_LABELS["other"])


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _tokens(text):
    return re.findall(r"[A-Za-z_][A-Za-z0-9_]{1,}|[\u4e00-\u9fff]{2,}|\d{2,}", text.lower())


def _expanded_tokens(question: str) -> set[str]:
    lowered = question.casefold()
    result = set(_tokens(question))
    for trigger, additions in QUERY_EXPANSIONS.items():
        if trigger in lowered:
            result.update(additions)
    return result


def _sectioned(label, chunks):
    """Give every chunk of a nonpaged source its own traceable section label."""
    if len(chunks) > 1:
        for number, chunk in enumerate(chunks, start=1):
            chunk["label"] = f"{label} — section {number}/{len(chunks)}"
    return chunks


def _row_ranges(label, chunks):
    """Label table chunks with the actual first/last data row they contain."""
    for chunk in chunks:
        rows = re.findall(r"(?m)^Row (\d+):", chunk["text"])
        if rows:
            chunk["label"] = f"{label} — rows {rows[0]}-{rows[-1]}" if len(chunks) > 1 else label
    return chunks


SENTENCE_END = re.compile(r"(?<=\w\w)[.!?:;]\s+|[。！？；]\s*|\n")


def _cut(text: str, table: bool = False) -> int:
    """Where to cut a text that is too long: between rows or sentences, else between cells or words."""
    window = text[:MAX_CHUNK_CHARS]
    if len(window) == len(text):
        return len(text)
    earliest = MAX_CHUNK_CHARS // 2  # no tiny excerpts
    for border in (re.compile(r"\n"), re.compile(r" \| ")) if table else (SENTENCE_END,):
        ends = [match.end() for match in border.finditer(window) if match.end() > earliest]
        if ends:
            return ends[-1]
    space = window.rfind(" ")
    return space + 1 if space > earliest else len(window)


def _split(text: str, table: bool = False) -> list[str]:
    parts = []
    while text:
        end = _cut(text, table)
        parts.append(text[:end].strip())
        text = text[end:].strip()
    return [part for part in parts if part]


def _last_sentence(text: str) -> str:
    """The end of the excerpt before, at most MAX_LEAD_CHARS, from the start of a sentence if possible."""
    tail = text[-MAX_LEAD_CHARS:]
    starts = [match.end() for match in SENTENCE_END.finditer(tail) if match.end() < len(tail) - 40]
    if starts:
        return tail[starts[0]:].strip()
    return text.strip() if len(text) <= MAX_LEAD_CHARS else tail[tail.find(" ") + 1:].strip()


def _chunks(label, text):
    """Excerpts of at most MAX_CHUNK_CHARS.  ``lead`` repeats the end of the excerpt before: it is
    searched and sent with an answer, but is not part of ``text``, so nothing is read twice."""
    result: list[dict[str, Any]] = []
    current = ""
    for paragraph in (part.strip() for part in re.split(r"\n\s*\n", text)):
        for part in _split(paragraph):
            if current and len(current) + 2 + len(part) > MAX_CHUNK_CHARS:
                result.append({"label": label, "text": current})
                current = part
            else:
                current = current + "\n\n" + part if current else part
    if current:
        result.append({"label": label, "text": current})
    for before, chunk in zip(result, result[1:]):
        chunk["lead"] = "… " + _last_sentence(before["text"])
    return result


def _header(rows: list[list[str]]) -> int | None:
    """Index of the row with the column names: among the first rows, wide enough and without numbers."""
    widths = [sum(bool(cell.strip()) for cell in row) for row in rows[:20]]
    wide = max(widths, default=0)
    for index, row in enumerate(rows[:10]):
        cells = [cell.strip() for cell in row if cell.strip()]
        if wide >= 2 and len(cells) >= max(2, 0.6 * wide) and all(re.search(r"[^\W\d_]", cell) for cell in cells):
            return index
    return None


def _table(label, rows: list[list[str]], numbers: list[int] | None = None, title: str = "") -> list[dict[str, Any]]:
    """Excerpts of whole rows.  Every excerpt after the first repeats the column names as its ``lead``."""
    lines = [(f"Row {numbers[index]}: " if numbers else "") + " | ".join(row) for index, row in enumerate(rows)]
    header = _header(rows)
    result: list[dict[str, Any]] = []
    current: list[str] = [title] if title else []
    for line in lines:
        for part in _split(line, table=True):
            if current and sum(map(len, current)) + len(current) + len(part) > MAX_CHUNK_CHARS:
                result.append({"label": label, "text": "\n".join(current)})
                current = []
            current.append(part)
    if current:
        result.append({"label": label, "text": "\n".join(current)})
    if header is not None:
        for chunk in result[1:]:
            if lines[header] not in chunk["text"]:
                chunk["lead"] = "\n".join(filter(None, [title, lines[header]]))[:MAX_LEAD_CHARS]
    return result


def excel_rows(path: Path, only: str | None = None, first: int = 1, last: int | None = None):
    """(sheet, row number, values) as Excel shows them: the saved result of a formula, not the formula.

    A file written by a program and never opened in Excel has no saved results: the formula stays."""
    from openpyxl import load_workbook
    shown, written = (load_workbook(path, read_only=True, data_only=flag) for flag in (True, False))
    try:
        for sheet in shown.worksheets:
            if only is not None and sheet.title != only:
                continue
            both = zip(*(book[sheet.title].iter_rows(min_row=first, max_row=last, values_only=True)
                         for book in (shown, written)))
            for number, (results, formulas) in enumerate(both, start=first):
                yield sheet.title, number, [formula if result is None else result
                                            for result, formula in zip(results, formulas)]
    finally:
        shown.close()
        written.close()


class LocalDocumentLibrary:
    """Documents and extracted chunks stay in one local JSON file."""

    # Set on a staged copy (chat_workbench) to postpone save() until it is committed.
    _defer_save: bool

    def __init__(self, path: Path):
        self.path = path
        self.data = self._load()
        self.last_visual_report: dict[str, object] = {}
        self._ocr_runtime_cache: dict[str, object] | None = None

    def _load(self):
        if self.path.exists():
            try:
                data = json.loads(self.path.read_text(encoding="utf-8"))
                if isinstance(data, dict) and isinstance(data.get("documents"), list):
                    from release_safety import valid_document_record
                    valid = [d for d in data["documents"] if valid_document_record(d)]
                    if len(valid) != len(data["documents"]):
                        import uuid
                        quarantine = self.path.parent / "quarantine" / ("documents-" + uuid.uuid4().hex + ".json")
                        quarantine.parent.mkdir(exist_ok=True)
                        quarantine.write_bytes(self.path.read_bytes())
                    data["documents"] = valid
                    return data
            except (OSError, json.JSONDecodeError):
                pass
        return {"version": 1, "documents": []}

    def _save(self):
        """Persist the index without ever exposing a partially written JSON file.

        The index is an expendable local cache, but a power loss during a direct
        ``write_text`` could otherwise leave it syntactically truncated.  Keep
        the temporary file in the same directory so ``os.replace`` is atomic on
        the local filesystem.  A corrupt historical index is still handled by
        ``_load`` as an empty index; no source material is touched.
        """
        if getattr(self, "_defer_save", False):
            return
        self.path.parent.mkdir(parents=True, exist_ok=True)
        descriptor, temporary_name = tempfile.mkstemp(
            prefix=f".{self.path.name}.", suffix=".tmp", dir=self.path.parent, text=True
        )
        temporary = Path(temporary_name)
        try:
            with os.fdopen(descriptor, "w", encoding="utf-8", newline="") as handle:
                json.dump(self.data, handle, ensure_ascii=False, indent=2)
                handle.flush()
                try:
                    os.fsync(handle.fileno())
                except OSError:
                    # Some network/synchronised folders do not support fsync.
                    # Closing and replacing still prevents half-written JSON.
                    pass
            os.replace(temporary, self.path)
        finally:
            try:
                temporary.unlink()
            except FileNotFoundError:
                pass

    def add(self, value: str):
        path = Path(value.strip().strip('"')).expanduser().resolve()
        if not path.is_file():
            raise ValueError(f"File does not exist: {path}")
        if path.suffix.lower() not in SUPPORTED_DOCUMENT_EXTENSIONS:
            allowed = ", ".join(sorted(SUPPORTED_DOCUMENT_EXTENSIONS))
            raise ValueError(f"Unsupported file type {path.suffix or '(none)'}. Supported: {allowed}")
        if path.stat().st_size > MAX_DOCUMENT_BYTES:
            raise ValueError(f"{path.name}: File is larger than {MAX_DOCUMENT_BYTES // (1024 * 1024)} MB.")
        raw = path.read_bytes()
        if len(raw) > MAX_DOCUMENT_BYTES:
            raise ValueError(f"File is larger than {MAX_DOCUMENT_BYTES // (1024 * 1024)} MB.")
        digest = hashlib.sha256(raw).hexdigest()
        previous = next((item for item in self.data["documents"] if item["path"] == str(path)), None)
        # Re-opening the same unchanged BG selection must not repeat local PDF
        # extraction, OCR or DFC preparation.  The document record already
        # carries those local artefacts and is safe to reuse by content hash.
        if previous and previous.get("sha256") == digest and previous.get("label_version") == LABEL_VERSION:
            previous["material_role"] = material_role(path)
            previous["index_cache_status"] = "reused"
            self._save()
            return previous
        chunks = self._extract(path)
        if not chunks:
            raise ValueError("No extractable text was found in this file.")
        document = {
            "id": previous["id"] if previous else hashlib.sha256(str(path).encode()).hexdigest()[:8],
            "name": path.name,
            "path": str(path),
            "sha256": digest,
            "bytes": len(raw),
            "indexed_at": _now(),
            "chunks": chunks[:MAX_CHUNKS_PER_DOCUMENT],
            "material_role": material_role(path),
            "index_cache_status": "new" if previous is None else "changed",
            "label_version": LABEL_VERSION,
        }
        if path.suffix.lower() == ".pdf":
            document["page_inventory"] = self.pdf_page_inventory(path)
        elif path.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}:
            document["image_type"] = self.image_type(path)
            if document["image_type"] == "dfc_structure_screenshot":
                document["dfc_structure"] = self.dfc_segment_manifest(path)
        self.data["documents"] = [item for item in self.data["documents"] if item["path"] != str(path)]
        self.data["documents"].append(document)
        self._save()
        return document

    def add_folder(self, value: str):
        """Index supported files below a Baugruppe directory, deterministically."""
        folder = Path(value.strip().strip('"')).expanduser().resolve()
        if not folder.is_dir():
            raise ValueError(f"Folder does not exist: {folder}")
        added, skipped = [], []
        for path in sorted(folder.rglob("*")):
            if not path.is_file() or path.suffix.lower() not in SUPPORTED_DOCUMENT_EXTENSIONS:
                continue
            try:
                added.append(self.add(str(path)))
            except Exception as exc:
                skipped.append(f"{path.name}: {exc}")
        if not added:
            raise ValueError("No supported, extractable files were found in this folder.")
        return added, skipped

    def list(self):
        return self.data["documents"]

    @staticmethod
    def pdf_page_inventory(path: Path) -> builtins.list[dict]:
        """Cheap local inventory; it never renders pages or calls OCR/LLM."""
        try:
            import fitz
            records: builtins.list[dict] = []
            with fitz.open(path) as document:
                for number, page in enumerate(document, start=1):
                    chars, images = len(page.get_text("text").strip()), len(page.get_images(full=True))
                    kind = "visual" if chars < 40 else ("mixed" if images or chars < 260 else "text")
                    records.append({"page": number, "native_chars": chars, "page_type": kind,
                                    "embedded_image_count": images, "ocr_status": "not_requested"})
            return records
        except Exception:
            return []

    def ensure_ocr_for_snippets(self, snippets: builtins.list[dict], question: str = "", classification: bool = False) -> builtins.list[dict]:
        """OCR selected visual PDF pages and DFC image segments locally.

        DFC OCR is deliberately segment-aware: its text remains tied to the
        exact image crop that will be shown to the model, rather than becoming
        an untraceable flattened list of component names.
        """
        changed = False
        by_path = {item.get("path"): item for item in self.data["documents"]}
        cache_dir = self.path.parent / "pdf_ocr_cache"
        for snippet in snippets:
            visual = snippet.get("visual") or {}
            document = by_path.get(str(visual.get("path", "")))
            if visual.get("kind") == "dfc_structure_screenshot":
                if not document:
                    continue
                manifest = document.get("dfc_structure")
                if not isinstance(manifest, dict):
                    manifest = self.dfc_segment_manifest(Path(document["path"]))
                    document["dfc_structure"] = manifest
                    changed = True
                segments = manifest.get("segments", []) if isinstance(manifest, dict) else []
                for segment in segments:
                    if segment.get("ocr_status") not in {None, "not_requested"}:
                        continue
                    text, status = self._ocr_page_image(Path(segment["path"]))
                    segment["ocr_text"], segment["ocr_status"] = text, status
                    changed = True
                selected = self._select_dfc_segments(segments, question, classification)
                ocr_parts = []
                for segment in selected:
                    text = str(segment.get("ocr_text", "")).strip()
                    if text:
                        ocr_parts.append(f"[DFC Struktur, Abschnitt {segment.get('part')}]\n{text}")
                if ocr_parts and "[DFC Struktur OCR]" not in snippet.get("text", ""):
                    snippet["text"] += "\n\n[DFC Struktur OCR]\n" + "\n\n".join(ocr_parts)
                visual["dfc_segment_count"] = len(segments)
                visual["dfc_segments"] = [
                    {key: segment.get(key) for key in ("part", "path", "top_px", "bottom_px", "ocr_status")}
                    for segment in selected
                ]
                visual["dfc_ocr_status"] = self._dfc_ocr_status(segments)
                continue
            if visual.get("kind") != "pdf_page":
                continue
            page_number = visual.get("page")
            if not document or not isinstance(page_number, int):
                continue
            if not document.get("page_inventory"):
                document["page_inventory"] = self.pdf_page_inventory(Path(document["path"]))
                changed = True
            record: dict = next((item for item in document.get("page_inventory", []) if item.get("page") == page_number), {})
            if record.get("page_type") == "text" or record.get("ocr_status") not in {"not_requested", None}:
                if record.get("ocr_text"):
                    snippet["text"] += "\n\n[Local OCR]\n" + record["ocr_text"]
                continue
            try:
                image = self._render_pdf_page(Path(document["path"]), page_number, cache_dir)
                text, status = self._ocr_page_image(image)
                record["ocr_status"], record["ocr_text"] = status, text
                if text:
                    snippet["text"] += "\n\n[Local OCR]\n" + text
                    for chunk in document.get("chunks", []):
                        chunk_visual = chunk.get("visual") or {}
                        if chunk_visual.get("kind") == "pdf_page" and chunk_visual.get("page") == page_number and "[Local OCR]" not in chunk.get("text", ""):
                            chunk["text"] += "\n\n[Local OCR]\n" + text
                changed = True
            except Exception as exc:
                record["ocr_status"] = f"unavailable: {str(exc)[:120]}"
                changed = True
        if changed:
            self._save()
        return snippets

    def ensure_document_ocr(self, document: dict, pages=None) -> None:
        """Prepare visual/mixed pages locally for a reading pass; only `pages` when given."""
        snippets = [{"text": "", "visual": chunk.get("visual")} for chunk in document.get("chunks", [])
                    if (chunk.get("visual") or {}).get("kind") in {"pdf_page", "dfc_structure_screenshot"}
                    and (pages is None or (chunk.get("visual") or {}).get("kind") != "pdf_page"
                         or (chunk.get("visual") or {}).get("page") in pages)]
        self.ensure_ocr_for_snippets(snippets, classification=True)

    def bilder_image_paths(self, allowed_ids=None) -> builtins.list[Path]:
        """Return explicitly selected CAD screenshots from direct Bilder folders."""
        allowed = set(allowed_ids or [])
        paths = []
        for document in self.data["documents"]:
            if allowed_ids is not None and document.get("id") not in allowed:
                continue
            path = Path(document.get("path", ""))
            if (path.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"} and path.parent.name.casefold() == "bilder"
                    and document.get("image_type") != "dfc_structure_screenshot" and path.is_file()):
                paths.append(path)
        return sorted(set(paths), key=lambda item: item.name.casefold())

    @staticmethod
    def image_type(path: Path) -> str:
        """Classify the important DFC hierarchy screenshots before CAD views.

        The rule deliberately requires a DFC/structure signal instead of
        treating every file named "structure" as DFC material.  It also keeps
        common historic spellings from manually exported Teamcenter files.
        """
        if has_dfc_structure_signal(path):
            return "dfc_structure_screenshot"
        return "image"

    def dfc_segment_manifest(self, source: Path) -> dict:
        """Create deterministic overlapping crops for a tall DFC screenshot.

        These are local reusable derivatives only.  They are *not* uploaded or
        OCRed by this change; that comes in the subsequent DFC reading step.
        """
        try:
            from PIL import Image
            with Image.open(source) as image:
                image.load()
                width, height = image.size
        except Exception as exc:
            return {"status": f"unavailable: {str(exc)[:120]}", "segments": []}

        is_long = height >= DFC_LONG_IMAGE_MIN_HEIGHT and height / max(width, 1) >= DFC_LONG_IMAGE_MIN_ASPECT
        manifest = {
            "status": "not_needed" if not is_long else "ready",
            "width": width,
            "height": height,
            "overlap_px": DFC_SEGMENT_OVERLAP if is_long else 0,
            "segments": [],
        }
        if not is_long:
            return manifest

        cache_dir = self.path.parent / "dfc_structure_segments"
        key = hashlib.sha256(f"{source}|{source.stat().st_mtime_ns}|{width}x{height}".encode()).hexdigest()[:16]
        segment_height = max(DFC_SEGMENT_MIN_HEIGHT, min(DFC_SEGMENT_MAX_HEIGHT, width * 2))
        step = max(1, segment_height - DFC_SEGMENT_OVERLAP)
        starts = builtins.list(range(0, max(1, height - segment_height + 1), step))
        last_start = max(0, height - segment_height)
        if not starts or starts[-1] != last_start:
            starts.append(last_start)

        try:
            with Image.open(source) as image:
                image.load()
                for number, top in enumerate(starts, start=1):
                    bottom = min(height, top + segment_height)
                    target = cache_dir / f"dfc_{key}_part_{number:02d}.jpg"
                    if not target.exists():
                        crop = image.crop((0, top, width, bottom))
                        # This is a local reading cache, so preserve more
                        # detail than the conservative upload-safe copies.
                        self._save_image_jpeg(crop, target, max_bytes=1_400_000, max_edge=3000)
                    manifest["segments"].append({
                        "part": number,
                        "top_px": top,
                        "bottom_px": bottom,
                        "path": str(target),
                    })
        except Exception as exc:
            manifest["status"] = f"unavailable: {str(exc)[:120]}"
            manifest["segments"] = []
        return manifest

    @staticmethod
    def dfc_audit(document: dict) -> dict | None:
        """Small serialisable audit record; never exposes the cached OCR text."""
        manifest = document.get("dfc_structure")
        if document.get("image_type") != "dfc_structure_screenshot" or not isinstance(manifest, dict):
            return None
        segments = manifest.get("segments", [])
        return {
            "type": "DFC Struktur",
            "status": manifest.get("status", "unknown"),
            "segments_total": len(segments),
            "ocr_status": LocalDocumentLibrary._dfc_ocr_status(segments),
            "ocr_ready_segments": [item.get("part") for item in segments if item.get("ocr_status") == "ok"],
            "ocr_failed_segments": [item.get("part") for item in segments if item.get("ocr_status") not in {"ok", None, "not_requested"}],
        }

    @staticmethod
    def _dfc_ocr_status(segments: builtins.list[dict]) -> str:
        if not segments:
            return "not_needed"
        statuses = [str(item.get("ocr_status", "not_requested")) for item in segments]
        if all(status == "ok" for status in statuses):
            return "ok"
        if any(status == "ok" for status in statuses):
            return "partial"
        return statuses[0]

    @staticmethod
    def _select_dfc_segments(segments: builtins.list[dict], question: str, classification: bool) -> builtins.list[dict]:
        """Choose OCR-matched crops, with deterministic whole-structure fallback."""
        if len(segments) <= MAX_DFC_SEGMENTS_PER_REQUEST:
            return list(segments)
        terms = _expanded_tokens(question)
        ranked = []
        for segment in segments:
            text = str(segment.get("ocr_text", "")).casefold()
            score = sum(1 for term in terms if term in text)
            ranked.append((score, int(segment.get("part", 0)), segment))
        matched = [item for item in ranked if item[0] > 0]
        if matched:
            return [item[2] for item in sorted(matched, key=lambda item: (-item[0], item[1]))[:MAX_DFC_SEGMENTS_PER_REQUEST]]
        # A first classification should see the full hierarchy from top to
        # bottom, even when the Chinese question has no lexical OCR match.
        indexes = {round(index * (len(segments) - 1) / (MAX_DFC_SEGMENTS_PER_REQUEST - 1))
                   for index in range(MAX_DFC_SEGMENTS_PER_REQUEST)}
        return [segment for index, segment in enumerate(segments) if index in indexes]

    def remove(self, document_id: str):
        before = len(self.data["documents"])
        self.data["documents"] = [item for item in self.data["documents"] if item["id"] != document_id]
        if len(self.data["documents"]) == before:
            return False
        self._save()
        return True

    def clear(self):
        count = len(self.data["documents"])
        self.data["documents"] = []
        self._save()
        return count

    def search(self, question: str, limit: int = 6, preferred_ids=None, classification=False, allowed_ids=None,
               extra_terms=None, preferred_pages=None, similarity: dict[tuple[str, int], float] | None = None):
        """Return local evidence, ranked by BM25 (lexical_search). Preferred documents are kept in the result.

        ``similarity`` (vector_search: how close each excerpt's meaning is to the question) is
        merged with the BM25 ranking by rank; without it BM25 decides alone.

        Chinese questions and German technical material rarely share literal
        words.  In classification mode we therefore also return a compact,
        diverse baseline from the selected Codebook/BG sources instead of
        silently returning only page one.
        """
        # Chinese questions keep the small Chinese-German word list; English words use the glossary.
        chinese = re.search(r"[\u4e00-\u9fff]", question)
        terms = lexical_search.question_terms(question, _expanded_tokens(question) - set(_tokens(question)) if chinese else frozenset())
        allowed = set(allowed_ids or [])
        documents = [item for item in self.data["documents"] if allowed_ids is None or item["id"] in allowed]
        if classification:
            documents.sort(key=lambda item: (MATERIAL_ROLE_PRIORITY.get(item.get("material_role", "other"), 50), item.get("name", "").casefold()))
        places = [(document, index, chunk) for document in documents for index, chunk in enumerate(document.get("chunks", []))]
        scored = []
        for (document, index, chunk), score in zip(places, lexical_search.bm25([lexical_search.excerpt(chunk) for _d, _i, chunk in places], terms)):
            text = chunk["text"].lower()
            # BOM part numbers and rule words from the session count less than the question's own words.
            score += min(1.5, 0.3 * sum(1 for term in (extra_terms or ()) if term in text))
            scored.append((score, document, index, chunk))
        no_word_found = not any(item[0] for item in scored)
        if similarity:
            numbers = vector_search.pinned_numbers(question)
            merged = vector_search.fuse([item[0] for item in scored],
                                        [similarity.get((item[1]["id"], item[2])) for item in scored],
                                        [vector_search.has_number(item[3]["text"], numbers) for item in scored])
            scored = [(score, *item[1:]) for score, item in zip(merged, scored)]
        scored = [item for item in scored if item[0]]
        scored.sort(key=lambda item: (-item[0], item[1]["name"], item[2]))
        preferred = set(preferred_ids or [])
        selected, used = [], set()
        # First keep best lexical hits, but reserve room for each pinned source.
        for item in scored:
            key = (item[1]["id"], item[2])
            if key not in used:
                selected.append(item)
                used.add(key)
            if len(selected) >= limit:
                break
        if classification and preferred:
            # A Codebook or a visual-only DFC has no matching words for a
            # Chinese question. Include one representative chunk per source.
            for document in documents:
                if document["id"] not in preferred or not document.get("chunks"):
                    continue
                candidates = [(score, doc, index, chunk) for score, doc, index, chunk in scored if doc["id"] == document["id"]]
                # Prefer the pages this file's pre-read covers over its first chunk.
                pages = set((preferred_pages or {}).get(document["id"]) or ())
                in_pages = [item for item in candidates if (item[3].get("visual") or {}).get("page") in pages]
                fallback = next(((0, document, index, chunk) for index, chunk in enumerate(document["chunks"])
                                 if (chunk.get("visual") or {}).get("page") in pages), (0, document, 0, document["chunks"][0]))
                item = (in_pages or candidates or [fallback])[0]
                key = (item[1]["id"], item[2])
                if key not in used:
                    selected.append(item)
                    used.add(key)
        overview = bool(similarity) and no_word_found and not classification
        beginnings = not selected
        if beginnings and documents:
            # Nothing to look for ("Fasse das zusammen"): the beginning of every file, in turn.
            selected = [(0, document, index, chunk) for document, index, chunk in sorted(places, key=lambda item: item[1])][:limit]
        elif overview:
            # The same question with vectors: half for the closest excerpts, half for the beginnings.
            close = selected[:limit // 2]
            taken = {(item[1]["id"], item[2]) for item in close}
            selected = close + [(0, document, index, chunk) for document, index, chunk in sorted(places, key=lambda item: item[1])
                                if (document["id"], index) not in taken][:limit - len(close)]
        if selected and not classification and not overview and not beginnings:
            # A page in isolation is a frequent source of wrong technical answers: up to
            # CONTEXT_EXCERPTS neighbours come along, those of the best excerpts first.
            found = {(item[1]["id"], item[2]) for item in selected}
            if len(places) <= limit:
                selected += [(0, *place) for place in places if (place[0]["id"], place[1]) not in found]
            else:
                extra, contextual = CONTEXT_EXCERPTS, []
                for score, document, index, chunk in selected:
                    for near in (index - 1, index, index + 1):
                        if near == index:
                            contextual.append((score, document, index, chunk))
                        elif extra and 0 <= near < len(document["chunks"]) and (document["id"], near) not in found:
                            found.add((document["id"], near))
                            contextual.append((max(0, score - 1), document, near, document["chunks"][near]))
                            extra -= 1
                selected, limit = contextual, limit + CONTEXT_EXCERPTS
        # Classification favours coverage; normal chat retains the old small context.
        result_limit = max(limit, 12) if classification and preferred else limit
        return [
            {
                "id": item[1]["id"],
                "name": item[1]["name"],
                "label": item[3]["label"],
                "text": lexical_search.excerpt(item[3]),
                "visual": item[3].get("visual"),
            }
            for item in selected[:result_limit]
        ]

    def first_snippets(self, document_ids) -> builtins.list[dict]:
        """The first excerpt of each given document, in the order given."""
        by_id = {item["id"]: item for item in self.data["documents"]}
        out = []
        for document_id in document_ids:
            document = by_id.get(document_id)
            if document and document.get("chunks"):
                chunk = document["chunks"][0]
                out.append({"id": document["id"], "name": document["name"], "label": chunk["label"],
                            "text": chunk["text"], "visual": chunk.get("visual")})
        return out

    def visual_paths(self, snippets, cache_dir: Path, limit: int = MAX_VISUALS_PER_REQUEST, bilder_images=None,
                     first_per_file_ids=None):
        """Make upload-safe visual evidence for only the current request.

        A small-page-count technical drawing is treated differently from a long
        datasheet: every sheet is represented, while no original PDF is ever
        attached.  JPEGs are compressed independently and as a group so a
        visually dense 20 MB drawing cannot cause an HTTP payload failure.
        """
        cache_dir.mkdir(parents=True, exist_ok=True)
        paths: builtins.list[str] = []
        seen: set[tuple[object, ...]] = set()
        used_bytes = 0
        skipped: builtins.list[str] = []
        grouped_image_sources = {Path(item) for item in (bilder_images or []) if Path(item).is_file()}
        image_group_reports: builtins.list[str] = []
        title_blocks: builtins.list[tuple[Path, Path | None]] = []
        dfc_reports: builtins.list[dict] = []
        image_group_details: builtins.list[dict] = []
        short_pdfs: builtins.list[Path] = []
        for snippet in snippets:
            visual = snippet.get("visual") or {}
            source = Path(visual.get("path", ""))
            # A short Codebook is reference material, not a technical drawing.
            # Keep its retrieved page available below, but reserve the full-page
            # treatment for the BG material that carries the visual geometry.
            if (visual.get("kind") == "pdf_page" and source.is_file() and source not in short_pdfs
                    and "codebook" not in source.name.casefold()):
                try:
                    if self._pdf_page_count(source) <= MAX_SHORT_PDF_PAGES:
                        short_pdfs.append(source)
                except Exception:
                    pass

        def attach(output: Path | None, description: str) -> bool:
            nonlocal used_bytes
            if not output or not output.is_file():
                skipped.append(f"{description} 无法转换")
                return False
            if str(output) in paths:
                return True  # the same picture is sent once
            size = output.stat().st_size
            if len(paths) >= limit or used_bytes + size > MAX_VISUAL_BYTES_PER_REQUEST:
                skipped.append(f"{description} 超出本轮视觉附件预算")
                return False
            paths.append(str(output))
            used_bytes += size
            return True

        def safe(make, *arguments) -> Path | None:
            """One damaged picture or page must not stop the whole question; attach() notes it."""
            try:
                return make(*arguments)
            except Exception:
                return None

        # One picture per selected file first, so no file is left without any
        # picture while another sends several (each file also has a summary).
        if first_per_file_ids is not None:
            wanted, represented = set(first_per_file_ids), set()
            for snippet in snippets:
                visual = snippet.get("visual") or {}
                kind, source = visual.get("kind"), Path(visual.get("path", ""))
                if snippet.get("id") not in wanted or not source.is_file() or str(source) in represented:
                    continue
                if kind == "image" and source in grouped_image_sources:
                    continue
                try:
                    if kind == "dfc_structure_screenshot":
                        parts = visual.get("dfc_segments") or []
                        output = (self._prepare_image(Path(str(parts[0]["path"])), cache_dir, max_bytes=520_000, max_edge=2600)
                                  if parts else self._prepare_image(source, cache_dir))
                    elif kind == "image":
                        output = self._prepare_image(source, cache_dir)
                    elif kind == "pdf_page":
                        output = self._render_pdf_page(source, int(visual["page"]), cache_dir)
                    else:
                        continue
                except Exception:
                    continue
                represented.add(str(source))
                attach(output, source.name)
            folders: dict[Path, builtins.list[Path]] = {}
            for source in grouped_image_sources:
                folders.setdefault(source.parent, []).append(source)
            for folder, sources in sorted(folders.items(), key=lambda item: str(item[0]).casefold()):
                sources = sorted(sources, key=lambda item: item.name.casefold())
                try:
                    output = self._prepare_image(sources[0], cache_dir) if len(sources) <= 4 else self._render_contact_sheet(sources, cache_dir)
                except Exception:
                    continue
                attach(output, folder.name)
        # DFC is a priority-1 structural source, not another CAD screenshot.
        # Attach its selected original-image crops before visual overviews use
        # the request budget.  OCR text for the same numbered crops is already
        # part of the textual evidence supplied to the model.
        dfc_seen = set()
        for snippet in snippets:
            visual = snippet.get("visual") or {}
            if visual.get("kind") != "dfc_structure_screenshot":
                continue
            source = Path(visual.get("path", ""))
            source_key = str(source)
            if source_key in dfc_seen:
                continue
            dfc_seen.add(source_key)
            selected = visual.get("dfc_segments") or []
            attached_parts = []
            if not selected and source.is_file():
                # A small structure picture is not cut into parts: send it whole.
                try:
                    if attach(self._prepare_image(source, cache_dir), source.name):
                        attached_parts.append(1)
                except Exception:
                    skipped.append(f"{source.name} 转换失败")
            for segment in selected:
                part = segment.get("part")
                try:
                    output = self._prepare_image(Path(str(segment.get("path", ""))), cache_dir,
                                                 max_bytes=520_000, max_edge=2600)
                except Exception:
                    skipped.append(f"{source.name} DFC 第 {part} 段无法转换")
                    continue
                if attach(output, f"{source.name} DFC 第 {part} 段"):
                    attached_parts.append(part)
            dfc_reports.append({
                "name": source.name,
                "segments_total": visual.get("dfc_segment_count", len(selected)),
                "segments_used": attached_parts,
                "ocr_status": visual.get("dfc_ocr_status", "not_requested"),
            })

        # For a 1–5 page PDF, an individual retrieved page is not sufficient:
        # the title block, view, BOM and revision can be on different sheets.
        for source in short_pdfs:
            page_count = self._pdf_page_count(source)
            all_overviews_attached = True
            for page_number in range(1, page_count + 1):
                output = safe(self._render_pdf_page, source, page_number, cache_dir)
                if not attach(output, f"{source.name} 第 {page_number} 页总览"):
                    all_overviews_attached = False
            # A readable title block is often decisive for a scanned drawing.
            # Add it only after all sheets and only if payload budget permits.
            if all_overviews_attached and page_count:
                title_blocks.append((source, safe(self._render_pdf_title_block, source, 1, cache_dir)))

        # CAD screenshots belong together. For a larger Bilder folder, a
        # contact sheet preserves the assembly overview in one attachment and
        # a few evenly distributed originals retain readable details.
        groups: dict[Path, builtins.list[Path]] = {}
        for source in grouped_image_sources:
            groups.setdefault(source.parent, []).append(source)
        for folder, sources in sorted(groups.items(), key=lambda item: str(item[0]).casefold()):
            sources = sorted(sources, key=lambda item: item.name.casefold())
            if len(sources) <= 4:
                for source in sources:
                    attach(safe(self._prepare_image, source, cache_dir), source.name)
                image_group_reports.append(f"{folder.name}: {len(sources)} 张原图")
                image_group_details.append({"name": folder.name, "count": len(sources), "overview": False})
                continue
            sheet = safe(self._render_contact_sheet, sources, cache_dir)
            attached_sheet = attach(sheet, f"{folder.name} 图片总览")
            details = self._evenly_spaced(sources, MAX_IMAGE_GROUP_DETAIL_VIEWS)
            details_attached = 0
            for source in details:
                if attach(safe(self._prepare_image, source, cache_dir), source.name):
                    details_attached += 1
            if attached_sheet:
                image_group_reports.append(f"{folder.name}: {len(sources)} 张，缩略总览 + {details_attached} 张细节")
                image_group_details.append({"name": folder.name, "count": len(sources), "overview": True, "details": details_attached})

        # A title block is useful but less important than an explicitly chosen
        # screenshot group; attach it only after that group has a chance.
        for source, title_block in title_blocks:
            attach(title_block, f"{source.name} 第 1 页标题栏")

        for snippet in snippets:
            visual = snippet.get("visual") or {}
            kind = visual.get("kind")
            source = Path(visual.get("path", ""))
            visual_key = (kind, str(source), visual.get("page"), visual.get("sheet"), visual.get("start_row"))
            if visual_key in seen or not source.is_file() or kind == "dfc_structure_screenshot" or (kind == "pdf_page" and source in short_pdfs) or (kind == "image" and source in grouped_image_sources):
                continue
            try:
                if kind in {"image", "dfc_structure_screenshot"}:
                    output = self._prepare_image(source, cache_dir)
                elif kind == "pdf_page":
                    output = self._render_pdf_page(source, int(visual["page"]), cache_dir)
                elif kind == "excel_range":
                    output = self._prepare_image(self._render_excel_range(source, visual, cache_dir), cache_dir)
                else:
                    continue
            except Exception:
                skipped.append(f"{source.name} 转换失败")
                continue
            seen.add(visual_key)
            attach(output, source.name)

        self.last_visual_report = {
            "attachments": len(paths), "bytes": used_bytes, "budget": MAX_VISUAL_BYTES_PER_REQUEST,
            "short_drawings": [item.name for item in short_pdfs], "image_groups": image_group_reports,
            "image_group_details": image_group_details,
            "dfc": dfc_reports, "skipped": skipped,
        }
        return paths

    def codebook_page_records(self, value: str | Path, cache_dir: Path, progress=None) -> builtins.list[dict]:
        """Build a durable, page-by-page evidence record for a PDF Codebook.

        Native PDF text is retained even when OCR is available.  OCR is a
        second reading channel for scanned/mixed pages, never a replacement
        for genuine embedded text.  A missing local Tesseract installation is
        recorded per page instead of making a long-running preparation fail.
        """
        path = Path(value).expanduser().resolve()
        if path.suffix.lower() != ".pdf":
            return []
        try:
            import fitz
        except ImportError as exc:
            raise ValueError("PDF support requires PyMuPDF.") from exc
        cache_dir.mkdir(parents=True, exist_ok=True)
        records: builtins.list[dict] = []
        with fitz.open(path) as document:
            total = document.page_count
            for number, page in enumerate(document, start=1):
                if progress:
                    progress(number, total)  # May raise to stop a cancelled preparation.
                native_text = page.get_text("text").strip()
                image_count = len(page.get_images(full=True))
                if len(native_text) < 40:
                    page_type = "visual"
                elif image_count or len(native_text) < 260:
                    page_type = "mixed"
                else:
                    page_type = "text"
                image = self._render_pdf_page(path, number, cache_dir)
                ocr_text, ocr_status = self._ocr_page_image(image)
                records.append({
                    "page": number, "page_type": page_type,
                    "native_text": native_text, "ocr_text": ocr_text,
                    "ocr_status": ocr_status, "image_path": str(image),
                    "embedded_image_count": image_count,
                })
        return records

    def ocr_runtime_status(self) -> dict[str, object]:
        """Locate a Windows Tesseract installation without requiring PATH."""
        if self._ocr_runtime_cache is not None:
            return self._ocr_runtime_cache
        try:
            import pytesseract
            # The package brings a portable Tesseract in ocr\ next to the program: used first.
            bundled = Path(__file__).resolve().parent / "ocr" / "tesseract.exe"
            candidates = [str(bundled), shutil.which("tesseract")]
            for root in (os.environ.get("LOCALAPPDATA"), os.environ.get("ProgramFiles"), os.environ.get("ProgramFiles(x86)")):
                if root:
                    candidates.append(str(Path(root) / "Programs" / "Tesseract-OCR" / "tesseract.exe"))
                    candidates.append(str(Path(root) / "Tesseract-OCR" / "tesseract.exe"))
            command = next((candidate for candidate in candidates if candidate and Path(candidate).is_file()), None)
            if not command:
                self._ocr_runtime_cache = {"available": False, "status": "Tesseract executable not found", "command": "", "languages": []}
                return self._ocr_runtime_cache
            pytesseract.pytesseract.tesseract_cmd = command
            if Path(command) == bundled and (bundled.parent / "tessdata").is_dir():
                os.environ.setdefault("TESSDATA_PREFIX", str(bundled.parent / "tessdata"))
            version = str(pytesseract.get_tesseract_version())
            languages = pytesseract.get_languages(config="")
            self._ocr_runtime_cache = {"available": True, "status": "ok", "command": command,
                                       "version": version, "languages": languages,
                                       "german_available": "deu" in languages,
                                       "bundled": Path(command) == bundled}
            return self._ocr_runtime_cache
        except ImportError:
            self._ocr_runtime_cache = {"available": False, "status": "pytesseract is not installed", "command": "", "languages": []}
            return self._ocr_runtime_cache
        except Exception as exc:
            self._ocr_runtime_cache = {"available": False, "status": str(exc)[:180], "command": "", "languages": []}
            return self._ocr_runtime_cache

    def _ocr_page_image(self, image_path: Path) -> tuple[str, str]:
        """Use the detected engine, with an explicit non-fatal page status."""
        runtime = self.ocr_runtime_status()
        if not runtime.get("available"):
            return "", "unavailable: " + str(runtime.get("status", "unknown"))
        try:
            import pytesseract
            from PIL import Image
            language = "deu+eng" if runtime.get("german_available") else "eng"
            with Image.open(image_path) as image:
                text = pytesseract.image_to_string(image, lang=language).strip()
            return text, "ok"
        except Exception as exc:
            return "", f"unavailable: {str(exc)[:180]}"

    @staticmethod
    def _evenly_spaced(items: builtins.list[Path], count: int) -> builtins.list[Path]:
        if len(items) <= count:
            return items
        indexes = {round(index * (len(items) - 1) / (count - 1)) for index in range(count)}
        return [item for index, item in enumerate(items) if index in indexes]

    @classmethod
    def _render_contact_sheet(cls, sources: builtins.list[Path], cache_dir: Path):
        from PIL import Image, ImageDraw, ImageFont, ImageOps
        identity = "|".join(f"{source}|{source.stat().st_mtime_ns}" for source in sources)
        key = hashlib.sha256(identity.encode()).hexdigest()[:14]
        target = cache_dir / f"bilder_contact_{key}.jpg"
        if target.exists() and target.stat().st_size <= MAX_VISUAL_BYTES_PER_FILE:
            return target
        columns, cell_w, cell_h, label_h, padding = 3, 430, 310, 25, 10
        rows = (len(sources) + columns - 1) // columns
        sheet = Image.new("RGB", (columns * cell_w + (columns + 1) * padding,
                                   rows * (cell_h + label_h) + (rows + 1) * padding), "white")
        draw, font = ImageDraw.Draw(sheet), ImageFont.load_default()
        for index, source in enumerate(sources):
            try:
                with Image.open(source) as image:
                    preview = ImageOps.contain(image.convert("RGB"), (cell_w, cell_h))
                    column, row = index % columns, index // columns
                    x = padding + column * (cell_w + padding) + (cell_w - preview.width) // 2
                    y = padding + row * (cell_h + label_h + padding) + (cell_h - preview.height) // 2
                    sheet.paste(preview, (x, y))
                    draw.text((padding + column * (cell_w + padding), y + cell_h + 3), source.name[:52], fill="black", font=font)
            except Exception:
                continue
        return cls._save_image_jpeg(sheet, target, max_bytes=620_000, max_edge=2000)

    def _extract(self, path: Path):
        suffix = path.suffix.lower()
        if suffix == ".pdf":
            return self._pdf(path)
        if suffix == ".docx":
            return self._docx(path)
        if suffix in {".xlsx", ".xlsm"}:
            return self._excel(path)
        if suffix == ".csv":
            return self._csv(path)
        if suffix in {".png", ".jpg", ".jpeg", ".webp"}:
            from PIL import Image
            with Image.open(path) as image:
                image.verify()
            kind = self.image_type(path)
            label_type = "DFC structure screenshot" if kind == "dfc_structure_screenshot" else "image"
            return [{"label": f"{path.name} — {label_type}", "text": f"Visual evidence: {path.name}", "visual": {"kind": kind, "path": str(path)}}]
        return _sectioned(path.name, _chunks(path.name, read_local_text(path)))

    def _pdf(self, path: Path):
        try:
            import fitz
        except ImportError as exc:
            raise ValueError("PDF support requires PyMuPDF. Run: python -m pip install -r requirements.txt") from exc
        chunks: builtins.list[dict] = []
        with fitz.open(path) as document:
            for number, page in enumerate(document, start=1):
                extracted = page.get_text("text").strip()
                label = f"{path.name} — page {number}"
                page_chunks: builtins.list[dict[str, Any]] = _chunks(label, extracted) if extracted else [{"label": label, "text": "[Visual/scanned PDF page: no embedded text]"}]
                for chunk in page_chunks:
                    chunk["visual"] = {"kind": "pdf_page", "path": str(path), "page": number}
                chunks.extend(page_chunks)
        return chunks

    def _docx(self, path: Path):
        try:
            from docx import Document
        except ImportError as exc:
            raise ValueError("Word support requires python-docx. Run: python -m pip install -r requirements.txt") from exc
        document = Document(path)
        import rule_documents
        text = "\n\n".join(text for paragraph in document.paragraphs
                           if (text := rule_documents.paragraph_text(paragraph)).strip())
        chunks = _chunks(path.name, text)
        for number, table in enumerate(document.tables, start=1):
            rows = [[str(cell.text).strip().replace("\n", " ") for cell in row.cells] for row in table.rows]
            if not rows:
                continue
            for part in _table(path.name, rows, title=f"Table {number}:"):
                # Small tables share an excerpt with what stands before them.
                if "lead" not in part and chunks and len(chunks[-1]["text"]) + 2 + len(part["text"]) <= MAX_CHUNK_CHARS:
                    chunks[-1]["text"] += "\n\n" + part["text"]
                else:
                    chunks.append(part)
        return _sectioned(path.name, chunks)

    def _excel(self, path: Path):
        try:
            import openpyxl  # noqa: F401
        except ImportError as exc:
            raise ValueError("Excel support requires openpyxl. Run: python -m pip install -r requirements.txt") from exc
        chunks = []
        sheets: dict[str, builtins.list[tuple[int, builtins.list[str]]]] = {}
        for sheet, number, row in excel_rows(path, last=MAX_EXCEL_ROWS_PER_SHEET + 1):
            rows = sheets.setdefault(sheet, [])
            if number > MAX_EXCEL_ROWS_PER_SHEET:
                rows.append((number, [f"[Stopped after {MAX_EXCEL_ROWS_PER_SHEET} rows]"]))
                continue
            values = [str(value).replace("\n", " ")[:500] if value is not None else "" for value in row]
            if any(values):
                rows.append((number, values))
        for sheet, rows in sheets.items():
            header = _header([values for _number, values in rows])
            # Keep ranges small enough that the matching rows can also be
            # rendered as a visual table for the model when needed.
            for start in range(0, len(rows), 80):
                part = rows[start:start + 80]
                numbers = [number for number, _values in part]
                range_chunks = _table("", [values for _number, values in part], numbers)
                for chunk in range_chunks:
                    own = [int(number) for number in re.findall(r"(?m)^Row (\d+):", chunk["text"])]
                    first, last = (own[0], own[-1]) if own else (numbers[0], numbers[-1])
                    chunk["label"] = f"{path.name} — sheet {sheet}, rows {first}-{last}"
                    chunk["visual"] = {"kind": "excel_range", "path": str(path), "sheet": sheet, "start_row": first, "end_row": last}
                    chunk.pop("lead", None)
                    if header is not None and rows[header][0] < first:
                        chunk["lead"] = (f"Row {rows[header][0]}: " + " | ".join(rows[header][1]))[:MAX_LEAD_CHARS]
                chunks.extend(range_chunks)
        return chunks

    def _csv(self, path: Path):
        text = read_local_text(path).lstrip("\ufeff")
        lines = text.splitlines()
        sample = "\n".join(lines[:20])
        delimiter = max(",;\t", key=sample.count)  # a German Excel writes semicolons
        rows = []
        for number, row in enumerate(csv.reader(lines, delimiter=delimiter), start=1):
            if number > MAX_EXCEL_ROWS_PER_SHEET:
                rows.append([f"[Stopped after {MAX_EXCEL_ROWS_PER_SHEET} rows]"])
                break
            rows.append([cell[:500] for cell in row])
        return _row_ranges(path.name, _table(path.name, rows, builtins.list(range(1, len(rows) + 1))))

    @staticmethod
    def _pdf_page_count(path: Path) -> int:
        import fitz
        with fitz.open(path) as document:
            return len(document)

    @classmethod
    def _render_pdf_page(cls, path: Path, page_number: int, cache_dir: Path):
        import fitz
        key = hashlib.sha256(f"{path}|{path.stat().st_mtime_ns}".encode()).hexdigest()[:10]
        with fitz.open(path) as document:
            page = document[page_number - 1]
            scale = min(180 / 72, 2200 / max(page.rect.width, page.rect.height))
            pix = page.get_pixmap(matrix=fitz.Matrix(scale, scale), alpha=False)
        return cls._save_safe_jpeg(pix, cache_dir / f"{key}_p{page_number}_overview.jpg")

    @classmethod
    def _render_pdf_title_block(cls, path: Path, page_number: int, cache_dir: Path):
        """Render the usual lower-right title-block area separately at legible size."""
        import fitz
        key = hashlib.sha256(f"{path}|{path.stat().st_mtime_ns}".encode()).hexdigest()[:10]
        with fitz.open(path) as document:
            page = document[page_number - 1]
            rect = page.rect
            clip = fitz.Rect(rect.x0 + rect.width * .55, rect.y0 + rect.height * .66, rect.x1, rect.y1)
            scale = min(250 / 72, 1900 / max(clip.width, clip.height))
            pix = page.get_pixmap(matrix=fitz.Matrix(scale, scale), clip=clip, alpha=False)
        return cls._save_safe_jpeg(pix, cache_dir / f"{key}_p{page_number}_title_block.jpg", max_bytes=420_000, max_edge=1700)

    @classmethod
    def _prepare_image(cls, source: Path, cache_dir: Path, max_bytes=MAX_VISUAL_BYTES_PER_FILE, max_edge=2000):
        key = hashlib.sha256(f"{source}|{source.stat().st_mtime_ns}|{max_bytes}|{max_edge}".encode()).hexdigest()[:12]
        target = cache_dir / f"image_{key}.jpg"
        if target.exists() and target.stat().st_size <= max_bytes:
            return target
        from PIL import Image
        with Image.open(source) as image:
            image.load()
            return cls._save_image_jpeg(image, target, max_bytes=max_bytes, max_edge=max_edge)

    @classmethod
    def _save_safe_jpeg(cls, pix, target: Path, max_bytes=MAX_VISUAL_BYTES_PER_FILE, max_edge=2000):
        if target.exists() and target.stat().st_size <= max_bytes:
            return target
        from PIL import Image
        with Image.open(io.BytesIO(pix.tobytes("png"))) as image:
            image.load()
            return cls._save_image_jpeg(image, target, max_bytes=max_bytes, max_edge=max_edge)

    @staticmethod
    def _save_image_jpeg(image, target: Path, max_bytes=MAX_VISUAL_BYTES_PER_FILE, max_edge=2000):
        """Bound both resolution and bytes; return None if an upload-safe copy fails."""
        target.parent.mkdir(parents=True, exist_ok=True)
        if image.mode in ("RGBA", "LA", "PA") or "transparency" in image.info:
            # Transparent CAD screenshots: white behind them; a plain conversion makes it black.
            from PIL import Image
            image = image.convert("RGBA")
            image = Image.alpha_composite(Image.new("RGBA", image.size, "white"), image)
        rgb = image.convert("RGB")
        for edge in (max_edge, 1700, 1450, 1200, 1000, 850):
            for quality in (84, 74, 64, 54):
                candidate = rgb.copy()
                candidate.thumbnail((edge, edge))
                candidate.save(target, "JPEG", quality=quality, optimize=True, progressive=True)
                if target.stat().st_size <= max_bytes:
                    return target
        target.unlink(missing_ok=True)
        return None

    @staticmethod
    def _render_excel_range(path: Path, visual: dict, cache_dir: Path):
        from PIL import Image, ImageDraw, ImageFont
        sheet_name = visual["sheet"]
        start = int(visual["start_row"])
        end = int(visual["end_row"])
        key = hashlib.sha256(f"{path}|{path.stat().st_mtime_ns}|{sheet_name}|{start}|{end}|v2".encode()).hexdigest()[:12]
        target = cache_dir / f"excel_{key}.png"
        if target.exists():
            return target
        values = [["" if value is None else str(value).replace("\n", " ")[:36] for value in row[:12]]
                  for sheet, number, row in excel_rows(path, sheet_name, start, end)]
        font = ImageFont.load_default()
        cell_w, cell_h = 130, 22
        columns = max(1, max((len(row) for row in values), default=1))
        image = Image.new("RGB", (columns * cell_w + 20, (len(values) + 2) * cell_h + 20), "white")
        draw = ImageDraw.Draw(image)
        draw.text((8, 4), f"{path.name} | {sheet_name} | rows {start}-{end}", fill="black", font=font)
        for r, row in enumerate(values):
            for c in range(columns):
                x, y = 8 + c * cell_w, 24 + r * cell_h
                draw.rectangle((x, y, x + cell_w, y + cell_h), outline="#808080")
                draw.text((x + 3, y + 4), row[c] if c < len(row) else "", fill="black", font=font)
        image.save(target)
        return target

