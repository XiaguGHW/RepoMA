"""Which Bosch Model Farm endpoint, path and request name a model ID uses.

The model menus and both connectors (chat: ``llm_connector_with_prompt_caching``,
batch: ``batch_requests``) read ``farm_models.json`` next to this file. It lists
the models of the Farm "Model Endpoint Reference" page with their endpoint:

* ``vertex``        #2 Vertex AI: google/v1/publishers/{publisher}/models/{id}:{method} (Gemini, Claude)
* ``azure``         #1 Azure OpenAI: openai/deployments/{id}/chat/completions?api-version=...
* ``vertex-openai`` #3 Vertex AI OpenAI-compatible: google/v1/endpoints/{id}/openapi/chat/completions,
                    request "model" = {publisher}/{id}
* ``vllm``          #6 vLLM: providers/bosch/msp/{id}/v1/chat/completions, request "model" case-sensitive

Models that are not listed are recognised by name (gemini/claude, ``...-maas`` / ``...-oss``,
glm/qwen, gpt/o1/o3/llama/deepseek) or written by hand as ``<endpoint>:<id>`` with an optional
``=<request model>``, e.g. ``vllm:glm-5.4=GLM-5.4``.
"""

from __future__ import annotations

import json
import re
import logging
from datetime import date
from dataclasses import dataclass
from pathlib import Path
from typing import Any

TABLE = Path(__file__).resolve().parent / "farm_models.json"
ENDPOINTS = ("vertex", "azure", "vertex-openai", "vllm")
_cache: dict[str, Any] = {}


@dataclass(frozen=True)
class FarmModel:
    id: str                 # value in menus, settings and prices (lower case)
    endpoint: str           # one of ENDPOINTS
    path_id: str            # model part of the URL path
    request_model: str      # "model" of an OpenAI-compatible request body
    publisher: str = ""     # vertex: google / anthropic
    label: str = ""
    group: str = ""

    @property
    def family(self) -> str:
        """Request format of the connectors: gemini, claude or openai."""
        if self.endpoint == "vertex":
            return "claude" if self.publisher == "anthropic" else "gemini"
        return "openai"

    def openai_base_url(self, base: str) -> str:
        """Base URL for the OpenAI SDK (it appends /chat/completions)."""
        if self.endpoint == "vertex-openai":
            return f"{base}/google/v1/endpoints/{self.path_id}/openapi"
        if self.endpoint == "vllm":
            return f"{base}/providers/bosch/msp/{self.path_id}/v1"
        return f"{base}/openai/deployments/{self.path_id}"

    @property
    def wants_api_version(self) -> bool:
        return self.endpoint == "azure"


def _page_stamp(folder: Path) -> tuple:
    stamp = []
    for pattern in ("*.html", "*.htm"):
        for page in folder.glob(pattern):
            try:
                stamp.append((page.name, page.stat().st_mtime_ns))
            except OSError:
                continue
    return tuple(sorted(stamp))


def load_table(path: Path = TABLE) -> dict[str, Any]:
    """The table, re-read when the file changes; an empty table if it is missing or broken.

    A saved "Model Endpoint Reference" page next to it decides the menus: models it lists are
    shown (with the table's details where the table has them), the others are hidden from the
    menus but still known for a typed model ID (``page_source`` says what was read)."""
    try:
        stamp = (path.stat().st_mtime_ns, _page_stamp(path.parent))
    except OSError:
        return {"groups": []}
    if _cache.get("path") == str(path) and _cache.get("stamp") == stamp:
        return _cache["data"]
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data.get("groups"), list):
            raise ValueError("groups missing")
    except (OSError, ValueError) as exc:
        logging.warning("Model table %s is unreadable (%s); using model-name rules only", path, exc)
        data = {"groups": []}
    data = merge_endpoint_page(data, path.parent)
    _cache.update(path=str(path), stamp=stamp, data=data)
    return data


def merge_endpoint_page(data: dict[str, Any], folder: Path) -> dict[str, Any]:
    """The menus follow a saved Model Endpoint Reference page: table models that are not on it get
    ``off_page`` (hidden from the menus), page models the table lacks are added. The ID counts, not the
    name: a model retired on one endpoint can go on under another ID on another endpoint."""
    import model_page
    source: dict[str, Any] = {"kind": "bundled"}
    page = model_page.find_endpoint_page(folder)
    if page is None:
        return {**data, "page_source": source}
    try:
        models, updated, page_ids = model_page.parse_endpoint_page(page.read_text(encoding="utf-8", errors="replace"))
    except Exception as exc:  # a broken page must never break the menus
        logging.warning("Model page %s is unreadable: %s", page.name, exc)
        return {**data, "page_source": {"kind": "bundled", "page_error": f"{page.name}: {type(exc).__name__}"}}
    if not models:
        return {**data, "page_source": {"kind": "bundled", "page_error": f"{page.name}: 0 models"}}
    groups = [dict(group, models=list(group.get("models", []))) for group in data.get("groups", [])
              if isinstance(group, dict)]
    listed: set[str] = set()
    names: set[str] = set()
    hidden = 0
    for group in groups:
        kept = []
        for model in group["models"]:
            if isinstance(model, dict):
                model_id = str(model.get("id") or "").strip().lower()
                on_page = model_id in page_ids
                model = {key: value for key, value in model.items() if key != "off_page"}
                if on_page:
                    listed.add(model_id)
                    names.add(str(model.get("label") or "").strip().casefold())
                else:
                    model["off_page"] = True
                    hidden += 1
            kept.append(model)
        group["models"] = kept
    by_group = {str(g.get("group") or ""): g for g in groups}
    labels = {"anthropic": "Anthropic (Claude)", "google": "Google (Gemini)", "openai": "OpenAI (GPT)",
              "open": "Open models (DeepSeek, Llama, Qwen, GLM)"}
    added = 0
    for model in models:
        if model["id"] in listed or model["label"].casefold() in names:
            continue  # listed already (also under another ID): the table's details are kept
        if model["group"] not in by_group:
            by_group[model["group"]] = {"group": model["group"], "models": [],
                                        "label": labels.get(model["group"], model["group"])}
            groups.append(by_group[model["group"]])
        group = by_group[model["group"]]
        group["models"].append({key: value for key, value in model.items() if key != "group"})
        listed.add(model["id"])
        names.add(model["label"].casefold())
        added += 1
    saved = updated or date.fromtimestamp(page.stat().st_mtime).isoformat()
    source = {"kind": "page", "file": page.name, "date": saved, "models": len(models), "added": added,
              "hidden": hidden}
    return {**data, "groups": groups, "page_source": source}


def _entry(model: dict[str, Any], group: str) -> FarmModel | None:
    model_id = str(model.get("id") or "").strip().lower()
    endpoint = str(model.get("endpoint") or "").strip().lower()
    if not model_id or endpoint not in ENDPOINTS:
        return None
    path_id = str(model.get("path_id") or model.get("id")).strip()
    publisher = str(model.get("publisher") or "").strip().lower()
    request = str(model.get("model") or "").strip()
    if not request:
        request = f"{publisher}/{path_id}" if endpoint == "vertex-openai" and publisher else path_id
    return FarmModel(model_id, endpoint, path_id, request, publisher, str(model.get("label") or model_id), group)


def fast_setting(model: FarmModel) -> dict[str, Any]:
    """The request fields that make this model think as little as it can; {} when that gains nothing.

    Measured per model through the Farm on 2026-12-31 (docs/temp_checks.md, sections 11 and 12).  Left out
    on purpose: Claude models that already answer without thinking first, Flash-Lite (minimal by default),
    Gemini 4 Hydrogen, DeepSeek and Qwen (not faster)."""
    name = model.id.split(":")[-1].split("/")[-1]
    if model.family == "claude":
        if name.startswith("claude-sonnet-5-5"):
            return {"thinking": {"type": "between_tools"}}
        return {"output_config": {"effort": "low"}} if refuses_forced_tool(model) else {}
    if model.family == "gemini":
        if "hydrogen" in name or "lite" in name:
            return {}
        if name.startswith("gemini-2.5-pro"):
            return {"thinkingConfig": {"thinkingBudget": 128}}
        if name.startswith(("gemini-3.5-flash", "gemini-3.6-flash")):
            return {"thinkingConfig": {"thinkingLevel": "MINIMAL"}}
        return {"thinkingConfig": {"thinkingLevel": "LOW"}} if name.startswith(("gemini-3", "gemini-4")) else {}
    if name.startswith(("gpt-5", "gpt-6-sol", "gpt-6-luna")):
        return {"reasoning_effort": "none"}
    if name.startswith(("gpt-6", "o1", "o3")):  # these refuse "none"
        return {"reasoning_effort": "low"}
    if name.startswith("glm-5.3-flash"):
        return {"chat_template_kwargs": {"enable_thinking": False}}
    return {}


def refuses_forced_tool(model: FarmModel) -> bool:
    """Claude models that answer a forced tool call (our way to ask for a fixed format) with HTTP 400."""
    return model.family == "claude" and re.search(
        r"claude-(opus|sonnet)-5-[56]|claude-(fable|mythos)-5-[12]", model.id) is not None


def listed_models(path: Path = TABLE) -> list[FarmModel]:
    out = []
    for group in load_table(path).get("groups", []):
        for model in group.get("models", []) if isinstance(group, dict) else []:
            entry = _entry(model, str(group.get("group") or "")) if isinstance(model, dict) else None
            if entry:
                out.append(entry)
    return out


def menu(path: Path = TABLE) -> list[dict[str, Any]]:
    """Groups for the model menus: [{group, label, models: [{id, label}]}], without hidden models."""
    groups = []
    for group in load_table(path).get("groups", []):
        if not isinstance(group, dict):
            continue
        models = [{"id": e.id, "label": e.label} for e in
                  (_entry(m, str(group.get("group") or "")) for m in group.get("models", [])
                   if isinstance(m, dict) and not m.get("off_page"))
                  if e]
        if models:
            groups.append({"group": str(group.get("group") or ""), "label": str(group.get("label") or ""),
                           "models": models})
    return groups


def _guess(raw: str) -> FarmModel | None:
    name = raw.lower()
    last = raw.split("/")[-1]
    if "gemini" in name:
        return FarmModel(name, "vertex", last, raw, "google")
    if "claude" in name:
        return FarmModel(name, "vertex", last, raw, "anthropic")
    if "-maas" in name or "-oss" in name:
        return FarmModel(name, "vertex-openai", last, raw)
    if name.startswith(("glm", "qwen")):
        return FarmModel(name, "vllm", last, raw)
    if (name.startswith(("gpt", "o1", "o3", "o4", "llama", "deepseek", "openai-")) or "openai-" in name
            or "llama" in name or "deepseek" in name):
        return FarmModel(name, "azure", raw, raw)
    return None


def resolve(model_id: str, path: Path = TABLE) -> FarmModel:
    """Endpoint, path ID and request model for a model ID; ValueError if it cannot be placed."""
    raw = str(model_id or "").strip()
    head, _, request = raw.partition("=")
    endpoint, colon, rest = head.partition(":")
    if colon and endpoint.lower() in ENDPOINTS and rest.strip():
        endpoint = endpoint.lower()
        path_id = rest.strip().split("/")[-1] if endpoint == "vertex-openai" else rest.strip()
        publisher = "anthropic" if endpoint == "vertex" and "claude" in rest.lower() else (
            "google" if endpoint == "vertex" else "")
        return FarmModel(raw.lower(), endpoint, path_id, request.strip() or rest.strip(), publisher)
    lowered = raw.lower()
    for entry in listed_models(path):
        if entry.id == lowered:
            return entry
    guessed = _guess(raw)
    if guessed is None:
        raise ValueError(f"Cannot place model {raw!r}: not in farm_models.json and no known name "
                         "(gemini, claude, gpt, o1, o3, llama, deepseek, glm, qwen, *-maas). "
                         "Write it as <endpoint>:<id>[=<request model>], endpoint one of " + ", ".join(ENDPOINTS))
    return guessed
