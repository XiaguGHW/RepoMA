"""Batch classification of Baugruppen (PDF, image or text input).

Rebuilds the three thesis batch scripts (``docs/batch_classification_spec.md``):
same row selection, file discovery, prompts, request-size reduction stages,
answer parsing and result sheet ("Sheet1").  Differences on purpose:

* all modes send the user prompt with real line breaks;
* an empty name cell is sent as an empty string (not "nan");
* a run can be repeated N times (one result file per run) and resumed;
* all rows are classified by default (no prompt_engineering column needed);
* a request error (HTTP error / connection error) is marked "ERROR: ..."
  (the scripts marked an error with a JSON body as SUCCESS);
* a row without a predicted label is sent again automatically, up to
  ``--retry-rounds`` (default 2) extra rounds after each run and again on
  resume; rows still without a label are listed with their folder path
  in the sheet "Missing_Labels" and on the console;
* the scripts' three evaluation sheets are not produced (evaluation is a
  separate step against an editable ground-truth version).

Command line::

    python batch_classification.py --mode pdf --input-excel input/Experiment_Dataset.xlsx \
        --prompt-file prompts/P1.txt --model gemini-2.5-pro --runs 10
"""

from __future__ import annotations

import argparse
import ast
import concurrent.futures
import json
import logging
import os
import re
import sys
import tempfile
import threading
import time
import uuid
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any

import pdf_compress
import rule_files
from batch_requests import CLAUDE_RAW_PDF_LIMIT_MB, BatchConnector
from request_runtime import proxy_idle_seconds

APP_DIR = Path(__file__).resolve().parent
MODES = ("pdf", "image", "text")
SUPPORTED_EXTENSIONS = {"pdf": {".pdf"}, "image": {".png", ".jpg", ".jpeg", ".bmp", ".webp"}, "text": {".txt"}}
DEFAULT_SHEET = "Experiment_Dataset"
DEFAULT_MAX_OUTPUT_TOKENS = 10000
DEFAULT_MAX_WORKERS = 4
CONVERTED_PDF_IMAGES = "converted_pdf_images"

CANONICAL_CLASS_ORDER = ("Lineareinheit", "Gantry", "Greifer", "Umsetzeinheit", "Roboter",
                         "Rotationseinheit", "Keine der verfügbaren Klassen")
LABEL_ALIASES = {
    "lineareinheit": "Lineareinheit",
    "gantry": "Gantry",
    "multi achs system gantry": "Gantry",
    "greifer": "Greifer",
    "umsetzeinheit": "Umsetzeinheit",
    "kombinierte einheit": "Umsetzeinheit",
    "umsetzeinheit/kombinierte einheit": "Umsetzeinheit",
    "umsetzeinheit kombinierte einheit": "Umsetzeinheit",
    "roboter": "Roboter",
    "rotationseinheit": "Rotationseinheit",
    "keine der verfügbaren klassen": "Keine der verfügbaren Klassen",
    "keine der verfugbaren klassen": "Keine der verfügbaren Klassen",
}

_TOO_LARGE_FILES = ("413", "request entity too large", "toobigbody", "body buffer overflow", "maximum of 100",
                    "too many total text bytes", "payload too large", "request payload size exceeds",
                    "too many images", "maximum number of images", "image exceeds", "context_length_exceeded",
                    "prompt is too long", "exceeds the maximum number of tokens")
TOO_LARGE_PATTERNS = {"pdf": _TOO_LARGE_FILES, "image": _TOO_LARGE_FILES, "text": ("413", "request entity too large")}
POSSIBLE_CLASS_KEYS = {
    "pdf": ("possible_classes_if_ambiguous", "possible_classes", "zweitwahl"),
    "image": ("possible_classes_if_ambiguous", "possible_classes", "zweitwahl"),
    "text": ("possible_classes_if_ambiguous", "possible_classes", "zweitwahl", "alternative_classes"),
}
STAGE1_TOTAL_LIMIT = 100
CAP_STEPS = (50, 25, 10)  # pages per file or folder tried one after the other when a request is too large
CAP_PAGES = CAP_STEPS[-1]
MIN_PAGES = 4
COMPRESS_FROM_BYTES = 300_000  # smaller PDFs are not worth the time

OUTPUT_COLUMNS = (
    "Predicted_Label", "Reasoning", "Confidence_Percent", "Possible_Classes_If_Ambiguous", "Processing_Status",
    "JSON_Parse_Status", "Files_Used", "Pages_Sent_Status", "Session_ID", "File_Count", "Prompt_Config",
    "Prompt_File", "Raw_Model_Response", "Retry_Round", "Run_Model", "Run_Timestamp", "Temperature",
    "Token_Usage_JSON",
)
PREFERRED_ORDER = (
    "prompt_engineering", "SAP-Nummer", "Teamcenter", "Benennung (E)", "Benennung (D)", "Ground Truth", "Register",
    "Weitere zulässige Ground Truth", "Predicted_Label", "Reasoning", "Confidence_Percent",
    "Possible_Classes_If_Ambiguous", "Processing_Status", "JSON_Parse_Status", "Files_Used", "Pages_Sent_Status",
    "Session_ID",
)
RESULT_COLUMNS = {"Predicted_Label", "Reasoning", "Confidence_Percent", "Possible_Classes_If_Ambiguous",
                  "JSON_Parse_Status", "Processing_Status"}
TECHNICAL_COLUMNS = {"Data_Folder_Path", "Files_Used", "Raw_Model_Response", "Token_Usage_JSON", "Prompt_File",
                     "Run_Timestamp", "Session_ID"}
COLUMN_WIDTHS = {
    "prompt_engineering": 18, "SAP-Nummer": 16, "Teamcenter": 16, "Benennung (E)": 22, "Benennung (D)": 22,
    "Ground Truth": 26, "Register": 10, "Weitere zulässige Ground Truth": 30, "Predicted_Label": 24,
    "Reasoning": 55, "Confidence_Percent": 18, "Possible_Classes_If_Ambiguous": 32, "Processing_Status": 30,
    "JSON_Parse_Status": 20, "Files_Used": 55, "Session_ID": 38,
}
HEADER_FILL, RESULT_FILL, TECHNICAL_FILL = "1F4E78", "2F75B5", "7F8C8D"
DEFAULT_RETRY_ROUNDS = 2
LOCKED_TRIES, LOCKED_PAUSE = 5, 1.0  # at the end of a run, while the result file is open in Excel
MISSING_SHEET = "Missing_Labels"
MISSING_COLUMNS = ("SAP-Nummer", "Teamcenter", "Benennung (D)", "Benennung (E)", "Data_Folder_Path",
                   "Processing_Status", "Retry_Round")
# Error strings the connector returns instead of an answer (see batch_requests).
REQUEST_ERROR_PREFIXES = ("HTTP error ", "Error: ", "Error after ")


# -- small helpers ---------------------------------------------------------

def clean_cell_text(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, float) and value != value:  # NaN
        return ""
    return str(value).strip()


def canonical_class_label(value: Any) -> str:
    text_value = clean_cell_text(value)
    if not text_value:
        return ""
    if text_value.casefold() in LABEL_ALIASES:
        return LABEL_ALIASES[text_value.casefold()]
    key = re.sub(r"[^a-z0-9äöüß]+", " ", text_value.casefold())
    return LABEL_ALIASES.get(" ".join(key.split()), "")


def canonicalize_label_collection(value: Any) -> set[str]:
    """Several class names separated by line breaks, ';', ',' or '|'.

    The thesis scripts split on ``r"[\\\\n;,|]+"``, which also splits on a
    backslash and on every lowercase "n" and so loses most class names; this
    splits on real separators only.
    """
    text_value = clean_cell_text(value)
    if not text_value:
        return set()
    if "umsetzeinheit/kombinierte einheit" in text_value.casefold():
        return {"Umsetzeinheit"}
    labels = (canonical_class_label(part) for part in re.split(r"[\n;,|]+", text_value))
    return {label for label in labels if label}


def parse_possible_classes(value: Any) -> set[str]:
    text_value = clean_cell_text(value)
    if not text_value or text_value.casefold() in ("na", "n/a"):
        return set()
    if text_value.startswith("[") and text_value.endswith("]"):
        try:
            parsed = ast.literal_eval(text_value)
        except (ValueError, SyntaxError):
            parsed = None
        if isinstance(parsed, list):
            return canonicalize_label_collection(", ".join(str(item) for item in parsed))
    return canonicalize_label_collection(text_value)


def natural_sort_key(text: Any) -> list[Any]:
    return [int(part) if part.isdigit() else part for part in re.split(r"(\d+)", str(text).casefold())]


def parse_json_response(raw_response: Any) -> tuple[dict[str, Any] | None, str]:
    raw = str(raw_response).strip()
    candidates = [raw]
    fence = re.escape("`" * 3)
    if raw.startswith("`" * 3):
        candidates.append(re.sub(rf"^{fence}(?:json)?\s*|\s*{fence}$", "", raw, flags=re.IGNORECASE))
    start, end = raw.find("{"), raw.rfind("}")
    if start >= 0 and end > start:
        candidates.append(raw[start:end + 1])
    for candidate in candidates:
        try:
            parsed = json.loads(candidate)
        except json.JSONDecodeError:
            continue
        if isinstance(parsed, dict):
            return parsed, "SUCCESS"
        return None, "JSON_IS_NOT_OBJECT"
    return None, "INVALID_JSON"


def json_value(payload: dict[str, Any] | None, *keys: str) -> Any:
    if payload is None:
        return None
    lowered = {str(key).casefold(): value for key, value in payload.items()}
    for key in keys:
        if key.casefold() in lowered:
            return lowered[key.casefold()]
    return None


def label_value(value: Any) -> Any:
    """The class name of an answer; some models put the one name into a list."""
    if isinstance(value, list) and len(value) == 1 and isinstance(value[0], str):
        return value[0]
    return value


def normalise_possible_classes(value: Any) -> Any:
    if value is None:
        return None
    if isinstance(value, list):
        return json.dumps(value, ensure_ascii=False)
    return str(value)


def request_is_too_large(response: Any, mode: str) -> bool:
    text = str(response).casefold()
    if not any(pattern in text for pattern in TOO_LARGE_PATTERNS[mode]):
        return False
    # "413" also occurs in part numbers (AVENTICS R413...): an answer with a class label is an answer.
    if str(response).startswith(REQUEST_ERROR_PREFIXES):
        return True
    return not clean_cell_text(json_value(parse_json_response(response)[0], "class_label", "class"))


def build_question(mode: str, row: dict[str, Any], text_content: str = "") -> str:
    english_name = clean_cell_text(row.get("Benennung (E)"))
    german_name = clean_cell_text(row.get("Benennung (D)"))
    head = ("Klassifiziere die beigefügte Baugruppe gemäß den Systemanweisungen.\n"
            f"Benennung (E): {english_name}\n"
            f"Benennung (D): {german_name}\n\n")
    if mode == "text":
        return (head
                + "--- START OF BAUGRUPPE TECHNICAL TEXT ---\n"
                + f"{text_content}\n"
                + "--- END OF BAUGRUPPE TECHNICAL TEXT ---\n\n"
                + "Berücksichtige alle bereitgestellten technischen Informationen. "
                + "Gib ausschließlich das angeforderte JSON-Objekt zurück.")
    return (head
            + "Berücksichtige alle beigefügten technischen Dateien. "
            + "Gib ausschließlich das angeforderte JSON-Objekt zurück.")


def read_prompt(prompt_file: Path) -> str:
    if not prompt_file.is_file():
        raise FileNotFoundError(f"Prompt file not found: {prompt_file}")
    text = prompt_file.read_text(encoding="utf-8").strip()
    if not text:
        raise ValueError(f"Prompt file is empty: {prompt_file}")
    return text


# -- dataset ----------------------------------------------------------------

@dataclass
class Dataset:
    columns: list[str]
    rows: list[dict[str, Any]]


def load_dataset(path: Path, sheet_name: str = DEFAULT_SHEET) -> Dataset:
    """Excel sheet as strings (like pandas dtype=str); empty cells stay None."""
    from openpyxl import load_workbook
    workbook = load_workbook(path, read_only=True, data_only=True)
    try:
        if sheet_name not in workbook.sheetnames:
            raise ValueError(f"Sheet '{sheet_name}' not found. Available: {workbook.sheetnames}")
        values = list(workbook[sheet_name].iter_rows(values_only=True))
    finally:
        workbook.close()
    if not values:
        raise ValueError("No rows found for processing.")
    columns = [clean_cell_text(name) for name in values[0]]
    rows = []
    for raw in values[1:]:
        if raw is None or all(cell is None or clean_cell_text(cell) == "" for cell in raw):
            continue
        row = {}
        for name, cell in zip(columns, raw):
            if name:
                row[name] = None if cell is None or clean_cell_text(cell) == "" else str(cell)
        rows.append(row)
    return Dataset([name for name in columns if name], rows)


def find_column(columns: Iterable[str], expected: str) -> str:
    for name in columns:
        if str(name).strip().casefold() == expected.casefold():
            return name
    raise ValueError(f"Column '{expected}' is missing. Available: {list(columns)}")


SELECTIONS = ("all", "prompt_engineering", "exclude_prompt_engineering")


def select_rows(dataset: Dataset, selection: str = "all",
                max_rows: int | None = None) -> list[dict[str, Any]]:
    """selection: "all" (default), "prompt_engineering" or "exclude_prompt_engineering".

    Only the two prompt_engineering selections need that column."""
    if selection not in SELECTIONS:
        raise ValueError(f"selection must be one of {SELECTIONS}")
    find_column(dataset.columns, "Data_Folder_Path")
    if selection == "all":
        rows = list(dataset.rows)
        if not rows:
            raise ValueError("No rows found for processing.")
        return rows[:max_rows] if max_rows else rows
    column = find_column(dataset.columns, "prompt_engineering")

    def is_pe(row: dict[str, Any]) -> bool:
        return clean_cell_text(row.get(column)).casefold() == "yes"
    if selection == "exclude_prompt_engineering":
        rows = [row for row in dataset.rows if not is_pe(row)]
    else:
        rows = [row for row in dataset.rows if is_pe(row)]
    if not rows:
        raise ValueError("No rows found for processing.")
    return rows[:max_rows] if max_rows else rows


# -- file discovery ---------------------------------------------------------

def supported_files(folder: Path, mode: str) -> list[Path]:
    if not folder.is_dir():
        return []
    return [path for path in sorted(folder.rglob("*"))
            if path.is_file() and path.suffix.casefold() in SUPPORTED_EXTENSIONS[mode]]


@dataclass
class ImageGroup:
    doc_id: str
    doc_name: str
    pages: list[str]
    orig_size: int


def collect_image_doc_groups(root: Path) -> list[ImageGroup]:
    groups: dict[str, dict[str, Any]] = {}
    for img_path in supported_files(root, "image"):
        parent = img_path.parent
        if parent == root or parent.name.casefold() == CONVERTED_PDF_IMAGES:
            doc_id, doc_name = str(img_path), img_path.name
        else:
            doc_id = str(parent)
            rel_parts = list(parent.relative_to(root).parts)
            if len(rel_parts) > 1 and rel_parts[0].casefold() == CONVERTED_PDF_IMAGES:
                rel_parts = rel_parts[1:]
            doc_name = "/".join(rel_parts)
        group = groups.setdefault(doc_id, {"doc_name": doc_name, "pages": []})
        group["pages"].append(str(img_path))
    result = []
    for doc_id in sorted(groups, key=natural_sort_key):
        pages = sorted(groups[doc_id]["pages"], key=lambda p: natural_sort_key(Path(p).name))
        result.append(ImageGroup(doc_id, groups[doc_id]["doc_name"], pages,
                                 sum(os.path.getsize(page) for page in pages)))
    return result


# -- PDF helpers --------------------------------------------------------------

def pdf_page_count(path: str) -> int:
    try:
        import fitz  # type: ignore[import-not-found]
        with fitz.open(path) as document:
            return len(document)
    except Exception:
        return 1


def write_short_pdf(source: str, pages: int, folder: Path) -> str:
    import fitz  # type: ignore[import-not-found]
    target = folder / f"{Path(source).stem}_first_{pages}_pages.pdf"
    if target.exists():  # the same file name in another subfolder, or fewer pages of this file
        target = Path(tempfile.mkdtemp(dir=folder)) / target.name
    with fitz.open(source) as original, fitz.open() as reduced:
        reduced.insert_pdf(original, from_page=0, to_page=min(pages, len(original)) - 1)
        reduced.save(str(target))
    return str(target)


# -- one row ----------------------------------------------------------------

@dataclass
class RunSettings:
    mode: str
    model: str
    system_prompt: str
    prompt_file: Path
    temperature: float = 0.0
    max_output_tokens: int = DEFAULT_MAX_OUTPUT_TOKENS
    text_input_dir: Path | None = None
    session_id: str = ""
    run_timestamp: str = ""
    api_key: str = ""
    connector_factory: Callable[..., Any] = BatchConnector

    @property
    def generation_config(self) -> dict[str, Any]:
        return {"temperature": self.temperature, "topP": 0.95, "candidateCount": 1,
                "maxOutputTokens": self.max_output_tokens}


@dataclass
class Unit:
    """A PDF file or an image group: what the reduction stages work on."""
    name: str
    pages: list[str]          # image pages; a single PDF path for PDFs
    original_pages: int
    original_size: int
    current_pages: int = 0
    dropped: bool = False
    reduced_path: str = ""
    source: str = ""          # PDF: the file pages are taken from (the original or a smaller copy)
    source_pages: int = 0
    compressed: bool = False

    def __post_init__(self) -> None:
        self.current_pages = self.source_pages = self.original_pages
        self.source = self.pages[0] if self.pages else ""


class Reducer:
    """Stages for oversized requests (PDF files or image groups), keeping as many pages as possible:
    at most 100 pages together, then smaller pictures inside the files, then at most 50, 25 and 10 per file, then the biggest files down
    to 4 pages, then without the biggest files."""

    def __init__(self, mode: str, units: list[Unit], ask: Callable[[list[str]], str], temp_dir: Path | None,
                 smaller: Callable[[], bool] | None = None, compress_above: int | None = None):
        """``smaller()`` makes the files smaller without removing pages; False: nothing to gain.
        ``compress_above``: PDFs above this size are compressed before the first request."""
        self.mode, self.units, self.ask, self.temp_dir = mode, units, ask, temp_dir
        self.smaller, self.compress_above = smaller, compress_above
        self.noun_plural = "PDFs" if mode == "pdf" else "folders"
        self.noun = "PDF" if mode == "pdf" else "folder"
        self.status = "Full Document"

    def _sent_files(self) -> list[str]:
        files: list[str] = []
        for unit in self.units:
            if unit.dropped:
                continue
            if self.mode == "pdf":
                files.append(self.pdf_path(unit))
            else:
                files.extend(unit.pages[:unit.current_pages])
        return files

    def pdf_path(self, unit: Unit) -> str:
        """The PDF with the pages to send now."""
        if unit.current_pages >= unit.source_pages:
            return unit.source
        assert self.temp_dir is not None
        unit.reduced_path = write_short_pdf(unit.source, unit.current_pages, self.temp_dir)
        return unit.reduced_path

    def _sent_path(self, unit: Unit) -> str:
        return unit.reduced_path if unit.current_pages < unit.source_pages and unit.reduced_path else unit.source

    def compress_pdfs(self, least_bytes: int) -> bool:
        """Replace PDFs above this size by smaller copies with the same pages (see pdf_compress)."""
        assert self.temp_dir is not None
        done = False
        for unit in self.units:
            path = self.pdf_path(unit)
            if unit.dropped or unit.compressed or os.path.getsize(path) < least_bytes:
                continue
            target = str(Path(tempfile.mkdtemp(dir=self.temp_dir)) / "small.pdf")
            if pdf_compress.smaller_copy(path, target):
                logging.info("%s compressed: %.1f MB -> %.1f MB", unit.name, os.path.getsize(path) / 1024 / 1024,
                             os.path.getsize(target) / 1024 / 1024)
                unit.source, unit.source_pages, unit.compressed, done = target, unit.current_pages, True, True
        return done

    def _current_size(self, unit: Unit) -> int:
        if self.mode == "pdf":
            return os.path.getsize(self._sent_path(unit))
        return sum(os.path.getsize(page) for page in unit.pages[:unit.current_pages])

    def _too_large(self, response: str) -> bool:
        return request_is_too_large(response, self.mode)

    def run(self) -> str:
        """Each stage that succeeds overwrites the status; it is not a list of all stages."""
        live = self.units
        if sum(unit.original_pages for unit in live) > STAGE1_TOTAL_LIMIT:
            cap = max(CAP_PAGES, max((limit for limit in range(1, STAGE1_TOTAL_LIMIT + 1) if
                                      sum(min(unit.original_pages, limit) for unit in live) <= STAGE1_TOTAL_LIMIT),
                                     default=0))
            capped = [unit for unit in live if unit.current_pages > cap]
            for unit in capped:
                unit.current_pages = cap
            if capped:
                names = ", ".join(f"{unit.name}->{cap}p" for unit in capped)
                self.status = f"Pre-capped {self.noun_plural} to {cap} pages, {STAGE1_TOTAL_LIMIT} in total ({names})"
        if self.mode == "pdf" and self.compress_above is not None:
            self.compress_pdfs(self.compress_above)
        response = self.ask(self._sent_files())
        if self.smaller is not None and self._too_large(response) and self.smaller():
            response = self.ask(self._sent_files())
        for cap in CAP_STEPS:
            newly = [unit for unit in live if unit.current_pages > cap]
            if not newly or not self._too_large(response):
                continue
            for unit in newly:
                unit.current_pages = cap
            response = self.ask(self._sent_files())
            if not self._too_large(response):
                names = ", ".join(f"{unit.name}->{cap}p" for unit in newly)
                self.status = f"Reduced >{cap}p {self.noun_plural} to first {cap} pages ({names})"
        if self._too_large(response):
            targets = sorted((unit for unit in live if not unit.dropped and unit.current_pages > MIN_PAGES),
                             key=lambda unit: unit.original_size, reverse=True)
            for target in targets:
                if not self._too_large(response):
                    break
                for next_pages in range(min(target.current_pages, CAP_PAGES) - 1, MIN_PAGES - 1, -1):
                    target.current_pages = next_pages
                    response = self.ask(self._sent_files())
                    if not self._too_large(response):
                        summary = ", ".join(f"{unit.name}:{unit.current_pages}/{unit.original_pages}p"
                                            for unit in live if unit.current_pages < unit.original_pages)
                        self.status = f"Step-down reduced ({summary})"
                        break
        dropped: list[str] = []
        while self._too_large(response) and any(not unit.dropped for unit in live):
            largest = max((unit for unit in live if not unit.dropped), key=self._current_size)
            largest.dropped = True
            dropped.append(largest.name)
            if all(unit.dropped for unit in live):
                self.status = f"Dropped largest {self.noun} ({', '.join(dropped)}); no other files remaining to send."
                break
            response = self.ask(self._sent_files())
            self.status = f"Dropped largest {self.noun} ({', '.join(dropped)}); sent remaining files."
        return response

    def note_shortened(self, shortened: dict[str, tuple[int, int]]) -> None:
        """The connector sent only the first pages of a file (limit of this model): say so in the result."""
        names = []
        for unit in self.units:
            path = self._sent_path(unit)
            if self.mode == "pdf" and not unit.dropped and path in shortened:
                unit.current_pages = min(unit.current_pages, shortened[path][0])
                names.append(f"{unit.name}->{unit.current_pages}/{unit.original_pages}p")
        if names:
            note = f"Limit of this model: first pages only ({', '.join(names)})"
            self.status = note if self.status == "Full Document" else f"{self.status}; {note}"

    def note_compressed(self, pictures: bool) -> None:
        names = [unit.name for unit in self.units if unit.compressed and not unit.dropped]
        if names or pictures:
            self.status += f"; compressed ({', '.join(names)})" if names else "; pictures compressed"

    @property
    def pages_sent_status(self) -> str:
        return self.status

    @property
    def files_used(self) -> str:
        items = []
        for unit in self.units:
            if unit.dropped:
                items.append(f"{unit.name} (DROPPED)")
            elif unit.current_pages < unit.original_pages:
                items.append(f"{unit.name} (Reduced to first {unit.current_pages}/{unit.original_pages} pages)")
            else:
                items.append(unit.name)
        return " | ".join(items)


def _read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8").strip()
    except UnicodeDecodeError:  # e.g. saved by an older Windows program
        from local_document_library import read_local_text
        return read_local_text(path).strip()


def blank_result() -> dict[str, Any]:
    return {column: None for column in OUTPUT_COLUMNS}


def process_row(row: dict[str, Any], settings: RunSettings) -> dict[str, Any]:
    """Classify one Baugruppe; returns the output columns."""
    result = blank_result()
    mode = settings.mode
    try:
        folder_text = clean_cell_text(row.get("Data_Folder_Path"))
        folder = Path(folder_text) if folder_text else None
        text_content = ""
        units: list[Unit] = []
        if mode == "text":
            sap = clean_cell_text(row.get("SAP-Nummer"))
            tc = clean_cell_text(row.get("Teamcenter"))
            if settings.text_input_dir is not None:
                txt_path = settings.text_input_dir / f"{sap}.txt"
                if not txt_path.is_file() and tc:
                    txt_path = settings.text_input_dir / f"{tc}.txt"
                if not txt_path.is_file():
                    result.update(Processing_Status=f"SKIPPED: Text file {sap}.txt not found", File_Count=0)
                    return result
                text_files = [txt_path]
                result["Files_Used"] = txt_path.name
            else:
                text_files = supported_files(folder, "text") if folder else []
                if not text_files:
                    result.update(Processing_Status="SKIPPED: no text files found", File_Count=0)
                    return result
                result["Files_Used"] = " | ".join(path.name for path in text_files)
            texts = [_read_text(path) for path in text_files]
            # One file is sent as it is (thesis way); several files of a BG folder all go in, named.
            text_content = texts[0] if len(texts) == 1 else "\n\n".join(
                f"--- {path.name} ---\n{text}" for path, text in zip(text_files, texts))
            result["File_Count"] = len(text_files)
        elif mode == "pdf":
            pdfs = supported_files(folder, "pdf") if folder else []
            if not pdfs:
                result.update(Processing_Status="SKIPPED: no supported PDF/image files", File_Count=0)
                return result
            units = [Unit(path.name, [str(path)], pdf_page_count(str(path)), os.path.getsize(path)) for path in pdfs]
            result["File_Count"] = len(pdfs)
        else:
            groups = collect_image_doc_groups(folder) if folder else []
            if not groups:
                result.update(Processing_Status="SKIPPED: no supported image files", File_Count=0)
                return result
            units = [Unit(group.doc_name, group.pages, len(group.pages), group.orig_size) for group in groups]
            result["File_Count"] = sum(len(group.pages) for group in groups)

        llm = settings.connector_factory(settings.model, settings.api_key, session_id=settings.session_id)
        question = build_question(mode, row, text_content)

        def ask(files: list[str]) -> str:
            return llm.ask_about_files(file_paths=files, question=question, system_prompt=settings.system_prompt,
                                       generation_config=settings.generation_config)

        if mode == "text":
            response = ask([])
            result["Pages_Sent_Status"] = "Text Document Only"
        else:
            with tempfile.TemporaryDirectory(prefix="batch_retry_") as temp:
                family = getattr(llm, "family", "")

                def smaller() -> bool:
                    if getattr(llm, "compact", None) is not False:  # already smaller, or a connector without it
                        return False
                    llm.use_smaller_pictures()
                    # OpenAI-compatible models get pages as pictures anyway.
                    return mode == "image" or family == "openai" or reducer.compress_pdfs(COMPRESS_FROM_BYTES)

                # For Claude the connector cuts larger PDFs: try to get them below that first.
                above = int(CLAUDE_RAW_PDF_LIMIT_MB * 1024 * 1024) if family == "claude" else None
                reducer = Reducer(mode, units, ask, Path(temp), smaller, above)
                response = reducer.run()
                reducer.note_shortened(getattr(llm, "shortened", None) or {})
                reducer.note_compressed((mode == "image" or family == "openai") and getattr(llm, "compact", False) is True)
            result["Files_Used"] = reducer.files_used
            result["Pages_Sent_Status"] = reducer.pages_sent_status

        payload, parse_status = parse_json_response(response)
        if request_is_too_large(response, mode):
            result["Processing_Status"] = ("ERROR: HTTP 413 - Text content is too large." if mode == "text" else
                                           "ERROR: HTTP 413/400 - Request too large even after page reduction and drop.")
            parse_status, payload = "REQUEST_TOO_LARGE", None
        elif str(response).startswith(REQUEST_ERROR_PREFIXES):
            # The scripts parsed an error body like {"error": ...} as a successful answer.
            result["Processing_Status"] = f"ERROR: {str(response)[:500]}"
            parse_status, payload = "", None
        elif payload and clean_cell_text(json_value(payload, "class_label", "class")):
            result["Processing_Status"] = "SUCCESS"
        elif getattr(llm, "cut_off", False) is True:
            result["Processing_Status"] = (f"CHECK: answer cut off at the output limit ({settings.max_output_tokens} "
                                           "tokens); raise the output limit")
        elif payload:
            result["Processing_Status"] = "CHECK: answer has no class label"
        else:
            result["Processing_Status"] = "CHECK: invalid JSON response"
        result.update(
            Predicted_Label=label_value(json_value(payload, "class_label", "class")),
            Reasoning=json_value(payload, "reasoning", "begruendung", "begründung"),
            Confidence_Percent=json_value(payload, "confidence_percent", "confidence", "konfidenz"),
            Possible_Classes_If_Ambiguous=normalise_possible_classes(
                json_value(payload, *POSSIBLE_CLASS_KEYS[mode])),
            JSON_Parse_Status=parse_status,
            Session_ID=settings.session_id,
            Prompt_Config=settings.prompt_file.stem,
            Prompt_File=str(settings.prompt_file),
            Raw_Model_Response=str(response),
            Run_Model=settings.model,
            Run_Timestamp=settings.run_timestamp,
            Temperature="model default" if getattr(llm, "temperature_left_out", False) is True else settings.temperature,
            Token_Usage_JSON=json.dumps(llm.get_last_token_usage() or {}, ensure_ascii=False),
        )
    except Exception as exc:
        logging.exception("Row %s failed", clean_cell_text(row.get("SAP-Nummer")))
        result["Processing_Status"] = f"ERROR: {exc}"
    return result


# -- result workbook ----------------------------------------------------------

def ordered_columns(columns: Iterable[str]) -> list[str]:
    present = list(dict.fromkeys(columns))
    first = [name for name in PREFERRED_ORDER if name in present]
    return first + sorted(name for name in present if name not in first)


def _excel_value(value: Any) -> Any:
    if value is None:
        return None
    if isinstance(value, float) and value != value:
        return None
    if isinstance(value, (list, dict, tuple)):  # a model answered with a list instead of a text
        value = json.dumps(value, ensure_ascii=False)
    if isinstance(value, str):  # control characters are not allowed in a workbook
        return re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", " ", value)
    return value


def _append_row(sheet: Any, number: int, values: Iterable[Any]) -> None:
    cells = [_excel_value(value) for value in values]
    sheet.append(cells)
    for column, value in enumerate(cells, start=1):
        if isinstance(value, str) and value.startswith("="):  # a text, not a formula
            sheet.cell(row=number, column=column).data_type = "s"


class ResultWriter:
    """Sheet1 written atomically after every finished row (crash-safe, resumable).

    Excel locks an opened workbook on Windows.  The run goes on then: every row stays in
    memory and is written with the next try; ``finish`` uses another name if it is still locked."""

    def __init__(self, path: Path, input_columns: list[str], rows: list[dict[str, Any]]):
        self.path = path
        self.columns = ordered_columns(list(input_columns) + list(OUTPUT_COLUMNS))
        self.rows = rows
        self.missing: list[dict[str, Any]] = []
        self.lock = threading.Lock()
        self.blocked = False  # the last try failed: the file is open in Excel

    def update(self) -> None:
        """Write now if possible; a locked file is tried again with the next row."""
        try:
            self.write()
            self.blocked = False
        except OSError as exc:
            if not self.blocked:
                logging.warning("Cannot write %s (%s): probably open in Excel. The run continues; close the file.",
                                self.path, exc)
            self.blocked = True

    def finish(self) -> Path:
        """The last write of a run: wait a little for a locked file, then save next to it."""
        for _attempt in range(LOCKED_TRIES):
            self.update()
            if not self.blocked:
                return self.path
            time.sleep(LOCKED_PAUSE)
        locked = self.path
        self.path = locked.with_name(f"{locked.stem}_{datetime.now():%H-%M-%S}{locked.suffix}")
        self.write()
        self.blocked = False
        logging.warning("%s stayed locked; the complete result is in %s", locked, self.path)
        return self.path

    def write(self) -> None:
        from openpyxl import Workbook
        from openpyxl.styles import Font, PatternFill
        from openpyxl.utils import get_column_letter
        with self.lock:
            workbook = Workbook()
            sheet = workbook.active
            sheet.title = "Sheet1"
            sheet.append(self.columns)
            for number, row in enumerate(self.rows, start=2):
                _append_row(sheet, number, (row.get(column) for column in self.columns))
            header_font = Font(color="FFFFFF", bold=True)
            for index, name in enumerate(self.columns, start=1):
                cell = sheet.cell(row=1, column=index)
                fill = RESULT_FILL if name in RESULT_COLUMNS else TECHNICAL_FILL if name in TECHNICAL_COLUMNS \
                    else HEADER_FILL
                cell.fill = PatternFill("solid", fgColor=fill)
                cell.font = header_font
                if name in COLUMN_WIDTHS:
                    sheet.column_dimensions[get_column_letter(index)].width = COLUMN_WIDTHS[name]
            sheet.freeze_panes = "A2"
            sheet.auto_filter.ref = sheet.dimensions
            if self.missing:
                extra = workbook.create_sheet(MISSING_SHEET)
                extra.append(list(MISSING_COLUMNS))
                for number, row in enumerate(self.missing, start=2):
                    _append_row(extra, number, (row.get(column) for column in MISSING_COLUMNS))
                for index, name in enumerate(MISSING_COLUMNS, start=1):
                    cell = extra.cell(row=1, column=index)
                    cell.fill = PatternFill("solid", fgColor=HEADER_FILL)
                    cell.font = header_font
                    extra.column_dimensions[get_column_letter(index)].width = \
                        {"Data_Folder_Path": 70, "Processing_Status": 45}.get(name, 18)
                extra.freeze_panes = "A2"
            temp = self.path.with_suffix(f".tmp{os.getpid()}{self.path.suffix}")
            try:
                workbook.save(temp)
                os.replace(temp, self.path)
            finally:
                temp.unlink(missing_ok=True)


def row_key(row: dict[str, Any]) -> tuple[str, str, str]:
    return (clean_cell_text(row.get("SAP-Nummer")), clean_cell_text(row.get("Teamcenter")),
            clean_cell_text(row.get("Data_Folder_Path")))


def needs_request(row: dict[str, Any]) -> bool:
    """True while a row has no predicted label and sending it again can help.

    Not sent again: rows without input files ("SKIPPED: ...") and requests that
    stay too large after every reduction step."""
    if clean_cell_text(row.get("Predicted_Label")):
        return False
    if no_files(row):
        return False
    return clean_cell_text(row.get("JSON_Parse_Status")) != "REQUEST_TOO_LARGE"


def no_files(row: dict[str, Any]) -> bool:
    return clean_cell_text(row.get("Processing_Status")).startswith("SKIPPED:")


def missing_label_rows(rows: Iterable[dict[str, Any]]) -> list[dict[str, Any]]:
    """Rows that still have no predicted label (for the user to check)."""
    return [row for row in rows if not clean_cell_text(row.get("Predicted_Label"))]


def load_finished_rows(path: Path) -> dict[tuple[str, str, str], dict[str, Any]]:
    """Rows of an earlier result file that need no new request.

    Rows without input files are looked up again: the files may be there now (no request if not)."""
    dataset = load_dataset(path, "Sheet1")
    return {row_key(row): row for row in dataset.rows if not needs_request(row) and not no_files(row)}


def check_resume(path: Path, selected: list[dict[str, Any]]) -> None:
    """Completing a file rewrites it with the chosen list: refuse when finished rows would be lost."""
    wanted = {row_key(row) for row in selected}
    lost = sum(1 for key in load_finished_rows(path) if key not in wanted)
    if lost:
        raise ValueError(f"{lost} finished rows of {path.name} are not in the chosen list.")


def result_file_status(path: Path) -> dict[str, Any]:
    """How complete a result file is: rows, rows a re-run would send, model used.

    ``missing`` counts the rows that ``--resume`` sends again (see ``needs_request``);
    rows stopped before their request count as missing.  ``no_files`` rows had no input
    files; ``--resume`` looks for them again.  ``unanswerable`` rows stay too large."""
    rows = load_dataset(path, "Sheet1").rows
    models: dict[str, int] = {}
    for row in rows:
        model = clean_cell_text(row.get("Run_Model"))
        if model:
            models[model] = models.get(model, 0) + 1
    missing = sum(1 for row in rows if needs_request(row))
    unlabelled = sum(1 for row in rows if not clean_cell_text(row.get("Predicted_Label")))
    without_files = sum(1 for row in rows if no_files(row))
    return {"path": str(path), "name": path.name, "rows": len(rows), "missing": missing, "no_files": without_files,
            "unanswerable": unlabelled - missing - without_files,
            # seconds without data after which the local proxy closed the connection (0: did not happen)
            "proxy_idle": max((proxy_idle_seconds(row.get("Processing_Status")) for row in rows
                               if not clean_cell_text(row.get("Predicted_Label"))), default=0),
            "model": max(models, key=lambda name: models[name]) if models else ""}


# -- run --------------------------------------------------------------------

@dataclass
class BatchJob:
    mode: str
    input_excel: Path
    prompt_file: Path
    model: str
    sheet_name: str = DEFAULT_SHEET
    temperature: float = 0.0
    max_output_tokens: int = DEFAULT_MAX_OUTPUT_TOKENS
    output_dir: Path = field(default_factory=lambda: APP_DIR / "outputs")
    max_rows: int | None = None
    max_workers: int = DEFAULT_MAX_WORKERS
    selection: str = "all"
    retry_rounds: int = DEFAULT_RETRY_ROUNDS
    text_input_dir: Path | None = None
    runs: int = 1
    session_id: str | None = None
    resume: Path | None = None
    api_key: str = ""
    connector_factory: Callable[..., Any] = BatchConnector
    classes: list[str] | None = None  # confirmed classes; used when the rule file has no answer format

    def validate(self) -> None:
        if self.mode not in MODES:
            raise ValueError(f"mode must be one of {MODES}")
        if not 0 <= self.temperature <= 2:
            raise ValueError("--temperature must be between 0 and 2.")
        if self.runs < 1:
            raise ValueError("--runs must be at least 1.")
        if self.retry_rounds < 0:
            raise ValueError("--retry-rounds must be 0 or more.")
        if self.resume is not None and self.runs != 1:
            raise ValueError("--resume continues one result file; use --runs 1.")
        if not self.api_key:
            raise OSError("BOSCH_FARM_SUBSCRIPTION_KEY is not set.")


def output_path(job: BatchJob, timestamp: str, run: int) -> Path:
    model = re.sub(r"[^A-Za-z0-9_.-]+", "_", job.model)
    run_part = f"_run{run:02d}" if job.runs > 1 else ""
    # The evaluation reads the file type from "_pdf_only" / "_image_only" / "_text_only".
    return job.output_dir / f"BG_Klassifikation_{job.prompt_file.stem}_{model}_{job.mode}_only{run_part}_{timestamp}.xlsx"


def run_batch(job: BatchJob, progress: Callable[[int, int, int], None] | None = None,
              stop: threading.Event | None = None,
              on_missing: Callable[[int, Path, list[dict[str, Any]]], None] | None = None,
              on_locked: Callable[[str], None] | None = None) -> list[Path]:
    """Run the job; returns the result files (one per run).

    ``progress(run, done, total)``; ``on_missing(run, path, rows)`` gets the rows
    that still have no predicted label after the retry rounds; ``on_locked(path)`` tells that
    the result file cannot be written now (open in Excel), ``on_locked("")`` that it can again."""
    job.validate()
    system_prompt = rule_files.system_prompt(rule_files.read_rule_text(job.prompt_file), job.classes)
    dataset = load_dataset(job.input_excel, job.sheet_name)
    selected = select_rows(dataset, job.selection, job.max_rows)
    job.output_dir.mkdir(parents=True, exist_ok=True)
    if job.resume:
        check_resume(job.resume, selected)
    finished = load_finished_rows(job.resume) if job.resume else {}
    results: list[Path] = []
    for run in range(1, job.runs + 1):
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        path = job.resume if job.resume else output_path(job, timestamp, run)
        settings = RunSettings(
            mode=job.mode, model=job.model, system_prompt=system_prompt, prompt_file=job.prompt_file,
            temperature=job.temperature, max_output_tokens=job.max_output_tokens, text_input_dir=job.text_input_dir,
            session_id=(job.session_id or str(uuid.uuid4())) if run == 1 else str(uuid.uuid4()),
            run_timestamp=datetime.now().isoformat(timespec="seconds"), api_key=job.api_key,
            connector_factory=job.connector_factory)
        frame = []
        pending = []
        for index, row in enumerate(selected):
            earlier = finished.get(row_key(row))
            if earlier is not None:
                frame.append({**row, **{column: earlier.get(column) for column in OUTPUT_COLUMNS}})
            else:
                frame.append({**row, **blank_result()})
                pending.append(index)
        writer = ResultWriter(path, dataset.columns, frame)
        writer.write()
        logging.info("Run %d/%d: %d rows, %d to classify -> %s", run, job.runs, len(frame), len(pending), path)
        done = len(frame) - len(pending)
        if progress:
            progress(run, done, len(frame))

        def save() -> None:
            before = writer.blocked
            writer.update()
            if on_locked and writer.blocked != before:
                on_locked(str(writer.path) if writer.blocked else "")

        def classify(indexes: list[int], retry_round: int) -> None:
            nonlocal done
            def classify_row(index: int) -> dict[str, Any] | None:
                if stop is not None and stop.is_set():
                    return None  # stopped before this row started; it stays open for --resume
                return process_row(selected[index], settings)

            with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, job.max_workers)) as pool:
                futures = {pool.submit(classify_row, index): index for index in indexes}
                for future in concurrent.futures.as_completed(futures):
                    result = None if future.cancelled() else future.result()
                    if result is None:
                        continue
                    index = futures[future]
                    frame[index].update(result, Retry_Round=retry_round)
                    save()
                    if retry_round == 0:
                        done += 1
                        if progress:
                            progress(run, done, len(frame))
                    if stop is not None and stop.is_set():
                        for other in futures:
                            other.cancel()

        classify(pending, 0)
        for retry_round in range(1, job.retry_rounds + 1):
            if stop is not None and stop.is_set():
                break
            again = [index for index, row in enumerate(frame) if needs_request(row)]
            if not again:
                break
            logging.info("Run %d: retry round %d/%d for %d rows without a label", run, retry_round,
                         job.retry_rounds, len(again))
            classify(again, retry_round)
        missing = missing_label_rows(frame)
        writer.missing = missing
        if missing:
            save()
        if writer.blocked:
            path = writer.finish()
            if on_locked:
                on_locked("")
        if missing:
            logging.warning("Run %d: %d assemblies still without a predicted label (sheet %s in %s)", run,
                            len(missing), MISSING_SHEET, path)
            for row in missing:
                logging.warning("  SAP %s | %s | %s", clean_cell_text(row.get("SAP-Nummer")),
                                clean_cell_text(row.get("Data_Folder_Path")),
                                clean_cell_text(row.get("Processing_Status")) or "not classified")
            if on_missing:
                on_missing(run, path, missing)
        results.append(path)
        if stop is not None and stop.is_set():
            break
    return results


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Batch classification of assemblies (thesis scripts rebuilt).")
    parser.add_argument("--mode", choices=MODES, required=True)
    parser.add_argument("--input-excel", type=Path, required=True)
    parser.add_argument("--sheet-name", default=DEFAULT_SHEET)
    parser.add_argument("--prompt-file", "--rule-file", dest="prompt_file", type=Path, required=True,
                        help="Rule file (.txt, .md, .docx, .pdf): the thesis prompts or a codebook.")
    parser.add_argument("--classes", default="",
                        help="Classes separated by ';' (needed when the rule file has no JSON answer format).")
    parser.add_argument("--model", required=True)
    parser.add_argument("--temperature", type=float, default=0.0)
    parser.add_argument("--max-output-tokens", type=int, default=DEFAULT_MAX_OUTPUT_TOKENS)
    parser.add_argument("--output-dir", type=Path, default=APP_DIR / "outputs")
    parser.add_argument("--max-rows", type=int)
    parser.add_argument("--max-workers", type=int, default=DEFAULT_MAX_WORKERS)
    parser.add_argument("--text-input-dir", type=Path)
    rows = parser.add_mutually_exclusive_group()
    rows.add_argument("--all-rows", action="store_true", help="classify every row (default)")
    rows.add_argument("--prompt-engineering-only", action="store_true",
                      help="only rows with prompt_engineering = yes")
    rows.add_argument("--exclude-prompt-engineering", action="store_true")
    parser.add_argument("--retry-rounds", type=int, default=DEFAULT_RETRY_ROUNDS,
                        help="extra rounds for rows without a predicted label (default 2)")
    parser.add_argument("--runs", type=int, default=1, help="repeat the whole run N times (one file per run)")
    parser.add_argument("--session-id")
    parser.add_argument("--resume", type=Path, help="continue an earlier result file (rows not yet done)")
    args = parser.parse_args(argv)

    try:
        from dotenv import load_dotenv
        load_dotenv(APP_DIR / ".env")
    except ImportError:
        pass
    log_dir = args.output_dir / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s", force=True,
                        handlers=[logging.FileHandler(log_dir / f"batch_{datetime.now():%Y%m%d_%H%M%S}.log",
                                                      encoding="utf-8"), logging.StreamHandler(sys.stdout)])
    job = BatchJob(
        mode=args.mode, input_excel=args.input_excel, prompt_file=args.prompt_file, model=args.model,
        classes=rule_files.clean_classes(args.classes.split(";")) or None,
        sheet_name=args.sheet_name, temperature=args.temperature, max_output_tokens=args.max_output_tokens,
        output_dir=args.output_dir, max_rows=args.max_rows, max_workers=args.max_workers,
        selection="prompt_engineering" if args.prompt_engineering_only
        else "exclude_prompt_engineering" if args.exclude_prompt_engineering else "all",
        retry_rounds=args.retry_rounds,
        text_input_dir=args.text_input_dir, runs=args.runs, session_id=args.session_id, resume=args.resume,
        api_key=os.environ.get("BOSCH_FARM_SUBSCRIPTION_KEY", "").strip())

    def show(run: int, done: int, total: int) -> None:
        print(f"\rRun {run}/{job.runs}: {done}/{total} assemblies", end="", flush=True)

    def missing(run: int, path: Path, rows: list[dict[str, Any]]) -> None:
        print(f"\nRun {run}: {len(rows)} assemblies still without a predicted label - please check "
              f"(sheet {MISSING_SHEET} in {path.name}):")
        for row in rows:
            print(f"  SAP {clean_cell_text(row.get('SAP-Nummer'))} | {clean_cell_text(row.get('Data_Folder_Path'))}"
                  f" | {clean_cell_text(row.get('Processing_Status')) or 'not classified'}")

    paths = run_batch(job, progress=show, on_missing=missing)
    print()
    for path in paths:
        print(f"Done: {path.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
