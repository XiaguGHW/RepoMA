"""Batch classification of Baugruppen (PDF, image or text input).

Rebuilds the three thesis batch scripts (``docs/batch_classification_spec.md``):
same row selection, file discovery, prompts, request-size reduction stages,
answer parsing and result sheet ("Sheet1").  Differences on purpose:

* all modes send the user prompt with real line breaks;
* an empty name cell is sent as an empty string (not "nan");
* a run can be repeated N times (one result file per run) and resumed;
* a request error (HTTP error / connection error) is marked "ERROR: ..."
  (the scripts marked an error with a JSON body as SUCCESS) and is
  classified again on resume;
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
import uuid
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any

from batch_requests import BatchConnector

APP_DIR = Path(__file__).resolve().parent
MODES = ("pdf", "image", "text")
SUPPORTED_EXTENSIONS = {"pdf": {".pdf"}, "image": {".png", ".jpg", ".jpeg"}, "text": {".txt"}}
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

TOO_LARGE_PATTERNS = {
    "pdf": ("413", "request entity too large", "toobigbody", "body buffer overflow",
            "maximum of 100 pdf pages", "too many total text bytes"),
    "image": ("413", "request entity too large", "toobigbody", "body buffer overflow", "maximum of 100",
              "too many total text bytes", "payload too large", "request payload size exceeds",
              "too many images", "maximum number of images", "image exceeds", "context_length_exceeded"),
    "text": ("413", "request entity too large"),
}
POSSIBLE_CLASS_KEYS = {
    "pdf": ("possible_classes_if_ambiguous", "possible_classes", "zweitwahl"),
    "image": ("possible_classes_if_ambiguous", "possible_classes", "zweitwahl"),
    "text": ("possible_classes_if_ambiguous", "possible_classes", "zweitwahl", "alternative_classes"),
}
STAGE1_TOTAL_LIMIT = 100
CAP_PAGES = 10
MIN_PAGES = 4

OUTPUT_COLUMNS = (
    "Predicted_Label", "Reasoning", "Confidence_Percent", "Possible_Classes_If_Ambiguous", "Processing_Status",
    "JSON_Parse_Status", "Files_Used", "Pages_Sent_Status", "Session_ID", "File_Count", "Prompt_Config",
    "Prompt_File", "Raw_Model_Response", "Run_Model", "Run_Timestamp", "Temperature", "Token_Usage_JSON",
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
DONE_STATUSES = ("SUCCESS", "CHECK:", "SKIPPED:")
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


def normalise_possible_classes(value: Any) -> Any:
    if value is None:
        return None
    if isinstance(value, list):
        return json.dumps(value, ensure_ascii=False)
    return str(value)


def request_is_too_large(response: Any, mode: str) -> bool:
    text = str(response).casefold()
    return any(pattern in text for pattern in TOO_LARGE_PATTERNS[mode])


def build_question(mode: str, row: dict[str, Any], text_content: str = "") -> str:
    english_name = clean_cell_text(row.get("Benennung (E)"))
    german_name = clean_cell_text(row.get("Benennung (D)"))
    head = ("Klassifiziere die beigefügte Baugruppe gemäß den Systemanweisungen.\n"
            f"Benennung (E): {english_name}\n"
            f"Benennung (D): {german_name}\n\n")
    if mode == "text":
        return (head
                + "--- START OF BAUGUPPPE TECHNICAL TEXT ---\n"
                + f"{text_content}\n"
                + "--- END OF BAUGUPPPE TECHNICAL TEXT ---\n\n"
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


def select_rows(dataset: Dataset, selection: str = "prompt_engineering",
                max_rows: int | None = None) -> list[dict[str, Any]]:
    """selection: "prompt_engineering" (default), "exclude_prompt_engineering" or "all"."""
    column = find_column(dataset.columns, "prompt_engineering")
    find_column(dataset.columns, "Data_Folder_Path")
    def is_pe(row: dict[str, Any]) -> bool:
        return clean_cell_text(row.get(column)).casefold() == "yes"
    if selection == "all":
        rows = list(dataset.rows)
    elif selection == "exclude_prompt_engineering":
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

    def __post_init__(self) -> None:
        self.current_pages = self.original_pages


class Reducer:
    """The scripts' three stages for oversized requests (PDF files or image groups)."""

    def __init__(self, mode: str, units: list[Unit], ask: Callable[[list[str]], str], temp_dir: Path | None):
        self.mode, self.units, self.ask, self.temp_dir = mode, units, ask, temp_dir
        self.noun_plural = "PDFs" if mode == "pdf" else "folders"
        self.noun = "PDF" if mode == "pdf" else "folder"
        self.status_parts: list[str] = []

    def _sent_files(self) -> list[str]:
        files: list[str] = []
        for unit in self.units:
            if unit.dropped:
                continue
            if self.mode == "pdf":
                if unit.current_pages < unit.original_pages:
                    assert self.temp_dir is not None
                    unit.reduced_path = write_short_pdf(unit.pages[0], unit.current_pages, self.temp_dir)
                    files.append(unit.reduced_path)
                else:
                    files.append(unit.pages[0])
            else:
                files.extend(unit.pages[:unit.current_pages])
        return files

    def _current_size(self, unit: Unit) -> int:
        if self.mode == "pdf":
            path = unit.reduced_path if unit.current_pages < unit.original_pages and unit.reduced_path else unit.pages[0]
            return os.path.getsize(path)
        return sum(os.path.getsize(page) for page in unit.pages[:unit.current_pages])

    def _too_large(self, response: str) -> bool:
        return request_is_too_large(response, self.mode)

    def run(self) -> str:
        live = self.units
        if (any(unit.original_pages > STAGE1_TOTAL_LIMIT for unit in live)
                or sum(unit.original_pages for unit in live) > STAGE1_TOTAL_LIMIT):
            capped = [unit for unit in live if unit.original_pages > CAP_PAGES]
            for unit in capped:
                unit.current_pages = CAP_PAGES
            if capped:
                names = ", ".join(f"{unit.name}->{CAP_PAGES}p" for unit in capped)
                self.status_parts.append(f"Pre-capped >10p {self.noun_plural} to 10 pages ({names})")
        response = self.ask(self._sent_files())
        if self._too_large(response):
            newly = [unit for unit in live if not unit.dropped and unit.current_pages > CAP_PAGES]
            if newly:
                for unit in newly:
                    unit.current_pages = CAP_PAGES
                names = ", ".join(unit.name for unit in newly)
                self.status_parts.append(f"Reduced >10p {self.noun_plural} to first 10 pages ({names})")
                response = self.ask(self._sent_files())
        if self._too_large(response):
            targets = sorted((unit for unit in live if not unit.dropped and unit.current_pages > MIN_PAGES),
                             key=lambda unit: unit.original_size, reverse=True)
            reduced: list[Unit] = []
            for target in targets:
                start_p = min(target.current_pages, CAP_PAGES)
                for next_pages in range(start_p - 1, MIN_PAGES - 1, -1):
                    target.current_pages = next_pages
                    if target not in reduced:
                        reduced.append(target)
                    response = self.ask(self._sent_files())
                    if not self._too_large(response):
                        break
                if not self._too_large(response):
                    break
            if reduced:
                summary = ", ".join(f"{unit.name}:{unit.current_pages}/{unit.original_pages}p" for unit in reduced)
                self.status_parts.append(f"Step-down reduced ({summary})")
        if self._too_large(response):
            remaining = [unit for unit in live if not unit.dropped]
            if not remaining:
                self.status_parts.append(f"Request too large, but no {self.noun} found to drop.")
            else:
                largest = max(remaining, key=self._current_size)
                largest.dropped = True
                if any(not unit.dropped for unit in live):
                    self.status_parts.append(f"Dropped largest {self.noun} ({largest.name}); sent remaining files.")
                    response = self.ask(self._sent_files())
                else:
                    self.status_parts.append(
                        f"Dropped largest {self.noun} ({largest.name}); no other files remaining to send.")
        if self._too_large(response) and not any("Dropped largest" in part for part in self.status_parts):
            self.status_parts.append("Failed to send (HTTP 413/400 - too large)")
        return response

    @property
    def pages_sent_status(self) -> str:
        return "; ".join(self.status_parts) if self.status_parts else "Full Document"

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
            text_content = text_files[0].read_text(encoding="utf-8").strip()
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
            with tempfile.TemporaryDirectory(prefix="prompt_dev_retry_") as temp:
                reducer = Reducer(mode, units, ask, Path(temp))
                response = reducer.run()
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
        elif payload:
            result["Processing_Status"] = "SUCCESS"
        else:
            result["Processing_Status"] = "CHECK: invalid JSON response"
        result.update(
            Predicted_Label=json_value(payload, "class_label", "class"),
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
            Temperature=settings.temperature,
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
    return value


class ResultWriter:
    """Sheet1 written atomically after every finished row (crash-safe, resumable)."""

    def __init__(self, path: Path, input_columns: list[str], rows: list[dict[str, Any]]):
        self.path = path
        self.columns = ordered_columns(list(input_columns) + list(OUTPUT_COLUMNS))
        self.rows = rows
        self.lock = threading.Lock()

    def write(self) -> None:
        from openpyxl import Workbook
        from openpyxl.styles import Font, PatternFill
        from openpyxl.utils import get_column_letter
        with self.lock:
            workbook = Workbook()
            sheet = workbook.active
            sheet.title = "Sheet1"
            sheet.append(self.columns)
            for row in self.rows:
                sheet.append([_excel_value(row.get(column)) for column in self.columns])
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
            temp = self.path.with_suffix(f".tmp{os.getpid()}{self.path.suffix}")
            workbook.save(temp)
            os.replace(temp, self.path)


def row_key(row: dict[str, Any]) -> tuple[str, str, str]:
    return (clean_cell_text(row.get("SAP-Nummer")), clean_cell_text(row.get("Teamcenter")),
            clean_cell_text(row.get("Data_Folder_Path")))


def load_finished_rows(path: Path) -> dict[tuple[str, str, str], dict[str, Any]]:
    """Rows of an earlier result file that need no new request (success, invalid answer, skipped)."""
    dataset = load_dataset(path, "Sheet1")
    finished = {}
    for row in dataset.rows:
        status = clean_cell_text(row.get("Processing_Status"))
        if status.startswith(DONE_STATUSES):
            finished[row_key(row)] = row
    return finished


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
    selection: str = "prompt_engineering"
    text_input_dir: Path | None = None
    runs: int = 1
    session_id: str | None = None
    resume: Path | None = None
    api_key: str = ""
    connector_factory: Callable[..., Any] = BatchConnector

    def validate(self) -> None:
        if self.mode not in MODES:
            raise ValueError(f"mode must be one of {MODES}")
        if not 0 <= self.temperature <= 2:
            raise ValueError("--temperature must be between 0 and 2.")
        if self.runs < 1:
            raise ValueError("--runs must be at least 1.")
        if self.resume is not None and self.runs != 1:
            raise ValueError("--resume continues one result file; use --runs 1.")
        if not self.api_key:
            raise OSError("BOSCH_FARM_SUBSCRIPTION_KEY is not set.")


def output_path(job: BatchJob, timestamp: str, run: int) -> Path:
    model = re.sub(r"[^A-Za-z0-9_.-]+", "_", job.model)
    prefix = "nachlauf_prompt_development" if job.mode == "pdf" else "prompt_development"
    run_part = f"_run{run:02d}" if job.runs > 1 else ""
    return job.output_dir / f"{prefix}_{job.prompt_file.stem}_{model}_{job.mode}_only{run_part}_{timestamp}.xlsx"


def run_batch(job: BatchJob, progress: Callable[[int, int, int], None] | None = None,
              stop: threading.Event | None = None) -> list[Path]:
    """Run the job; returns the result files (one per run).  ``progress(run, done, total)``."""
    job.validate()
    system_prompt = read_prompt(job.prompt_file)
    dataset = load_dataset(job.input_excel, job.sheet_name)
    selected = select_rows(dataset, job.selection, job.max_rows)
    job.output_dir.mkdir(parents=True, exist_ok=True)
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
        with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, job.max_workers)) as pool:
            futures = {pool.submit(process_row, selected[index], settings): index for index in pending}
            for future in concurrent.futures.as_completed(futures):
                index = futures[future]
                frame[index].update(future.result())
                writer.write()
                done += 1
                if progress:
                    progress(run, done, len(frame))
                if stop is not None and stop.is_set():
                    for other in futures:
                        other.cancel()
        results.append(path)
        if stop is not None and stop.is_set():
            break
    return results


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Batch classification of Baugruppen (thesis scripts rebuilt).")
    parser.add_argument("--mode", choices=MODES, required=True)
    parser.add_argument("--input-excel", type=Path, required=True)
    parser.add_argument("--sheet-name", default=DEFAULT_SHEET)
    parser.add_argument("--prompt-file", type=Path, required=True)
    parser.add_argument("--model", required=True)
    parser.add_argument("--temperature", type=float, default=0.0)
    parser.add_argument("--max-output-tokens", type=int, default=DEFAULT_MAX_OUTPUT_TOKENS)
    parser.add_argument("--output-dir", type=Path, default=APP_DIR / "outputs")
    parser.add_argument("--max-rows", type=int)
    parser.add_argument("--max-workers", type=int, default=DEFAULT_MAX_WORKERS)
    parser.add_argument("--text-input-dir", type=Path)
    rows = parser.add_mutually_exclusive_group()
    rows.add_argument("--all-rows", action="store_true")
    rows.add_argument("--exclude-prompt-engineering", action="store_true")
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
                        handlers=[logging.FileHandler(log_dir / f"prompt_dev_{datetime.now():%Y%m%d_%H%M%S}.log",
                                                      encoding="utf-8"), logging.StreamHandler(sys.stdout)])
    job = BatchJob(
        mode=args.mode, input_excel=args.input_excel, prompt_file=args.prompt_file, model=args.model,
        sheet_name=args.sheet_name, temperature=args.temperature, max_output_tokens=args.max_output_tokens,
        output_dir=args.output_dir, max_rows=args.max_rows, max_workers=args.max_workers,
        selection="all" if args.all_rows else "exclude_prompt_engineering" if args.exclude_prompt_engineering
        else "prompt_engineering",
        text_input_dir=args.text_input_dir, runs=args.runs, session_id=args.session_id, resume=args.resume,
        api_key=os.environ.get("BOSCH_FARM_SUBSCRIPTION_KEY", "").strip())

    def show(run: int, done: int, total: int) -> None:
        print(f"\rRun {run}/{job.runs}: {done}/{total} Baugruppen", end="", flush=True)

    paths = run_batch(job, progress=show)
    print()
    for path in paths:
        print(f"Done: {path.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
