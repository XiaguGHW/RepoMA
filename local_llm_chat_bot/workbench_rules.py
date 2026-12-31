"""Rule files (Codebooks) of the chat: the original text as numbered passages, the rule
profile built from them, failure reasons and rule-ID checks.

The job runner and HTTP endpoints stay in chat_workbench.
"""

from __future__ import annotations

import re
from datetime import datetime
from typing import Any

from release_safety import safe_error
from request_runtime import proxy_idle_seconds
from workbench_i18n import UIMessage


def with_blocks(record: dict, values: object, key: str = "blocks") -> dict:
    """Keep text-block references of nonpaged Codebooks (TXT/DOCX) when present.

    The key is added only when the source carried it, so a PDF profile and an
    unchanged edit round-trip keep exactly their previous shape.
    """
    if isinstance(values, list):
        record[key] = [int(value) for value in values if str(value).isdigit() and int(value) > 0]
    return record


def profile_rules_in_order(draft: dict):
    """Yield (owner, rule) for every rule; owner is a class key or '' for global/table rules."""
    for key in ("global_rules", "table_rules"):
        for rule in draft.get(key, []) if isinstance(draft.get(key), list) else []:
            if isinstance(rule, dict):
                yield "", rule
    for item in draft.get("classes", []) if isinstance(draft.get("classes"), list) else []:
        if not isinstance(item, dict):
            continue
        owner = re.sub(r"[^a-z0-9]+", "-", str(item.get("name", "")).casefold()).strip("-") or "class"
        for key in ("decision_rules", "boundaries"):
            for rule in item.get(key, []) if isinstance(item.get(key), list) else []:
                if isinstance(rule, dict):
                    yield owner, rule


def rule_id_conflicts(draft: dict | None) -> list[str]:
    """Rule IDs used more than once anywhere in the profile, in first-seen order."""
    counts: dict[str, int] = {}
    for _owner, rule in profile_rules_in_order(draft or {}):
        if isinstance(rule.get("id"), str):
            counts[rule["id"]] = counts.get(rule["id"], 0) + 1
    return [rule_id for rule_id, count in counts.items() if count > 1]


# Codebook rule files the workbench can prepare, by lower-case suffix.
CODEBOOK_FILE_TYPES = {".pdf": "pdf", ".docx": "docx", ".txt": "txt"}


# Offered first when no rule-parsing model was used before (UI default only).
CODEBOOK_RECOMMENDED_MODEL = "claude-haiku-5-5"


CODEBOOK_JOB_LOG_LIMIT = 200


CODEBOOK_FAILURE_REASONS = {
    "output_limit", "timeout", "network", "http", "invalid_json", "empty", "model_error",
    "cancelled", "no_rules", "empty_file", "encoding", "binary", "unreadable", "interrupted", "internal",
    "proxy", "connect_timeout", "proxy_idle",
}


def local_timestamp() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def codebook_unit_label(unit: dict | None):
    """Localized, user-facing name of one page or text-block range."""
    if not unit:
        return None
    if unit.get("kind") == "page":
        return UIMessage("rulejob.unit.page", "zh", number=unit["number"])
    if unit.get("first") == unit.get("last"):
        return UIMessage("rulejob.unit.block", "zh", number=unit["first"])
    return UIMessage("rulejob.unit.blocks", "zh", first=unit["first"], last=unit["last"])


class CodebookPrepareError(RuntimeError):
    """A classified Codebook preparation failure with a user-explainable reason."""

    def __init__(self, reason: str, stage: str, *, unit: dict | None = None, attempts: int | None = None,
                 technical: Any = "", params: dict | None = None):
        technical_text = safe_error(technical if isinstance(technical, str) else str(technical or ""))
        super().__init__(technical_text or reason)
        self.reason = reason if reason in CODEBOOK_FAILURE_REASONS else "internal"
        self.stage, self.unit, self.attempts = stage, unit, attempts
        self.technical, self.params = technical_text, dict(params or {})

    def messages(self) -> tuple[UIMessage, UIMessage]:
        """(full message, short card text); both re-localized by the browser."""
        params = dict(self.params)
        where = codebook_unit_label(self.unit) or UIMessage(f"rulejob.where.{self.stage}", "zh")
        params.setdefault("where", where)
        params.setdefault("unit", where)
        if self.attempts is not None:
            params.setdefault("attempts", self.attempts)
        full = UIMessage(f"rulejob.reason.{self.reason}", "zh", **{
            key: params[key] for key in re_placeholders(f"rulejob.reason.{self.reason}") if key in params})
        short = UIMessage(f"rulejob.short.{self.reason}", "zh", **{
            key: params[key] for key in re_placeholders(f"rulejob.short.{self.reason}") if key in params})
        return full, short


def re_placeholders(key: str) -> set[str]:
    from workbench_i18n import runtime_messages
    return set(re.findall(r"\{(\w+)\}", runtime_messages()["zh"][key]))


def proxy_idle_message_seconds(failure: Any) -> int:
    """Seconds of a "closed by the local proxy" failure: connector text, page message or an error around one."""
    message = getattr(failure, "ui_message", failure)
    while isinstance(message, UIMessage):
        if message.message_key == "model.proxy_idle":
            return int(message.params.get("seconds") or 0)
        message = message.params.get("detail")
    return proxy_idle_seconds(message)


def classify_model_failure(failure: Any) -> tuple[str, dict[str, Any]]:
    """Map a connector failure text to a stable reason code."""
    if isinstance(failure, UIMessage) and failure.message_key in {"model.empty", "model.empty_endpoint"}:
        return "empty", {}
    idle = proxy_idle_message_seconds(failure)
    if idle:
        return "proxy_idle", {"seconds": idle}
    text = str(failure or "").casefold()
    if "max_tokens" in text or "(length)" in text or "max tokens" in text:
        return "output_limit", {}
    if "proxyerror" in text or "proxy error" in text:
        return "proxy", {}
    if "connecttimeout" in text:
        return "connect_timeout", {}
    if "no complete response within" in text or "timed out" in text or "timeout" in text:
        return "timeout", {}
    if text.startswith("http error"):
        match = re.search(r"\d{3}", text)
        return "http", {"status": match.group(0) if match else "?"}
    if "connection" in text or text.startswith("error after"):
        return "network", {}
    return "model_error", {}


def split_text_in_half(text: str) -> tuple[str, str]:
    """Split near the middle, preferring a line break, then a space."""
    middle = len(text) // 2
    window = max(80, len(text) // 5)
    for separator in ("\n\n", "\n", " "):
        left = text.rfind(separator, max(0, middle - window), middle + 1)
        right = text.find(separator, middle, min(len(text), middle + window))
        candidates = [index for index in (left, right) if index > 0]
        if candidates:
            cut = min(candidates, key=lambda index: abs(index - middle))
            return text[:cut].strip(), text[cut:].strip()
    return text[:middle].strip(), text[middle:].strip()


# -- original text as numbered passages ------------------------------------------------------

PASSAGE_CHARS = 280    # short enough to cite, long enough to keep a rule together
MAX_PASSAGES = 150     # every passage ID is an allowed value in the answer schema
_PAGE_HEAD = re.compile(r"^--- Seite (\d+) ---$")
_HEADING = re.compile(r"^(#{1,6}\s|\d+(\.\d+)*\.?\s+[A-ZÄÖÜ]|[A-Z][.)]\s)")


def text_pages(text: str) -> list[tuple[int | None, list[str]]]:
    """The lines of each page of a converted PDF ("--- Seite N ---"); one entry without a page otherwise."""
    pages: list[tuple[int | None, list[str]]] = [(None, [])]
    for line in text.splitlines():
        head = _PAGE_HEAD.match(line.strip())
        if head:
            pages.append((int(head[1]), []))
        else:
            pages[-1][1].append(line.rstrip())
    return [(page, lines) for page, lines in pages if any(line.strip() for line in lines)]


def rule_passages(text: str, paged: bool, names: list[str] | None = None) -> list[dict[str, Any]]:
    """The rule text in reading order as passages with an ID: S3-2 (page 3) or A12 (no pages).

    Nothing is reworded, left out or reordered.  A passage ends at a heading, before a line
    that starts with a class name (``names``), or at a line end;
    long rules get longer passages, so that their number stays limited."""
    size = PASSAGE_CHARS
    starts = [name.strip().casefold() for name in names or [] if name.strip()]
    passages = _passages(text, paged, size, starts)
    while len(passages) > MAX_PASSAGES and size < len(text):
        size *= 2
        passages = _passages(text, paged, size, starts)
    return passages


def _passages(text: str, paged: bool, size: int, starts: list[str]) -> list[dict[str, Any]]:
    passages: list[dict[str, Any]] = []
    for page, lines in text_pages(text) if paged else [(None, text.splitlines())]:
        parts: list[str] = []
        current: list[str] = []
        length = 0
        for line in lines:
            closed = not line.strip() or (bool(current) and current[-1].rstrip().endswith((".", ":", ";", "!", "?", "]")))
            begins = _HEADING.match(line.strip()) or line.strip().casefold().startswith(tuple(starts))
            if current and ((length >= size and closed) or length >= 2 * size or (length >= size // 4 and begins)):
                parts.append("\n".join(current).strip("\n"))
                current, length = [], 0
            current.append(line.rstrip())
            length += len(line) + 1
        parts.append("\n".join(current).strip("\n"))
        for number, part in enumerate((part for part in parts if part.strip()), start=1):
            if page is not None:
                passages.append({"id": f"S{page}-{number}", "text": part, "pages": [page]})
            else:
                count = len(passages) + 1
                passages.append({"id": f"A{count}", "text": part, "pages": [], "blocks": [count]})
    return passages


def original_rules_draft(passages: list[dict[str, Any]], classes: list[dict[str, Any]]) -> dict[str, Any]:
    """Rule profile of the original text: the classes found, and every passage as a rule that can be cited."""
    from rule_files import class_key
    keyed = [(class_key(item["text"]), item) for item in passages]
    draft_classes = []
    for found in classes:
        name, quote = str(found["name"]).strip(), str(found.get("quote") or "").strip()
        wanted = [class_key(value) for value in (quote, name) if value]
        source = next((item for value in wanted for text, item in keyed if value in text), None)
        record = {"name": name, "definition": quote or name, "decision_rules": [], "boundaries": [],
                  "evidence_pages": list(source["pages"]) if source else []}
        if source and "blocks" in source:
            record["evidence_blocks"] = list(source["blocks"])
        draft_classes.append(record)
    return {"classes": draft_classes, "global_rules": passages, "table_rules": [], "uncertainties": []}
