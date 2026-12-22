"""Rule files as the model receives them: Word/PDF converted to text, pictures read by OCR, saved versions.

The batch sends the rule text as it is (the thesis way).  For a Word or PDF file the
text is what the program extracts, so the extraction must keep what rules depend on:

- Word: paragraphs and tables in order, with the automatic numbering written out
  ("1.2 ...", "a) ..."), and the text of text boxes;
- PDF: page by page, each page headed "--- Seite N ---".

That extraction is fixed (no OCR), so the same file always gives the same text.
The rule preview converts more: it reads the pictures in the file with OCR and
puts their text, marked, where the picture is; pictures without readable text
(flow charts) are marked for a description by the model.  That converted text is
only sent after the user has checked it and saved it as a version (a .txt in
AI_Bot_State/rule_versions); the original file is never changed.
"""

from __future__ import annotations

import hashlib
import io
import json
import re
from datetime import datetime
from pathlib import Path
from typing import Any, Callable

OcrFn = Callable[[Path], tuple[str, str]]  # image file -> (text, status)
MIN_PICTURE_EDGE = 80          # logos and icons below this are skipped
MIN_OCR_LETTERS = 20           # fewer letters: the picture needs a description
VERSION_NAME = re.compile(r"^(?P<stem>.+)_v(?P<n>\d+)$")

# -- Word ---------------------------------------------------------------------------------

_W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
_R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
_NS = {"w": _W, "a": "http://schemas.openxmlformats.org/drawingml/2006/main", "r": _R,
       "v": "urn:schemas-microsoft-com:vml"}


def _roman(number: int) -> str:
    values = [(1000, "m"), (900, "cm"), (500, "d"), (400, "cd"), (100, "c"), (90, "xc"), (50, "l"), (40, "xl"),
              (10, "x"), (9, "ix"), (5, "v"), (4, "iv"), (1, "i")]
    out = ""
    for value, letters in values:
        while number >= value:
            out, number = out + letters, number - value
    return out


def _letters(number: int) -> str:
    out = ""
    while number > 0:
        number, rest = divmod(number - 1, 26)
        out = chr(97 + rest) + out
    return out


def _format_number(value: int, fmt: str) -> str:
    if fmt in ("lowerLetter",):
        return _letters(value)
    if fmt in ("upperLetter",):
        return _letters(value).upper()
    if fmt in ("lowerRoman",):
        return _roman(value)
    if fmt in ("upperRoman",):
        return _roman(value).upper()
    if fmt == "none":
        return ""
    return str(value)  # decimal and everything else


class _Numbering:
    """Word's automatic list numbers, counted in document order."""

    def __init__(self, document: Any):
        self.levels: dict[str, dict[int, dict[str, Any]]] = {}
        self.num_to_abstract: dict[str, str] = {}
        self.overrides: dict[tuple[str, int], int] = {}
        self.counters: dict[str, list[int]] = {}
        try:
            root = document.part.numbering_part.element
        except Exception:  # no numbering in this document
            return
        for abstract in root.findall(f"{{{_W}}}abstractNum"):
            key = abstract.get(f"{{{_W}}}abstractNumId")
            levels = {}
            for lvl in abstract.findall(f"{{{_W}}}lvl"):
                level = int(lvl.get(f"{{{_W}}}ilvl", "0"))

                def value(tag: str, default: str = "") -> str:
                    node = lvl.find(f"{{{_W}}}{tag}")
                    return node.get(f"{{{_W}}}val", default) if node is not None else default
                levels[level] = {"fmt": value("numFmt", "decimal"), "text": value("lvlText", f"%{level + 1}."),
                                 "start": int(value("start", "1") or 1)}
            self.levels[key] = levels
        for num in root.findall(f"{{{_W}}}num"):
            num_id = num.get(f"{{{_W}}}numId")
            abstract = num.find(f"{{{_W}}}abstractNumId")
            if abstract is not None:
                self.num_to_abstract[num_id] = abstract.get(f"{{{_W}}}val")
            for override in num.findall(f"{{{_W}}}lvlOverride"):
                start = override.find(f"{{{_W}}}startOverride")
                if start is not None:
                    self.overrides[(num_id, int(override.get(f"{{{_W}}}ilvl", "0")))] = int(start.get(f"{{{_W}}}val"))

    def label(self, paragraph: Any) -> str:
        num_pr = paragraph._p.find(f"{{{_W}}}pPr/{{{_W}}}numPr")
        if num_pr is None:
            style = getattr(paragraph, "style", None)
            num_pr = style.element.find(f"{{{_W}}}pPr/{{{_W}}}numPr") if style is not None else None
        if num_pr is None:
            return ""
        num_node, level_node = num_pr.find(f"{{{_W}}}numId"), num_pr.find(f"{{{_W}}}ilvl")
        num_id = num_node.get(f"{{{_W}}}val") if num_node is not None else None
        level = int(level_node.get(f"{{{_W}}}val", "0")) if level_node is not None else 0
        abstract = self.num_to_abstract.get(num_id or "")
        levels = self.levels.get(abstract or "")
        if not levels or num_id == "0" or level not in levels:
            return ""
        counters = self.counters.setdefault(abstract, [0] * 9)
        start = self.overrides.get((num_id, level), levels[level]["start"])
        counters[level] = start if counters[level] == 0 else counters[level] + 1
        for deeper in range(level + 1, 9):
            counters[deeper] = 0
        spec = levels[level]
        if spec["fmt"] == "bullet":
            return "•"
        text = spec["text"]
        for index in range(level + 1):
            info = levels.get(index, {"fmt": "decimal", "start": 1})
            value = counters[index] or info["start"]
            text = text.replace(f"%{index + 1}", _format_number(value, info["fmt"]))
        return text.strip()


def paragraph_text(paragraph: Any) -> str:
    """The text as Word shows it.  python-docx leaves out inserted text that is still marked as a
    tracked change, and text inside content controls."""
    element = paragraph._p
    if all(element.find(f".//w:{tag}", _NS) is None for tag in ("ins", "moveTo", "sdt", "smartTag")):
        return paragraph.text
    skipped = {f"{{{_W}}}{tag}" for tag in ("del", "moveFrom", "txbxContent", "pict", "drawing")}
    out: list[str] = []

    def walk(node: Any) -> None:
        for child in node:
            if child.tag in skipped:
                continue
            if child.tag == f"{{{_W}}}t":
                out.append(child.text or "")
            elif child.tag == f"{{{_W}}}tab":
                out.append("\t")
            elif child.tag in (f"{{{_W}}}br", f"{{{_W}}}cr"):
                out.append("\n")
            elif child.tag != f"{{{_W}}}pPr":
                walk(child)
    walk(element)
    return "".join(out)


def cell_text(cell: Any) -> str:
    """One table cell in one line, with the rows of a table inside it."""
    parts = [paragraph_text(paragraph).strip() for paragraph in cell.paragraphs]
    parts += ["; ".join(row_text(row)) for table in cell.tables for row in table.rows]
    return " ".join(part.replace("\n", " ") for part in parts if part)


def row_text(row: Any) -> list[str]:
    """The cells of a row in their columns: a merged cell once, an empty cell stays empty."""
    cells, seen = [], set()
    for cell in row.cells:
        if cell._tc not in seen:
            seen.add(cell._tc)
            cells.append(cell_text(cell))
    return cells if any(cells) else []


def body_children(element: Any) -> Any:
    """Paragraphs and tables in order, also those inside content controls (not a table of contents)."""
    for child in element.iterchildren():
        if child.tag == f"{{{_W}}}sdt":
            gallery = child.find("w:sdtPr/w:docPartObj/w:docPartGallery", _NS)
            if gallery is not None and gallery.get(f"{{{_W}}}val") == "Table of Contents":
                continue
            content = child.find("w:sdtContent", _NS)
            if content is not None:
                yield from body_children(content)
        else:
            yield child


def _docx_blocks(path: Path) -> tuple[list[dict[str, Any]], Any]:
    """Word body in order: {"text"} blocks and {"image": rel id} blocks right after their paragraph."""
    try:
        from docx import Document
        from docx.table import Table
        from docx.text.paragraph import Paragraph
    except ImportError as exc:
        raise ValueError("Word rule files need python-docx (requirements.txt).") from exc
    document = Document(str(path))
    numbering = _Numbering(document)
    blocks: list[dict[str, Any]] = []

    def pictures(element: Any) -> list[str]:
        ids = [blip.get(f"{{{_R}}}embed") for blip in element.iterfind(".//a:blip", _NS)]
        ids += [data.get(f"{{{_R}}}id") for data in element.iterfind(".//v:imagedata", _NS)]
        return [rel for rel in ids if rel]

    def boxes(element: Any) -> list[str]:
        out = []
        for box in element.iterfind(".//w:txbxContent", _NS):
            text = " ".join(t.text or "" for t in box.iterfind(".//w:t", _NS)).strip()
            if text and text not in out:
                out.append(text)
        return out

    for child in body_children(document.element.body):
        if child.tag == f"{{{_W}}}p":
            paragraph = Paragraph(child, document._body)
            text = paragraph_text(paragraph).strip()
            label = numbering.label(paragraph) if text else ""
            if text:
                blocks.append({"text": f"{label} {text}" if label else text})
            for box in boxes(child):
                blocks.append({"text": f"[Textfeld] {box}"})
            for rel in pictures(child):
                blocks.append({"image": rel})
        elif child.tag == f"{{{_W}}}tbl":
            for row in Table(child, document._body).rows:
                cells = row_text(row)
                if cells:
                    blocks.append({"text": " | ".join(cells)})
                for rel in pictures(row._tr):
                    blocks.append({"image": rel})
    return blocks, document


def docx_text(path: Path) -> str:
    """The fixed Word extraction (no OCR): what the batch sends for a .docx rule file."""
    blocks, _document = _docx_blocks(path)
    return "\n".join(block["text"] for block in blocks if "text" in block)


# -- PDF ------------------------------------------------------------------------------------

def _fitz():
    try:
        import fitz
    except ImportError as exc:
        raise ValueError("PDF rule files need PyMuPDF (requirements.txt).") from exc
    return fitz


def pdf_text(path: Path) -> str:
    """The fixed PDF extraction (no OCR): pages headed '--- Seite N ---'."""
    fitz = _fitz()
    parts, any_text = [], False
    with fitz.open(str(path)) as document:
        for number, page in enumerate(document, start=1):
            text = page.get_text("text").strip()
            any_text = any_text or bool(text)
            parts.append(f"--- Seite {number} ---" + (f"\n{text}" if text else ""))
    return "\n\n".join(parts) if any_text else ""  # a scan without text layer: no text at all


# -- conversion with pictures ---------------------------------------------------------------

def _letters_in(text: str) -> int:
    return sum(1 for char in text if char.isalpha())


def _picture_size(data: bytes) -> tuple[int, int]:
    try:
        from PIL import Image
        with Image.open(io.BytesIO(data)) as image:
            return image.size
    except Exception:
        return (0, 0)


class _Pictures:
    """Saves pictures once, skips small and repeated ones, reads them with OCR."""

    def __init__(self, folder: Path, ocr: OcrFn | None):
        self.folder, self.ocr = folder, ocr
        self.items: list[dict[str, Any]] = []
        self.seen: set[str] = set()
        self.skipped_small = self.duplicates = 0
        self.ocr_available = ocr is not None

    def add(self, data: bytes, ext: str, page: int | None, *, whole_page: bool = False) -> dict[str, Any] | None:
        digest = hashlib.sha256(data).hexdigest()
        if digest in self.seen:
            self.duplicates += 1
            return None
        width, height = _picture_size(data)
        if not whole_page and (width < MIN_PICTURE_EDGE or height < MIN_PICTURE_EDGE):
            self.skipped_small += 1
            return None
        self.seen.add(digest)
        number = len(self.items) + 1
        file = self.folder / f"bild_{number}.{ext}"
        file.write_bytes(data)
        text, status = ("", "unavailable")
        if self.ocr is not None:
            text, status = self.ocr(file)
            if str(status).startswith("unavailable"):
                self.ocr_available = False
        text = (text or "").strip()
        state = ("ocr" if _letters_in(text) >= MIN_OCR_LETTERS else "describe") if self.ocr_available else "no_ocr"
        item = {"id": number, "page": page, "file": file.name, "ocr_text": text, "state": state,
                "whole_page": whole_page}
        self.items.append(item)
        return item


def picture_label(item: dict[str, Any]) -> str:
    where = f" auf Seite {item['page']}" if item.get("page") else ""
    noun = f"Seite {item['page']} (ganze Seite)" if item.get("whole_page") else f"Bild {item['id']}{where}"
    return noun


def picture_marker(item: dict[str, Any]) -> str:
    """The marked text for one picture, as it stands in the converted rules."""
    label = picture_label(item)
    if item["state"] == "ocr":
        return f"[{label} – OCR]\n{item['ocr_text']}\n[Ende {label}]"
    if item["state"] == "described":
        return f"[{label} – vom Modell beschrieben, bitte prüfen]\n{item['description']}\n[Ende {label}]"
    if item["state"] == "no_ocr":
        return f"[{label} – nicht gelesen: OCR fehlt]"
    return f"[{label} – kein Text erkannt, bitte beschreiben]"


def convert(path: Path, cache: Path, ocr: OcrFn | None) -> dict[str, Any]:
    """{"text", "base_text", "pictures", "report"} for the rule preview; cached per file content.

    base_text is the fixed extraction the batch sends for this file; text adds the
    pictures (OCR or marked for a description)."""
    from rule_files import read_rule_text
    data = path.read_bytes()
    folder = cache / hashlib.sha256(data).hexdigest()[:32]
    saved = folder / "conversion.json"
    if saved.is_file():
        try:
            return json.loads(saved.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            pass
    folder.mkdir(parents=True, exist_ok=True)
    try:
        base = read_rule_text(path)
    except ValueError:
        if path.suffix.lower() != ".pdf":
            raise
        base = ""  # a scanned PDF: only OCR can read it
    suffix = path.suffix.lower()
    pictures = _Pictures(folder, ocr)
    report: dict[str, Any] = {"kind": suffix.lstrip("."), "pages_without_text": [], "numbered": 0, "text_boxes": 0}
    if suffix == ".docx":
        blocks, document = _docx_blocks(path)
        parts = []
        for block in blocks:
            if "text" in block:
                parts.append(block["text"])
                report["text_boxes"] += block["text"].startswith("[Textfeld]")
                continue
            part = document.part.related_parts.get(block["image"])
            if part is None:
                continue
            ext = Path(getattr(part, "partname", "x.png")).suffix.lstrip(".") or "png"
            item = pictures.add(part.blob, ext, None)
            if item:
                parts.append(picture_marker(item))
        text = "\n".join(parts)
        report["numbered"] = sum(1 for line in base.splitlines() if re.match(r"^(\d+(\.\d+)*\.?|[a-z]\)|[ivx]+\.|•)\s", line))
    elif suffix == ".pdf":
        fitz = _fitz()
        parts = []
        with fitz.open(str(path)) as document:
            for number, page in enumerate(document, start=1):
                page_text = page.get_text("text").strip()
                block = [f"--- Seite {number} ---"] + ([page_text] if page_text else [])
                if not page_text:
                    report["pages_without_text"].append(number)
                    item = pictures.add(page.get_pixmap(dpi=200).tobytes("png"), "png", number, whole_page=True)
                    if item:
                        block.append(picture_marker(item))
                else:
                    for image in page.get_images(full=True):
                        try:
                            extracted = document.extract_image(image[0])
                        except Exception:
                            continue
                        item = pictures.add(extracted["image"], extracted.get("ext") or "png", number)
                        if item:
                            block.append(picture_marker(item))
                parts.append("\n".join(block))
        text = "\n\n".join(parts)
    else:
        text = base
    report.update(pictures=len(pictures.items), skipped_small=pictures.skipped_small, duplicates=pictures.duplicates,
                  ocr_available=pictures.ocr_available if pictures.items else (ocr is not None),
                  read=sum(1 for item in pictures.items if item["state"] == "ocr"),
                  describe=sum(1 for item in pictures.items if item["state"] == "describe"))
    result = {"text": text, "base_text": base, "pictures": pictures.items, "report": report}
    if report["ocr_available"]:  # without OCR the file is read again once OCR is there
        saved.write_text(json.dumps(result, ensure_ascii=False), encoding="utf-8")
    return result


def picture_file(path: Path, cache: Path, number: int) -> Path:
    """The saved picture number of a converted rule file (KeyError when there is none)."""
    folder = cache / hashlib.sha256(path.read_bytes()).hexdigest()[:32]
    found = [file for file in folder.glob(f"bild_{int(number)}.*") if file.is_file()]
    if not found:
        raise KeyError(number)
    return found[0]


DESCRIBE_SYSTEM = ("You turn one picture from a classification codebook (a flow chart, decision tree or "
                   "diagram) into plain-text rules. Write in the language of the picture. State every "
                   "decision and its result as a short line, e.g. 'Hat Greifbacken und keinen Antrieb -> "
                   "Greifer'. Keep names exactly as written. Do not add rules that the picture does not show. "
                   "Answer with the text only.")
DESCRIBE_QUESTION = "Describe the decisions this picture shows as text rules."


# -- versions -------------------------------------------------------------------------------

def version_source(path: Path) -> Path | None:
    meta = path.with_suffix(".json")
    if VERSION_NAME.match(path.stem) and meta.is_file():
        try:
            return Path(json.loads(meta.read_text(encoding="utf-8"))["source"])
        except (OSError, ValueError, KeyError):
            return None
    return None


def save_version(rule_file: Path, text: str, folder: Path, original_text: str) -> Path:
    """The checked text as a new .txt version (name_vN.txt); the original is never changed."""
    from rule_files import FORMAT_MARKER
    text = text.strip()
    if not text:
        raise ValueError("rule_text_empty")
    if FORMAT_MARKER in original_text and FORMAT_MARKER not in text:
        raise ValueError("rule_format_removed")
    source = version_source(rule_file) or rule_file
    match = VERSION_NAME.match(rule_file.stem)
    stem = match["stem"] if match and version_source(rule_file) else source.stem
    folder.mkdir(parents=True, exist_ok=True)
    taken = [int(m["n"]) for p in folder.glob(f"{stem}_v*.txt") if (m := VERSION_NAME.match(p.stem)) and m["stem"] == stem]
    target = folder / f"{stem}_v{max(taken, default=1) + 1}.txt"
    target.write_text(text + "\n", encoding="utf-8")
    target.with_suffix(".json").write_text(json.dumps(
        {"source": str(source), "based_on": str(rule_file), "created": datetime.now().astimezone().isoformat(timespec="seconds"),
         "sha256": hashlib.sha256(text.encode("utf-8")).hexdigest()}, ensure_ascii=False, indent=1), encoding="utf-8")
    return target
