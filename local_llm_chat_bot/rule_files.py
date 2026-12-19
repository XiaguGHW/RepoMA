"""Rule files for batch classification: read any format, find the classes, build the system prompt.

A rule file is what the model classifies by: the thesis prompts (P1-P4 .txt,
which already end with the JSON answer format) or a colleague's codebook as
.txt, .md, .docx or .pdf.  The text is sent as the system prompt, as the
thesis scripts did.  When the file does not ask for the JSON answer itself,
the answer format with the confirmed class list is appended, so whoever
writes rules only writes rules.

The classes are found once per file content by asking the model, and every
name it gives must occur in the rule text; the user confirms or edits the
list on the page.
"""

from __future__ import annotations

import hashlib
import json
import logging
import re
import unicodedata
from pathlib import Path
from typing import Any, Callable

RULE_SUFFIXES = (".txt", ".md", ".docx", ".pdf")
# The thesis prompts ask for this key; a file that names it brings its own answer format.
FORMAT_MARKER = "class_label"
NO_CLASS_FALLBACK = "Keine passende Klasse"
# Rough size check: about 4 characters per token; the rule text goes with every BG request.
CHARS_PER_TOKEN = 4
LONG_RULES_TOKENS = 60_000
MAX_CLASSES = 40


def read_rule_text(path: Path) -> str:
    """Plain text of a rule file (.txt/.md/.docx/.pdf); ValueError when there is none."""
    suffix = path.suffix.lower()
    if suffix not in RULE_SUFFIXES:
        raise ValueError(f"Rule file: use {', '.join(RULE_SUFFIXES)} (got {suffix or 'no extension'}).")
    if not path.is_file():
        raise FileNotFoundError(f"Rule file not found: {path}")
    if suffix in (".txt", ".md"):
        try:
            text = path.read_text(encoding="utf-8")  # as the thesis scripts read their prompts
        except UnicodeDecodeError:
            from local_document_library import read_local_text
            text = read_local_text(path)
    elif suffix == ".docx":
        text = _docx_text(path)
    else:
        text = _pdf_text(path)
    text = text.strip()
    if not text:
        raise ValueError(f"Rule file has no readable text (a scanned PDF needs a text layer): {path}")
    return text


def _docx_text(path: Path) -> str:
    try:
        from docx import Document
    except ImportError as exc:
        raise ValueError("Word rule files need python-docx (requirements.txt).") from exc
    document = Document(str(path))
    parts: list[str] = []
    body = document.element.body
    paragraphs = {id(paragraph._p): paragraph for paragraph in document.paragraphs}
    tables = {id(table._tbl): table for table in document.tables}
    for child in body.iterchildren():  # paragraphs and tables in document order
        if id(child) in paragraphs:
            text = paragraphs[id(child)].text.strip()
            if text:
                parts.append(text)
        elif id(child) in tables:
            for row in tables[id(child)].rows:
                cells = [cell.text.strip().replace("\n", " ") for cell in row.cells]
                cells = [cell for index, cell in enumerate(cells) if cell and cell not in cells[:index]]
                if cells:
                    parts.append(" | ".join(cells))
    return "\n".join(parts)


def _pdf_text(path: Path) -> str:
    try:
        import fitz
    except ImportError as exc:
        raise ValueError("PDF rule files need PyMuPDF (requirements.txt).") from exc
    with fitz.open(str(path)) as document:
        return "\n\n".join(page.get_text("text").strip() for page in document)


def has_answer_format(text: str) -> bool:
    return FORMAT_MARKER in text


def answer_format(classes: list[str]) -> str:
    """Appended to rule files without their own answer format (German, like the batch question)."""
    listed = "\n".join(f"- {name}" for name in classes)
    return (
        "\n\n--- ANTWORTFORMAT (vom Programm ergänzt) ---\n"
        "Zulässige Klassen (genau so schreiben):\n"
        f"{listed}\n\n"
        "Antworte ausschließlich mit einem JSON-Objekt:\n"
        '{"class_label": "<genau eine zulässige Klasse>", '
        '"reasoning": "<kurze Begründung mit den entscheidenden Belegen>", '
        '"confidence_percent": <0-100>, '
        '"possible_classes_if_ambiguous": ["<weitere passende zulässige Klassen>"]}\n'
        f'Passt keine Klasse und nennen die Regeln dafür keine eigene Klasse, schreibe "{NO_CLASS_FALLBACK}".'
    )


def system_prompt(text: str, classes: list[str] | None) -> str:
    """The rule text as is when it has its own answer format; else with the answer format appended."""
    if has_answer_format(text):
        return text
    if not classes:  # the page asks for classes first; scripts may still send bare rules
        logging.warning("Rule file has no JSON answer format and no class list: sent as it is.")
        return text
    return text + answer_format(classes)


def estimated_tokens(text: str) -> int:
    return len(text) // CHARS_PER_TOKEN + 1


def content_key(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:32]


def class_key(text: str) -> str:
    """Class names compared without case, width or spacing differences."""
    return _key(text)


def _key(text: str) -> str:
    text = unicodedata.normalize("NFKC", text).casefold()
    text = re.sub(r"[‐-―−]", "-", text)
    return re.sub(r"\s+", " ", text).strip()


DETECT_SYSTEM = (
    "You read classification rules (a codebook or prompt) and list the classes they define. "
    "Answer only with JSON.")
DETECT_QUESTION = (
    "Which classes does the rule text below let a classifier choose from? Give each class name exactly "
    "as written in the text (same spelling and language), once, plus one short verbatim quote from the "
    "text that defines or names it. Include a class for 'none of the classes / other' only if the text "
    "defines one, and name it in \"none_class\". Do not invent classes.\n"
    'Answer: {"classes": [{"name": "...", "quote": "..."}], "none_class": "<name or null>"}\n\n'
    "--- RULE TEXT ---\n{rules}\n--- END ---")


def parse_detected(raw: str, text: str) -> dict[str, Any]:
    """Model answer -> {"classes": [{name, quote, in_text}], "none_class"}; names checked against the text."""
    from batch_classification import parse_json_response
    payload, _status = parse_json_response(raw)
    if not isinstance(payload, dict):
        raise ValueError(f"The model gave no readable class list: {str(raw)[:200]}")
    haystack = _key(text)
    classes: list[dict[str, Any]] = []
    seen: set[str] = set()
    for item in payload.get("classes") or []:
        name = str(item.get("name") if isinstance(item, dict) else item or "").strip()
        if not name or _key(name) in seen:
            continue
        seen.add(_key(name))
        quote = str(item.get("quote") or "").strip()[:300] if isinstance(item, dict) else ""
        classes.append({"name": name, "quote": quote, "in_text": _key(name) in haystack})
        if len(classes) >= MAX_CLASSES:
            break
    none_class = payload.get("none_class")
    none_class = str(none_class).strip() if none_class not in (None, "", "null") else ""
    if none_class and _key(none_class) not in {_key(c["name"]) for c in classes}:
        none_class = ""
    return {"classes": classes, "none_class": none_class}


def detect_classes(text: str, ask: Callable[[str, str], str], cache_dir: Path | None = None,
                   refresh: bool = False) -> dict[str, Any]:
    """Classes defined by the rules, from the cache or one model request ``ask(system, question)``."""
    key = content_key(text)
    cache = cache_dir / f"{key}.json" if cache_dir else None
    if cache and cache.is_file() and not refresh:
        try:
            found = json.loads(cache.read_text(encoding="utf-8"))
            found["cached"] = True
            return found
        except (OSError, ValueError):
            pass
    found = parse_detected(ask(DETECT_SYSTEM, DETECT_QUESTION.replace("{rules}", text)), text)
    if not found["classes"]:
        raise ValueError("No classes found in the rule file; enter them by hand.")
    if cache:
        cache.parent.mkdir(parents=True, exist_ok=True)
        cache.write_text(json.dumps(found, ensure_ascii=False, indent=2), encoding="utf-8")
    return {**found, "cached": False}


def clean_classes(values: list[str] | None) -> list[str]:
    """Confirmed class list from the page: trimmed, no empty lines or duplicates."""
    out: list[str] = []
    for value in values or []:
        name = str(value).strip()
        if name and _key(name) not in {_key(item) for item in out}:
            out.append(name)
    return out[:MAX_CLASSES]
