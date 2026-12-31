"""Local browser workbench for the Bosch Farm code/document chat.

Run only on 127.0.0.1.  The browser is a local UI: paths, indexes, source
files, credentials and session data stay on the computer that starts it.
"""
from __future__ import annotations

from workbench_startup import (APP_DIRECTORY, StartupConfig, StartupError, FarmEnvironment, HOST, bootstrap,
                               check_state_directory, check_port, install_command, open_browser_when_ready,
                               running_workbench, workbench_url)


import webbrowser
import asyncio
import contextvars
import copy
import hashlib
import importlib.util
import json
import os
import logging
import re
import shutil
import sys
import threading
import time
import urllib.request
import uuid
from concurrent.futures import ThreadPoolExecutor, as_completed
from contextvars import ContextVar
from dataclasses import dataclass
from functools import wraps
from queue import Empty, Full, Queue
from datetime import datetime
from pathlib import Path
from typing import Any, Callable, cast

STARTUP_CONFIG = bootstrap() if __name__ == '__main__' else StartupConfig()
FARM_ENVIRONMENT = FarmEnvironment()

try:
    from fastapi import FastAPI, HTTPException, Request
    from fastapi.responses import HTMLResponse, StreamingResponse, JSONResponse
    import uvicorn

    import page_presence

    from release_safety import (safe_error, summarize_usage, context_state_error, valid_rule_profile)
    from dotenv import dotenv_values, load_dotenv
    from workbench_i18n import catalog_script_json, UIMessage, localize_message
    from workbench_frontend import load_frontend_html
    from workbench_session import Session
    from workbench_tasks import ModelSlot
    import workbench_state_files as state_files
    from workbench_messages import (UIRequestError, UIValidationError, error_copy, message_payload, redact_value,
                                    ui_message)
    from workbench_models import (BGRequest, CacheConfirmRequest, CacheFileRequest, ChatCancelRequest,
                                  ChatRequest, CodebookEditRequest, CodebookPrepareRequest, CompareRequest,
                                  CoverageRequest, ExportRequest, LanguageRequest, ModelSwitchRequest, ModelTestRequest,
                                  OperationCancelRequest, PathRequest, RetrievalRequest,
                                  SessionDeleteRequest, SessionOpenRequest,
                                  SessionPinRequest, SessionRenameRequest, Setup, TargetRequest)
    from workbench_model_calls import (check_answer_size, check_request, commit_answer, model_request_failed,
                                       require_model_success)
    # Re-exported for tests and diagnostics scripts.
    from workbench_model_calls import accounted_model_call, connector_failure  # noqa: F401
    from workbench_structured import Attempt, CallTask, StructuredCallError, call_model_text, structured_call
    from workbench_schemas import answer_schema, structured_output_enabled
    from workbench_rules import (CODEBOOK_FILE_TYPES, CODEBOOK_JOB_LOG_LIMIT, CODEBOOK_JSON_REPAIR_SYSTEM,
                                 CODEBOOK_MERGE_SYSTEM, CODEBOOK_PAGE_SYSTEM, CODEBOOK_RECOMMENDED_MODEL,
                                 CODEBOOK_SECTION_SYSTEM, CodebookParseBudget, CodebookPrepareError,
                                 classify_model_failure, codebook_notes_text, codebook_piece_request,
                                 codebook_text_units, codebook_unit_key, codebook_unit_label, json_error_detail,
                                 load_codebook_note_cache, local_timestamp, namespace_duplicate_rule_ids,
                                 nonpaged_references, parse_codebook_note, rule_id_conflicts, split_codebook_piece,
                                 with_blocks)
    from workbench_materials import (BG_DOSSIER_CACHE_VERSION, BG_DOSSIER_FORMAT, BG_DOSSIER_RETRY_TOKENS,
                                     BG_DOSSIER_SHORTEN, BG_DOSSIER_TOKENS, MATERIAL_GROUP_FORMAT,
                                     MATERIAL_GROUP_NOTE_VERSION, MATERIAL_GROUP_TOKENS, MATERIAL_KIND_LINE,
                                     MATERIAL_MERGE_FORMAT, MATERIAL_MERGE_TOKENS, MATERIAL_SUMMARY_CACHE_VERSION,
                                     MATERIAL_SUMMARY_SYSTEM, PREREAD_VISUAL_INSTRUCTION, bg_dossier_identity,
                                     coverage_summary_for_answer, document_ocr_audit, document_pages,
                                     guess_document_kind, material_folder, material_retry_limit, model_document_kind,
                                     preread_groups, reading_hints, reading_plan, scope_message,
                                     selected_reading_chunks, selected_target_files, split_material_group,
                                     summary_groups, target_tree, traceable_evidence)
    from workbench_classification import (ANSWER_OUTPUT_TOKENS, ANSWER_RETRY_OUTPUT_TOKENS,
                                          ANSWER_SHORTEN_INSTRUCTION, ClassificationValidationError,
                                          classification_scope, image_group_notices, relevant_codebook_page_evidence,
                                          validated_model_action)
    from code_chat_agent import (PricingCatalog, ProjectState, SYSTEM, prompt_for, safe_name)
    from local_document_library import (LocalDocumentLibrary, SUPPORTED_DOCUMENT_EXTENSIONS, TextDecodingError,
                                        decode_text_bytes, material_role_label, MAX_CHUNKS_PER_DOCUMENT)
    from llm_connector_with_prompt_caching import LLMConnector, farm_base_url, farm_streaming_enabled
    from workbench_logging import network_summary, setup_logging
    import farm_models
    import vector_search
    from evaluation_page import router as evaluation_router, configure as configure_evaluation_page
    from request_runtime import (RequestControl, RequestStopped, RequestCancelled, RequestTimedOut,
                                 ResponseLimitExceeded, AnswerPreview, looks_like_action)
except ImportError as exc:
    if __name__ != '__main__':
        raise
    print('Cannot import runtime module: ' + str(exc.name or 'required dependency') +
          '\nKeep all downloaded program files together. Repair this Python environment with:\n' + install_command(), file=sys.stderr)
    raise SystemExit(1) from None


app = FastAPI(title="Bosch Assembly Assistant", docs_url=None, redoc_url=None)
# Evaluation page (/evaluation): ground-truth versions and evaluation runs, data in AI_Bot_State/evaluation.
app.include_router(evaluation_router)
configure_evaluation_page(lambda: app_state_home(), lambda: batch_farm_settings())
# LOCK serializes requests that change the session or its context, and the
# short moment in which a model task captures that context.  It is never held
# while a model call runs: the model slot (MODEL_SLOT) marks a running task, and
# context changes are refused while it is taken.
LOCK = threading.RLock()
ACTIVE: Session = {}
# At most one model task at a time; each stoppable by its operation ID
# (/api/operation/cancel).  MODEL_WORK_IN_PROGRESS is the slot's busy Event.
MODEL_SLOT = ModelSlot()
MODEL_WORK_IN_PROGRESS = MODEL_SLOT.busy
CHAT_TASK_GUARD = threading.Lock()
# Serializes small settings writes that may run while model work runs.
SETTINGS_GUARD = threading.Lock()
CHAT_TASK: dict[str, Any] = {}
# The session/context a browser page displays (X-Workbench-Context). Requests
# that act on the current context are rejected when it no longer matches, so a
# stale tab can never run in, or change, another tab's session or material scope.
PAGE_CONTEXT: ContextVar[str] = ContextVar("PAGE_CONTEXT", default="")
CONTEXT_HEADER = "X-Workbench-Context"
# Navigation that (re)binds a page, and controls that must work from any page.
# /api/codebook/edit has its own stricter guard: the edited profile_version.
UNCHECKED_PAGE_PATHS = {"/api/setup", "/api/session/open", "/api/session/new", "/api/language",
                        "/api/chat/cancel", "/api/operation/cancel", "/api/model-test", "/api/codebook/edit"}

# Retain existing local settings/sessions made by early workbench releases,
# while never sending their obsolete dotted Farm IDs to the endpoint again.
MODEL_ID_MIGRATIONS = {"claude-haiku-5.5": "claude-haiku-5-5",
                       "llama-3.3-70b-instruct-maas": "llama-3.3-70b-instruct"}  # Farm moved Llama to Azure


def canonical_model_id(value: Any) -> str:
    """Lower-case model ID; a hand-written request model after "=" keeps its case (vLLM names are case-sensitive)."""
    head, equals, request = str(value or "").strip().partition("=")
    model = head.strip().lower()
    model = MODEL_ID_MIGRATIONS.get(model, model)
    return f"{model}={request.strip()}" if equals and request.strip() else model


APP_NAME = "Bosch_Assembly_Assistant"
# Data lives next to the program: wherever the folder is unpacked, the
# launcher and the program find it there.  WORKBENCH_STATE_DIR can override.
LEGACY_STATE_HOME = Path(__file__).resolve().parent / "AI_Bot_State"
_STATE_HOME: Path | None = None


def resolve_state_home(environ=None) -> Path:
    environ = os.environ if environ is None else environ
    override = str(environ.get("WORKBENCH_STATE_DIR") or "").strip().strip('"')
    return Path(override).expanduser().resolve() if override else LEGACY_STATE_HOME


def app_state_home() -> Path:
    global _STATE_HOME
    if _STATE_HOME is None:
        _STATE_HOME = resolve_state_home()
    return _STATE_HOME


def workbench_settings_path() -> Path:
    return app_state_home() / "workbench_settings.json"


def model_tests_path() -> Path:
    return app_state_home() / "model_tests.json"


def material_selections_path() -> Path:
    return app_state_home() / "material_selections.json"


def codebook_profile_path() -> Path:
    return app_state_home() / "codebook_profile.json"


def write_json_atomically(path: Path, payload: Any) -> None:
    """Replace one local JSON file without ever exposing a half-written file.

    All workbench state stays beside the program.  Writing a sibling temporary
    file and replacing it only after close prevents an interrupted shutdown
    from corrupting settings, Codebook profiles or reusable evidence caches.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f".{path.name}.{os.getpid()}.{threading.get_ident()}.tmp")
    try:
        with temporary.open("w", encoding="utf-8", newline="") as handle:
            json.dump(payload, handle, ensure_ascii=False, indent=2)
            handle.flush()
            try:
                os.fsync(handle.fileno())
            except OSError:
                pass
        os.replace(temporary, path)
    finally:
        try:
            temporary.unlink()
        except FileNotFoundError:
            pass


def load_codebook_profile() -> dict:
    try:
        return state_files.decode(state_files.CODEBOOK_PROFILE,
                                  json.loads(codebook_profile_path().read_text(encoding="utf-8")))
    except (OSError, ValueError):
        return {}


def save_codebook_profile(profile: dict) -> None:
    profile["version"] = uuid.uuid4().hex
    write_json_atomically(codebook_profile_path(), state_files.encode(state_files.CODEBOOK_PROFILE, profile))


def file_digest(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def load_material_selection(folder: Path) -> tuple[set[str], int, int]:
    """Restore only still-existing files; never touch the original BG folder."""
    try:
        all_records = state_files.decode(state_files.MATERIAL_SELECTIONS,
                                         json.loads(material_selections_path().read_text(encoding="utf-8")))
        record = all_records.get(str(folder), {})
        items = record.get("files", []) if isinstance(record, dict) else []
    except (OSError, ValueError):
        items = []
    restored, missing, changed = set(), 0, 0
    for item in items if isinstance(items, list) else []:
        if not isinstance(item, dict) or not isinstance(item.get("path"), str):
            continue
        try:
            path = (folder / item["path"]).resolve()
            path.relative_to(folder)
        except (OSError, ValueError):
            missing += 1
            continue
        if not path.is_file():
            missing += 1
            continue
        restored.add(item["path"])
        try:
            if item.get("bytes") != path.stat().st_size or item.get("mtime_ns") != path.stat().st_mtime_ns:
                changed += 1
        except OSError:
            missing += 1
            restored.discard(item["path"])
    return restored, missing, changed


def save_material_selection(folder: Path, files: list[Path]) -> None:
    """Persist a compact, path-relative manual selection under AI_Bot_State."""
    app_state_home().mkdir(parents=True, exist_ok=True)
    try:
        records = state_files.decode(state_files.MATERIAL_SELECTIONS,
                                     json.loads(material_selections_path().read_text(encoding="utf-8")))
    except (OSError, ValueError):
        records = {}
    entries = []
    for path in files:
        try:
            stat = path.stat()
            entries.append({"path": path.relative_to(folder).as_posix(), "bytes": stat.st_size,
                            "mtime_ns": stat.st_mtime_ns})
        except (OSError, ValueError):
            continue
    records[str(folder)] = {"updated_at": datetime.now().astimezone().isoformat(timespec="seconds"), "files": entries}
    # A bounded history keeps this settings file permanently lightweight.
    if len(records) > 100:
        keep = sorted(records, key=lambda key: str((records[key] if isinstance(records[key], dict) else {}).get("updated_at", "")), reverse=True)[:100]
        records = {key: records[key] for key in keep}
    write_json_atomically(material_selections_path(), state_files.encode(state_files.MATERIAL_SELECTIONS, records))


def load_model_tests() -> dict[str, dict]:
    try:
        return state_files.decode(state_files.MODEL_TESTS, json.loads(model_tests_path().read_text(encoding="utf-8")))
    except (OSError, ValueError):
        return {}


def save_model_test(result: dict) -> None:
    records = load_model_tests()
    records[str(result["requested_model"])] = result
    write_json_atomically(model_tests_path(), state_files.encode(state_files.MODEL_TESTS, records))


def local_diagnostics() -> dict[str, Any]:
    """Return a non-sensitive readiness report for the local workbench.

    This deliberately never calls a model endpoint and never includes a
    credential (or even its length).  It is safe to show directly in the UI.
    """
    env_file, explicit = effective_env_file()
    configuration_error = None
    endpoint = ''
    try:
        # Read-only: a model call may be running and reads os.environ.
        farm = FARM_ENVIRONMENT.peek(env_file, dotenv_values, explicit=explicit)
        endpoint = validate_farm_endpoint(env_file, farm.values)
        key_present = True
    except StartupError as exc:
        configuration_error = exc
        key_present = False
    checks: list[dict[str, Any]] = [
        {"id": "env_file", "label": "配置文件 (.env)", "ok": env_file.is_file(), "required": explicit or not key_present,
         "path": str(env_file), "detail": "已找到。" if env_file.is_file() else "未找到；请在程序目录添加 .env。"},
        {"id": "farm_key", "label": "Bosch Farm 密钥", "ok": key_present, "required": True,
         "detail": "已读取（不会显示密钥）。" if key_present else "未读取；请设置 BOSCH_FARM_SUBSCRIPTION_KEY。"},
        {"id": "farm_endpoint", "label": "Bosch Farm 地址", "ok": bool(endpoint), "required": True,
         "detail": endpoint or "未配置。"},
    ]
    if configuration_error:
        error = error_copy(configuration_error, ACTIVE)
        checks[1]['detail'] = str(error)
        checks[1]['detail_message'] = message_payload(error)
    package_groups = {
        "Web 服务": ("fastapi", "uvicorn"),
        "PDF 读取 (PyMuPDF)": ("fitz",),
        "DOCX / Excel 读取": ("docx", "openpyxl"),
    }
    for label, modules in package_groups.items():
        missing = [module for module in modules if importlib.util.find_spec(module) is None]
        checks.append({"id": "packages_" + "_".join(modules), "label": label,
                       "ok": not missing, "required": True,
                       "detail": "可用。" if not missing else "缺少：" + ", ".join(missing)})
    try:
        probe = LocalDocumentLibrary(app_state_home() / ".diagnostic_document_index.json")
        ocr = probe.ocr_runtime_status()
        ocr_ok = bool(ocr.get("available"))
        if ocr_ok:
            detail = "可用" + ("；已安装德语 deu。" if ocr.get("german_available") else "；未检测到德语 deu 语言包。")
        else:
            detail = "不可用：" + str(ocr.get("status", "未知原因"))
        checks.append({"id": "ocr", "label": "OCR (Tesseract)", "ok": ocr_ok,
                       "required": False, "detail": detail})
    except Exception as exc:
        checks.append({"id": "ocr", "label": "OCR (Tesseract)", "ok": False,
                       "required": False, "detail": "检查失败：" + str(exc)[:160]})
    try:
        state_dir = app_state_home()
        check_state_directory(state_dir)
        checks.append({"id": "state_storage", "label": "本地状态目录", "ok": True,
                       "required": True, "detail": "可读写。"})
    except StartupError as exc:
        error = error_copy(exc, ACTIVE)
        checks.append({"id": "state_storage", "label": "本地状态目录", "ok": False,
                       "required": True, "detail": str(error), "detail_message": message_payload(error)})
    settings = load_workbench_settings()
    active_model = str(ACTIVE.get("model") or settings.get("model") or "")
    previous_test = load_model_tests().get(active_model, {})
    if previous_test:
        detail = ("上次测试可用：" if previous_test.get("ok") else "上次测试失败：") + str(previous_test.get("tested_at", "—"))
        checks.append({"id": "model_test", "label": "当前模型的上次测试", "ok": bool(previous_test.get("ok")),
                       "required": False, "detail": detail})
    else:
        checks.append({"id": "model_test", "label": "当前模型的上次测试", "ok": None,
                       "required": False, "detail": "尚未测试；可在模型选择器旁测试。"})
    return {"generated_at": datetime.now().astimezone().isoformat(timespec="seconds"),
            "overall": "ready" if all(check["ok"] or not check["required"] for check in checks) else "attention",
            "checks": checks}


DEFAULT_SETTINGS = {"workspace": "", "session": "default", "model": "claude-haiku-5-5", "language": "de", "retrieval": "bm25"}


def load_workbench_settings() -> dict[str, str]:
    try:
        data = state_files.decode(state_files.SETTINGS, json.loads(workbench_settings_path().read_text(encoding="utf-8")))
        return {
            "workspace": str(data.get("workspace", "")),
            "session": str(data.get("session", "default")) or "default",
            "model": canonical_model_id(data.get("model", "claude-haiku-5-5")) or "claude-haiku-5-5",
            "language": normalize_language(data.get("language", "de")),
            "retrieval": "hybrid" if data.get("retrieval") == "hybrid" else "bm25",
        } if isinstance(data, dict) else dict(DEFAULT_SETTINGS)
    except (OSError, ValueError):
        return dict(DEFAULT_SETTINGS)


def normalize_language(value: Any) -> str:
    return str(value or "de").lower() if str(value or "de").lower() in {"zh", "en", "de"} else "de"


def save_workbench_settings(workspace: Path, session_name: str, model: str, language: str = "zh",
                            retrieval: str | None = None) -> None:
    """``retrieval``: the search method; None keeps the saved one."""
    write_json_atomically(workbench_settings_path(), state_files.encode(state_files.SETTINGS, {
        "workspace": str(workspace), "session": session_name,
        "model": canonical_model_id(model), "language": normalize_language(language),
        "retrieval": retrieval or load_workbench_settings()["retrieval"],
    }))


def session() -> Session:
    if not ACTIVE:
        raise HTTPException(400, ui_message(ACTIVE, 'error.workspace_required'))
    return ACTIVE


def ui_state(data: Session, value):
    keys = {'ok': 'state.ok', 'not_needed': 'state.not_needed', 'partial': 'state.partial', 'not_requested': 'state.not_requested', 'unknown': 'state.unknown',
            'not_applicable': 'state.not_applicable', 'not applicable': 'state.not_applicable',
            '已完成': 'state.complete', '部分完成': 'state.partial', '不需要（原生文字页）': 'state.native_text',
            '不适用（无页码文档）': 'state.not_applicable', 'not applicable to DOCX': 'state.not_applicable'}
    return ui_message(data, keys[value]) if value in keys else str(value or '—')


@app.exception_handler(HTTPException)
async def localized_http_error(request: Request, error: HTTPException):
    language = request.headers.get('X-Workbench-Language') or ACTIVE.get('language', 'de')
    detail = error_copy(error, {'language': language})
    return JSONResponse(status_code=error.status_code,
                        content={'detail': str(detail), **message_payload(detail)}, headers=error.headers)


def protect_configuration(state: ProjectState, env_file: Any = None) -> ProjectState:
    """Keep every configuration file the app reads outside the model's file access."""
    state.protect(env_file, STARTUP_CONFIG.env_file, Path(__file__).resolve().parent / ".env")
    return state


def context_token(data: Session) -> str:
    """Opaque binding of one session directory and its material/rule revision."""
    state = data["state"]
    identity = f"{state.root}\0{state.data.get('context_revision', '')}"
    return hashlib.sha256(identity.encode("utf-8")).hexdigest()[:32]


def ensure_current_page() -> None:
    """Reject a request made from a page that shows an older session/context."""
    expected = PAGE_CONTEXT.get()
    if expected and ACTIVE and expected != context_token(ACTIVE):
        raise HTTPException(409, ui_message(ACTIVE, 'context.stale_page'), headers={"X-Workbench-Stale": "1"})


def reject_context_change_while_processing() -> None:
    """Keep the selected session, model and material scope stable per request."""
    if MODEL_WORK_IN_PROGRESS.is_set():
        raise HTTPException(409, ui_message(ACTIVE, 'error.busy'))


def begin_model_work(request_id: str = "") -> Session:
    """Reserve the single model slot and capture its complete request context.

    A nonempty request_id makes a synchronous operation stoppable through
    /api/operation/cancel; callers release it with end_model_work().
    """
    if not LOCK.acquire(blocking=False):
        raise HTTPException(409, ui_message(ACTIVE, 'error.busy'))
    try:
        if MODEL_WORK_IN_PROGRESS.is_set():
            raise HTTPException(409, ui_message(ACTIVE, 'error.busy'))
        ensure_current_page()
        data = cast(Session, dict(session()))
        data["request_control"] = RequestControl()
        data["cancel_event"] = data["request_control"].cancel_event
        data["operation_id"] = request_id
        if not MODEL_SLOT.reserve():  # cannot happen while LOCK is held; kept as a guard
            raise HTTPException(409, ui_message(ACTIVE, 'error.busy'))
        MODEL_SLOT.register(request_id, data["request_control"])
        return data
    finally:
        LOCK.release()


def end_model_work(data: Session) -> None:
    """Release a synchronous operation only after its work returned or raised."""
    MODEL_SLOT.forget(data.get("operation_id") or "")
    MODEL_SLOT.release()


def status_data(data: Session) -> dict[str, Any]:
    state = data["state"]
    usage = state.data["usage"]
    return {
        "workspace": str(state.workspace), "model": data["model"], "session": state.data["session_id"][:8],
        "session_name": state.root.name,
        "code_files": len(state.data["files"]), "documents": len(data["documents"].list()),
        "requests": usage["requests"], "input_tokens": usage["input"], "output_tokens": usage["output"],
        "known_input_tokens": usage.get("known_input", usage["input"]),
        "known_output_tokens": usage.get("known_output", usage["output"]),
        "usage_complete": usage.get("usage_complete", not usage.get("unpriced_requests")),
        "cost": None if usage.get("unpriced_requests") else round(float(usage.get("estimated_cost_usd", 0)), 6),
        "known_cost_usd": usage.get("estimated_cost_usd", 0),
        "cost_complete": not usage.get("unpriced_requests"),
        "unpriced_requests": usage.get("unpriced_requests", 0),
        "unpriced_detail": usage.get("unpriced_detail", {}),
        "usage_by_model": usage.get("by_model", {}),
        "pricing_source": getattr(data.get("pricing"), "source", {"kind": "bundled"}),
        "models_source": farm_models.load_table().get("page_source", {"kind": "bundled"}),
        "data_folder": str(app_state_home()),
        "bg_context": state.data.get("bg_context"),
        "context_issue": context_issue(data),
        "materials": material_summary(data),
        "model_busy": MODEL_WORK_IN_PROGRESS.is_set(),
        "context_revision": state.data.get("context_revision", ""),
        "last_classification": last_classification_summary(state),
    }


def material_summary(data: Session) -> dict[str, Any] | None:
    """Name and file count of the confirmed materials (a folder, or one file)."""
    state = data["state"]
    target, ids = state.data.get("selected_target"), state.data.get("active_source_ids")
    if not ids or not isinstance(target, dict) or not target.get("path"):
        return None
    return {"name": re.split(r"[\\/]", str(target["path"]).rstrip("\\/"))[-1], "count": len(ids)}


def last_classification_summary(state: ProjectState) -> dict[str, Any] | None:
    """The latest validated classification of the current material range, if any."""
    record = state.data.get("last_bg_analysis")
    classification = record.get("classification") if isinstance(record, dict) else None
    if not isinstance(classification, dict) or not classification.get("label"):
        return None
    return {"label": str(classification["label"]), "confidence": str(classification.get("confidence") or ""),
            "created_at": str(record.get("created_at", "")),
            "current": record.get("context_revision") == state.data.get("context_revision", "")}


def material_title(data: dict[str, Any]) -> str:
    """"BG_A", and "BG_A · Rotationseinheit" as soon as the current materials and rules gave a class."""
    target, record = data.get("selected_target"), data.get("last_bg_analysis")
    if not data.get("active_source_ids") or not isinstance(target, dict) or not target.get("path"):
        return ""
    name = re.split(r"[\\/]", str(target["path"]).rstrip("\\/"))[-1]
    if isinstance(record, dict) and isinstance(record.get("classification"), dict) \
            and record.get("context_revision") == data.get("context_revision", ""):
        return f"{name} · {record['classification'].get('label') or ''}".rstrip(" ·")
    return name


def session_list_item(root: Path) -> dict[str, Any]:
    """Small, local-only metadata for the ChatGPT-style session sidebar."""
    state_file = root / "state.json"
    data: dict[str, Any] = {}
    try:
        data = json.loads(state_file.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        pass
    if not isinstance(data, dict):
        data = {}
    question = str(data.get("sidebar_title") or "").strip()
    given = question if data.get("sidebar_named") else "" if root.name == "default" or root.name.startswith("chat_") else root.name
    material = material_title(data) if not given else ""
    title = given or material or question or root.name
    title_key = "session.new_title" if (not question and title == root.name and root.name.startswith("chat_")
                                      or is_new_session_title(title)) else ""
    try:
        updated = state_file.stat().st_mtime
    except OSError:
        updated = 0.0
    return {"name": root.name, "title": title[:100], "title_key": title_key, "from_material": bool(material),
            "pinned": bool(data.get("sidebar_pinned", False)),
            "updated_at": updated}


def available_sessions(state: ProjectState) -> list[dict[str, Any]]:
    root = state.root.parent
    if not root.is_dir():
        return [session_list_item(state.root)]
    records = [session_list_item(item) for item in root.iterdir() if item.is_dir()]
    titles = [item["title"] for item in records]
    for item in records:  # several chats about the same materials: the time tells them apart
        if item["from_material"] and titles.count(item["title"]) > 1:
            made = re.fullmatch(r"chat_(\d{8}_\d{6}).*", item["name"])
            moment = datetime.strptime(made[1], "%Y%m%d_%H%M%S") if made else datetime.fromtimestamp(item["updated_at"])
            item["title"] += f" · {moment:%d.%m. %H:%M}"
    seen: dict[str, int] = {}
    for item in sorted(records, key=lambda item: item["name"]):  # made in the same minute: a number as well
        if item["from_material"]:
            seen[item["title"]] = seen.get(item["title"], 0) + 1
            if seen[item["title"]] > 1:
                item["title"] += f" ({seen[item['title']]})"
    records.sort(key=lambda item: (not item["pinned"], -item["updated_at"], item["name"].casefold()))
    return records or [session_list_item(state.root)]


def is_new_session_title(value: Any) -> bool:
    """Recognize historical new-chat labels while presentation stays in the catalog."""
    return str(value or "").strip() in {"新聊天", "New chat", "Neuer Chat"}


def title_session_from_question(state: ProjectState, question: str) -> None:
    current = str(state.data.get("sidebar_title", "")).strip()
    if current and not is_new_session_title(current):
        return
    title = " ".join(str(question).strip().split())[:72]
    if title:
        state.data["sidebar_title"] = title
        state.save()


def safe_file(value: str) -> Path:
    path = Path(value.strip().strip('"')).expanduser().resolve()
    if not path.is_file():
        raise HTTPException(400, ui_message(ACTIVE, 'error.file_missing', path=path))
    return path


def parse_codebook_draft(raw: str) -> dict:
    text = raw.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text, flags=re.I)
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end < start:
        raise UIValidationError(ui_message(ACTIVE, 'rules.model_json'))
    draft = json.loads(text[start:end + 1])
    if not isinstance(draft, dict) or not isinstance(draft.get("classes"), list):
        raise UIValidationError(ui_message(ACTIVE, 'rules.classes_required'))
    # Generated IDs must never collide with each other or with an explicit ID;
    # explicit duplicates are reported by rule_id_conflicts() instead.
    explicit_ids = {str(rule["id"]) for group in [draft.get("global_rules"), draft.get("table_rules")]
                    + [item.get(key) for item in draft["classes"] if isinstance(item, dict)
                       for key in ("decision_rules", "boundaries")]
                    for rule in (group if isinstance(group, list) else [])
                    if isinstance(rule, dict) and rule.get("id")}
    generated: set[str] = set()

    def generated_id(base: str) -> str:
        candidate, number = base, 2
        while candidate in explicit_ids or candidate in generated:
            candidate, number = f"{base}-{number}", number + 1
        generated.add(candidate)
        return candidate
    classes: list[dict[str, Any]] = []
    seen_names = set()
    for item in draft["classes"]:
        if not isinstance(item, dict) or not isinstance(item.get("name"), str) or not item["name"].strip():
            continue
        def rules(values: object, prefix: str) -> list[dict[str, Any]]:
            result: list[dict[str, Any]] = []
            for index, value in enumerate(values if isinstance(values, list) else [], start=1):
                if isinstance(value, str):
                    result.append({"id": generated_id(f"{prefix}-{index}"), "text": value, "pages": []})
                elif isinstance(value, dict) and str(value.get("text", "")).strip():
                    result.append(with_blocks({"id": str(value.get("id") or generated_id(f"{prefix}-{index}")),
                                               "text": str(value["text"]).strip(),
                                               "pages": [int(page) for page in (value.get("pages") or []) if str(page).isdigit()]},
                                              value.get("blocks")))
            return result
        name = item["name"].strip()
        if name.casefold() in seen_names or not isinstance(item.get("definition"), str) or not item["definition"].strip():
            raise UIValidationError(ui_message(ACTIVE, 'rules.class_definitions'))
        seen_names.add(name.casefold())
        key = re.sub(r"[^a-z0-9]+", "-", name.casefold()).strip("-") or "class"
        classes.append(with_blocks({
            "name": name, "definition": str(item.get("definition", "")).strip(),
            "decision_rules": rules(item.get("decision_rules", []), f"{key}-rule"),
            "boundaries": rules(item.get("boundaries", []), f"{key}-boundary"),
            "evidence_pages": [int(page) for page in (item.get("evidence_pages") or []) if str(page).isdigit()],
        }, item.get("evidence_blocks"), "evidence_blocks"))
    if not classes:
        raise UIValidationError(ui_message(ACTIVE, 'rules.classes_empty'))
    def profile_rules(values: object, prefix: str) -> list[dict[str, Any]]:
        result: list[dict[str, Any]] = []
        for index, value in enumerate(values if isinstance(values, list) else [], start=1):
            if isinstance(value, str):
                result.append({"id": generated_id(f"{prefix}-{index}"), "text": value, "pages": []})
            elif isinstance(value, dict) and str(value.get("text", "")).strip():
                result.append(with_blocks({"id": str(value.get("id") or generated_id(f"{prefix}-{index}")), "text": str(value["text"]).strip(),
                                           "pages": [int(page) for page in (value.get("pages") or []) if str(page).isdigit()],
                                           "table": value.get("table") if isinstance(value.get("table"), dict) else None},
                                          value.get("blocks")))
        return result
    return {"classes": classes, "global_rules": profile_rules(draft.get("global_rules", []), "global"),
            "table_rules": profile_rules(draft.get("table_rules", []), "table"), "uncertainties": draft.get("uncertainties", [])}


def require_unique_rule_ids(draft: dict | None, status: int = 400) -> None:
    conflicts = rule_id_conflicts(draft)
    if conflicts:
        raise HTTPException(status, ui_message(ACTIVE, 'rules.duplicate_ids', ids=", ".join(conflicts[:20])))


CODEBOOK_BUDGET = CodebookParseBudget()


def model_text(data: Session, connector: Any, task: CallTask, context: UIMessage, *,
               usage_records: list | None = None,
               before_attempt: Callable[[Attempt, int], None] | None = None) -> str:
    """call_model_text for free-text results: the stripped text, or the
    user-visible "model request failed" error naming ``context``."""
    try:
        return call_model_text(data, connector, task, usage_records=usage_records,
                               before_attempt=before_attempt).strip()
    except StructuredCallError as failed:
        raise model_request_failed(failed.failure, context) from None


def parse_codebook_draft_with_repair(connector: LLMConnector, raw: str, *, data: Session, usage_records=None,
                                     on_call=None, output_tokens: int | None = None) -> tuple[dict, dict | None]:
    """Parse the final Codebook JSON, making one syntax-only repair attempt if needed."""
    try:
        return parse_codebook_draft(raw), None
    except (ValueError, json.JSONDecodeError) as initial_error:
        if isinstance(initial_error, UIValidationError) and initial_error.ui_message.message_key != 'rules.model_json':
            raise  # Structurally valid JSON without usable classes: a syntax repair cannot help.
        repair_prompt = (
            "The candidate Codebook JSON below could not be parsed. Repair its JSON syntax only; "
            "do not summarize, add, omit, translate, or change any factual content.\n"
            f"Parser error: {initial_error}\n\n--- CANDIDATE JSON ---\n{raw}"
        )
        tokens = output_tokens or CODEBOOK_BUDGET.repair_output_tokens
        task = CallTask(CODEBOOK_JSON_REPAIR_SYSTEM, repair_prompt, (Attempt(tokens),))
        repaired = model_text(data, connector, task, ui_message(data, 'model.context_codebook_repair'),
                              usage_records=usage_records,
                              before_attempt=(lambda _attempt, _number: on_call()) if on_call else None)
        repair_usage = connector.get_last_token_usage() or {}
        try:
            return parse_codebook_draft(repaired), repair_usage
        except (ValueError, json.JSONDecodeError) as repair_error:
            raise UIValidationError(ui_message(data, 'rules.repair_invalid', detail=error_copy(repair_error, data))) from initial_error


# ---------------------------------------------------------------------------
# Observable Codebook preparation
#
# One preparation is described by a small JSON record (stage, current unit,
# log, final result or classified failure).  The record lives in memory while
# the job runs and is mirrored to AI_Bot_State/codebook_task.json, so a page
# reload or a restarted program can show the latest final state.  The rule
# profile itself is written only after every unit, the merge and validation
# succeeded; a failed or cancelled attempt never replaces existing rules.
# ---------------------------------------------------------------------------
CODEBOOK_JOB_GUARD = threading.Lock()
CODEBOOK_JOB: dict[str, Any] = {}


def codebook_job_path() -> Path:
    return app_state_home() / "codebook_task.json"


class CodebookJob:
    """Observable state of one Codebook preparation (background or direct API call)."""

    def __init__(self, path: Path, file_type: str, model: str, request_id: str = "", previous: dict | None = None):
        self.calls = 0
        self.call_limit = CODEBOOK_BUDGET.max_total_calls
        self.usages: list[dict] = []
        try:
            size = path.stat().st_size
        except OSError:
            size = None
        now = local_timestamp()
        self.record: dict[str, Any] = {
            "task_id": uuid.uuid4().hex, "request_id": request_id, "state": "running", "stage": "reading",
            "source": {"path": str(path), "name": path.name, "type": file_type, "bytes": size},
            "model": model, "unit_kind": "page" if file_type == "pdf" else "block",
            "progress": {}, "units_total": None, "started_at": now, "updated_at": now, "finished_at": None,
            "result": None, "failure": None, "log": [], "calls": 0,
            "budget": {"unit_output_tokens": CODEBOOK_BUDGET.unit_output_tokens,
                       "max_attempts_per_unit": CODEBOOK_BUDGET.max_attempts_per_unit,
                       "max_calls_per_unit": CODEBOOK_BUDGET.max_calls_per_unit,
                       "max_total_calls": CODEBOOK_BUDGET.max_total_calls},
            "previous_profile": previous,
        }
        self.event("reading", "rulejob.log.started", name=path.name, type=file_type.upper(), model=model)

    def publish(self) -> None:
        self.record["updated_at"] = local_timestamp()
        self.record["calls"] = self.calls
        snapshot = copy.deepcopy(self.record)
        with CODEBOOK_JOB_GUARD:
            CODEBOOK_JOB.clear()
            CODEBOOK_JOB.update(home=str(app_state_home()), record=snapshot)
        try:
            write_json_atomically(codebook_job_path(), state_files.encode(state_files.CODEBOOK_JOB, snapshot))
        except OSError:
            pass  # The in-memory record still serves the open page.

    def event(self, stage: str, key: str, *, progress: dict | None = None, level: str = "info",
              publish: bool = True, **params) -> None:
        self.record["stage"] = stage
        if progress is not None:
            self.record["progress"] = progress
        self.record["log"].append({"at": local_timestamp(), "stage": stage, "level": level,
                                   "message": UIMessage(key, "zh", **params).payload()})
        del self.record["log"][:-CODEBOOK_JOB_LOG_LIMIT]
        if publish:
            self.publish()

    def count_call(self) -> None:
        if self.calls >= self.call_limit:
            raise CodebookPrepareError("call_limit", self.record["stage"], params={"limit": self.call_limit})
        self.calls += 1
        self.publish()  # The page shows the call count while the request is in flight.

    def succeed(self, profile: dict) -> None:
        nonpaged = profile.get("unit_kind") == "block"
        self.record.update(state="succeeded", finished_at=local_timestamp(), usage=profile.get("usage"), result={
            "status": profile.get("status"), "prepared_at": profile.get("prepared_at"),
            "profile_version": profile.get("version"), "parser_model": profile.get("parser_model"),
            "page_count": 0 if nonpaged else profile.get("page_count"),
            "block_count": profile.get("block_count") if nonpaged else None,
            "unit_count": profile.get("page_groups"), "classes": len((profile.get("draft") or {}).get("classes", [])),
            "encoding": profile.get("source_encoding")})
        # Published by run_codebook_job only after the model slot is free, so
        # the page can never offer Lock while the server still reports busy.
        self.event("done", "rulejob.log.succeeded", progress={}, publish=False,
                   classes=self.record["result"]["classes"], calls=self.calls)

    def fail(self, error: CodebookPrepareError) -> None:
        full, short = error.messages()
        state = "cancelled" if error.reason == "cancelled" else "failed"
        logging.log(logging.INFO if state == "cancelled" else logging.ERROR,
                    "Codebook preparation %s at %s (%s): %s", state, error.stage, error.reason, error.technical or full)
        self.record.update(state=state, finished_at=local_timestamp(), usage=summarize_usage(self.usages), failure={
            "reason": error.reason, "stage": error.stage, "unit": error.unit, "attempts": error.attempts,
            "message": full.payload(), "short": short.payload(), "technical": error.technical})
        self.record["log"].append({"at": local_timestamp(), "stage": error.stage,
                                   "level": "warning" if state == "cancelled" else "error",
                                   "message": full.payload(), "technical": error.technical})
        del self.record["log"][:-CODEBOOK_JOB_LOG_LIMIT]


def codebook_failure(exc: BaseException, job: CodebookJob | None) -> CodebookPrepareError:
    """Classify any exception raised while preparing rules."""
    stage = job.record["stage"] if job else "reading"
    if isinstance(exc, CodebookPrepareError):
        return exc
    if isinstance(exc, RequestCancelled):
        return CodebookPrepareError("cancelled", stage, technical=str(exc))
    if isinstance(exc, RequestTimedOut):
        return CodebookPrepareError("timeout", stage, technical=str(exc))
    if isinstance(exc, (UIRequestError, ResponseLimitExceeded)):
        reason, params = classify_model_failure(exc)
        return CodebookPrepareError(reason, stage, technical=str(exc), params=params)
    return CodebookPrepareError("internal", stage, technical=f"{type(exc).__name__}: {exc}")


def load_codebook_job() -> dict | None:
    """The live job, or the last persisted final state (interrupted runs are closed)."""
    home = str(app_state_home())
    with CODEBOOK_JOB_GUARD:
        live = copy.deepcopy(CODEBOOK_JOB.get("record")) if CODEBOOK_JOB.get("home") == home else None
    if live:
        # A job of this process: its record is current.  The file can lag
        # behind it for a moment (publish() updates memory first), and must not
        # then be read as a run interrupted by a restart.
        return live
    try:
        record = state_files.decode(state_files.CODEBOOK_JOB, json.loads(codebook_job_path().read_text(encoding="utf-8")))
    except (OSError, ValueError):
        return live
    if not isinstance(record, dict):
        return live
    if record.get("state") == "running" and not MODEL_WORK_IN_PROGRESS.is_set():
        # The program stopped (or crashed) mid-way: nothing was saved.
        error = CodebookPrepareError("interrupted", str(record.get("stage") or "reading"))
        full, short = error.messages()
        record.update(state="failed", finished_at=record.get("updated_at"), failure={
            "reason": "interrupted", "stage": error.stage, "unit": None, "attempts": None,
            "message": full.payload(), "short": short.payload(), "technical": ""})
        try:
            write_json_atomically(codebook_job_path(), state_files.encode(state_files.CODEBOOK_JOB, record))
        except OSError:
            pass
    return record


# Failures where the same content in smaller requests can succeed: the answer was too long, or it took so
# long that the local proxy closed the silent connection (Px: 30 s for the whole answer, see AI_HANDOVER 7.5).
SMALLER_STEPS_HELP = ("output_limit", "proxy_idle")


def parse_codebook_unit(job: CodebookJob, data: Session, connector: LLMConnector, unit: dict,
                        total: int, file_type: str) -> list[dict]:
    """Parse one unit within CODEBOOK_BUDGET; returns complete JSON notes only."""
    budget = CODEBOOK_BUDGET
    reference = {key: unit[key] for key in ("kind", "number", "first", "last") if key in unit}
    tried = {"levels": 0}

    def attempts() -> int:
        return tried["levels"]

    def request(piece: dict, tokens: int) -> tuple[dict | None, tuple[str, dict, str] | None]:
        files, prompt, source = codebook_piece_request(unit, piece, total, file_type)
        # One attempt per piece: after an output-limit stop, run() splits the piece instead.
        task = CallTask(CODEBOOK_PAGE_SYSTEM, prompt, (Attempt(tokens),), files=files)
        try:
            raw = call_model_text(data, connector, task, usage_records=job.usages,
                                  before_attempt=lambda _attempt, _number: job.count_call())
        except StructuredCallError as failed:
            return None, (failed.reason, failed.params, failed.technical)
        note = parse_codebook_note(raw)
        if note is None:
            if not str(raw).strip():
                raise CodebookPrepareError("invalid_json", "parsing", unit=reference, technical=str(raw)[:800])
            # The response is complete (its stop reason was checked) but not
            # valid JSON.  A page note is only input to the merge, so its text
            # is passed on as is instead of failing the whole Codebook or
            # paying for the page again.  The final profile is still validated
            # strictly, and the page is flagged for review before locking.
            note = {"unparsed_note": str(raw).strip()[:20000]}
            job.record.setdefault("unparsed_units", []).append(dict(reference, detail=json_error_detail(raw)[:600]))
            job.event("parsing", "rulejob.log.note_unparsed", level="warning", unit=codebook_unit_label(reference))
        note["source"] = source
        return note, None

    def run(piece: dict, level: int) -> list[dict]:
        tried["levels"] = max(tried["levels"], level + 1)
        note, failure = request(piece, budget.unit_output_tokens if level == 0 else budget.part_output_tokens)
        if note is not None:
            return [note]
        reason, params, technical = failure or ("model_error", {}, "")
        if reason not in SMALLER_STEPS_HELP:
            raise CodebookPrepareError(reason, "parsing", unit=reference, technical=technical, params=params)
        parts = split_codebook_piece(piece, budget.min_split_chars) if level < budget.max_split_depth else None
        if parts:
            job.event("parsing", "rulejob.log.retry_split_idle" if reason == "proxy_idle" else "rulejob.log.retry_split", level="warning", unit=codebook_unit_label(reference),
                      attempt=level + 2, limit=budget.max_attempts_per_unit)
            return [note for part in parts for note in run(part, level + 1)]
        # Already at the full ceiling and split once (or not splittable): stop.
        raise CodebookPrepareError(reason, "parsing", unit=reference, attempts=attempts(),
                                   technical=technical, params=params)

    if unit["kind"] == "page":
        piece = {"native": unit["native_text"], "ocr": unit["ocr_text"], "part": (1, 1)}
    else:
        piece = {"chunks": unit["chunks"], "part": (1, 1)}
    return run(piece, 0)


def merge_codebook_notes(job: CodebookJob, data: Session, connector: LLMConnector,
                         notes: list[list[dict]], nonpaged: bool,
                         cache: tuple[dict, Path] | None = None) -> str:
    """Merge every unit's notes into profile JSON.

    One request first; on an output-limit stop, or when the local proxy closed
    the silent connection, the profile is merged section by section (see CodebookParseBudget) instead of asking for ever longer
    single responses.
    """
    budget = CODEBOOK_BUDGET
    notes_text = codebook_notes_text(notes, nonpaged)
    prompt = (f"Consolidate every Codebook {'text-block' if nonpaged else 'page'} note below. "
              "All classes, tables and boundary rules must be retained.")
    if nonpaged:
        prompt += (" This Codebook has no physical pages: cite the supplied block numbers in \"blocks\" and "
                   "\"evidence_blocks\" and leave \"pages\" and \"evidence_pages\" empty.")
    prompt += "\n\n" + notes_text
    task = CallTask(CODEBOOK_MERGE_SYSTEM, prompt, CallTask.ladder(*budget.merge_output_tokens))
    # Sections saved by an earlier try: one request was not enough then, continue with the open sections.
    if cache and any(str(key).startswith("section:") for key in cache[0]):
        return json.dumps(merge_codebook_sections(job, data, connector, notes_text, cache), ensure_ascii=False)
    reason = ""
    try:
        return call_model_text(data, connector, task, usage_records=job.usages,
                               before_attempt=lambda _attempt, _number: job.count_call())
    except StructuredCallError as failed:
        reason = failed.reason
        if reason not in SMALLER_STEPS_HELP:
            raise CodebookPrepareError(reason, "merging", technical=failed.technical, params=failed.params)
    job.event("merging", "rulejob.log.merge_sectioned_idle" if reason == "proxy_idle" else "rulejob.log.merge_sectioned",
              tokens=budget.section_output_tokens[0])
    return json.dumps(merge_codebook_sections(job, data, connector, notes_text, cache), ensure_ascii=False)


def parse_section(raw: str) -> dict:
    result = parse_codebook_note(raw)
    if result is None:
        raise ValueError("section response is not a JSON object")
    return result


class SectionCache:
    """Merge sections that succeeded before (same notes, request and model) are
    reused, so a retry after a dropped connection pays only for the rest."""

    def __init__(self, cache: tuple[dict, Path], job: "CodebookJob", label: UIMessage):
        self.entries, self.path, self.job, self.label = cache[0], cache[1], job, label

    def get(self, key: str) -> dict | None:
        stored = self.entries.get(key)
        if isinstance(stored, list) and stored:
            self.job.event("merging", "rulejob.log.section_reused", section=self.label)
            return dict(stored[0])
        return None

    def put(self, key: str, value: dict) -> None:
        self.entries[key] = [value]
        try:
            write_json_atomically(self.path, self.entries)
        except OSError:
            pass


def merge_codebook_sections(job: CodebookJob, data: Session, connector: LLMConnector, notes_text: str,
                            cache: tuple[dict, Path] | None = None) -> dict:
    """Outline, one request per class, general rules and table rules; assembled locally.

    The notes travel in the system prompt so Claude's prompt cache serves the
    repeated input; each section is one request with the normal ceiling.
    """
    budget = CODEBOOK_BUDGET
    system = CODEBOOK_SECTION_SYSTEM + notes_text

    def section(label: UIMessage, request: str, current: int | None, total: int | None) -> dict:
        # A section that succeeded before (same notes, request and model) is
        # reused, so a retry after a dropped connection pays only for the rest.
        key = "section:" + hashlib.sha256(f"{system}\0{request}".encode("utf-8")).hexdigest()[:24]

        def before_attempt(_attempt: Attempt, number: int) -> None:
            if number == 1:
                if total is None:
                    job.event("merging", "rulejob.log.merge_outline", progress={}, section=label)
                else:
                    job.event("merging", "rulejob.log.merge_section", progress={"current": current, "total": total},
                              current=current, total=total, section=label)
            job.count_call()

        task = CallTask(system, request, CallTask.ladder(*budget.section_output_tokens))
        try:
            return structured_call(data, connector, task, parse_section, usage_records=job.usages,
                                   before_attempt=before_attempt,
                                   cache=SectionCache(cache, job, label) if cache else None, cache_key=key)
        except StructuredCallError as failed:
            if failed.reason == "invalid":
                raise CodebookPrepareError("invalid_json", "merging", technical=failed.raw[:800])
            if failed.reason == "output_limit":
                raise CodebookPrepareError("section_output_limit", "merging", attempts=failed.attempts,
                                           technical=failed.technical, params={"section": label})
            raise CodebookPrepareError(failed.reason, "merging", technical=failed.technical, params=failed.params)

    outline = section(UIMessage("rulejob.section.outline", "zh"),
                      'SECTION outline. Return {"classes":[{"name":"exact official class name"}]} listing every '
                      'classification class defined in the notes, in Codebook order. Names only.', None, None)
    names: list[str] = []
    for item in outline.get("classes", []) if isinstance(outline.get("classes"), list) else []:
        name = str((item.get("name") if isinstance(item, dict) else item) or "").strip()
        if name and name.casefold() not in {known.casefold() for known in names}:
            names.append(name)
    if not names:
        raise CodebookPrepareError("no_rules", "merging", technical="The class outline contains no class",
                                   params={"detail": UIMessage("rules.classes_empty", "zh")})
    if len(names) > budget.max_merge_classes:
        raise CodebookPrepareError("call_limit", "merging", params={"limit": budget.max_merge_classes},
                                   technical=f"{len(names)} classes exceed max_merge_classes")
    total = len(names) + 2
    classes = []
    for index, name in enumerate(names, start=1):
        key = re.sub(r"[^a-z0-9]+", "-", name.casefold()).strip("-") or "class"
        result = section(UIMessage("rulejob.section.class", "zh", name=name),
                         f'SECTION class. Return {{"name":{json.dumps(name, ensure_ascii=False)},"definition":"...",'
                         f'"decision_rules":[{{"id":"{key}-rule-1","text":"...","pages":[1]}}],'
                         f'"boundaries":[{{"id":"{key}-boundary-1","text":"...","pages":[1]}}],"evidence_pages":[1]}} '
                         f'for the class {json.dumps(name, ensure_ascii=False)} only, with every decision rule and '
                         'boundary/exclusion rule that applies to it.', index, total)
        result["name"] = name  # The outline fixes the exact official name.
        classes.append(result)
    general = section(UIMessage("rulejob.section.general", "zh"),
                      'SECTION general. Return {"global_rules":[{"id":"global-1","text":"...","pages":[1]}],'
                      '"uncertainties":["..."]} with rules that apply to all classes (procedure, counting, required '
                      'fields) and the uncertainties noted. Do not repeat class-specific rules.', total - 1, total)
    tables = section(UIMessage("rulejob.section.tables", "zh"),
                     'SECTION tables. Return {"table_rules":[{"id":"table-1","text":"meaning of the table rule",'
                     '"pages":[1],"table":{"columns":["..."],"rows":[["..."]]}}]} for the decision tables. Keep only '
                     'classification-relevant rows with short cells; return {"table_rules":[]} if there are none.',
                     total, total)
    return {"classes": classes,
            "global_rules": general.get("global_rules", []) if isinstance(general.get("global_rules"), list) else [],
            "table_rules": tables.get("table_rules", []) if isinstance(tables.get("table_rules"), list) else [],
            "uncertainties": general.get("uncertainties", []) if isinstance(general.get("uncertainties"), list) else []}


# Completed page/block notes are kept per file content, model and parsing
# prompt, so a retry after a failed merge or a dropped connection does not
# pay for pages that already succeeded.  Notes are complete JSON only.
CODEBOOK_NOTES_VERSION = hashlib.sha256(json.dumps([
    CODEBOOK_PAGE_SYSTEM, CODEBOOK_BUDGET.unit_output_tokens, CODEBOOK_BUDGET.part_output_tokens,
    CODEBOOK_BUDGET.max_split_depth, CODEBOOK_BUDGET.min_split_chars,
]).encode("utf-8")).hexdigest()[:12]


def codebook_note_cache_path(file_sha: str, model: str) -> Path:
    identity = hashlib.sha256(f"{model}\0{CODEBOOK_NOTES_VERSION}".encode("utf-8")).hexdigest()[:12]
    return app_state_home() / "codebook_note_cache" / f"{file_sha[:20]}_{identity}.json"


def read_codebook_source(data: Session, path: Path, file_type: str, job: CodebookJob) -> tuple[bytes, str | None, dict]:
    """The rule file's bytes, its text encoding (TXT) and its extracted document."""
    encoding = None
    try:
        raw_bytes = path.read_bytes()
    except OSError as exc:
        raise CodebookPrepareError("unreadable", "reading", technical=f"{type(exc).__name__}: {exc}") from exc
    if file_type == "txt":
        job.event("extracting", "rulejob.stage.extracting_txt")
        try:
            _text, encoding = decode_text_bytes(raw_bytes)  # TXT stays local: no PDF, OCR or page images.
        except TextDecodingError as exc:
            reason = {"empty": "empty_file", "binary": "binary", "encoding": "encoding"}[exc.reason]
            raise CodebookPrepareError(reason, "extracting", technical=str(exc)) from exc
    else:
        job.event("extracting", "rulejob.stage.extracting_pdf" if file_type == "pdf" else "rulejob.stage.extracting_docx")
    try:
        document = data["documents"].add(str(path))
    except Exception as exc:
        empty = "no extractable text" in str(exc).casefold()
        raise CodebookPrepareError("empty_file" if empty else "unreadable", "extracting",
                                   technical=f"{type(exc).__name__}: {exc}") from exc
    return raw_bytes, encoding, document


def codebook_units_of(data: Session, path: Path, file_type: str, document: dict, encoding: str | None,
                      job: CodebookJob) -> tuple[list[dict], list[dict], dict]:
    """(page records, units to parse, OCR status): pages of a PDF, text blocks otherwise."""
    records: list[dict] = []
    if file_type == "pdf":
        ocr_runtime = data["documents"].ocr_runtime_status()

        def extracted(current: int, total: int) -> None:
            check_request(data)
            job.event("extracting", "rulejob.stage.extracting_pdf_page", progress={"current": current, "total": total},
                      current=current, total=total)
        try:
            records = data["documents"].codebook_page_records(path, app_state_home() / "codebook_visual_cache",
                                                              progress=extracted)
        except (RequestCancelled, RequestTimedOut):
            raise
        except Exception as exc:
            raise CodebookPrepareError("unreadable", "extracting", technical=f"{type(exc).__name__}: {exc}") from exc
        if not records:
            raise CodebookPrepareError("empty_file", "extracting")
        units = [{"kind": "page", "number": record["page"], "page_type": record["page_type"],
                  "native_text": record["native_text"], "ocr_text": record["ocr_text"],
                  "ocr_status": record["ocr_status"], "image_path": record["image_path"]} for record in records]
    else:
        ocr_runtime = {"available": False, "status": f"not applicable to {file_type.upper()}"}
        units = codebook_text_units(document.get("chunks", []))
        if not units:
            raise CodebookPrepareError("empty_file", "extracting")
        if encoding:
            job.event("extracting", "rulejob.log.txt_decoded", encoding=encoding, blocks=len(document.get("chunks", [])))
    return records, units, ocr_runtime


def parse_codebook_units(job: CodebookJob, data: Session, connector: LLMConnector, units: list[dict], file_type: str,
                         note_cache_path: Path) -> tuple[list[list[dict]], int, dict]:
    """Notes of every unit (cached units are reused); (notes, reused units, note cache)."""
    nonpaged = file_type != "pdf"
    notes: list[list[dict]] = []
    note_cache = load_codebook_note_cache(note_cache_path)
    job.event("parsing", "rulejob.log.cache_status", reusable=sum(codebook_unit_key(unit) in note_cache for unit in units),
              total=len(units), file=note_cache_path.name)
    reused_units = 0
    for index, unit in enumerate(units, start=1):
        if nonpaged:
            job.event("parsing", "rulejob.stage.parsing_blocks", current=index, total=len(units),
                      first=unit["first"], last=unit["last"],
                      progress={"current": index, "total": len(units), "first": unit["first"], "last": unit["last"],
                                "blocks": unit["blocks_total"]})
        else:
            job.event("parsing", "rulejob.stage.parsing_page", current=unit["number"], total=len(units),
                      progress={"current": unit["number"], "total": len(units)})
        key = codebook_unit_key(unit)
        if key in note_cache:
            reused_units += 1
            if any("unparsed_note" in note for note in note_cache[key]):
                job.record.setdefault("unparsed_units", []).append(
                    {name: unit[name] for name in ("kind", "number", "first", "last") if name in unit})
            job.event("parsing", "rulejob.log.unit_reused", unit=codebook_unit_label(
                {name: unit[name] for name in ("kind", "number", "first", "last") if name in unit}))
            notes.append(note_cache[key])
            continue
        unit_notes = parse_codebook_unit(job, data, connector, unit, len(units), file_type)
        notes.append(unit_notes)
        note_cache[key] = unit_notes
        try:
            write_json_atomically(note_cache_path, note_cache)
        except OSError:
            pass  # Reuse is an optimisation only.
    return notes, reused_units, note_cache


def codebook_draft(job: CodebookJob, data: Session, connector: LLMConnector, merged: str) -> dict:
    """The merged notes as a validated draft (one JSON syntax repair at most)."""
    try:
        draft, _ = parse_codebook_draft_with_repair(connector, merged, data=data, usage_records=job.usages,
                                                    on_call=job.count_call)
    except UIValidationError as exc:
        key = exc.ui_message.message_key
        if key in {"rules.classes_required", "rules.classes_empty", "rules.class_definitions"}:
            raise CodebookPrepareError("no_rules", "merging", technical=str(exc), params={"detail": exc.ui_message}) from exc
        raise CodebookPrepareError("invalid_json", "merging", technical=str(exc)) from exc
    except UIRequestError as exc:
        reason, params = classify_model_failure(exc)
        raise CodebookPrepareError("invalid_json" if reason == "output_limit" else reason, "merging",
                                   technical=str(exc), params=params) from exc
    return draft


def prepare_codebook_profile(data: Session, path: Path, model: str, job: CodebookJob | None = None) -> dict:
    """Read, parse, merge and validate a Codebook into an unsaved draft profile."""
    file_type = CODEBOOK_FILE_TYPES.get(path.suffix.lower())
    if not file_type:
        raise CodebookPrepareError("unreadable", "reading", technical=f"Unsupported rule file type {path.suffix}")
    job = job or CodebookJob(path, file_type, model, data.get("operation_id", ""))
    raw_bytes, encoding, document = read_codebook_source(data, path, file_type, job)
    connector = LLMConnector(model, data["llm"].api_key, session_id=f"codebook_{os.urandom(6).hex()}")
    records, units, ocr_runtime = codebook_units_of(data, path, file_type, document, encoding, job)
    nonpaged = file_type != "pdf"
    job.record["units_total"] = len(units)
    job.call_limit = CODEBOOK_BUDGET.call_limit(len(units))
    note_cache_path = codebook_note_cache_path(hashlib.sha256(raw_bytes).hexdigest(), model)
    notes, reused_units, note_cache = parse_codebook_units(job, data, connector, units, file_type, note_cache_path)
    job.event("merging", "rulejob.stage.merging", progress={})
    merged = merge_codebook_notes(job, data, connector, notes, nonpaged, (note_cache, note_cache_path))
    draft = codebook_draft(job, data, connector, merged)
    if nonpaged:
        nonpaged_references(draft)
    rule_id_renames = namespace_duplicate_rule_ids(draft)
    usage = summarize_usage(job.usages)
    chunk_count = len(document.get("chunks", []))
    return {"status": "draft", "source_path": str(path), "source_name": path.name, "sha256": file_digest(path),
            "source_type": file_type, "unit_kind": "block" if nonpaged else "page",
            "source_encoding": encoding,
            "prepared_at": local_timestamp(), "parser_model": connector.last_response_model or model,
            "requested_model": model,
            "page_count": len(records) or chunk_count, "block_count": chunk_count if nonpaged else None,
            "page_groups": len(units), "usage": usage, "draft": draft, "document_id": document["id"],
            "parse_calls": job.calls, "reused_units": reused_units,
            "unparsed_units": [{key: item[key] for key in ("kind", "number", "first", "last") if key in item}
                               for item in job.record.get("unparsed_units", [])],
            "page_records": [{key: record[key] for key in ("page", "page_type", "ocr_status", "embedded_image_count")} for record in records],
            "page_transcriptions": [json.dumps(unit_notes, ensure_ascii=False) for unit_notes in notes],
            "ocr_runtime": ocr_runtime, "rule_id_renames": rule_id_renames}


def run_codebook_job(data: Session, job: CodebookJob, path: Path, model: str) -> dict:
    """Prepare and save a draft; on any failure record it and keep existing rules.

    Owns the model slot reserved by begin_model_work(): it is released before
    the final state is published, so a finished state never meets a busy server.
    """
    try:
        profile = prepare_codebook_profile(data, path, model, job)
        job.event("saving", "rulejob.stage.saving")
        with commit_answer(data):  # A Stop that wins here saves no profile.
            save_codebook_profile(profile)
            rules_changed(data)
            data["state"].data["selected_codebook_path"] = str(path)
            data["state"].save()
        # Saving rules changes the context revision.  The page that started
        # the job (and was current then) may adopt the new token; any other
        # page stays stale exactly as with every other context change.
        job.record["context_after"] = context_token(data)
        job.succeed(profile)
        return profile
    except Exception as exc:
        error = codebook_failure(exc, job)
        job.fail(error)
        if error is exc:
            raise
        raise error from exc
    finally:
        end_model_work(data)
        job.publish()


def write_session_export(data: Session) -> Path:
    state = data["state"]
    exports = state.root / "exports"
    exports.mkdir(parents=True, exist_ok=True)
    target = exports / f"session_transcript_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
    usage = state.data.get("usage", {})
    transcript = state.full_history()
    def copy(key, **params):
        return str(ui_message(data, key, **params))

    def number(value):
        return 0 if value is None else value
    cost = f"${float(number(usage.get('estimated_cost_usd', 0))):.6f}"
    cost_text = f"{copy('state.unknown')}; {copy('export.known_tokens')}: {cost}" if usage.get("unpriced_requests") else cost
    lines = [
        f"# {copy('export.session_heading')}", "",
        f"- {copy('export.generated_at')}: {datetime.now().astimezone().isoformat(timespec='seconds')}",
        f"- {copy('export.session_name')}: {state.root.name}",
        f"- {copy('export.model')}: {data['model']}",
        f"- {copy('export.total_requests')}: {number(usage.get('requests', 0))}",
        f"- {copy('export.total_tokens')}: {number(usage.get('input', 0))} / {number(usage.get('output', 0))}",
        f"- {copy('export.estimated_cost')}: {cost_text}",
        f"- {copy('export.known_tokens')}: {number(usage.get('known_input', usage.get('input', 0)))} / {number(usage.get('known_output', usage.get('output', 0)))}",
        "", f"## {copy('export.transcript')}", "",
    ]
    for item in transcript:
        if item.get("role") == "divider":
            lines.extend(["---", "", f"*{copy(str(item.get('content')))}*", ""])
            continue
        role = copy('export.user') if item.get("role") == "user" else copy('export.assistant')
        timestamp = item.get("time", "")
        lines.extend([f"### {role} {timestamp}", "", str(item.get("content", "")), ""])
    target.write_text("\n".join(lines), encoding="utf-8")
    return target


def confidence_copy(value, copy) -> str:
    """The model's high / medium / low in the reader's language; any other wording stays as it is."""
    word = str(value or "")
    return copy("classification.confidence_" + word.lower()) if word.lower() in ("high", "medium", "low") else word


def classification_export_lines(classification, copy) -> list[str]:
    """The concise result first, then the details; older results without
    reasons list their evidence instead."""
    if not isinstance(classification, dict):
        return []
    def bullets(items):
        return [f"- {item}" for item in items if str(item).strip()]
    lines = ["## " + copy("classification.title"), "",
             f"- {copy('classification.label')}: {classification.get('label', '')}"
             f" ({copy('classification.confidence')} {confidence_copy(classification.get('confidence'), copy)})"]
    if classification.get("alternative_label"):
        lines.append(f"- {copy('classification.alternative')}: {classification['alternative_label']}")
    reasons = [item for item in classification.get("reasons") or [] if isinstance(item, dict)]
    lines += ["", "### " + copy("classification.reasons"), ""]
    lines += [f"{number}. {item.get('text', '')} [{'; '.join(item.get('evidence_labels') or [])}]"
              for number, item in enumerate(reasons, 1)] or bullets(classification.get("evidence_labels") or [])
    if str(classification.get("decisive_uncertainty") or "").strip():
        lines += ["", "### " + copy("classification.decisive_uncertainty"), "", str(classification["decisive_uncertainty"])]
    if classification.get("check_next"):
        lines += ["", "### " + copy("classification.check_next"), ""] + bullets(classification["check_next"])
    if str(classification.get("decision_path") or "").strip():
        lines += ["", "### " + copy("classification.decision_path"), "", str(classification["decision_path"])]
    rules = ", ".join(classification.get("codebook_rule_ids") or [])
    pages = ", ".join(str(page) for page in classification.get("codebook_rule_pages") or []) or \
        ", ".join(classification.get("codebook_rule_refs") or [])
    lines += ["", "### " + copy("classification.rules"), "", f"- {rules}" + (f" ({pages})" if pages else "")]
    evidence = list(dict.fromkeys([*(classification.get("evidence_labels") or []),
                                   *(classification.get("bg_evidence_pages") or [])]))
    lines += ["", "### " + copy("classification.evidence"), ""] + bullets(evidence)
    if classification.get("uncertainties"):
        lines += ["", "### " + copy("classification.all_uncertainties"), ""] + bullets(classification["uncertainties"])
    return lines + [""]


def write_bg_analysis_export(state: ProjectState, language: str = "zh") -> Path:
    record = state.data.get("last_bg_analysis")
    if not isinstance(record, dict):
        raise HTTPException(400, ui_message(ACTIVE, 'error.export_missing'))
    exports = state.root / "exports"
    exports.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    target = exports / f"bg_analysis_{timestamp}.md"
    def copy(key, **params):
        return str(ui_message({"language": language}, key, **params))

    def number(value):
        return 0 if value is None else value
    unknown = copy("state.unknown")
    sources = "\n".join(f"- {item}" for item in record.get("sources", [])) or f"- {copy('export.no_sources')}"
    bg = record.get("bg_context") or {}
    token = record.get("token_usage") or {}
    content = "\n".join([
        "# " + copy("export.analysis_heading"),
        "",
        "- " + copy("export.generated_at") + ": " + str(record.get("created_at", "")),
        "- " + copy("export.session_name") + ": " + str(record.get("session", "")),
        "- " + copy("export.model") + ": " + str(record.get("model", "")),
        "- " + copy("export.codebook") + ": " + str(bg.get("codebook_name") or "—"),
        "- " + copy("export.folder") + ": " + str(bg.get("folder") or "—"),
        "- " + copy("export.turn_tokens") + ": " + str(number(token.get("input", 0))) + " / " + str(number(token.get("output", 0))),
        "- " + copy("export.reasoning_tokens") + ": " + str(number(token.get("reasoning", 0))),
        "- " + copy("export.gemini_thinking_tokens") + ": " + str(number(token.get("gemini_thinking", 0))),
        "- " + copy("export.claude_cache") + ": " + str(number(token.get("cache_read", 0))) + " / " + str(number(token.get("cache_write", 0))),
        "- " + copy("export.turn_cost") + ": " + (unknown if token.get("cost_usd") is None else "$" + format(float(token["cost_usd"]), ".6f")),
        "",
        "## " + copy("export.question"),
        "",
        str(record.get("question", "")),
        "",
        "## " + copy("export.answer"),
        "",
        str(record.get("answer", "")),
        "",
        *classification_export_lines(record.get("classification"), copy),
        "## " + copy("export.evidence_sources"),
        "",
        sources,
        "",
    ])
    target.write_text(content, encoding="utf-8")
    return target


def coverage_path(state: ProjectState) -> Path:
    return state.root / "analysis_coverage.json"


def material_summary_cache_path(document: dict, model: str, full: bool, read_pages: list[int]) -> Path:
    """A content-addressed local cache, never written beside BG source files."""
    digest = str(document.get("sha256") or "unknown")
    identity = json.dumps({"version": MATERIAL_SUMMARY_CACHE_VERSION, "sha256": digest,
                           "model": model, "full": full, "pages": read_pages},
                          ensure_ascii=False, sort_keys=True)
    key = hashlib.sha256(identity.encode("utf-8")).hexdigest()[:24]
    return app_state_home() / "material_cache" / digest / f"{key}.json"


MODEL_CHECK_TOKENS = 4096


def material_group_note_path(document: dict, model: str, group: str) -> Path:
    """One successful group note, keyed by its exact text, model and prompt version.

    Lives below the file's material_cache folder, so rebuilding that file or
    clearing summary caches removes it too.
    """
    digest = str(document.get("sha256") or "unknown")
    identity = hashlib.sha256(f"{MATERIAL_GROUP_NOTE_VERSION}\0{model}\0{group}".encode("utf-8")).hexdigest()[:24]
    return app_state_home() / "material_cache" / digest / "groups" / f"{identity}.json"


def load_material_group_note(document: dict, model: str, group: str) -> str | None:
    try:
        cached = json.loads(material_group_note_path(document, model, group).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if not isinstance(cached, dict) or cached.get("version") != MATERIAL_GROUP_NOTE_VERSION or cached.get("model") != model:
        return None
    note = cached.get("note")
    return note if isinstance(note, str) and note.strip() else None


def save_material_group_note(document: dict, model: str, group: str, note: str) -> None:
    try:
        write_json_atomically(material_group_note_path(document, model, group), {
            "version": MATERIAL_GROUP_NOTE_VERSION, "model": model, "note": note,
            "created_at": datetime.now().astimezone().isoformat(timespec="seconds")})
    except OSError:
        pass  # Reuse is an optimisation; the pre-reading result is unaffected.


def load_material_summary_cache(document: dict, model: str, full: bool, read_pages: list[int]) -> dict | None:
    path = material_summary_cache_path(document, model, full, read_pages)
    try:
        cached = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if not isinstance(cached, dict) or cached.get("version") != MATERIAL_SUMMARY_CACHE_VERSION:
        return None
    if cached.get("sha256") != document.get("sha256") or cached.get("model") != model:
        return None
    if cached.get("full") is not full or cached.get("pages") != read_pages:
        return None
    record = cached.get("record")
    return record if isinstance(record, dict) else None


def save_material_summary_cache(document: dict, model: str, full: bool, read_pages: list[int], record: dict) -> None:
    path = material_summary_cache_path(document, model, full, read_pages)
    payload = {"version": MATERIAL_SUMMARY_CACHE_VERSION, "created_at": datetime.now().astimezone().isoformat(timespec="seconds"),
               "sha256": document.get("sha256"), "model": model, "full": full, "pages": read_pages,
               "record": record}
    write_json_atomically(path, payload)


def bg_dossier_cache_path(coverage: dict, model: str) -> Path:
    encoded = json.dumps(bg_dossier_identity(coverage, model), ensure_ascii=False, sort_keys=True)
    key = hashlib.sha256(encoded.encode("utf-8")).hexdigest()[:24]
    return app_state_home() / "bg_dossier_cache" / f"{key}.json"


def load_bg_dossier_cache(coverage: dict, model: str) -> dict | None:
    try:
        payload = json.loads(bg_dossier_cache_path(coverage, model).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if not isinstance(payload, dict) or payload.get("identity") != bg_dossier_identity(coverage, model):
        return None
    return payload if str(payload.get("summary", "")).strip() else None


def prepare_bg_dossier(data: Session, coverage: dict, *, force: bool = False, usage_records=None) -> tuple[dict | None, dict | None, bool]:
    """Consolidate reusable per-file facts once; raw evidence remains query-specific."""
    ensure_current_sources(data)
    if not coverage_matches_current_selection(data, coverage):
        raise HTTPException(409, ui_message(ACTIVE, 'context.reconfirm'))
    cached = None if force else load_bg_dossier_cache(coverage, data["model"])
    if cached:
        cached = dict(cached)
        cached["cache_status"] = "reused"
        return cached, None, False
    records = [item for item in coverage.get("files", []) if isinstance(item, dict) and item.get("summary")]
    if not records:
        return None, None, False
    sources = "\n\n".join(
        f"--- SOURCE FILE: {item.get('name', 'unknown')} | read pages: {item.get('pages_read', []) or 'n/a'} | unread pages: {item.get('pages_unread', []) or 'none'} ---\n{item.get('summary', '')}"
        for item in records)
    system_prompt = "You are a careful technical evidence consolidator. Use only supplied file summaries. Write concise Chinese factual evidence for later Baugruppe questions; do not classify it and do not invent facts. Preserve every source file name and page/section label, distinguish confirmed facts from uncertainty, and omit irrelevant detail."
    request = "Create one reusable BG comprehensive evidence dossier with sections: composition/BOM; motion and main functional chain; actuators/transmission; relevant geometry/interfaces; DFC hierarchy; conflicts or limitations; source evidence. Every factual bullet must retain its source file and page/section label. " + BG_DOSSIER_FORMAT + "\n\n" + sources
    records_used: list[dict] = []
    try:
        # After an output-limit stop: once more with a higher ceiling and a tighter form.
        ladder = (Attempt(BG_DOSSIER_TOKENS), Attempt(BG_DOSSIER_RETRY_TOKENS, BG_DOSSIER_SHORTEN))
        raw = model_text(data, data["llm"], CallTask(system_prompt, request, ladder),
                         ui_message(data, 'model.context_dossier'), usage_records=records_used)
    finally:
        if usage_records is not None:
            usage_records.extend(records_used)
    usage = summarize_usage(records_used)
    dossier = {"version": BG_DOSSIER_CACHE_VERSION, "created_at": datetime.now().astimezone().isoformat(timespec="seconds"),
               "identity": bg_dossier_identity(coverage, data["model"]), "model": data["model"],
               "summary": raw, "source_files": [{"name": item.get("name"), "sha256": item.get("sha256"),
                                                     "pages_read": item.get("pages_read", [])} for item in records],
               "cache_status": "created"}
    path = bg_dossier_cache_path(coverage, data["model"])
    write_json_atomically(path, dossier)
    return dossier, usage, True


def material_cache_entries(document: dict) -> list[dict]:
    """Return metadata only; source text and model summaries stay local/private."""
    digest = str(document.get("sha256") or "")
    root = app_state_home() / "material_cache" / digest
    entries = []
    try:
        candidates = sorted(root.glob("*.json"))
    except OSError:
        candidates = []
    for path in candidates:
        try:
            item = json.loads(path.read_text(encoding="utf-8"))
            record = item.get("record", {}) if isinstance(item, dict) else {}
            if not isinstance(item, dict) or item.get("sha256") != digest:
                continue
            entries.append({"model": item.get("model", ""), "created_at": item.get("created_at", ""),
                            "full": bool(item.get("full")), "pages": item.get("pages", []),
                            "complete": bool(record.get("complete")), "groups": record.get("text_groups_processed", 0)})
        except (OSError, ValueError):
            continue
    return entries


def cache_audit(data: Session) -> dict:
    state, documents = data["state"], data["documents"]
    active = set(state.data.get("active_source_ids") or [])
    selected = [item for item in documents.list() if item.get("id") in active]
    coverage = load_coverage(state)
    current = coverage_matches_current_selection(data, coverage)
    dossier = load_bg_dossier_cache(coverage, data["model"]) if current else None
    return {"selection_current": current, "coverage_created_at": coverage.get("created_at", ""),
            "dossier": {"ready": bool(dossier), "created_at": dossier.get("created_at", "") if dossier else "",
                        "model": dossier.get("model", "") if dossier else ""},
            "files": [{"id": item.get("id"), "name": item.get("name"), "sha256": str(item.get("sha256", ""))[:12],
                       "role": material_role_label(item.get("material_role", "other")),
                       "index_status": item.get("index_cache_status", "unknown"), "ocr_status": document_ocr_audit(item),
                       "summary_entries": material_cache_entries(item)} for item in selected]}


def invalidate_current_coverage(state: ProjectState, document_id: str | None = None) -> None:
    coverage = load_coverage(state)
    if not coverage:
        return
    if document_id:
        coverage["files"] = [item for item in coverage.get("files", []) if item.get("id") != document_id]
    coverage["complete"] = False
    write_json_atomically(coverage_path(state), state_files.encode(state_files.COVERAGE, coverage))


def load_coverage(state: ProjectState) -> dict:
    try:
        return state_files.decode(state_files.COVERAGE, json.loads(coverage_path(state).read_text(encoding="utf-8")))
    except (OSError, ValueError):
        return {}


def coverage_matches_current_selection(data: Session, coverage: dict | None = None) -> bool:
    """A session report is usable only when complete and made for the exact selected material hashes/model."""
    coverage = coverage if coverage is not None else load_coverage(data["state"])
    return bool(coverage.get("complete")) and coverage_is_for_current_selection(data, coverage)


def coverage_is_for_current_selection(data: Session, coverage: dict) -> bool:
    """True when the report belongs to the current materials and model, complete or not.

    An incomplete report of the current selection must still be shown with its
    per-file failures, not hidden behind a "selection changed" notice."""
    if coverage.get("model") != data["model"]:
        return False
    if context_issue(data) or coverage.get("context_revision") != data["state"].data.get("context_revision"):
        return False
    active = set(data["state"].data.get("active_source_ids") or [])
    selected = [item for item in data["documents"].list() if item.get("id") in active]
    expected = {(item.get("id"), item.get("sha256")) for item in selected}
    actual = {(item.get("id"), item.get("sha256")) for item in coverage.get("files", []) if isinstance(item, dict)}
    return bool(expected) and actual == expected


def coverage_for_ui(data: Session) -> dict:
    coverage = load_coverage(data["state"])
    if coverage:
        coverage = dict(coverage)
        coverage["current_selection"] = coverage_is_for_current_selection(data, coverage)
        if coverage_matches_current_selection(data, coverage):
            dossier = load_bg_dossier_cache(coverage, data["model"])
            coverage["bg_dossier"] = {"ready": bool(dossier), "created_at": dossier.get("created_at", "") if dossier else ""}
    return coverage


class MaterialScan:
    """One pre-read of the selected materials: shared call counters and the
    retry allowance across files, one summary record per file."""

    def __init__(self, data: Session, full: bool, progress, usage_records: list[dict] | None,
                 selected: list[dict], hints: dict, retry_limit: int):
        self.data, self.full, self.progress, self.usage_records = data, full, progress, usage_records
        self.selected, self.hints, self.retry_limit = selected, hints, retry_limit
        self.total_calls = 0
        self.retry_calls = 0

    def report(self, message: UIMessage, percent: int | None) -> None:
        if self.progress:
            self.progress("reading", message, percent)

    def percent(self, done_files: float) -> int:
        return 12 + int(done_files / max(len(self.selected), 1) * 48)

    def count(self, attempts: list[dict]) -> None:
        self.total_calls += len(attempts)
        if self.usage_records is not None:
            self.usage_records.extend(attempts)

    def cached_record(self, document: dict, reading: dict, previous_records: dict) -> dict | None:
        """The file's summary from the cache (or the preceding report), rebound to the current file."""
        data, documents, hints = self.data, self.data["documents"], self.hints
        read_pages, unread_pages = reading["read"], reading["unread"]
        cached = load_material_summary_cache(document, data["model"], self.full, read_pages)
        # Migrate a valid summary generated by the immediately preceding
        # version.  This makes the first incremental file addition cheap even
        # when the user prepared its original selection before this update.
        if not cached:
            old = previous_records.get((document.get("id"), document.get("sha256")))
            if (old and old.get("complete") and old.get("preread_version") == MATERIAL_SUMMARY_CACHE_VERSION
                    and old.get("pages_read") == read_pages and old.get("pages_unread") == unread_pages):
                cached = dict(old)
                save_material_summary_cache(document, data["model"], self.full, read_pages, cached)
        if not cached:
            return None
        # Cached facts remain tied to the exact source hash, model and
        # reading scope.  Rebind display metadata in case a same-content
        # file was moved or reselected under a different path.
        record = dict(cached)
        record.update({"id": document["id"], "name": document["name"], "path": document["path"],
                       "sha256": document.get("sha256"), "pages_total": len(document_pages(document)),
                       "pages_read": read_pages, "pages_unread": unread_pages,
                       "full_coverage": not unread_pages, "reading_scope": reading["scope"], "reading_scope_message": scope_message(reading, len(document_pages(document))), "page_reasons": {str(page): reasons for page, reasons in reading["reasons"].items()}, "bom_found": hints["bom_found"],
                       "dfc_structure": documents.dfc_audit(document), "cache_status": "reused"})
        return record

    def plan_file(self, document: dict, reading: dict) -> tuple[list[dict], Any]:
        data = self.data
        return preread_groups(data["documents"], document, reading["chunks"], material_folder(data),
                              data["state"].root / "visual_cache")

    def read_file(self, document: dict, reading: dict, file_index: int,
                  planned: "tuple[list[dict], Any] | None" = None,
                  prefetched: "dict[str, GroupOutcome] | None" = None) -> dict:
        """Summarise one file group by group (cut groups in halves), then merge the notes."""
        documents = self.data["documents"]
        read_chunks = reading["chunks"]
        plan, visual_skipped = planned or self.plan_file(document, reading)
        groups = [item["text"] for item in plan]
        images_for = {item["text"]: item["images"] for item in plan}
        reader = FileGroupReader(self, document, images_for, prefetched)
        for number, group in enumerate(groups, start=1):
            reader.read_group(group, number, len(groups), file_index)
        notes, failures = reader.notes, reader.failures
        summary = self.merge_notes(document, notes, failures)
        return {"id": document["id"], "name": document["name"], "path": document["path"],
                "sha256": document.get("sha256"), "pages_total": len(document_pages(document)),
                "pages_read": reading["read"], "pages_unread": reading["unread"],
                "full_coverage": not reading["unread"],
                "text_chunks_total": len(document.get("chunks", [])), "text_chunks_selected": len(read_chunks),
                "reading_scope": reading["scope"], "reading_scope_message": scope_message(reading, len(document_pages(document))), "page_reasons": {str(page): reasons for page, reasons in reading["reasons"].items()}, "bom_found": self.hints["bom_found"], "text_groups_total": len(groups),
                "text_groups_processed": len(notes), "text_groups_reused": reader.reused_groups,
                "retry_calls": reader.retry_calls,
                "complete": bool(notes) and not failures,
                "failures": failures, "failure_messages": [message_payload(item) for item in failures], "dfc_structure": documents.dfc_audit(document), "summary": summary,
                "images_read": [label for item in plan for label in item["labels"]], "images_skipped": visual_skipped, "images_fallback": reader.visual_fallback,
                "kind_guess": guess_document_kind(document), "kind_model": model_document_kind(summary or (notes[0] if notes else "")),
                "preread_version": MATERIAL_SUMMARY_CACHE_VERSION,
                "cache_status": "created"}

    def merge_notes(self, document: dict, notes: list[str], failures: list) -> str:
        """One summary of several group notes; joined notes if the merge request fails."""
        data = self.data
        if not notes or len(notes) == 1:
            return notes[0] if notes else ""
        try:
            merged = "\n\n".join(f"[片段组 {i}]\n{note}" for i, note in enumerate(notes, start=1))
            attempts: list[dict] = []
            prompt = (f"请将下列同一文件的全部片段笔记合成为一份不遗漏冲突或不确定处的技术摘要。必须保留证据标签。"
                      f"{MATERIAL_MERGE_FORMAT}\n\n文件：{document['name']}\n\n{merged}")
            try:
                return model_text(data, data["llm"], CallTask(MATERIAL_SUMMARY_SYSTEM, prompt, (Attempt(MATERIAL_MERGE_TOKENS),)),
                                  ui_message(data, 'model.context_merge', name=document["name"]), usage_records=attempts)
            finally:
                self.count(attempts)
        except RequestStopped:
            raise
        except Exception as exc:
            logging.error("Pre-read merge of %s failed: %s: %s", document["name"], type(exc).__name__, exc)
            failures.append(ui_message(data, "reading.merge_failed", detail=error_copy(exc, data)))
            return "\n\n".join(notes)


PREREAD_WORKERS_DEFAULT = 3


def preread_workers() -> int:
    """Pre-read requests sent at the same time (WORKBENCH_PREREAD_PARALLEL, 1-4, default 3).
    1 reads strictly one request after another."""
    try:
        return min(4, max(1, int(os.environ.get("WORKBENCH_PREREAD_PARALLEL", PREREAD_WORKERS_DEFAULT))))
    except ValueError:
        return PREREAD_WORKERS_DEFAULT


@dataclass
class GroupOutcome:
    """A whole-group request made ahead of time: its answer or error, usage and picture fallback."""
    raw: str | None
    error: BaseException | None
    attempts: list[dict]
    fallback: bool

    def consume(self, reader: "FileGroupReader") -> str:
        reader.scan.count(self.attempts)
        reader.visual_fallback = reader.visual_fallback or self.fallback
        if self.error is not None:
            raise self.error
        return cast(str, self.raw)


@dataclass
class PendingFile:
    document: dict
    reading: dict
    file_index: int
    plan: list[dict]
    visual_skipped: Any


def whole_group_jobs(data: Session, pending: list[PendingFile]) -> list[tuple[PendingFile, str, str, list[str]]]:
    """(file, group text, label, pictures) of every group the sequential reader
    would send whole: no cached note and no cached half."""
    jobs = []
    for item in pending:
        seen: set[str] = set()  # a repeated group is read once; its second copy reuses the saved note
        groups = [entry["text"] for entry in item.plan]
        images_for = {entry["text"]: entry["images"] for entry in item.plan}
        for number, group in enumerate(groups, start=1):
            if group in seen or load_material_group_note(item.document, data["model"], group):
                continue
            seen.add(group)
            halves = split_material_group(group)
            if halves and any(load_material_group_note(item.document, data["model"], half) for half in halves):
                continue
            label = f"这是第 {number}/{len(groups)} 个完整文本片段组。" + (MATERIAL_KIND_LINE if number == 1 else "")
            jobs.append((item, group, label, list(images_for.get(group) or [])))
    return jobs


def prefetch_groups(scan: "MaterialScan", pending: list[PendingFile], workers: int) -> dict[str, dict[str, GroupOutcome]]:
    """Send the whole-group requests of all pending files, ``workers`` at a time.

    Each request uses its own copy of the connector (per-request state), the
    results are applied later in file and group order, so notes, retries,
    failures and records are the same as when reading one by one."""
    data = scan.data
    jobs = whole_group_jobs(data, pending)
    outcomes: dict[str, dict[str, GroupOutcome]] = {}
    if not jobs:
        return outcomes
    copies: list[Any] = []

    def run(item: PendingFile, group: str, label: str, images: list[str]) -> GroupOutcome:
        connector = copy.copy(data["llm"])
        copies.append(connector)
        probe = FileGroupReader(GroupProbe(scan), item.document, {}, connector=connector)
        try:
            raw = probe.group_call(group, label, images)
            return GroupOutcome(raw, None, probe.scan.attempts, probe.visual_fallback)
        except RequestStopped:
            raise
        except Exception as exc:  # Applied in order by the sequential pass.
            return GroupOutcome(None, exc, probe.scan.attempts, probe.visual_fallback)

    done = 0
    pool = ThreadPoolExecutor(max_workers=workers, thread_name_prefix="preread")
    try:
        futures = {pool.submit(contextvars.copy_context().run, lambda job=job: run(*job)): job for job in jobs}
        for future in as_completed(futures):
            item, group, _, _ = futures[future]
            outcomes.setdefault(item.document["id"], {})[group] = future.result()
            done += 1
            scan.report(ui_message(data, "reading.parallel", done=done, total=len(jobs), name=item.document["name"]),
                        12 + int(done / len(jobs) * 40))
    except BaseException:
        pool.shutdown(wait=True, cancel_futures=True)
        raise
    pool.shutdown(wait=True)
    llm = data["llm"]
    for connector in copies:  # What one request learned about the endpoint applies to the next.
        for flag in ("_stream_rejected", "_schema_rejected"):
            if getattr(connector, flag, False):
                setattr(llm, flag, True)
    return outcomes


class GroupProbe:
    """Collects the usage of one ahead-of-time request (counted when it is applied)."""

    def __init__(self, scan: "MaterialScan"):
        self.data = scan.data
        self.attempts: list[dict] = []

    def count(self, attempts: list[dict]) -> None:
        self.attempts.extend(attempts)


class FileGroupReader:
    """The group notes of one file: cached notes are reused, a group cut at its
    output limit is read in two halves within the scan's retry allowance."""

    def __init__(self, scan: Any, document: dict, images_for: dict[str, list[str]],
                 prefetched: "dict[str, GroupOutcome] | None" = None, connector: Any = None):
        self.scan, self.document, self.images_for = scan, document, images_for
        self.data = scan.data
        self.prefetched = prefetched or {}  # whole-group results requested in parallel beforehand
        self.connector = connector
        self.notes: list[str] = []
        self.failures: list = []
        self.reused_groups = 0
        self.retry_calls = 0
        self.visual_fallback = False

    def call(self, text: str, label: str, attached: list[str]) -> str:
        data, document = self.data, self.document
        attempts: list[dict] = []
        hint = PREREAD_VISUAL_INSTRUCTION.format(count=len(attached)) if attached else ""
        prompt = (f"文件：{document['name']}。{label}提取结构、部件、驱动、运动、接口、尺寸和不确定处，"
                  f"并保留页面/表格标签。{hint}{MATERIAL_GROUP_FORMAT}\n\n{text}")
        try:
            return call_model_text(data, self.connector or data["llm"],
                                   CallTask(MATERIAL_SUMMARY_SYSTEM, prompt, (Attempt(MATERIAL_GROUP_TOKENS),), files=attached),
                                   usage_records=attempts)
        finally:
            self.scan.count(attempts)

    def group_call(self, text: str, label: str, images: list[str] | None = None) -> str:
        outcome = self.prefetched.pop(text, None)
        if outcome is not None:
            return outcome.consume(self)
        images = list(images or [])
        try:
            return self.call(text, label, images)
        except StructuredCallError as failed:
            if not images or failed.reason in {"output_limit", "timeout", "proxy_idle"}:
                raise
        # A model or endpoint that refuses pictures still gets the text.
        self.visual_fallback = True
        return self.call(text, label, [])

    def read_group(self, group: str, number: int, total: int, file_index: int) -> None:
        data, document, scan = self.data, self.document, self.scan
        model = data["model"]
        # A group that succeeded before (e.g. in a scan where another group
        # failed) is never paid for again.
        cached_note = load_material_group_note(document, model, group)
        if cached_note:
            self.notes.append(cached_note)
            self.reused_groups += 1
            return
        halves = split_material_group(group)
        half_notes = [load_material_group_note(document, model, half) for half in halves] if halves else []
        if halves and all(half_notes):
            self.notes.append("\n".join(note for note in half_notes if note))
            self.reused_groups += 1
            return
        label = f"这是第 {number}/{total} 个完整文本片段组。" + (MATERIAL_KIND_LINE if number == 1 else "")
        try:
            # A cached half means this whole group was cut before: go
            # straight to the missing half instead of paying for it again.
            split = bool(halves) and any(half_notes)
            if not split:
                scan.report(ui_message(data, "reading.group", name=document["name"], index=number, total=total),
                            scan.percent(file_index - 1 + number / max(total, 1)))
                try:
                    raw = self.group_call(group, label, self.images_for.get(group))
                except StructuredCallError as failed:
                    if failed.reason != "output_limit" or not halves:
                        raise model_request_failed(failed.failure, ui_message(data, 'model.context_group', name=document["name"])) from None
                else:
                    self.notes.append(raw.strip())
                    save_material_group_note(document, model, group, raw.strip())
                    return
            self.read_halves(group, halves, half_notes, number, total, label)
        except RequestStopped:
            raise
        except Exception as exc:
            logging.error("Pre-read group %d of %s failed: %s: %s", number, document["name"], type(exc).__name__, exc)
            self.failures.append(ui_message(data, "reading.group_failed", index=number, detail=error_copy(exc, data)))

    def read_halves(self, group: str, halves: "tuple[str, str] | None", half_notes: list, number: int, total: int, label: str) -> None:
        data, document, scan = self.data, self.document, self.scan
        needed = sum(1 for note in half_notes if not note)
        if scan.retry_calls + needed > scan.retry_limit:
            self.failures.append(ui_message(data, "reading.retry_limit", index=number, limit=scan.retry_limit))
            self.notes.extend(note for note in half_notes if note)
            return
        collected = list(half_notes)
        for part, half in enumerate(halves or (), start=1):
            if collected[part - 1]:
                continue
            scan.report(ui_message(data, "reading.group_part", name=document["name"], index=number, total=total, part=part), None)
            scan.retry_calls += 1
            self.retry_calls += 1
            # Pictures ride with the first half of a split group.
            try:
                raw = self.group_call(half, label + f"本次只处理该组的第 {part}/2 部分。",
                                      self.images_for.get(group) if part == 1 else None)
            except StructuredCallError as failed:
                error = model_request_failed(failed.failure, ui_message(data, 'model.context_group', name=document["name"]))
                logging.error("Pre-read group %d/%d of %s failed: %s", number, part, document["name"], error)
                self.failures.append(ui_message(data, "reading.part_failed", index=number, part=part, detail=error_copy(error, data)))
                continue
            note = raw.strip()
            collected[part - 1] = note
            save_material_group_note(document, data["model"], half, note)
        self.notes.extend(note for note in collected if note)
        if all(collected):
            save_material_group_note(document, data["model"], group, "\n".join(note for note in collected if note))


def read_files_in_parallel(scan: MaterialScan, selected: list[dict], previous_records: dict,
                           workers: int) -> tuple[list[dict], int, int]:
    """Local preparation of every file, all whole-group requests in parallel,
    then the per-file pass (halves, merge, record) in file order."""
    data, documents, full = scan.data, scan.data["documents"], scan.full
    total_documents = len(selected)
    slots: list[dict | PendingFile] = []
    for file_index, document in enumerate(selected, start=1):
        scan.report(ui_message(data, "reading.check", index=file_index, total=total_documents, name=document["name"]),
                    12)
        reading = reading_plan(document, full, scan.hints)
        documents.ensure_document_ocr(document, pages=set(reading["read"]) or None)
        record = scan.cached_record(document, reading, previous_records)
        if record:
            slots.append(record)
            continue
        plan, visual_skipped = scan.plan_file(document, reading)
        slots.append(PendingFile(document, reading, file_index, plan, visual_skipped))
    pending = [slot for slot in slots if isinstance(slot, PendingFile)]
    outcomes = prefetch_groups(scan, pending, workers)
    records: list[dict] = []
    reused_files = created_files = 0
    for slot in slots:
        if not isinstance(slot, PendingFile):
            records.append(slot)
            reused_files += 1
            continue
        document = slot.document
        record = scan.read_file(document, slot.reading, slot.file_index, (slot.plan, slot.visual_skipped),
                                outcomes.get(document["id"], {}))
        records.append(record)
        if record["complete"]:
            save_material_summary_cache(document, data["model"], full, slot.reading["read"], record)
            created_files += 1
        scan.report(ui_message(data, "reading.complete", index=slot.file_index, total=total_documents, name=document["name"]),
                    scan.percent(slot.file_index))
    return records, reused_files, created_files


def prepare_coverage(data: Session, full: bool = False, progress=None, usage_records=None) -> dict:
    """Prepare auditable, document-aware evidence before a BG classification question."""
    ensure_current_sources(data)
    state, documents = data["state"], data["documents"]
    active_ids = state.data.get("active_source_ids") or []
    selected = [item for item in documents.list() if item.get("id") in active_ids]
    if not selected:
        raise HTTPException(400, ui_message(ACTIVE, 'error.target_required'))
    records: list[dict] = []
    reused_files = created_files = 0
    previous_report = load_coverage(state)
    previous_records = {(item.get("id"), item.get("sha256")): item for item in previous_report.get("files", [])
                        if isinstance(item, dict)} if previous_report.get("model") == data["model"] and previous_report.get("requested_full_coverage") is full else {}
    total_documents = len(selected)
    # The retry allowance is sized from every group this scan may read.
    hints = reading_hints(data, selected)
    planned_groups = sum(len(summary_groups(item, selected_reading_chunks(item, full=full, hints=hints)[0], folder=material_folder(data)))
                         for item in selected)
    scan = MaterialScan(data, full, progress, usage_records, selected, hints, material_retry_limit(planned_groups))
    workers = preread_workers()
    if workers > 1:
        records, reused_files, created_files = read_files_in_parallel(scan, selected, previous_records, workers)
    for file_index, document in enumerate(selected if workers == 1 else [], start=1):
        scan.report(ui_message(data, "reading.check", index=file_index, total=total_documents, name=document["name"]),
                    scan.percent(file_index - 1))
        # Complete analysis prepares OCR locally for visual pages. It adds no
        # Farm token cost and lets a scanned page participate in the same
        # auditable page/chunk coverage as native-text pages.
        reading = reading_plan(document, full, hints)
        # OCR only the pages that will be read (scans among them); no token cost.
        documents.ensure_document_ocr(document, pages=set(reading["read"]) or None)
        record = scan.cached_record(document, reading, previous_records)
        if record:
            records.append(record)
            reused_files += 1
            scan.report(ui_message(data, "reading.reused", index=file_index, total=total_documents, name=document["name"]),
                        scan.percent(file_index))
            continue
        record = scan.read_file(document, reading, file_index)
        records.append(record)
        if record["complete"]:
            save_material_summary_cache(document, data["model"], full, reading["read"], record)
            created_files += 1
        scan.report(ui_message(data, "reading.complete", index=file_index, total=total_documents, name=document["name"]),
                    scan.percent(file_index))
    report = {"context_revision": state.data.get("context_revision"), "created_at": datetime.now().astimezone().isoformat(timespec="seconds"), "model": data["model"], "requested_full_coverage": full,
              "files": records, "complete": all(item["complete"] for item in records), "model_calls": scan.total_calls,
              "retry_calls": scan.retry_calls, "retry_limit": scan.retry_limit,
              "reused_files": reused_files, "created_files": created_files}
    write_json_atomically(coverage_path(state), state_files.encode(state_files.COVERAGE, report))
    return report


        # No success notice until this same validator accepts the repaired action.


@dataclass
class TurnScope:
    """Which materials one question is about."""
    bg_context: dict | None
    material_ids: list[str]
    focus: dict | None          # one file the question is restricted to, if any
    preferred: list[str]        # search order: Codebook first in BG mode
    allowed: list[str]          # files the evidence may come from

    @property
    def payload(self) -> dict[str, Any]:
        """The scope tag shown with the answer."""
        if self.focus:
            return {"kind": "file", "id": self.focus["id"], "name": self.focus["name"]}
        return {"kind": "all", "count": len(self.material_ids)}


def resolve_turn_scope(data: Session, focus_source_id: str) -> TurnScope:
    state, documents = data["state"], data["documents"]
    bg_context = state.data.get("bg_context")
    active_source_ids = state.data.get("active_source_ids", [])
    material_ids = list(bg_context.get("source_ids", [])) if bg_context else list(active_source_ids)
    focus = None
    if focus_source_id:
        if focus_source_id not in material_ids:
            raise HTTPException(409, ui_message(data, 'scope.focus_invalid'))
        focus = next((item for item in documents.list() if item.get("id") == focus_source_id), None)
        if not focus:
            raise HTTPException(409, ui_message(data, 'scope.focus_invalid'))
        material_ids = [focus_source_id]
    preferred = ([bg_context.get("codebook_id")] + material_ids) if bg_context else material_ids
    allowed = material_ids + [bg_context.get("codebook_id")] if bg_context else material_ids
    return TurnScope(bg_context, material_ids, focus, preferred, allowed)


# ---- search method: BM25 alone (default) or merged with vectors (vector_search) ----
VECTORS = vector_search.VectorIndex()


def update_vector_index(data: Session, retry: bool = False) -> None:
    """Calculate missing vectors of the current materials in the background, if switched on."""
    try:
        if load_workbench_settings()["retrieval"] != "hybrid":
            if VECTORS.status()["state"] != "off":
                VECTORS.stop()
            return
        context = data["state"].data.get("bg_context") or {}
        ids = [*(data["state"].data.get("active_source_ids") or []), context.get("codebook_id")]
        VECTORS.prepare(data["documents"], ids, app_state_home() / "vectors", data["llm"].api_key, farm_base_url(), retry)
    except Exception as exc:  # the chat works without vectors
        logging.error("Vectors not started: %s: %s", type(exc).__name__, exc)


def retrieval_status() -> dict[str, Any]:
    return {"mode": load_workbench_settings()["retrieval"], **VECTORS.status()}


def question_similarity(data: Session, question: str, ids: list) -> tuple[dict[tuple[str, int], float] | None, str]:
    """How close each excerpt is to the question, or None and the reason why BM25 works alone."""
    update_vector_index(data)
    return VECTORS.similarity(question, data["documents"], [item for item in ids if item])


SMALL_SELECTION_FILES = 10  # up to this many files, normal chat shows each file to the model


def gather_turn_evidence(data: Session, question: str, scope: TurnScope, report) -> tuple[list[dict], list[str], dict]:
    """Excerpts, attached pictures and the picture report for one question."""
    state, documents = data["state"], data["documents"]
    bg_context, material_ids = scope.bg_context, scope.material_ids
    report("search", ui_message(data, 'progress.search'), 10)
    plans = {}
    search_terms = set()
    if bg_context:
        chosen_docs = [item for item in documents.list() if item.get("id") in material_ids]
        hints = reading_hints(data, [item for item in documents.list() if item.get("id") in (state.data.get("active_source_ids") or [])])
        plans = {item["id"]: reading_plan(item, False, hints) for item in chosen_docs}
        search_terms = set(hints["bom_terms"]) | set(hints["rule_terms"])
    similarity, bm25_only = question_similarity(data, question, scope.allowed)
    evidence = traceable_evidence(data, documents.search(question, preferred_ids=scope.preferred, similarity=similarity,
                                                         classification=bool(bg_context), allowed_ids=scope.allowed,
                                                         extra_terms=search_terms,
                                                         preferred_pages={key: plan["read"] for key, plan in plans.items()}))
    # Mark excerpts from pages the pre-read did not cover, for the model and the audit.
    for item in evidence:
        plan = plans.get(item.get("id"))
        page = (item.get("visual") or {}).get("page")
        if plan and page in plan["unread"] and "[not pre-read]" not in str(item.get("label", "")):
            item["label"] = f"{item.get('label', '')} [not pre-read]"
            item["unread_page"] = True
    if bg_context:
        existing = {(item.get("visual") or {}).get("page") for item in evidence if item.get("name") == bg_context.get("codebook_name")}
        evidence.extend(item for item in relevant_codebook_page_evidence(question, bg_context) if (item.get("visual") or {}).get("page") not in existing)
    # A small selection without rules: every file is shown to the model (one excerpt and one
    # picture each), so a picture with no searchable text is not left out.
    every_file = bool(bg_context) or 0 < len(material_ids) <= SMALL_SELECTION_FILES
    if every_file and not bg_context:
        present = {item.get("id") for item in evidence}
        evidence.extend(traceable_evidence(data, documents.first_snippets(
            [item for item in material_ids if item not in present])))
    report("search", ui_message(data, 'progress.visual'), 12)
    evidence = documents.ensure_ocr_for_snippets(evidence, question, classification=bool(bg_context))
    visuals = documents.visual_paths(evidence, state.root / "visual_cache",
                                     bilder_images=documents.bilder_image_paths(scope.allowed),
                                     first_per_file_ids=set(material_ids) if every_file else None)
    return evidence, visuals, {**documents.last_visual_report, "bm25_only": bm25_only}


def visual_report_notices(data: Session, visual_report: dict, *, names_separator: str = "、") -> list:
    """Notices about attached drawings, picture groups, DFC sheets and skipped pictures."""
    notices: list = []
    if visual_report.get("short_drawings"):
        names = names_separator.join(str(name) for name in visual_report["short_drawings"])
        notices.append(ui_message(data, 'notice.short_drawings', names=names, count=visual_report.get("attachments", 0), kb=int(visual_report.get("bytes", 0)) // 1024))
    if visual_report.get("image_groups"):
        notices.extend(image_group_notices(data, visual_report))
    if visual_report.get("dfc"):
        for item in visual_report["dfc"]:
            parts = "、".join(str(part) for part in item.get("segments_used", [])) or "—"
            notices.append(ui_message(data, 'notice.dfc', name=item.get("name"), status=ui_state(data, item.get("ocr_status")), segments=parts))
    if visual_report.get("skipped"):
        notices.append(ui_message(data, 'notice.visual_skipped'))
    if visual_report.get("bm25_only"):
        notices.append(ui_message(data, 'notice.vectors_' + visual_report["bm25_only"]))
    return notices


def classification_mode(data: Session, scope: TurnScope, require_classification: bool | None) -> bool | None:
    """True: a classification is required; None: the model decides; False: explanation only."""
    if require_classification is None:
        # No mode switch: the first whole-material question on a confirmed
        # Baugruppe is a classification; later questions let the model decide.
        first_turn = not data["state"].data.get("history")
        return (True if first_turn and not scope.focus else None) if scope.bg_context else False
    return bool(scope.bg_context) and require_classification


@dataclass
class TurnMaterial:
    """Pre-read summaries and dossier one answer is based on."""
    coverage: dict
    summaries: list[dict]
    dossier: Any
    auto_prepared: bool


def prepare_turn_material(data: Session, scope: TurnScope, report, notices: list, usage_records: list[dict]) -> TurnMaterial:
    focus = scope.focus
    coverage = load_coverage(data["state"])
    auto_prepared = False
    # Once a material range is confirmed as a Baugruppe, its first question
    # should transparently prepare the shared understanding, even if the user
    # phrases it as a natural question rather than using a classification word.
    # A question focused on one file needs neither the whole-range pre-read
    # nor the comprehensive dossier, so it costs no extra model calls.
    preparation_request = bool(scope.bg_context) and not focus
    if focus:
        report("reading", ui_message(data, 'progress.focus_file', name=focus["name"]), 62)
    if not coverage_matches_current_selection(data, coverage) and preparation_request:
        report("reading", ui_message(data, 'progress.reading_start'), 12)
        coverage = prepare_coverage(data, progress=report, usage_records=usage_records)
        auto_prepared = True
        report("reading", ui_message(data, 'progress.reading_done'), 62)
    elif preparation_request:
        report("reading", ui_message(data, 'progress.reading_reused'), 62)
    coverage_summaries = coverage.get("files", []) if coverage_matches_current_selection(data, coverage) else []
    if focus:  # Reuse only this file's existing pre-read summary, if any.
        coverage_summaries = [item for item in coverage_summaries if item.get("id") == focus["id"]]
    dossier = None
    # A dossier only pays off when it combines several files; for a single
    # file its pre-read summary is used directly (no extra model call).
    if len(coverage_summaries) > 1 and not focus:
        try:
            report("dossier", ui_message(data, 'progress.dossier'), 70)
            dossier, _, dossier_created = prepare_bg_dossier(data, coverage, usage_records=usage_records)
            if dossier_created:
                notices.append(ui_message(data, 'notice.dossier_created'))
            elif dossier:
                notices.append(ui_message(data, 'notice.dossier_reused'))
            report("dossier", ui_message(data, 'progress.dossier_ready'), 80)
        except RequestStopped:
            raise
        except Exception as exc:
            notices.append(ui_message(data, 'notice.dossier_failed', detail=error_copy(exc, data)))
            dossier = None
    elif focus and coverage_matches_current_selection(data, coverage):
        # Keep the cached prompt start identical to whole-range turns: reuse an
        # existing dossier as background, never build one for a focused turn.
        dossier = load_bg_dossier_cache(coverage, data["model"])
    return TurnMaterial(coverage, coverage_summaries, dossier, auto_prepared)


class AnswerRequests:
    """Answer requests of one turn: the streamed answer preview, progress, and
    one shortened retry after an output-limit stop."""

    def __init__(self, data: Session, visuals: list[str], schema: dict, report, events, notices: list,
                 usage_records: list[dict]):
        self.data, self.visuals, self.schema = data, visuals, schema
        self.report, self.events, self.notices, self.usage_records = report, events, notices, usage_records
        self.started = False
        self.preview = AnswerPreview()

    def model_events(self, kind: str, text: str) -> None:
        data = self.data
        self.events(kind, text)
        check_request(data)
        if kind == "content":
            delta = self.preview.feed(text)
            if delta and data.get("answer_events"):
                data["answer_events"]({"type": "answer_delta", "text": delta})
        if not self.started:
            self.started = True
            self.report("model", ui_message(data, 'progress.generating'), 92)

    def before_attempt(self, attempt: Attempt, number: int) -> None:
        data = self.data
        if number > 1:
            self.report("model", ui_message(data, 'progress.answer_shorten'), 92)
            self.notices.append(ui_message(data, 'notice.answer_shortened'))
        check_request(data)
        limit = data["request_control"].policy.max_answer_chars if data.get("request_control") else 131072
        self.preview = AnswerPreview(limit)
        if data.get("answer_events"):
            data["answer_events"]({"type": "answer_reset"})

    def flush_preview(self, text: str) -> None:
        # Non-streaming providers cannot emit early chunks; still use the same
        # safe answer decoder, without replaying chunks from streaming providers.
        if not self.preview.started and not self.preview.disabled:
            self.model_events("content", text)

    def call(self, prompt: str, context: UIMessage) -> str:
        """One answer request: full ceiling, then once shorter after an output-limit stop."""
        data = self.data
        task = CallTask(SYSTEM, prompt, (Attempt(ANSWER_OUTPUT_TOKENS),
                                         Attempt(ANSWER_RETRY_OUTPUT_TOKENS, ANSWER_SHORTEN_INSTRUCTION)),
                        files=self.visuals, event_handler=self.model_events, schema=self.schema)
        try:
            raw_response = call_model_text(data, data["llm"], task, usage_records=self.usage_records,
                                           before_attempt=self.before_attempt)
        except StructuredCallError as failed:
            if failed.reason == "output_limit":
                raise UIRequestError(ui_message(data, 'model.answer_too_long', tokens=task.attempts[-1].output_tokens))
            self.flush_preview(failed.raw)
            raise model_request_failed(failed.failure, context) from None
        self.flush_preview(raw_response)
        return raw_response.strip()


def bg_analysis_record(data: Session, question: str, action: dict, evidence: list[dict], visual_report: dict,
                       token_usage: dict, bg_context: dict) -> dict[str, Any]:
    """The exportable result of a BG turn (``last_bg_analysis``)."""
    state, llm = data["state"], data["llm"]
    return {
        "created_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "session": state.root.name,
        "model": llm.last_response_model or data["model"],
        "question": question,
        "answer": action.get("answer", ""),
        "sources": [str(item.get("label", item.get("name", "未知来源"))) for item in evidence],
        "dfc_evidence": visual_report.get("dfc", []),
        "bg_context": dict(bg_context),
        "token_usage": token_usage,
        # The validated result and the context it was made in drive the
        # "classified" state of the classify button in the composer.
        "classification": action.get("classification"),
        "context_revision": state.data.get("context_revision", ""),
    }


def call_model(data: Session, question: str, progress=None, *, require_classification: bool | None = True,
               focus_source_id: str = "") -> dict[str, Any]:
    """Answer one question: scope, evidence, pre-read and dossier, answer
    request, local validation (one repair at most), then commit the turn."""
    state, documents, llm = data["state"], data["documents"], data["llm"]
    ensure_current_sources(data)
    def report(phase: str, text: str, percent: int | None = None) -> None:
        check_request(data)
        if progress:
            progress(phase, text, percent)

    report("search", ui_message(data, 'progress.check'), 5)
    scope = resolve_turn_scope(data, focus_source_id)
    bg_context, focus = scope.bg_context, scope.focus
    evidence, visuals, visual_report = gather_turn_evidence(data, question, scope, report)
    reasoning: list[str] = []
    notices = visual_report_notices(data, visual_report)

    def events(kind: str, text: str):
        if kind == "reasoning":
            reasoning.append(text)
        elif kind == "notice":
            notices.append(localize_message(text, data.get("language", "zh")))

    usage_records: list[dict] = []
    classification_request = classification_mode(data, scope, require_classification)
    classification_required = classification_request is True
    material = prepare_turn_material(data, scope, report, notices, usage_records)
    coverage, dossier = material.coverage, material.dossier
    model_prompt = prompt_for(state, question, document_snippets=evidence, bg_context=bg_context,
                              coverage_summaries=[] if dossier and not focus else material.summaries, bg_dossier=dossier,
                              response_language=data.get("language", "zh"), require_classification=classification_request,
                              focus_name=focus["name"] if focus else "")
    report("model", ui_message(data, 'progress.connect', model=data["model"]), 86)
    answers = AnswerRequests(data, visuals,
                             answer_schema((bg_context or {}).get("locked_profile"), classification_required=classification_required),
                             report, events, notices, usage_records)
    report("model", ui_message(data, 'progress.waiting'), 90)
    raw = answers.call(model_prompt, ui_message(data, 'model.context_main'))
    validation = {"required": classification_required, "repairs": 0}

    def repair_classification(repair_prompt):
        report("validation", ui_message(data, 'progress.repair'), 96)
        return answers.call(repair_prompt, ui_message(data, 'model.context_repair'))

    def validated_action(raw_response: str, request_prompt: str) -> dict:
        result = validated_model_action(raw_response, request_prompt, evidence=evidence,
                                        scope=classification_scope(documents, bg_context),
                                        validation=validation, repair=repair_classification, notices=notices, language=data.get("language", "zh"))
        check_answer_size(data, result["answer"])
        return result

    def result(answer: str, classification: dict | None, can_export: bool, turn_usage: dict,
               coverage_summary: Any) -> dict[str, Any]:
        if material.auto_prepared:
            notices.insert(0, ui_message(data, 'notice.auto_prepared', files=len(coverage.get("files", [])), calls=coverage.get("model_calls", 0)))
        report("complete", ui_message(data, 'model.complete'), 100)
        if notices:  # The page folds technical notices away; the log keeps all of them.
            logging.info("Turn notices: %s", "; ".join(str(ui_message("en", item.message_key, **item.params))
                                                     if isinstance(item, UIMessage) else str(item) for item in notices))
        return {"answer": answer, "reasoning": "".join(reasoning), "notices": notices, "notice_messages": [message_payload(item) for item in notices],
                "sources": redact_value(evidence, llm.api_key), "dfc_evidence": visual_report.get("dfc", []), "visuals": visuals,
                "can_export_bg": can_export,
                "turn_usage": turn_usage, "model_response": llm.last_response_model or data["model"],
                "turn_cost": turn_usage["cost_usd"],
                "classification": classification, "coverage_summary": coverage_summary,
                "scope": scope.payload,
                "usage": status_data(data)}

    try:
        report("validation", ui_message(data, 'progress.validation'), 96)
        action = validated_action(raw, model_prompt)
    except RequestStopped:
        raise
    except Exception as exc:
        if bg_context or isinstance(exc, ClassificationValidationError):
            error = ClassificationValidationError(str(exc))
            error.ui_message = getattr(exc, "ui_message", None)
            raise error from exc
        if looks_like_action(raw):
            raise ValueError("Incomplete or invalid action JSON; no answer committed") from exc
        # Some Bosch Farm models return a normal natural-language answer despite
        # the code-action schema. A read-only question must remain useful:
        # show that answer and never treat it as a file modification.
        answer = raw.strip() or str(ui_message(data, "model.empty"))
        check_answer_size(data, answer)
        with commit_answer(data):
            ensure_current_sources(data)
            title_session_from_question(state, question)
            state.add_turn("user", question)
            state.add_turn("assistant", answer)
        return result(answer, None, False, summarize_usage(usage_records),
                      coverage_summary_for_answer(coverage) if classification_required and not focus else None)
    # The answer schema is {answer, classification}; any other field a model
    # adds (e.g. file requests or changes) is ignored.
    with commit_answer(data):
        ensure_current_sources(data)
        title_session_from_question(state, question)
        state.add_turn("user", question)
        shown = {"classification": action.get("classification"), "scope": scope.payload,
                 "coverage_summary": coverage_summary_for_answer(coverage) if action.get("classification") is not None and not focus else None}
        state.add_turn("assistant", action.get("answer", ""), card=shown)  # the page shows the same result after a reload
        turn_token_usage = summarize_usage(usage_records)
        # An explanation turn must not overwrite the exportable classification.
        if bg_context and (action.get("classification") is not None or not state.data.get("last_bg_analysis")):
            state.data["last_bg_analysis"] = bg_analysis_record(data, question, action, evidence, visual_report,
                                                                turn_token_usage, bg_context)
            state.save()
    return result(action.get("answer", ""), action.get("classification"), bool(bg_context), turn_token_usage,
                  coverage_summary_for_answer(coverage) if action.get("classification") is not None and not focus else None)


MULTI_PARALLEL = 3  # models answering at the same time in multi-model mode
MULTI_HISTORY_CHARS = 1500  # per model in the text later questions see


def multi_history_text(data: Session, payload: dict[str, Any]) -> str:
    """What later questions see of a multi-model turn: every model's answer, labelled."""
    lines = [str(ui_message(data, 'multi.history_title', models=", ".join(r["model"] for r in payload["results"])))]
    for r in payload["results"]:
        head = f"### {r['model']}"
        if r.get("classification"):
            head += f" -> {r['classification'].get('label', '')} ({r['classification'].get('confidence', '')})"
        body = r["answer"] if r["ok"] else str(ui_message(data, 'multi.failed_short'))
        lines.append(head + "\n" + (body[:MULTI_HISTORY_CHARS] + (" …" if len(body) > MULTI_HISTORY_CHARS else "")))
    return "\n\n".join(lines)


def call_multi(data: Session, question: str, models: list[str], progress=None, model_event=None, *,
               require_classification: bool | None = True, focus_source_id: str = "") -> dict[str, Any]:
    """Multi-model mode: the same scope, evidence, pre-read and prompt as a normal turn, then each
    model answers with the normal validation (one repair at most), MULTI_PARALLEL at a time.  The
    turn is committed once, with every answer."""
    state, documents, llm = data["state"], data["documents"], data["llm"]
    ensure_current_sources(data)

    def report(phase: str, text: str, percent: int | None = None) -> None:
        check_request(data)
        if progress:
            progress(phase, text, percent)

    report("search", ui_message(data, 'progress.check'), 5)
    scope = resolve_turn_scope(data, focus_source_id)
    bg_context, focus = scope.bg_context, scope.focus
    evidence, visuals, visual_report = gather_turn_evidence(data, question, scope, report)
    base_notices = visual_report_notices(data, visual_report)
    prep_usage: list[dict] = []
    classification_request = classification_mode(data, scope, require_classification)
    classification_required = classification_request is True
    material = prepare_turn_material(data, scope, report, base_notices, prep_usage)
    prompt = prompt_for(state, question, document_snippets=evidence, bg_context=bg_context,
                        coverage_summaries=[] if material.dossier and not focus else material.summaries,
                        bg_dossier=material.dossier, response_language=data.get("language", "zh"),
                        require_classification=classification_request, focus_name=focus["name"] if focus else "")
    schema = answer_schema((bg_context or {}).get("locked_profile"), classification_required=classification_required)
    report("model", ui_message(data, 'multi.progress', count=len(models)), 86)
    all_usage: list[dict] = []

    def answer_with(index: int, model: str) -> dict[str, Any]:
        notices: list = []
        usage_records: list[dict] = []
        started = time.monotonic()

        def events(kind: str, text: str) -> None:
            check_request(data)
            if kind == "notice":
                notices.append(localize_message(text, data.get("language", "zh")))

        if model_event:
            model_event({"type": "model_status", "model": model, "state": "running"})
        connector = LLMConnector(model, llm.api_key, session_id=f"{state.data['session_id']}-multi-{index}")
        try:
            task = CallTask(SYSTEM, prompt, (Attempt(ANSWER_OUTPUT_TOKENS),
                                             Attempt(ANSWER_RETRY_OUTPUT_TOKENS, ANSWER_SHORTEN_INSTRUCTION)),
                            files=visuals, event_handler=events, schema=schema)
            raw = model_text(data, connector, task, ui_message(data, 'model.context_compare', model=model),
                             usage_records=usage_records)

            def repair(repair_prompt: str) -> str:
                repair_task = CallTask(SYSTEM, repair_prompt, (Attempt(ANSWER_OUTPUT_TOKENS),), files=visuals,
                                       event_handler=events, schema=schema)
                return model_text(data, connector, repair_task,
                                  ui_message(data, 'model.context_compare_repair', model=model), usage_records=usage_records)

            try:
                action = validated_model_action(raw, prompt, evidence=evidence,
                                                scope=classification_scope(documents, bg_context),
                                                validation={"required": classification_required, "repairs": 0},
                                                repair=repair, notices=notices, language=data.get("language", "zh"))
                answer, classification = action.get("answer", ""), action.get("classification")
            except RequestStopped:
                raise
            except Exception as exc:
                if bg_context or isinstance(exc, ClassificationValidationError) or looks_like_action(raw):
                    raise
                answer, classification = raw.strip() or str(ui_message(data, "model.empty")), None
            check_answer_size(data, answer)
            result = {"model": connector.last_response_model or model, "requested_model": model, "ok": True,
                      "answer": answer, "classification": classification}
        except RequestStopped:
            raise
        except Exception as exc:
            logging.warning("Multi-model answer of %s failed: %s", model, exc)
            result = {"model": model, "requested_model": model, "ok": False, "answer": "",
                      "classification": None, "error": str(error_copy(exc, data)),
                      "error_message": message_payload(error_copy(exc, data))}
        result.update(seconds=round(time.monotonic() - started, 1), usage=summarize_usage(usage_records),
                      notices=[message_payload(item) for item in notices])
        all_usage.extend(usage_records)
        if model_event:
            model_event({"type": "model_status", "model": model, "state": "done" if result["ok"] else "failed",
                         "seconds": result["seconds"]})
        return result

    results: list[dict[str, Any] | None] = [None] * len(models)
    with ThreadPoolExecutor(max_workers=min(MULTI_PARALLEL, len(models)), thread_name_prefix="multi") as pool:
        futures = {pool.submit(answer_with, index, model): index for index, model in enumerate(models, start=1)}
        stopped: BaseException | None = None
        for future in as_completed(futures):
            try:
                results[futures[future] - 1] = future.result()
            except RequestStopped as exc:  # stop or deadline: the others see it at their next check
                stopped = stopped or exc
        if stopped:
            raise stopped
    answered = [item for item in results if item is not None]
    payload: dict[str, Any] = {"kind": "classification" if classification_required else "answer",
                               "question": question, "results": answered}
    if not any(r["ok"] for r in answered):
        reasons = "\n".join(f"{r['model']}: {r.get('error') or '—'}" for r in answered)
        raise UIRequestError(ui_message(data, 'multi.all_failed', detail=reasons))
    with commit_answer(data):
        ensure_current_sources(data)
        title_session_from_question(state, question)
        state.add_turn("user", question)
        state.add_turn("assistant", multi_history_text(data, payload), multi=payload)
    report("complete", ui_message(data, 'model.complete'), 100)
    return {"multi": payload, "sources": redact_value(evidence, llm.api_key),
            "dfc_evidence": visual_report.get("dfc", []), "scope": scope.payload,
            "notices": base_notices, "notice_messages": [message_payload(item) for item in base_notices],
            "turn_usage": summarize_usage(prep_usage + all_usage),
            "usage": status_data(data)}


def call_comparison(data: Session, question: str, models: list[str]) -> dict[str, Any]:
    """Run an isolated, read-only answer for each model against identical BG evidence."""
    ensure_current_sources(data)
    state, documents = data["state"], data["documents"]
    bg_context = state.data.get("bg_context")
    if not bg_context:
        raise HTTPException(400, ui_message(ACTIVE, 'error.bg_required'))
    preferred = [bg_context.get("codebook_id")] + list(bg_context.get("source_ids", []))
    similarity, bm25_only = question_similarity(data, question, preferred)
    evidence = traceable_evidence(data, documents.search(question, preferred_ids=preferred, classification=True,
                                                         allowed_ids=preferred, similarity=similarity))
    evidence.extend(relevant_codebook_page_evidence(question, bg_context))
    evidence = documents.ensure_ocr_for_snippets(evidence, question, classification=True)
    visuals = documents.visual_paths(evidence, state.root / "visual_cache",
                                     bilder_images=documents.bilder_image_paths(preferred))
    visual_report: dict[str, Any] = {**documents.last_visual_report, "bm25_only": bm25_only}
    coverage = load_coverage(state)
    dossier = load_bg_dossier_cache(coverage, data["model"]) if coverage_matches_current_selection(data, coverage) else None
    prompt = prompt_for(state, question, document_snippets=evidence, bg_context=bg_context,
                        coverage_summaries=[] if dossier else (coverage.get("files", []) if coverage_matches_current_selection(data, coverage) else []),
                        bg_dossier=dossier, response_language=data.get("language", "zh"))
    comparison_schema = answer_schema(bg_context.get("locked_profile"), classification_required=True)
    results = []
    for index, model in enumerate(models, start=1):
        notices: list = visual_report_notices(data, visual_report, names_separator=", ")

        def events(kind: str, text: str):
            if kind == "notice":
                notices.append(localize_message(text, data.get("language", "zh")))

        usage_records: list[dict] = []
        try:
            connector = LLMConnector(model, data["llm"].api_key,
                                     session_id=f"{state.data['session_id']}-comparison-{index}")
            # One attempt at the normal answer ceiling (no shortened retry in a comparison).
            task = CallTask(SYSTEM, prompt, (Attempt(ANSWER_OUTPUT_TOKENS),), files=visuals, event_handler=events,
                            schema=comparison_schema)
            raw = model_text(data, connector, task, ui_message(data, 'model.context_compare', model=model),
                             usage_records=usage_records)
            actual_model = connector.last_response_model or model
            validation = {"required": True, "repairs": 0}

            def repair_comparison(repair_prompt):
                repair_task = CallTask(SYSTEM, repair_prompt, (Attempt(ANSWER_OUTPUT_TOKENS),), files=visuals,
                                       event_handler=events, schema=comparison_schema)
                return model_text(data, connector, repair_task,
                                  ui_message(data, 'model.context_compare_repair', model=model), usage_records=usage_records)

            action = validated_model_action(raw, prompt, evidence=evidence,
                                            scope=classification_scope(documents, bg_context),
                                            validation=validation, repair=repair_comparison, notices=notices, language=data.get("language", "zh"))
            answer = action["answer"]
            classification = action["classification"]
            token_usage = summarize_usage(usage_records)
            results.append({"requested_model": model, "model_response": actual_model, "ok": True,
                            "answer": answer, "classification": classification, "usage": token_usage, "notices": notices, "notice_messages": [message_payload(item) for item in notices]})
        except RequestStopped:
            raise  # Stop/deadline ends the comparison; consumed usage is already recorded.
        except Exception as exc:
            results.append({"requested_model": model, "model_response": model, "ok": False,
                            "answer": "", "error": str(error_copy(exc, data)), "error_message": message_payload(error_copy(exc, data)), "usage": summarize_usage(usage_records), "notices": notices, "notice_messages": [message_payload(item) for item in notices]})
    return {"question": question, "results": results,
            "usage": status_data(data),
            "sources": [str(item.get("label", item.get("name", "未知来源"))) for item in evidence]}


def alongside_model_work(function):
    """A request that may run while a model task holds the slot.

    Unlike context_mutation it does not refuse a running task; the endpoint
    itself must leave that task's context alone.  Used for: pin, rename and
    delete of saved sessions (each calls reject_active_session_while_busy(),
    as the task writes the active session's folder), diagnostics and the model
    test (both read the .env with FarmEnvironment.peek(), never rewriting the
    process environment the task reads).
    """
    @wraps(function)
    def guarded(*args, **kwargs):
        if not LOCK.acquire(blocking=False):
            raise HTTPException(409, ui_message(ACTIVE, 'error.busy'))
        try:
            ensure_current_page()
            return function(*args, **kwargs)
        finally:
            LOCK.release()
    return guarded


def reject_active_session_while_busy(folder: Path) -> None:
    active = ACTIVE.get("state")
    if MODEL_WORK_IN_PROGRESS.is_set() and active is not None and folder == active.root:
        raise HTTPException(409, ui_message(ACTIVE, 'error.busy'))


def context_mutation(function):
    @wraps(function)
    def guarded(*args, **kwargs):
        if not LOCK.acquire(blocking=False):
            raise HTTPException(409, ui_message(ACTIVE, 'error.busy'))
        try:
            reject_context_change_while_processing()
            ensure_current_page()
            return function(*args, **kwargs)
        finally:
            LOCK.release()
    return guarded


def reset_context(data: Session):
    state = data["state"]
    if state.transcript_path.exists():
        archive = state.root / "archives"
        archive.mkdir(exist_ok=True)
        state.transcript_path.rename(archive / (uuid.uuid4().hex + '.jsonl'))
    state.data['history'] = []
    state.data['summary'] = ''
    state.data.pop('last_bg_analysis', None)
    coverage_path(state).unlink(missing_ok=True)
    state.data["context_revision"] = uuid.uuid4().hex
    state.save()


def rules_changed(data: Session, issue="rules_changed"):
    """The rules were edited, prepared again or removed.  A chat that did not use them just goes on;
    one that did keeps its turns in view and waits for the new rules (removed rules: plain questions)."""
    state = data["state"]
    state.data["context_revision"] = uuid.uuid4().hex
    if state.data.get("bg_context") or state.data.get("context_issue"):
        state.start_new_part("divider." + issue)
        state.data.pop("last_bg_analysis", None)
        state.data.pop("bg_context", None)
        coverage_path(state).unlink(missing_ok=True)
        materials = state.data.get("selected_target") or state.data.get("active_source_ids")
        state.data["context_issue"] = issue if materials and issue != "rules_removed" else ""
    state.save()


def reconnect_rules(data: Session) -> bool:
    """Use the locked rules with the materials this chat already has, so the order of the two does not
    matter.  False: nothing to connect (no materials, no valid locked rules, or the materials changed)."""
    state, documents = data["state"], data["documents"]
    if context_state_error(state.data) or state.data.get("context_issue", "") not in ("", "rules_changed", "rules_removed"):
        return False
    ids, target = list(state.data.get("active_source_ids") or []), state.data.get("selected_target")
    if not ids or not target or (state.data.get("bg_context") and context_issue(data) != "rules_changed"):
        return False
    if state.data.get("source_binding") != source_binding(documents, ids):
        return False
    profile = load_codebook_profile()
    path = Path(str(profile.get("source_path", "")))
    try:
        if (profile.get("status") != "locked" or not valid_rule_profile(profile.get("draft"))
                or rule_id_conflicts(profile["draft"]) or not path.is_file() or file_digest(path) != profile.get("sha256")):
            return False
        codebook = documents.add(str(path))
    except (OSError, ValueError) as exc:
        logging.warning("Locked rules not connected to the materials: %s", exc)
        return False
    state.start_new_part("divider.rules_updated")
    state.data.pop("last_bg_analysis", None)
    coverage_path(state).unlink(missing_ok=True)
    state.data.update({
        "context_issue": "", "context_schema_version": 1, "context_revision": uuid.uuid4().hex,
        "selected_target": {**target, "codebook_path": str(path)}, "selected_codebook_path": str(path),
        "bg_context": {
            "codebook_id": codebook["id"], "codebook_name": codebook["name"], "source_ids": ids, "folder": target["path"],
            "locked_profile": copy.deepcopy(profile["draft"]), "codebook_path": str(path),
            "codebook_sha256": profile["sha256"], "rule_profile_version": profile.get("version"),
        }})
    state.save()
    return True


def context_issue(data: Session):
    state = data["state"]
    if context_state_error(state.data):
        return "restored_invalid"
    if state.data.get("context_issue"):
        return state.data["context_issue"]
    context = state.data.get("bg_context")
    if context:
        profile = load_codebook_profile()
        if (profile.get("status") != "locked"
                or profile.get("version") != context.get("rule_profile_version")
                or profile.get("draft") != context.get("locked_profile")):
            return "rules_changed"
    ids = set(state.data.get("active_source_ids") or [])
    if state.data.get("bg_context"):
        ids.add(state.data["bg_context"]["codebook_id"])
    if ids - {item["id"] for item in data["documents"].list()}:
        return "index_invalid"
    return ""


def source_binding(documents, ids):
    return [{key: item[key] for key in ("id", "path", "sha256")}
            for item in documents.list() if item["id"] in set(ids)]


def restore_context_binding(data: Session):
    state = data["state"]
    if "source_binding" not in state.data:
        try:
            ensure_current_sources(data)
        except (HTTPException, OSError):
            state.data["context_issue"] = context_issue(data) or "source_changed"
        else:
            state.data["source_binding"] = source_binding(data["documents"], state.data.get("active_source_ids", []))


def ensure_current_sources(data: Session):
    state = data["state"]
    if context_issue(data):
        raise HTTPException(409, ui_message(ACTIVE, 'context.reconfirm'))
    context = state.data.get('bg_context')
    if context:
        profile = load_codebook_profile()
        path = Path(context.get('codebook_path', ''))
        if (profile.get('status') != 'locked' or not valid_rule_profile(profile.get("draft"))
            or profile.get('draft') != context.get('locked_profile')
            or profile.get("version") != context.get("rule_profile_version")
            or profile.get("sha256") != context.get("codebook_sha256")
            or not path.is_file() or file_digest(path) != profile.get('sha256')):
            raise HTTPException(409, ui_message(ACTIVE, 'error.rules_changed'))
        # A profile locked before IDs were enforced could never validate a classification.
        require_unique_rule_ids(context.get('locked_profile'), 409)
    ids = set(state.data.get('active_source_ids') or [])
    bound = state.data.get("source_binding")
    if bound is not None and bound != source_binding(data["documents"], ids):
        raise HTTPException(409, ui_message(ACTIVE, 'context.reconfirm'))
    for item in data['documents'].list():
        if item.get('id') in ids:
            path = Path(item['path'])
            if not path.is_file() or file_digest(path) != item.get('sha256'):
                raise HTTPException(409, ui_message(ACTIVE, 'error.source_changed', path=path.name))


@app.exception_handler(Exception)
@app.exception_handler(ValueError)
@app.exception_handler(OSError)
@app.exception_handler(RuntimeError)
async def readable_error(request: Request, exc: Exception):
    detail = error_copy(exc, {'language': request.headers.get('X-Workbench-Language') or ACTIVE.get('language', 'de')})
    status = 503 if isinstance(exc, StartupError) and exc.code == 'startup.state_unwritable' else 400
    return JSONResponse(status_code=status, content={"detail": str(detail), **message_payload(detail)})


@app.middleware("http")
async def local_origin_only(request: Request, call_next):
    from urllib.parse import urlsplit
    origin = request.headers.get('origin')
    host = request.headers.get('host', '').split(':')[0]
    allowed_hosts = {'127.0.0.1', 'localhost'}
    if os.getenv('WORKBENCH_ALLOW_TEST_HOST') == '1':
        allowed_hosts.add('testserver')
    if request.headers.get('sec-fetch-site', '').strip().lower() == 'cross-site':
        return JSONResponse(status_code=403, content={"detail": "Local same-origin access only"})
    if host not in allowed_hosts or (origin and urlsplit(origin).netloc != request.headers.get('host')):
        return JSONResponse(status_code=403, content={"detail": "Local same-origin access only"})
    checked = request.method not in {"GET", "HEAD", "OPTIONS"} and request.url.path not in UNCHECKED_PAGE_PATHS
    marker = PAGE_CONTEXT.set(request.headers.get(CONTEXT_HEADER, "").strip() if checked else "")
    try:
        response = await call_next(request)
    finally:
        PAGE_CONTEXT.reset(marker)
    if ACTIVE.get("state") is not None:
        response.headers[CONTEXT_HEADER] = context_token(ACTIVE)
    return response


@app.get("/", response_class=HTMLResponse)
def index():
    return HTML


def effective_env_file(override: str = '') -> tuple[Path, bool]:
    if override.strip():
        try:
            return Path(override.strip().strip('"')).expanduser().resolve(), True
        except (OSError, ValueError):
            raise StartupError('startup.env_unreadable', path=override) from None
    active_path = ACTIVE.get('env_file')
    return (Path(active_path), bool(ACTIVE.get('env_explicit'))) if active_path else (STARTUP_CONFIG.env_file, STARTUP_CONFIG.env_explicit)


def batch_farm_settings() -> tuple[str, str]:
    """Key and endpoint for the batch classification page, read from the active .env without changing it."""
    env_file, explicit = effective_env_file()
    settings = FARM_ENVIRONMENT.peek(env_file, dotenv_values, explicit=explicit)
    return settings.key, validate_farm_endpoint(env_file, settings.values)


def validate_farm_endpoint(path: Path, env: dict[str, str] | None = None) -> str:
    try:
        return farm_base_url(env)
    except ValueError:
        raise StartupError('startup.endpoint_invalid', path=path) from None


def automatic_workspace(state_home: Path) -> Path:
    """The session folder used when no workspace is given; adopts earlier sessions once."""
    folder = (state_home / "workspace").resolve()
    folder.mkdir(parents=True, exist_ok=True)
    previous = load_workbench_settings().get("workspace", "")
    if previous:
        try:
            adopt_sessions(state_home, Path(previous).expanduser().resolve(), folder)
        except (OSError, ValueError, shutil.Error):
            pass  # earlier sessions stay where they are; a new session starts
    return folder


def project_key(workspace: Path) -> str:
    return hashlib.sha256(str(workspace).encode()).hexdigest()[:16]


def adopt_sessions(state_home: Path, old: Path, new: Path) -> bool:
    """Copy sessions of a workspace chosen in earlier versions to the automatic folder.

    Rules, materials and chats then stay available; their code index is
    dropped because code is no longer part of any prompt."""
    source = state_home / "projects" / project_key(old)
    target = state_home / "projects" / project_key(new)
    if old == new or not source.is_dir() or target.exists():
        return False
    shutil.copytree(source, target)
    for state_file in target.glob("*/state.json"):
        try:
            data = json.loads(state_file.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if isinstance(data, dict):
            data["workspace"], data["files"] = str(new), {}
            write_json_atomically(state_file, data)
    return True


@app.post("/api/setup")
@context_mutation
def setup(request: Setup):
    reject_context_change_while_processing()
    state_home = app_state_home()
    if request.workspace.strip():
        workspace = Path(request.workspace.strip().strip('"')).expanduser().resolve()
        if not workspace.is_dir():
            raise HTTPException(400, ui_message(ACTIVE, 'error.workspace_missing', path=workspace))
    else:
        # The page no longer asks for a folder: sessions live in an empty,
        # automatic folder, so no program or code files reach any prompt.
        workspace = automatic_workspace(state_home)
    if request.state_dir.strip():
        raise StartupError('startup.state_fixed', path=state_home)
    env_file, explicit = effective_env_file(request.env_file)
    try:
        with FARM_ENVIRONMENT.use(env_file, load_dotenv, explicit=explicit) as key:
            validate_farm_endpoint(env_file)
            check_state_directory(state_home)
            state = protect_configuration(ProjectState(state_home, workspace, request.session), env_file)
            documents = LocalDocumentLibrary(state.root.parent / "documents.json")
            price_file = Path(__file__).resolve().parent / "model_pricing.json"
            language = normalize_language(request.language)
            model = canonical_model_id(request.model)
            connector = LLMConnector(model, key, session_id=state.data["session_id"])
            candidate: Session = {"state": state, "documents": documents, "model": model, "language": language,
                         "llm": connector, "env_file": str(env_file), "env_explicit": explicit,
                         "pricing": PricingCatalog(price_file)}
            restore_context_binding(candidate)
            reconnect_rules(candidate)
            state.scan()
            state.data["selected_model"] = model
            state.save()
            save_workbench_settings(workspace, state.root.name, model, language)
            cast(dict, ACTIVE).clear()  # TypedDict has no clear() for mypy; same dict
            ACTIVE.update(candidate)
            update_vector_index(ACTIVE)
            return status_data(ACTIVE)
    except OSError:
        raise StartupError('startup.state_unwritable', path=state_home) from None


@app.get("/api/status")
def status(): return status_data(session())


# ---- one program per port; it closes itself when its pages are gone (page_presence) ----
def program_busy() -> bool:
    """A model request, rule job or batch run is working: never close now."""
    if MODEL_WORK_IN_PROGRESS.is_set():
        return True
    try:
        from evaluation_page import BATCH
        return bool(BATCH.thread and BATCH.thread.is_alive())
    except Exception:
        return False


PRESENCE = page_presence.Presence(busy=program_busy)
UVICORN_SERVER: dict[str, Any] = {}


def stop_server() -> None:
    PRESENCE.closing = True
    VECTORS.stop()  # what is calculated so far is kept
    server = UVICORN_SERVER.get("server")
    if server is not None:
        server.should_exit = True


async def page_id_from(request: Request) -> str:
    """Page ID from JSON or from sendBeacon's text body."""
    try:
        raw = (await request.body())[:500].decode("utf-8", "replace")
        value = json.loads(raw).get("page_id") if raw.strip().startswith("{") else raw
    except (ValueError, AttributeError):
        value = ""
    return str(value or "")


@app.post("/api/page/hello")
async def page_hello(request: Request):
    PRESENCE.hello(await page_id_from(request))
    return {"ok": True, "closing": PRESENCE.closing}


@app.post("/api/page/bye")
async def page_bye(request: Request):
    PRESENCE.bye(await page_id_from(request))
    return {"ok": True}


@app.get("/api/instance")
def instance_info():
    """For a second start of the launcher: is this the program, from which folder, closing or busy?"""
    return {"app": "bosch-assembly-assistant", "state": "closing" if PRESENCE.closing else "running",
            "folder": str(APP_DIRECTORY), "busy": program_busy(), "pages": PRESENCE.page_count()}


@app.post("/api/instance/exit")
def instance_exit(request: Request):
    """A newer copy from another folder takes over the port.  The custom header keeps web pages of
    other sites from calling this (it would need a CORS preflight the program never allows)."""
    if request.headers.get("x-workbench-launcher") != "1":
        raise HTTPException(403, "launcher only")
    if program_busy():
        raise HTTPException(409, "busy")
    threading.Timer(0.3, stop_server).start()
    return {"ok": True}


@app.get("/api/models")
def model_menu():
    """Model menus grouped by maker, from farm_models.json (re-read when the file changes)."""
    table = farm_models.load_table()
    return {"groups": farm_models.menu(), "updated": table.get("updated", ""),
            "source": table.get("page_source", {"kind": "bundled"})}


@app.post("/api/model")
@context_mutation
def switch_model(request: ModelSwitchRequest):
    reject_context_change_while_processing()
    model = canonical_model_id(request.model)
    if not model:
        raise HTTPException(400, ui_message(ACTIVE, 'model.id_required'))
    with LOCK:
        reject_context_change_while_processing()
        data = session()
        try:
            data["llm"] = LLMConnector(model, data["llm"].api_key, session_id=data["state"].data["session_id"])
        except ValueError as exc:
            raise HTTPException(400, str(exc)) from exc
        if data["model"] != model:
            # The conversation and the materials stay; what this model still has to read is read again.
            coverage_path(data["state"]).unlink(missing_ok=True)
            data["state"].data["context_revision"] = uuid.uuid4().hex
        data["model"] = model
        data["state"].data["selected_model"] = model
        data["state"].save()
        save_workbench_settings(data["state"].workspace, data["state"].root.name, model, data.get("language", "zh"))
        return status_data(data)


def activate_local_session(data: Session, session_name: str) -> dict:
    with LOCK:
        reject_context_change_while_processing()
        state = protect_configuration(ProjectState(app_state_home(), data["state"].workspace, session_name),
                                      data.get("env_file"))
        data["state"] = state
        data["documents"] = LocalDocumentLibrary(state.root.parent / "documents.json")
        restore_context_binding(data)
        reconnect_rules(data)
        data["model"] = canonical_model_id(state.data.get("selected_model") or data["model"])
        data["llm"] = LLMConnector(data["model"], data["llm"].api_key, session_id=state.data["session_id"])
        save_workbench_settings(state.workspace, state.root.name, data["model"], data.get("language", "zh"))
        update_vector_index(data)
        return status_data(data)


@app.post("/api/session/rename")
@alongside_model_work
def rename_session(request: SessionRenameRequest):
    with LOCK:
        data = session()
        name = safe_name(request.name.strip())
        state = data["state"]
        if request.source.strip() and safe_name(request.source.strip()) != state.root.name:
            state = ProjectState(app_state_home(), state.workspace, safe_name(request.source.strip()))
        reject_active_session_while_busy(state.root)
        if not state.root.is_dir():
            raise HTTPException(404, ui_message(ACTIVE, 'error.session_missing'))
        target = state.root.parent / name
        if target != state.root and target.exists():
            raise HTTPException(409, ui_message(ACTIVE, 'error.session_exists'))
        # The name the user chose is shown from now on instead of the automatic title.
        before = {key: state.data.get(key) for key in ("sidebar_title", "sidebar_named")}
        state.data.update({"sidebar_title": request.name.strip()[:100], "sidebar_named": True})
        state.save()
        if target == state.root:
            return status_data(data)
        try:
            state.root.rename(target)
        except OSError as exc:
            state.data.update(before)
            state.save()
            raise HTTPException(500, ui_message(ACTIVE, 'error.session_rename', detail=error_copy(exc, ACTIVE))) from exc
        return activate_local_session(data, name) if state is data["state"] else status_data(data)


@app.post("/api/session/delete")
@alongside_model_work
def delete_session(request: SessionDeleteRequest):
    with LOCK:
        if not request.confirmed:
            raise HTTPException(400, ui_message(ACTIVE, 'error.confirmation'))
        data = session()
        state = data["state"] if not request.name.strip() else ProjectState(app_state_home(), data["state"].workspace, safe_name(request.name.strip()))
        reject_active_session_while_busy(state.root)
        if not state.root.is_dir():
            raise HTTPException(404, ui_message(ACTIVE, 'error.session_missing'))
        current = state.root
        parent = current.parent
        try:
            shutil.rmtree(current)
        except OSError as exc:
            raise HTTPException(500, ui_message(ACTIVE, 'error.session_delete', detail=error_copy(exc, ACTIVE))) from exc
        remaining = available_sessions(ProjectState(app_state_home(), data["state"].workspace, "default")) if parent.is_dir() else []
        return activate_local_session(data, str(remaining[0]["name"]) if remaining else "default") if current == data["state"].root else status_data(data)


@app.get("/api/settings")
def settings():
    # Only the local path is returned. No source documents or credentials leave this computer.
    return load_workbench_settings()


@app.post("/api/language")
def set_language(request: LanguageRequest):
    language = normalize_language(request.language)
    # A rule preparation or answer holds LOCK for minutes.  Saving the GUI
    # language must not wait for it: while model work runs, setup and session
    # switches are refused, so ACTIVE cannot be replaced underneath us, and the
    # running job uses its own captured copy of the session.
    acquired = LOCK.acquire(blocking=not MODEL_WORK_IN_PROGRESS.is_set())
    try:
        with SETTINGS_GUARD:
            if ACTIVE:
                data = ACTIVE
                data['language'] = language
                save_workbench_settings(data['state'].workspace, data['state'].root.name, data['model'], language)
            else:
                settings = load_workbench_settings()
                settings['language'] = language
                write_json_atomically(workbench_settings_path(), state_files.encode(state_files.SETTINGS, settings))
    finally:
        if acquired:
            LOCK.release()
    return {"language": language}


@app.get("/api/sessions")
def sessions(offset: int = 0, limit: int = 10):
    state = session()["state"]
    records = available_sessions(state)
    start, amount = max(0, offset), max(1, min(20, limit))
    return {"current": state.root.name, "sessions": records[start:start + amount], "has_more": start + amount < len(records)}


@app.post("/api/session/open")
@context_mutation
def open_saved_session(request: SessionOpenRequest):
    with LOCK:
        reject_context_change_while_processing()
        data = session()
        name = safe_name(request.name.strip())
        target = data["state"].root.parent / name
        if not target.is_dir():
            raise HTTPException(404, ui_message(ACTIVE, 'error.session_missing'))
        return activate_local_session(data, name)


@app.post("/api/session/new")
@context_mutation
def create_session():
    with LOCK:
        reject_context_change_while_processing()
        data = session()
        stamp = datetime.now().astimezone().strftime("chat_%Y%m%d_%H%M%S")
        return activate_local_session(data, stamp)


@app.post("/api/session/pin")
@alongside_model_work
def pin_session(request: SessionPinRequest):
    data = session()
    name = safe_name(request.name.strip())
    target = data["state"].root.parent / name
    reject_active_session_while_busy(target)
    if not target.is_dir():
        raise HTTPException(404, ui_message(ACTIVE, 'error.session_missing'))
    saved = ProjectState(app_state_home(), data["state"].workspace, name)
    saved.data["sidebar_pinned"] = bool(request.pinned)
    saved.save()
    return {"name": name, "pinned": bool(request.pinned)}


@app.get("/api/history")
def history():
    state = session()["state"]
    records = state.full_history()
    last = state.data.get("last_bg_analysis") or {}  # a result from before cards were kept with the turn
    for item in reversed(records):
        if last.get("classification") and item.get("role") == "assistant" and item.get("content") == last.get("answer"):
            item.setdefault("card", {"classification": last["classification"]})
            break
    return {"history": [
        {"role": item.get("role", "assistant"), "content": str(item.get("content", "")),
         **{key: item[key] for key in ("multi", "card") if isinstance(item.get(key), dict)}}
        for item in records if isinstance(item, dict) and item.get("content")
    ]}


@app.get("/api/session/context")
def session_context():
    data = session()
    state = data["state"]
    return {"model": data["model"], "target": state.data.get("selected_target", {}),
            "codebook_path": state.data.get("selected_codebook_path", ""),
            "bg_context": state.data.get("bg_context"), "context_issue": context_issue(data)}


PROGRAM_STARTED_AT = datetime.now().astimezone().isoformat(timespec="seconds")


@app.get("/api/retrieval")
def get_retrieval():
    return retrieval_status()


@app.post("/api/retrieval")
@alongside_model_work
def set_retrieval(request: RetrievalRequest):
    """Switch between BM25 and BM25 + vectors; the next question uses it."""
    if request.mode not in {"bm25", "hybrid"}:
        raise HTTPException(400, "Unknown search method")
    data = session()
    with SETTINGS_GUARD:
        save_workbench_settings(data["state"].workspace, data["state"].root.name, data["model"],
                                data.get("language", "zh"), request.mode)
    update_vector_index(data, retry=True)
    return retrieval_status()


@app.get("/api/model-tests")
def model_tests():
    """Saved test results; ``started_at`` lets the page show only this start's tests as current."""
    return {"tests": load_model_tests(), "started_at": PROGRAM_STARTED_AT}


@app.get("/api/diagnostics")
@alongside_model_work
def diagnostics():
    """Local-only readiness checks; this endpoint never contacts Bosch Farm."""
    return local_diagnostics()


@app.post("/api/model-test")
@alongside_model_work
def model_test(request: ModelTestRequest):
    env_file, explicit = effective_env_file()
    if ACTIVE:
        # A session is open and a model task may be running: test with the
        # current .env without rewriting the environment that task reads.
        settings = FARM_ENVIRONMENT.peek(env_file, dotenv_values, explicit=explicit)
        base_url = validate_farm_endpoint(env_file, settings.values)
        check_state_directory(app_state_home())
        return run_model_test(request, settings.key, base_url)
    # No session yet (so no model task): a working .env is adopted, as before.
    with FARM_ENVIRONMENT.use(env_file, load_dotenv, explicit=explicit) as key:
        base_url = validate_farm_endpoint(env_file)
        check_state_directory(app_state_home())
        return run_model_test(request, key, base_url)


MODEL_CHECK_SCHEMA = {"type": "object", "properties": {"ok": {"type": "boolean"}}, "required": ["ok"]}


def probe_structured_output(probe: LLMConnector) -> UIMessage:
    """One tiny request with a response schema (only when WORKBENCH_STRUCTURED_OUTPUT is on)."""
    notices: list = []
    try:
        answer = probe.ask_about_files(
            [], 'Return the result object with ok set to true.', "You are a connection test.",
            {"maxOutputTokens": MODEL_CHECK_TOKENS, "temperature": 0}, stream=True,
            event_handler=lambda kind, text: notices.append(text) if kind == "notice" else None,
            response_schema=MODEL_CHECK_SCHEMA)
        answer = require_model_success(answer, ui_message(ACTIVE, 'model.test'))
    except Exception as exc:
        return ui_message(ACTIVE, 'model.structured_failed', detail=error_copy(exc, ACTIVE))
    if any(getattr(item, 'message_key', '') == 'notice.schema_fallback' for item in notices):
        return ui_message(ACTIVE, 'model.structured_refused')
    try:
        valid = isinstance(json.loads(answer).get("ok"), bool)
    except (ValueError, AttributeError):
        valid = False
    return ui_message(ACTIVE, 'model.structured_native' if valid else 'model.structured_invalid')


def run_model_test(request: ModelTestRequest, key: str, base_url: str):
    model = request.model.strip()
    if not model:
        raise HTTPException(400, ui_message(ACTIVE, 'model.id_required'))
    def record(ok: bool, message: str, **extra):
        result = {
            "requested_model": model, "ok": ok, "message": str(message), **message_payload(message),
            "tested_at": datetime.now().astimezone().isoformat(timespec="seconds"), **extra,
        }
        save_model_test(result)
        return result
    try:
        probe = LLMConnector(model, key, session_id=f"model_check_{os.urandom(6).hex()}", base_url=base_url)
        notices = []
        answer = probe.ask_about_files(
            [], "Reply with exactly OK.", "You are a connection test. Follow the user instruction exactly.",
            {"maxOutputTokens": MODEL_CHECK_TOKENS, "temperature": 0}, stream=True,
            event_handler=lambda kind, text: notices.append(text) if kind == "notice" else None,
        )
        answer = require_model_success(answer, ui_message(ACTIVE, 'model.test'))
        usage = probe.get_last_token_usage() or {}
        if any(getattr(item, 'message_key', '') == 'notice.stream_fallback' for item in notices):
            streaming = ui_message(ACTIVE, 'model.stream_fallback')
        elif notices:
            streaming = ui_message(ACTIVE, 'model.stream_full')
        else:
            streaming = ui_message(ACTIVE, 'model.stream_native')
        usage_available = bool(usage) and (
            "input_tokens" in usage or "output_tokens" in usage or "total_tokens" in usage
        )
        message = ui_message(ACTIVE, 'model.test_ok' if usage_available else 'model.test_no_usage')
        extra = {}
        if structured_output_enabled():
            structured = probe_structured_output(probe)
            extra = {"structured": str(structured), "structured_message": message_payload(structured)}
        logging.info("Model test %s ok: %s; %s; structured: %s; tokens in/out %s/%s",
                     probe.last_response_model or model, streaming, message, extra.get("structured", "-"),
                     usage.get("input_tokens", "-"), usage.get("output_tokens", "-"))
        return record(
            True, message, **extra,
            model=probe.last_response_model or model, answer=answer[:120], streaming=str(streaming),
            streaming_message=message_payload(streaming),
            usage_available=usage_available,
            input_tokens=usage.get("input_tokens", 0), output_tokens=usage.get("output_tokens", 0),
        )
    except Exception as exc:
        logging.error("Model test %s failed: %s: %s", model, type(exc).__name__, exc)
        return record(False, error_copy(exc, ACTIVE), model=model)


@app.get("/api/pick/{kind}")
def pick(kind: str, request: Request, name: str = ""):
    """Use the local Python GUI only as a native path chooser, never for files.

    kind "save" asks where an export goes (a .md file; name is the suggested file name)."""
    if kind not in {"file", "folder", "save"}:
        raise HTTPException(400, ui_message(ACTIVE, 'error.picker_type'))
    try:
        import tkinter as tk
        from tkinter import filedialog
        root = tk.Tk()
        root.withdraw()
        root.attributes("-topmost", True)
        language = request.headers.get('X-Workbench-Language') or ACTIVE.get('language', 'de')
        if kind == "save":
            value = filedialog.asksaveasfilename(title=ui_message(language, 'picker.save_title'),
                                                 initialfile=Path(name).name or "export.md", defaultextension=".md",
                                                 filetypes=[("Markdown", "*.md")])
        elif kind == "file":
            value = filedialog.askopenfilename(title=ui_message(language, 'picker.file_title'))
        else:
            value = filedialog.askdirectory(title=ui_message(language, 'picker.folder_title'))
        root.destroy()
    except Exception as exc:
        raise HTTPException(501, ui_message(ACTIVE, 'error.picker_failed', detail=error_copy(exc, ACTIVE))) from exc
    return {"path": value}


@app.get("/api/documents")
def documents():
    return [{"id": item["id"], "name": item["name"], "path": item["path"], "chunks": len(item.get("chunks", [])),
             "material_role": item.get("material_role", "other"),
             "material_role_label": material_role_label(item.get("material_role", "other"))}
            for item in session()["documents"].list() if item["id"] in set(session()["state"].data.get("active_source_ids") or [])]


@app.post("/api/document")
@context_mutation
def add_document(request: PathRequest):
    reject_context_change_while_processing()
    if session()["state"].data.get("bg_context") or context_issue(session()):
        raise HTTPException(409, ui_message(ACTIVE, 'context.reconfirm'))
    item = session()["documents"].add(str(safe_file(request.path)))
    state = session()["state"]
    state.data.setdefault("active_source_ids", []).append(item["id"])
    state.data["active_source_ids"] = list(dict.fromkeys(state.data["active_source_ids"]))
    state.data["source_binding"] = source_binding(session()["documents"], state.data["active_source_ids"])
    state.data["context_revision"] = uuid.uuid4().hex
    state.save()
    return {"id": item["id"], "name": item["name"], "chunks": len(item["chunks"]),
            "material_role": item.get("material_role", "other"),
            "material_role_label": material_role_label(item.get("material_role", "other"))}


@app.post("/api/bg")
@context_mutation
def activate_bg(request: BGRequest):
    """Legacy endpoint: confirm every supported file below ``folder`` as material.

    The ``codebook`` field is ignored. Classification always uses the globally
    prepared and locked rules, exactly as /api/target does.
    """
    reject_context_change_while_processing()
    return analyze_target(TargetRequest(target=request.folder, selected_paths=["."]))


def restore_state_file(path: Path, original: bytes | None):
    if original is None:
        path.unlink(missing_ok=True)
    elif not path.exists() or path.read_bytes() != original:
        temporary = path.with_name("." + path.name + "." + uuid.uuid4().hex + ".restore")
        try:
            temporary.write_bytes(original)
            os.replace(temporary, path)
        finally:
            temporary.unlink(missing_ok=True)


@app.post("/api/target")
@context_mutation
def analyze_target(request: TargetRequest):
    """Prepare against a private index copy, then commit or restore all bindings."""
    reject_context_change_while_processing()
    data = session()
    if not request.target.strip():
        raise HTTPException(400, ui_message(ACTIVE, 'error.target_required'))
    target = Path(request.target.strip().strip('"')).expanduser().resolve()
    profile = load_codebook_profile()
    codebook_path = None
    if profile.get("status") == "locked":
        codebook_path = Path(str(profile.get("source_path", "")))
        if (not valid_rule_profile(profile.get("draft")) or not codebook_path.is_file()
                or file_digest(codebook_path) != profile.get("sha256")):
            raise HTTPException(409, ui_message(ACTIVE, 'error.rules_changed'))
        require_unique_rule_ids(profile.get("draft"), 409)
    elif data["state"].data.get("context_issue") == "rules_changed":
        raise HTTPException(409, ui_message(ACTIVE, 'error.rules_lock'))

    # Defer index writes while preserving content-addressed parser/OCR caches.
    documents = data["documents"]
    staged = copy.copy(documents)
    staged.data = copy.deepcopy(documents.data)
    staged._defer_save = True
    selected, sources, skipped = [], [], []
    if target.is_file():
        sources = [staged.add(str(target))]
        target_kind = "文件"
    elif target.is_dir():
        selected = selected_target_files(target, request.selected_paths)
        if not selected:
            raise HTTPException(400, ui_message(ACTIVE, 'materials.selection_required'))
        for path in selected:
            try:
                sources.append(staged.add(str(path)))
            except OSError:
                raise
            except Exception as exc:
                skipped.append(f"{path.name}: {exc}")
        if not sources:
            raise HTTPException(400, ui_message(ACTIVE, "error.material_unreadable", detail="; ".join(skipped[:10])))
        target_kind = "文件夹"
    else:
        raise HTTPException(400, ui_message(ACTIVE, 'error.file_missing', path=target))
    codebook = staged.add(str(codebook_path)) if codebook_path else None
    if profile != load_codebook_profile():
        raise HTTPException(409, ui_message(ACTIVE, 'error.rules_changed'))
    for item in sources + ([codebook] if codebook else []):
        if file_digest(Path(item["path"])) != item["sha256"]:
            raise HTTPException(409, ui_message(ACTIVE, 'context.reconfirm'))

    state = data["state"]
    old_state, old_index = state.data, documents.data
    candidate = copy.deepcopy(old_state)
    candidate.update({
        "history": [], "summary": "", "context_issue": "", "context_schema_version": 1,
        "context_revision": uuid.uuid4().hex,
        "active_source_ids": [item["id"] for item in sources],
        "selected_target": {
            "path": str(target), "kind": target_kind,
            "selected_paths": [path.relative_to(target).as_posix() for path in selected] if target.is_dir() else [str(target)],
            "codebook_path": str(codebook_path) if codebook_path else "",
        },
    })
    candidate.pop("bg_context", None)
    candidate.pop("last_bg_analysis", None)
    if codebook:
        candidate["bg_context"] = {
            "codebook_id": codebook["id"], "codebook_name": codebook["name"],
            "source_ids": [item["id"] for item in sources], "folder": str(target),
            "locked_profile": copy.deepcopy(profile["draft"]), "codebook_path": str(codebook_path),
            "codebook_sha256": profile["sha256"], "rule_profile_version": profile.get("version"),
        }
        candidate["selected_codebook_path"] = str(codebook_path)
    candidate["source_binding"] = source_binding(staged, candidate["active_source_ids"])
    problem = context_state_error(candidate)
    if problem:
        raise HTTPException(409, ui_message(ACTIVE, "error.binding", detail=problem))

    paths = [state.path, documents.path, material_selections_path(), state.transcript_path, coverage_path(state)]
    originals = {path: path.read_bytes() if path.exists() else None for path in paths}
    archive = state.root / "archives" / (uuid.uuid4().hex + ".jsonl")
    staged_state = copy.copy(state)
    staged_state.data = candidate
    try:
        staged._defer_save = False
        staged._save()
        staged_state.save()
        if target.is_dir():
            save_material_selection(target, selected)
        if state.transcript_path.exists():
            archive.parent.mkdir(exist_ok=True)
            state.transcript_path.replace(archive)
        coverage_path(state).unlink(missing_ok=True)
    except Exception:
        state.data, documents.data = old_state, old_index
        for path, original in originals.items():
            restore_state_file(path, original)
        archive.unlink(missing_ok=True)
        raise
    state.data, documents.data = candidate, staged.data
    update_vector_index(data, retry=True)
    return {"sources": len(sources), "skipped": skipped[:10], "skipped_count": len(skipped), "target_kind": target_kind,
            "files": [scan_report_file(item, reading_hints(data, sources)) for item in sources],
            "classification": bool(codebook_path), "status": status_data(data)}


def scan_report_file(item: dict, hints: dict | None = None) -> dict:
    pages = document_pages(item)
    plan = reading_plan(item, False, hints or {})
    no_text = sum(1 for record in item.get("page_inventory", []) if isinstance(record, dict) and record.get("page_type") == "visual")
    return {"name": item["name"], "chunks": len(item.get("chunks", [])), "bytes": item.get("bytes", 0),
            "material_role": item.get("material_role", "other"),
            "material_role_label": material_role_label(item.get("material_role", "other")),
            "index_cache_status": item.get("index_cache_status", "unknown"),
            "pages_total": len(pages), "pages_no_text": no_text, "plan_read": len(plan["read"]),
            "plan_scope": plan["scope"], "kind_guess": guess_document_kind(item),
            "chunk_limit_reached": len(item.get("chunks", [])) >= MAX_CHUNKS_PER_DOCUMENT,
            "bom_found": bool((hints or {}).get("bom_found"))}


@app.get("/api/scan/report")
def current_scan_report():
    """Rebuild the local scan report of the confirmed materials, e.g. after a page reload.

    Only local index data is used; skipped files of the original scan are not kept."""
    data = session()
    active = list(data["state"].data.get("active_source_ids") or [])
    by_id = {item["id"]: item for item in data["documents"].list()}
    sources = [by_id[source_id] for source_id in active if source_id in by_id]
    target = data["state"].data.get("selected_target") or {}
    return {"sources": len(sources), "skipped": [], "skipped_count": 0, "target_kind": target.get("kind", ""),
            "files": [scan_report_file(item, reading_hints(data, sources)) for item in sources], "restored": True}


@app.get("/api/target-tree")
def get_target_tree(target: str):
    folder = Path(target.strip().strip('"')).expanduser().resolve()
    if not folder.is_dir():
        raise HTTPException(400, ui_message(ACTIVE, 'tree.not_found', path=target.strip().strip('"')))
    tree, truncated = target_tree(folder)
    saved_paths, missing, changed = load_material_selection(folder)
    return {"tree": tree, "truncated": truncated,
            "saved_selection": sorted(saved_paths), "missing_saved_files": missing,
            "changed_saved_files": changed,
            "supported_extensions": sorted(SUPPORTED_DOCUMENT_EXTENSIONS)}


@app.get("/api/codebook")
def codebook_status():
    return load_codebook_profile()


def codebook_profile_summary(profile: dict) -> dict | None:
    """Which rules are in effect, recorded at the start of a new preparation."""
    if not profile.get("status") or profile.get("status") == "none":
        return None
    return {key: profile.get(key) for key in ("status", "source_name", "source_path", "source_type", "version",
                                              "prepared_at", "locked_at", "parser_model")}


def validated_codebook_model(value: str, fallback: str) -> str:
    model = canonical_model_id(value) or canonical_model_id(fallback)
    try:
        LLMConnector._detect_family(model)
        if not model or any(character.isspace() for character in model) or any(character in model for character in "?#\\"):
            raise ValueError(model)
    except ValueError:
        raise HTTPException(400, ui_message(ACTIVE, 'rulejob.model_invalid', model=model or '—')) from None
    return model


@app.get("/api/codebook/task")
def codebook_task_status():
    """Latest rule preparation (live or final) plus the model the page should offer."""
    task = load_codebook_job()
    profile = load_codebook_profile()
    default = (task or {}).get("model") or profile.get("requested_model") or ""
    return {"task": task, "running": bool(task and task.get("state") == "running"),
            "default_model": default, "recommended_model": CODEBOOK_RECOMMENDED_MODEL,
            "budget": {"unit_output_tokens": CODEBOOK_BUDGET.unit_output_tokens,
                       "max_attempts_per_unit": CODEBOOK_BUDGET.max_attempts_per_unit,
                       "max_total_calls": CODEBOOK_BUDGET.max_total_calls}}


@app.post("/api/codebook/prepare")
def codebook_prepare(request: CodebookPrepareRequest):
    path = safe_file(request.path)
    file_type = CODEBOOK_FILE_TYPES.get(path.suffix.lower())
    if not file_type:
        raise HTTPException(400, ui_message(ACTIVE, 'error.rules_format'))
    session()
    model = validated_codebook_model(request.model, ACTIVE.get("model", ""))
    request_id = request.request_id or (uuid.uuid4().hex if request.background else "")
    data = begin_model_work(request_id)
    try:
        job = CodebookJob(path, file_type, model, request_id, codebook_profile_summary(load_codebook_profile()))
        job.record["context_before"] = context_token(data)
    except BaseException:
        end_model_work(data)
        raise
    if request.background:
        def worker():
            try:
                run_codebook_job(data, job, path, model)
            except Exception:
                pass  # Recorded in the job; the browser reads /api/codebook/task.
        try:
            threading.Thread(target=worker, name="codebook-prepare", daemon=True).start()
        except BaseException as exc:
            job.fail(codebook_failure(exc, job))
            end_model_work(data)
            job.publish()
            raise
        return JSONResponse(status_code=202, content={"task": job.record, "running": True})
    try:
        return run_codebook_job(data, job, path, model)
    except CodebookPrepareError as exc:
        detail = error_copy(HTTPException(400, ui_message(ACTIVE, 'error.rules_prepare', detail=exc.technical or exc.reason)), ACTIVE)
        return JSONResponse(status_code=400, content={'detail': str(detail), **message_payload(detail),
                                                      'failure': job.record.get('failure')})


@app.post("/api/codebook/edit")
@context_mutation
def codebook_edit(request: CodebookEditRequest):
    if not request.confirmed:
        raise HTTPException(400, ui_message(ACTIVE, 'error.confirmation'))
    profile = load_codebook_profile()
    if not profile.get('source_path'):
        raise HTTPException(400, ui_message(ACTIVE, 'error.rules_first'))
    if not request.profile_version:
        raise HTTPException(400, ui_message(ACTIVE, 'rules.version_required'))
    if request.profile_version != profile.get('version'):
        raise HTTPException(409, ui_message(ACTIVE, 'rules.version_changed'))
    try:
        draft = parse_codebook_draft(json.dumps(request.draft))
    except ValueError as exc:
        raise HTTPException(400, ui_message(ACTIVE, 'error.rules_invalid', detail=error_copy(exc, ACTIVE))) from exc
    require_unique_rule_ids(draft)
    previous = dict(profile)
    profile['draft'] = draft
    profile['status'] = 'draft'
    profile['previous_draft'] = previous.get('draft', {})
    save_codebook_profile(profile)
    if ACTIVE:
        rules_changed(ACTIVE)
    return profile


@app.post("/api/codebook/lock")
@context_mutation
def codebook_lock():
    reject_context_change_while_processing()
    profile = load_codebook_profile()
    if profile.get("status") != "draft" or not (profile.get("draft") or {}).get("classes"):
        raise HTTPException(400, ui_message(ACTIVE, 'error.rules_first'))
    path = Path(str(profile.get("source_path", "")))
    if not path.is_file() or file_digest(path) != profile.get("sha256"):
        raise HTTPException(409, ui_message(ACTIVE, 'error.rules_changed'))
    profile["draft"] = parse_codebook_draft(json.dumps(profile["draft"]))
    require_unique_rule_ids(profile["draft"])
    profile["status"] = "locked"
    profile["locked_at"] = datetime.now().astimezone().isoformat(timespec="seconds")
    save_codebook_profile(profile)
    if ACTIVE:
        if not reconnect_rules(ACTIVE):
            rules_changed(ACTIVE)
        ACTIVE["state"].data["selected_codebook_path"] = str(path)
        ACTIVE["state"].save()
        update_vector_index(ACTIVE)
    return profile


@app.delete("/api/codebook")
@context_mutation
def codebook_clear():
    reject_context_change_while_processing()
    # The finished preparation goes too, so the drawer no longer shows it.
    with CODEBOOK_JOB_GUARD:
        if (CODEBOOK_JOB.get("record") or {}).get("state") != "running":
            CODEBOOK_JOB.pop("record", None)
    for stale in (codebook_profile_path(), codebook_job_path()):
        try:
            stale.unlink()
        except FileNotFoundError:
            pass
    # A changed Codebook must not keep classifying with an old profile in the
    # currently open session.  Other sessions are likewise harmless until they
    # explicitly analyse a target again, at which time the global lock is read.
    # With no rules left, reconfirming the materials for ordinary questions is
    # allowed; only a changed-but-unlocked profile requires locking first.
    if ACTIVE:
        rules_changed(ACTIVE, "rules_removed")
    return {"status": "none"}


@app.get("/api/coverage")
def coverage_status():
    return coverage_for_ui(session())


@app.post("/api/coverage")
def create_coverage(request: CoverageRequest = CoverageRequest()):
    data = begin_model_work(request.request_id)
    try:
        return prepare_coverage(data, full=request.full)
    finally:
        end_model_work(data)


@app.get("/api/cache/audit")
def cache_audit_status():
    return cache_audit(session())


@app.post("/api/cache/file/rebuild")
@context_mutation
def rebuild_cached_file(request: CacheFileRequest):
    reject_context_change_while_processing()
    if not request.confirmed:
        raise HTTPException(400, ui_message(ACTIVE, 'error.confirmation'))
    data = session()
    ensure_current_sources(data)
    document = next((item for item in data["documents"].list() if item.get("id") == request.document_id
                     and item["id"] in data["state"].data.get("active_source_ids", [])), None)
    if not document:
        raise HTTPException(404, ui_message(ACTIVE, 'error.material_missing'))
    target = app_state_home() / "material_cache" / str(document.get("sha256") or "")
    if target.is_dir():
        shutil.rmtree(target)
    invalidate_current_coverage(data["state"], str(document["id"]))
    message = ui_message(data, 'cache.file_cleared', name=document['name'])
    return {"message": str(message), **message_payload(message), "audit": cache_audit(data)}


@app.post("/api/cache/dossier/rebuild")
def rebuild_bg_dossier(request: CacheConfirmRequest):
    if not request.confirmed:
        raise HTTPException(400, ui_message(ACTIVE, 'error.confirmation'))
    # Reserve the shared model slot before inspecting the session.  Until the
    # finally block runs, every context-changing route and every other model
    # task sees this rebuild as active.
    data = begin_model_work(request.request_id)
    try:
        ensure_current_sources(data)
        coverage = load_coverage(data["state"])
        if not coverage_matches_current_selection(data, coverage):
            raise HTTPException(409, ui_message(ACTIVE, 'error.coverage_missing'))
        # Do not unlink an existing dossier first.  The replacement is
        # written atomically only after the new model response succeeded,
        # so a failed rebuild cannot masquerade as a completed cache or
        # discard a previously valid audit record.
        dossier, usage, _created = prepare_bg_dossier(data, coverage, force=True)
        message = ui_message(data, 'cache.dossier_rebuilt')
        return {"message": str(message), **message_payload(message), "dossier": dossier,
                "usage": usage or summarize_usage([]), "audit": cache_audit(data)}
    finally:
        end_model_work(data)


@app.post("/api/cache/clear")
@context_mutation
def clear_summary_caches(request: CacheConfirmRequest):
    reject_context_change_while_processing()
    if not request.confirmed:
        raise HTTPException(400, ui_message(ACTIVE, 'error.confirmation'))
    for name in ("material_cache", "bg_dossier_cache"):
        target = app_state_home() / name
        if target.is_dir():
            shutil.rmtree(target)
    # Keep local source indexes/OCR derivatives intact; only model-generated
    # summaries and dossiers are cleared.  The current report is marked stale.
    invalidate_current_coverage(session()["state"])
    message = ui_message(ACTIVE, 'cache.cleared')
    return {"message": str(message), **message_payload(message), "audit": cache_audit(session())}


@app.delete("/api/bg")
@context_mutation
def clear_bg():
    reject_context_change_while_processing()
    data = session()
    reset_context(data)
    data["state"].data.pop("bg_context", None)
    data["state"].data["context_issue"] = ""
    data["state"].save()
    return status_data(data)


def export_payload(target: Path, request: ExportRequest | None) -> dict[str, str]:
    """The export stays in the workspace; it is also saved where the user chose, or returned for a download."""
    content = target.read_text(encoding="utf-8")
    chosen = (request.path if request else "").strip().strip('"')
    if not chosen:
        return {"path": str(target), "name": target.name, "content": content}
    destination = Path(chosen).expanduser()
    if destination.suffix.lower() != ".md":
        destination = destination.with_name(destination.name + ".md")
    if not destination.parent.is_dir():
        raise HTTPException(400, ui_message(ACTIVE, 'export.folder_missing', path=str(destination.parent)))
    try:
        destination.write_text(content, encoding="utf-8")
    except OSError as exc:
        raise HTTPException(400, ui_message(ACTIVE, 'export.save_failed', path=str(destination), detail=str(exc))) from exc
    return {"path": str(target), "name": target.name, "saved": str(destination)}


@app.post("/api/export/session")
def export_session(request: ExportRequest | None = None):
    ensure_current_page()
    target = write_session_export(session())
    return export_payload(target, request)


@app.post("/api/export/bg-analysis")
def export_bg_analysis(request: ExportRequest | None = None):
    ensure_current_page()
    data = session()
    target = write_bg_analysis_export(data["state"], data.get("language", "zh"))
    return export_payload(target, request)


@app.post("/api/chat")
def chat(request: ChatRequest):
    if not request.question.strip():
        raise HTTPException(400, ui_message(ACTIVE, 'error.question'))
    data = begin_model_work()
    try:
        return call_model(data, request.question.strip(), require_classification=request.require_classification,
                          focus_source_id=request.focus_source_id)
    finally:
        MODEL_WORK_IN_PROGRESS.clear()


def chat_task_status(task):
    return {"request_id": task["id"], "done": task["done"].is_set(),
            "state": task["state"], "worker_alive": task["worker"].is_alive()}


@app.get("/api/chat/task/{request_id}")
def get_chat_task(request_id: str):
    with CHAT_TASK_GUARD:
        if CHAT_TASK.get("id") != request_id:
            raise HTTPException(404, ui_message(ACTIVE, 'error.unknown_task'))
        return chat_task_status(CHAT_TASK)


@app.post("/api/chat/cancel")
def cancel_chat(request: ChatCancelRequest):
    with CHAT_TASK_GUARD:
        if CHAT_TASK.get("id") != request.request_id:
            raise HTTPException(404, ui_message(ACTIVE, 'error.unknown_task'))
        task = dict(CHAT_TASK)
    if not task["done"].is_set() and task["control"].cancel():
        with CHAT_TASK_GUARD:
            if CHAT_TASK.get("id") == request.request_id and not task["done"].is_set():
                CHAT_TASK["state"] = "cancelling"
    return get_chat_task(request.request_id)


@app.post("/api/operation/cancel")
def cancel_operation(request: OperationCancelRequest):
    """Stop a running Codebook preparation, coverage, comparison or dossier rebuild."""
    control = MODEL_SLOT.control(request.request_id)
    if control is None:
        raise HTTPException(404, ui_message(ACTIVE, 'error.unknown_task'))
    return {"request_id": request.request_id, "cancelled": bool(control.cancel())}


@app.post("/api/chat/stream")
async def chat_stream(request: ChatRequest, http_request: Request):
    """A bounded preview queue; only the joined worker can release its slot."""
    question = request.question.strip()
    if not question:
        raise HTTPException(400, ui_message(ACTIVE, 'error.question'))
    data = begin_model_work()
    try:
        with LOCK:
            ensure_current_sources(data)
    except Exception:
        MODEL_WORK_IN_PROGRESS.clear()
        raise
    control = data["request_control"]
    events: Queue[dict[str, Any]] = Queue(maxsize=64)
    task: dict[str, Any] = {"id": request.request_id or uuid.uuid4().hex, "control": control, "done": threading.Event(),
            "state": "running", "result": None, "error": None}

    def emit(event):
        while True:
            control.check()
            try:
                events.put(event, timeout=.05)
                return
            except Full:
                if control.committed:
                    return
                continue

    def publish(phase: str, text: str, percent: int | None = None) -> None:
        emit({"type": "progress", "phase": phase, "text": str(text), "percent": percent,
              **message_payload(text)})

    data["answer_events"] = emit

    models = list(dict.fromkeys(m.strip() for m in request.models if m and m.strip()))
    if len(models) > 4:  # one model: "retry this model" of a multi-model turn
        MODEL_WORK_IN_PROGRESS.clear()
        raise HTTPException(400, ui_message(ACTIVE, 'compare.models_required'))

    def worker():
        try:
            if models:
                task["result"] = call_multi(data, question, models, progress=publish, model_event=emit,
                                            require_classification=request.require_classification,
                                            focus_source_id=request.focus_source_id)
                return
            task["result"] = call_model(data, question, progress=publish,
                                        require_classification=request.require_classification,
                                        focus_source_id=request.focus_source_id)
        except Exception as exc:
            task["error"] = chat_error_event(exc, data)

    thread = threading.Thread(target=worker, daemon=True)
    task["worker"] = thread
    with CHAT_TASK_GUARD:
        CHAT_TASK.clear()
        CHAT_TASK.update(task)
    try:
        thread.start()
    except Exception:
        MODEL_WORK_IN_PROGRESS.clear()
        raise

    threading.Thread(target=lambda: reap_chat_worker(task, thread, data), daemon=True).start()
    asyncio.create_task(cancel_on_disconnect(task, control, http_request))
    return StreamingResponse(chat_event_stream(task, events, control, http_request), media_type="text/event-stream",
                             headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})


def chat_error_event(exc: Exception, data: Session) -> dict[str, Any]:
    """The terminal error event of a chat worker that raised."""
    code = ("cancelled" if isinstance(exc, RequestCancelled) else
            "timeout" if isinstance(exc, RequestTimedOut) else
            "limit" if isinstance(exc, RequestStopped) else "failed")
    detail = error_copy(exc, data)
    if code == "failed":
        logging.error("Question failed: %s: %s", type(exc).__name__, exc, exc_info=not isinstance(exc, (UIRequestError, UIValidationError, ClassificationValidationError, HTTPException)))
    else:
        logging.warning("Question stopped (%s): %s", code, exc)
    return {"type": "error", "code": code, "message": safe_error(str(detail)), **message_payload(detail)}


def reap_chat_worker(task: dict[str, Any], thread: threading.Thread, data: Session) -> None:
    """Wait for the worker's actual exit, record the final state, then free the model slot."""
    try:
        thread.join()
        with CHAT_TASK_GUARD:
            if task["result"] is None and not isinstance(task.get("error"), dict):
                detail = ui_message(data, "error.worker_failed")
                task["error"] = {"type": "error", "code": "failed", "message": safe_error(str(detail)),
                                 **message_payload(detail)}
            code = (task.get("error") or {}).get("code", "failed")
            task["state"] = ("completed" if task["result"] is not None else
                             "cancelled" if code == "cancelled" else
                             "timed_out" if code == "timeout" else "failed")
            if CHAT_TASK.get("id") == task["id"]:
                CHAT_TASK.update(task)
    finally:
        with CHAT_TASK_GUARD:
            task["done"].set()
            if CHAT_TASK.get("id") == task["id"]:
                CHAT_TASK.update(task)
        MODEL_WORK_IN_PROGRESS.clear()


async def cancel_on_disconnect(task: dict[str, Any], control, http_request: Request) -> None:
    # Also cover a connection lost before the body iterator starts.
    while not task["done"].is_set():
        if await http_request.is_disconnected():
            control.cancel("disconnected")
            return
        await asyncio.sleep(.05)


async def chat_event_stream(task: dict[str, Any], events: "Queue[dict[str, Any]]", control, http_request: Request):
    """Server-sent events: start, progress and preview events, one terminal result or error, end."""
    last_heartbeat = time.monotonic()
    try:
        yield "data: " + json.dumps({"type": "start", "request_id": task["id"]}) + "\n\n"
        while True:
            if await http_request.is_disconnected():
                control.cancel("disconnected")
                break
            try:
                control.check()
            except RequestStopped:
                pass  # Worker still owns the slot until its actual exit.
            try:
                event = events.get_nowait()
            except Empty:
                if task["done"].is_set():
                    terminal = ({"type": "result", "data": task["result"]}
                                if task["result"] is not None else task["error"])
                    yield "data: " + json.dumps(terminal, ensure_ascii=False) + "\n\n"
                    yield 'data: {"type":"end"}\n\n'
                    break
                if time.monotonic() - last_heartbeat >= 5:
                    yield ": keep-alive\n\n"
                    last_heartbeat = time.monotonic()
                await asyncio.sleep(.02)
                continue
            yield "data: " + json.dumps(event, ensure_ascii=False) + "\n\n"
    finally:
        if not task["done"].is_set():
            control.cancel("disconnected")


@app.post("/api/compare")
def compare(request: CompareRequest):
    question = request.question.strip()
    models = list(dict.fromkeys(model.strip() for model in request.models if model and model.strip()))
    if not question:
        raise HTTPException(400, ui_message(ACTIVE, 'error.question'))
    if not 2 <= len(models) <= 4:
        raise HTTPException(400, ui_message(ACTIVE, 'compare.models_required'))
    data = begin_model_work(request.request_id)
    try:
        return call_comparison(data, question, models)
    finally:
        end_model_work(data)


HTML = load_frontend_html()

# Embed the packaged catalog without introducing an HTTP endpoint or network call.
HTML = HTML.replace('__WORKBENCH_I18N_JSON__', catalog_script_json())


def instance_on_port(port: int, timeout: float = 1.5) -> dict[str, Any] | None:
    """What answers on the port: this program's instance info, {} for an older version, None for nothing/other."""
    try:
        with urllib.request.urlopen(workbench_url(port) + "/api/instance", timeout=timeout) as response:
            info = json.loads(response.read().decode("utf-8"))
        return info if isinstance(info, dict) and info.get("app") == "bosch-assembly-assistant" else None
    except Exception:
        return {} if running_workbench(port, timeout) else None


def wait_port_free(port: int, seconds: float = 20.0) -> bool:
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        try:
            check_port(port)
            return True
        except StartupError:
            time.sleep(0.5)
    return False


def ocr_startup_line() -> str:
    """One line for the black window: is text in pictures read (OCR)?"""
    try:
        ocr = LocalDocumentLibrary(app_state_home() / ".diagnostic_document_index.json").ocr_runtime_status()
    except Exception as exc:  # the line must never stop the start
        return f"OCR: not checked ({type(exc).__name__})"
    if not ocr.get("available"):
        return "OCR: not found - text inside pictures is not read"
    where = "bundled with the program" if ocr.get("bundled") else str(ocr.get("command"))
    german = "German ok" if ocr.get("german_available") else "no German (deu) data"
    return f"OCR: Tesseract {ocr.get('version', '')} ({where}, {german})"


def take_over_or_reuse(port: int, open_browser: bool) -> bool:
    """True when the running program is reused (its page opened); False when this start goes on.

    - running, same folder (or an older version): open its page; a page that is closing
      within the grace time cancels the exit by saying hello again.
    - closing right now: wait until the port is free, then start.
    - running from another folder (an older copy) and idle: ask it to close, then start.
    """
    info = instance_on_port(port)
    if info is None:
        return False
    if info.get("state") == "closing":
        print("Waiting for the previous program to close …", flush=True)
        if wait_port_free(port):
            return False
    elif info.get("folder") and Path(info["folder"]) != APP_DIRECTORY and not info.get("busy"):
        print(f"Closing the program from {info['folder']} so that this copy can start …", flush=True)
        try:
            request = urllib.request.Request(workbench_url(port) + "/api/instance/exit", data=b"{}", method="POST",
                                             headers={"X-Workbench-Launcher": "1", "Content-Type": "application/json"})
            urllib.request.urlopen(request, timeout=3).close()
        except Exception:
            pass
        if wait_port_free(port):
            return False
    print(f"Bosch Assembly Assistant is already running: {workbench_url(port)}", flush=True)
    if open_browser:
        webbrowser.open(workbench_url(port))
    return True


def main() -> None:
    config = STARTUP_CONFIG
    try:
        # A second double-click on the launcher reuses the running program (see take_over_or_reuse).
        if take_over_or_reuse(config.port, config.open_browser):
            return
        with FARM_ENVIRONMENT.use(config.env_file, load_dotenv, explicit=config.env_explicit):
            validate_farm_endpoint(config.env_file)
            check_state_directory(app_state_home())
            check_port(config.port)
            log_file = setup_logging(app_state_home())
            # With the .env applied: what model requests will use.
            logging.info("Bosch Assembly Assistant starting: %s, Python %s", workbench_url(config.port), sys.version.split()[0])
            logging.info("Farm endpoint: %s; network: %s", farm_base_url(), network_summary())
            logging.info("Switches: structured output %s, Farm streaming %s; log file: %s",
                         "on" if structured_output_enabled() else "off",
                         "on" if farm_streaming_enabled() else "off", log_file)
        print(f"Bosch Assembly Assistant: {workbench_url(config.port)}", flush=True)
        print(f"Log file: {log_file}", flush=True)
        print(ocr_startup_line(), flush=True)
        if config.open_browser:
            open_browser_when_ready(config.port)
        server = uvicorn.Server(uvicorn.Config(app, host=HOST, port=config.port))
        UVICORN_SERVER["server"] = server
        if page_presence.auto_exit_enabled():
            page_presence.watch(PRESENCE, stop_server)
        server.run()
    except StartupError as exc:
        print(str(exc), file=sys.stderr)
        raise SystemExit(1) from None
    except (OSError, SystemExit) as exc:
        if isinstance(exc, SystemExit) and exc.code in (None, 0):
            raise
        # The port probe is advisory; another process may bind before Uvicorn.
        print(str(StartupError('startup.server_failed', port=config.port)), file=sys.stderr)
        raise SystemExit(1) from None


if __name__ == "__main__":
    main()

