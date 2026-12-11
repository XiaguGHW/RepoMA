"""Response schemas for the model's native structured output.

WORKBENCH_STRUCTURED_OUTPUT (on by default; 0 turns it off): when on, the answer
request carries a JSON Schema in addition to the prompt's JSON instructions.
The connector translates it per provider (Gemini responseSchema, Claude forced
tool call, OpenAI-compatible json_schema).  The schema only constrains the
shape and the fixed vocabularies (class names, confidence); every value is
still checked by the local validation, exactly as without the schema.

The schemas use a small JSON Schema subset that all three providers accept:
type (a name, or [name, "null"]), properties, required, items, enum,
description.
"""

from __future__ import annotations

import os
from typing import Any

SWITCH = "WORKBENCH_STRUCTURED_OUTPUT"
MAX_ENUM = 200  # Longer vocabularies stay free text (provider schema size limits).


def structured_output_enabled(env: "dict[str, str] | None" = None) -> bool:
    """On by default; 0/false/no/off turns it off.  Read per request, so a
    value set in .env applies after the GUI loads it."""
    value = (os.environ if env is None else env).get(SWITCH, "")
    return value.strip().lower() not in {"0", "false", "no", "off"}


def _strings(values: list[str] | None = None) -> dict[str, Any]:
    schema: dict[str, Any] = {"type": "string"}
    if values and len(values) <= MAX_ENUM:
        schema["enum"] = values
    return schema


def _string_list(values: list[str] | None = None) -> dict[str, Any]:
    return {"type": "array", "items": _strings(values)}


def locked_vocabulary(profile: dict | None) -> tuple[list[str], list[str]]:
    """Class names and rule IDs of a locked Codebook profile, in profile order."""
    names: list[str] = []
    rule_ids: list[str] = []
    if not isinstance(profile, dict):
        return names, rule_ids
    groups: list[Any] = [profile.get("global_rules", []), profile.get("table_rules", [])]
    for item in profile.get("classes", []):
        if isinstance(item, dict):
            if isinstance(item.get("name"), str) and item["name"] and item["name"] not in names:
                names.append(item["name"])
            groups.extend([item.get("decision_rules", []), item.get("boundaries", [])])
    for group in groups:
        for rule in group if isinstance(group, list) else []:
            if isinstance(rule, dict) and isinstance(rule.get("id"), str) and rule["id"] and rule["id"] not in rule_ids:
                rule_ids.append(rule["id"])
    return names, rule_ids


def answer_schema(profile: dict | None, *, classification_required: bool) -> dict[str, Any]:
    """{answer, classification}; classification is an object (required) or null.

    Property order matters for providers that honour it: the answer comes
    first, so a streamed preview can show it while the classification follows.
    """
    names, rule_ids = locked_vocabulary(profile)
    classification: dict[str, Any] = {
        "type": "object" if classification_required else ["object", "null"],
        "properties": {
            "label": _strings(names),
            "confidence": {"type": "string", "enum": ["high", "medium", "low"]},
            "alternative_label": {"type": "string", "description": "Empty, or one exact locked class name."},
            "reasons": {"type": "array", "items": {
                "type": "object",
                "properties": {"text": {"type": "string"}, "evidence_labels": _string_list()},
                "required": ["text", "evidence_labels"]}},
            "decisive_uncertainty": {"type": "string"},
            "check_next": _string_list(),
            "decision_path": {"type": "string"},
            "codebook_rule_ids": _string_list(rule_ids),
            "codebook_rule_pages": {"type": "array", "items": {"type": "integer"}},
            "codebook_rule_refs": _string_list(),
            "evidence_labels": _string_list(),
            "bg_evidence_pages": _string_list(),
            "uncertainties": _string_list(),
        },
    }
    classification["required"] = list(classification["properties"])
    return {
        "type": "object",
        "properties": {"answer": {"type": "string"}, "classification": classification},
        "required": ["answer", "classification"],
    }
