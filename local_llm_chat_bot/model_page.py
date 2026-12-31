"""Read Farm models from a saved Bosch Model Farm "Model Endpoint Reference" page (Docupedia).

Save the Docupedia page as HTML (Ctrl+S, "Webpage, HTML only") into the program
folder.  ``farm_models`` then adds the chat models of that page to the model
menus; models already listed in farm_models.json stay exactly as they are.
Only the standard library is used; nothing is downloaded.

Read are the tables "Available Models on Endpoint #N" for the endpoints the
connectors speak: #1 Azure OpenAI (azure), #2 Vertex AI (vertex), #3 Vertex AI
OpenAI-compatible (vertex-openai) and #6 vLLM (vllm).  Skipped are the
availability matrix (no ID column), #4 and #5, everything under "Retired",
models past their retirement date and models that are not chat models
(embeddings, speech, images, OCR), header rows repeated inside a table, and
models of other publishers on #2 (Mistral: no request format here).  A model (by its name) on several endpoints
is taken from the first of #2, #1, #6, #3.
"""
from __future__ import annotations

from datetime import date, datetime
from html.parser import HTMLParser
from pathlib import Path
import re
from typing import Any

from price_page import _grid

PAGE_PATTERNS = ("*.html", "*.htm")
MARKER = "available models on endpoint"
MAX_PAGE_BYTES = 20_000_000
ENDPOINTS = {1: "azure", 2: "vertex", 3: "vertex-openai", 6: "vllm"}
PRIORITY = (2, 1, 6, 3)
NOT_CHAT = re.compile(r"embedding|whisper|\bimage\b|\bocr\b|document ai|\btts\b|dall|sora|transcri", re.I)
GROUPS = {"anthropic": "anthropic", "google": "google", "openai": "openai"}
_NEW = re.compile(r"\(\s*new\s*\)", re.I)
_UPDATED = re.compile(r"last updated on\s+(\d{4}),?\s+([A-Za-z]{3})[a-z]*\.?\s+(\d{1,2})", re.I)
_ENDPOINT = re.compile(r"endpoint\s*#\s*(\d+)", re.I)
_DATE = re.compile(r"(\d{4}-\d{2}-\d{2})")


class _Page(HTMLParser):
    """Tables with the heading above them; marks tables under a 'Retired' heading."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.tables: list[dict[str, Any]] = []
        self.text: list[str] = []
        self._stack: list[list[list[tuple[str, int, int]]]] = []
        self._cell: list[str] | None = None
        self._span = (1, 1)
        self._heading: list[str] | None = None
        self.last_heading = ""
        self.retired = False

    @staticmethod
    def _int(value: str | None) -> int:
        try:
            return max(1, min(50, int(value or 1)))
        except ValueError:
            return 1

    def handle_starttag(self, tag, attrs):
        if tag in ("h1", "h2", "h3", "h4", "h5", "h6") and not self._stack:
            self._heading = []
        elif tag == "table":
            self._stack.append([])
        elif tag == "tr" and self._stack:
            self._stack[-1].append([])
        elif tag in ("td", "th") and self._stack and self._stack[-1]:
            values = dict(attrs)
            self._cell, self._span = [], (self._int(values.get("rowspan")), self._int(values.get("colspan")))
        elif tag in ("br", "p", "div", "li") and self._cell is not None:
            self._cell.append(" ")

    def handle_endtag(self, tag):
        if tag in ("h1", "h2", "h3", "h4", "h5", "h6") and self._heading is not None:
            heading = re.sub(r"\s+", " ", "".join(self._heading)).strip()
            self._heading = None
            if heading:
                self.last_heading = heading
                if tag in ("h1", "h2") and "retired" in heading.lower():
                    self.retired = True
                elif tag in ("h1", "h2"):
                    self.retired = False
        elif tag in ("td", "th") and self._cell is not None and self._stack and self._stack[-1]:
            text = re.sub(r"\s+", " ", "".join(self._cell)).strip()
            self._stack[-1][-1].append((text, *self._span))
            self._cell = None
        elif tag == "table" and self._stack:
            rows = self._stack.pop()
            if not self._stack:
                self.tables.append({"heading": self.last_heading, "retired": self.retired, "rows": rows})

    def handle_data(self, data):
        if self._heading is not None:
            self._heading.append(data)
        if self._cell is not None:
            self._cell.append(data)
        if len(self.text) < 400:
            self.text.append(data)


def _columns(header: list[str]) -> dict[str, int]:
    found: dict[str, int] = {}
    for index, raw in enumerate(header):
        name = raw.lower().replace("\u201c", '"').replace("\u201d", '"')
        if name.startswith("creator"):
            found.setdefault("creator", index)
        elif name.startswith("publisher"):
            found.setdefault("publisher", index)
        elif "deployment name" in name or "model id" in name:
            found.setdefault("id", index)
        elif '"model"' in name:
            found.setdefault("request", index)
        elif "retirement" in name:
            found.setdefault("retire", index)
        elif name.strip() == "model":
            found.setdefault("label", index)
    return found


def _endpoint(heading: str, columns: dict[str, int], rows: list[list[str]]) -> int | None:
    match = _ENDPOINT.search(heading or "")
    if match and "available models" in heading.lower():
        return int(match.group(1))
    if "publisher" in columns:
        return 2
    if "request" in columns:
        values = [row[columns["request"]] for row in rows if len(row) > columns["request"]]
        return 3 if any(value.lower().startswith("google/") for value in values) else 6
    if "id" in columns:
        return 1
    return None


def _compact(text: str) -> str:
    return re.sub(r"\s+", "", text or "")


_WRITTEN = re.compile(r"([A-Za-z]{3,9})\.?\s+(\d{1,2}),?\s+(\d{4})")


def _retired(text: str, today: date) -> bool:
    """A plain retirement date in the past.  "October 13, 2027 or later", "Not sooner than ...",
    "No retirement date announced" and "N/A" leave the model in the menu while it is on the page."""
    text = (text or "").strip()
    if re.search(r"later|sooner|earliest|frühestens|announced", text, re.I):
        return False
    match = _DATE.search(text)
    try:
        if match:
            return date.fromisoformat(match.group(1)) < today
        match = _WRITTEN.search(text)
        if match:
            month = match.group(1)[:3].title()
            return datetime.strptime(f"{match.group(3)} {month} {match.group(2)}", "%Y %b %d").date() < today
    except ValueError:
        return False
    return False


def page_date(text: str) -> str:
    """'last updated on 2026, Dec 09' -> '2026-12-09' (or '')."""
    match = _UPDATED.search(text or "")
    if not match:
        return ""
    try:
        return datetime.strptime(f"{match.group(1)} {match.group(2).title()} {match.group(3)}", "%Y %b %d").date().isoformat()
    except ValueError:
        return ""


def parse_endpoint_html(html: str, today: date | None = None) -> tuple[list[dict[str, Any]], str]:
    """Models of the page as farm_models.json entries (with 'group'), and the page's update date."""
    models, updated, _ids = parse_endpoint_page(html, today)
    return models, updated


def parse_endpoint_page(html: str, today: date | None = None) -> tuple[list[dict[str, Any]], str, set[str]]:
    """As parse_endpoint_html, plus every model ID in use on the page (one model can have several)."""
    today = today or date.today()
    parser = _Page()
    parser.feed(html)
    parser.close()
    found: dict[str, tuple[int, dict[str, Any]]] = {}
    ids: set[str] = set()
    for table in parser.tables:
        if table["retired"] or len(table["rows"]) < 2:
            continue
        grid = _grid(table["rows"])
        columns = _columns(grid[0])
        if "id" not in columns or "label" not in columns:
            continue  # availability matrix, endpoint overview, other tables
        body = grid[1:]
        number = _endpoint(table["heading"], columns, body)
        if number not in ENDPOINTS:
            continue
        for row in body:
            repeated = _columns(row)
            if "id" in repeated and "label" in repeated:
                columns = repeated  # a header row in the middle of the table, not a model
                continue

            def cell(key: str) -> str:
                index = columns.get(key)
                return row[index] if index is not None and index < len(row) else ""
            label = re.sub(r"\s+", " ", _NEW.sub("", cell("label"))).strip()
            path_id = _compact(cell("id"))
            if not label or not path_id or NOT_CHAT.search(label) or NOT_CHAT.search(path_id):
                continue
            if _retired(cell("retire"), today):
                continue
            endpoint = ENDPOINTS[number]
            entry: dict[str, Any] = {"id": path_id.lower(), "label": label, "endpoint": endpoint}
            if path_id != path_id.lower():
                entry["path_id"] = path_id
            creator = cell("creator").strip().lower()
            publisher = _compact(cell("publisher")).lower()
            request = _compact(cell("request"))
            if endpoint == "vertex":
                if publisher and publisher not in ("google", "anthropic"):
                    continue  # e.g. Mistral: the connectors have no request format for it
                entry["publisher"] = publisher or ("anthropic" if "claude" in path_id.lower() else "google")
            elif endpoint == "vertex-openai":
                entry["model"] = request or f"google/{path_id}"
            elif endpoint == "vllm" and request and request != path_id:
                entry["model"] = request
            entry["group"] = GROUPS.get(creator.split()[0] if creator else "", "open")
            if endpoint == "vertex":
                entry["group"] = "anthropic" if entry["publisher"] == "anthropic" else "google"
            ids.add(entry["id"])
            key = label.casefold()  # the same model can have another ID on another endpoint
            known = found.get(key)
            if known is None or PRIORITY.index(number) < PRIORITY.index(known[0]):
                found[key] = (number, entry)
    models = [entry for _number, entry in found.values()]
    return models, page_date(" ".join(parser.text) + " " + html[:200_000]), ids


def find_endpoint_page(folder: Path) -> Path | None:
    """The newest saved Model Endpoint Reference page in the program folder, if any."""
    candidates = []
    for pattern in PAGE_PATTERNS:
        for path in folder.glob(pattern):
            try:
                if path.is_file() and path.stat().st_size <= MAX_PAGE_BYTES:
                    candidates.append(path)
            except OSError:
                continue
    for path in sorted(candidates, key=lambda item: item.stat().st_mtime, reverse=True):
        try:
            text = path.read_text(encoding="utf-8", errors="replace").casefold()
        except OSError:
            continue
        if MARKER in text and ("model id" in text or "deployment name" in text):
            return path
    return None
