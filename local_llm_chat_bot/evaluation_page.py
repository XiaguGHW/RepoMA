"""Experiments page of the Workbench: batch classification, ground-truth versions, evaluation.

Served at ``/evaluation`` (``static/evaluation.html``).  Batch classification
runs ``batch_classification.run_batch`` in a background thread (one job at a
time; result files go to the chosen output folder, default ``outputs``).  Data
lives in the program state folder::

    AI_Bot_State/evaluation/ground_truth/<version>.json   rows + change log
    AI_Bot_State/evaluation/draws/                        bootstrap draws (reused)
    AI_Bot_State/evaluation/results/<time>_<version>/     Excel, SVG, CSV of one run

The calculations are in ``evaluation.py``; it needs numpy, which is imported
only when a page action needs it, so the chat starts without it.
"""

from __future__ import annotations

import json
import logging
import os
import re
import tempfile
import threading
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Callable

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse, HTMLResponse, Response
from pydantic import BaseModel, Field

import rule_files
from workbench_i18n import UIMessage

STATIC = Path(__file__).resolve().parent / "static" / "evaluation.html"
NAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9 _.\-]{0,59}$")
RUN = re.compile(r"^\d{8}-\d{6}(?:-\d+)?_[A-Za-z0-9 _.\-]{1,60}$")

router = APIRouter()
_state_home: Callable[[], Path] = lambda: Path.cwd() / "AI_Bot_State"  # noqa: E731
_farm: Callable[[], tuple[str, str]] | None = None


def configure(state_home: Callable[[], Path], farm: Callable[[], tuple[str, str]] | None = None) -> None:
    """state_home: the program state folder; farm: returns (key, base URL) from the active .env."""
    global _state_home, _farm
    _state_home = state_home
    _farm = farm


def folder(*parts: str) -> Path:
    path = _state_home().joinpath("evaluation", *parts)
    path.mkdir(parents=True, exist_ok=True)
    return path


def engine() -> Any:
    """evaluation.py, or a clear message when numpy is missing."""
    try:
        import evaluation
    except ImportError as exc:
        raise HTTPException(503, msg("error", detail=str(exc))) from exc
    return evaluation


def msg(name: str, /, **params: Any) -> UIMessage:
    """Page message in the reader's language (the app's error handler localises it per request)."""
    return UIMessage("eval_page." + name, **params)


# Messages of evaluation.py / batch_classification.py / rule_files.py stay English (the thesis
# scripts and the command line use them); the page shows the known ones in the reader's language.
_ENGINE_MESSAGES: list[tuple[re.Pattern[str], str, tuple[str, ...]]] = [
    (re.compile(r"Sheet '(.+)' not found\. Available: (.*)"), "sheet_missing", ("sheet", "sheets")),
    (re.compile(r"Column '(.+)' is missing\. Available: (.*)"), "column_missing", ("column", "columns")),
    (re.compile(r"No rows found for processing\."), "no_rows", ()),
    (re.compile(r"Rule file: use (.+) \(got .*\)\."), "rule_suffix", ("suffixes",)),
    (re.compile(r"Rule file has no readable text.*: (.+)"), "rule_no_text", ("file",)),
    (re.compile(r"Prompt file is empty: (.+)"), "rule_empty", ("file",)),
    (re.compile(r"No classes found in the rule file; enter them by hand\."), "no_classes", ()),
    (re.compile(r"The model gave no readable class list: (.*)", re.S), "classes_unreadable", ("detail",)),
    (re.compile(r"--temperature must be between 0 and 2\."), "temperature", ()),
    (re.compile(r"--resume continues one result file; use --runs 1\."), "resume_one_run", ()),
    (re.compile(r"(.+): columns SAP-Nummer/Teamcenter and Ground Truth are needed \((.*)\)"), "gt_columns",
     ("file", "columns")),
]


def engine_message(exc: BaseException) -> UIMessage:
    """A known engine error as a page message; anything else as "Error: <text>"."""
    text = str(exc) or type(exc).__name__
    if isinstance(exc, FileNotFoundError) and re.match(r"(Rule|Prompt) file not found: ", text):
        return msg("field_no_file", field=msg("field.rules"), path=text.split(": ", 1)[1])
    for pattern, key, names in _ENGINE_MESSAGES:
        found = pattern.fullmatch(text.strip())
        if found:  # a Python list in the text ("['A', 'B']") reads as "A, B"
            values = [re.sub(r"^\[(.*)\]$", r"\1", value).replace("'", "") for value in found.groups()]
            return msg(key, **dict(zip(names, values)))
    return msg("error", detail=text)


def now() -> str:
    return datetime.now().isoformat(timespec="seconds")


def check_name(name: str) -> str:
    name = (name or "").strip()
    if not NAME.match(name):
        raise HTTPException(400, msg("version_name"))
    return name


def version_path(name: str) -> Path:
    return folder("ground_truth") / f"{check_name(name)}.json"


def write_atomic(path: Path, data: dict[str, Any]) -> None:
    handle, temp = tempfile.mkstemp(dir=path.parent, prefix=".tmp_", suffix=".json")
    try:
        with os.fdopen(handle, "w", encoding="utf-8") as stream:
            json.dump(data, stream, ensure_ascii=False, indent=1)
        os.replace(temp, path)
    finally:
        if os.path.exists(temp):
            os.unlink(temp)


def read_version(name: str) -> dict[str, Any]:
    path = version_path(name)
    if not path.exists():
        raise HTTPException(404, msg("version_missing", name=name))
    return json.loads(path.read_text(encoding="utf-8"))


def describe(row: dict[str, Any]) -> str:
    if row.get("excluded"):
        return "excluded"
    others = [c for c in row.get("allowed", []) if c != row.get("primary")]
    return (row.get("primary") or "–") + (f" (+ {', '.join(others)})" if others else "")


def version_info(data: dict[str, Any]) -> dict[str, Any]:
    rows = data.get("rows", [])
    active = [r for r in rows if not r.get("excluded") and r.get("primary")]
    return dict(name=data["name"], source=data.get("source", ""), created=data.get("created", ""),
                updated=data.get("updated", ""), rows=len(rows), active=len(active),
                ambiguous=sum(1 for r in active if len(set(r.get("allowed", [])) | {r["primary"]}) > 1),
                excluded=sum(1 for r in rows if r.get("excluded")),
                missing=sum(1 for r in rows if not r.get("excluded") and not r.get("primary")),
                changes=sum(1 for e in data.get("log", []) if e.get("action") == "edit"))


@router.get("/evaluation", response_class=HTMLResponse)
def page() -> str:
    return STATIC.read_text(encoding="utf-8")


@router.get("/api/eval/gt")
def list_versions() -> list[dict[str, Any]]:
    out = []
    for path in sorted(folder("ground_truth").glob("*.json")):
        try:
            out.append(version_info(json.loads(path.read_text(encoding="utf-8"))))
        except (OSError, ValueError, KeyError):
            continue
    return out


@router.get("/api/eval/gt/version")
def get_version(name: str) -> dict[str, Any]:
    data = read_version(name)
    active = version_scheme(data)
    return dict(info=version_info(data), rows=data.get("rows", []), log=data.get("log", []),
                issues=data.get("issues", []), classes=list(active.classes), scheme=engine().scheme_view(active))


def version_scheme(data: dict[str, Any]) -> Any:
    """Class scheme of a GT version: the thesis classes unless the version stores its own."""
    return engine().scheme_from_data(data.get("scheme"))


class ClassesRequest(BaseModel):
    name: str
    abbr: dict[str, str] = {}
    full_names: bool = False
    add: list[str] = []


@router.post("/api/eval/gt/classes")
def save_classes(request: ClassesRequest) -> dict[str, Any]:
    """Abbreviations and matrix labels of a GT version; other class schemes can also gain classes
    (e.g. from the rule file) that the ground truth itself does not use."""
    ev = engine()
    data = read_version(request.name)
    active = version_scheme(data)
    classes = list(active.classes)
    if request.add:
        if active.thesis:
            raise HTTPException(400, msg("thesis_fixed"))
        for name in (str(n).strip() for n in request.add):
            if name and ev._norm(name) not in {ev._norm(c) for c in classes}:
                classes.append(name)
    abbr = {} if active.thesis else {c: str(request.abbr.get(c, dict(active.abbr).get(c, ""))).strip()
                                     for c in classes if str(request.abbr.get(c, dict(active.abbr).get(c, ""))).strip()}
    updated = ev.ClassScheme(tuple(classes), tuple(abbr.items()), request.full_names, active.thesis)
    problems = ev.check_abbreviations(updated)
    if problems:
        raise HTTPException(400, msg("abbreviations", detail="; ".join(problems)))
    data["scheme"] = ev.scheme_data(updated)
    data["updated"] = now()
    write_atomic(version_path(data["name"]), data)
    return ev.scheme_view(updated)


class ImportRequest(BaseModel):
    path: str = Field(min_length=1, max_length=2000)
    name: str = Field(default="", max_length=60)


@router.post("/api/eval/gt/import")
def import_version(request: ImportRequest) -> dict[str, Any]:
    ev = engine()
    source = Path(request.path.strip().strip('"')).expanduser()
    if not source.is_file() or source.suffix.lower() not in (".md", ".xlsx", ".xlsm"):
        raise HTTPException(400, msg("gt_file_type", file=str(source)))
    name = check_name(request.name or ev.gt_name_from_path(source))
    path = version_path(name)
    if path.exists():
        raise HTTPException(409, msg("version_exists", name=name))
    try:
        active = ev.scheme_for_gt_file(source)
        with ev.using(active):
            rows, issues = ev.gt_rows(source)
    except Exception as exc:  # missing columns, unreadable or damaged file
        raise HTTPException(400, engine_message(exc)) from exc
    if not rows:
        raise HTTPException(400, msg("gt_no_rows", file=source.name))
    data = dict(name=name, source=str(source), created=now(), updated=now(), rows=rows, issues=issues,
                log=[dict(time=now(), action="import", key="", before="", after=str(source), note="")])
    if not active.thesis:
        data["scheme"] = ev.scheme_data(active)
    write_atomic(path, data)
    info = version_info(data)
    if info["excluded"]:  # named in the import message only when the file really excludes rows
        info["exclusion_column"] = ev.exclusion_column(source) or ""
    return info


class Change(BaseModel):
    key: str
    primary: str = ""
    allowed: list[str] = []
    excluded: bool = False


class SaveRequest(BaseModel):
    base: str
    name: str
    note: str = Field(default="", max_length=500)
    changes: list[Change] = []


@router.post("/api/eval/gt/save")
def save_version(request: SaveRequest) -> dict[str, Any]:
    data = read_version(request.base)
    name = check_name(request.name)
    if name == data["name"]:  # a saved version never changes: edits go into a new version
        raise HTTPException(409, msg("save_as_new"))
    if version_path(name).exists():
        raise HTTPException(409, msg("version_exists", name=name))
    rows = {row["key"]: row for row in data["rows"]}
    log = list(data.get("log", []))
    class_names = version_scheme(data).classes
    if name != data["name"]:
        log.append(dict(time=now(), action="copy", key="", before=data["name"], after=name, note=request.note))
    for change in request.changes:
        row = rows.get(change.key)
        if row is None:
            raise HTTPException(400, msg("unknown_bg", bg=change.key))
        if change.primary and change.primary not in class_names:
            raise HTTPException(400, msg("unknown_class", name=change.primary))
        if not change.excluded and not change.primary:
            raise HTTPException(400, msg("need_label", bg=change.key))
        allowed = {c for c in change.allowed if c in class_names} | ({change.primary} if change.primary else set())
        updated = dict(row, primary=change.primary, excluded=change.excluded,
                       allowed=[c for c in class_names if c in allowed])
        before, after = describe(row), describe(updated)
        if before != after:
            rows[change.key] = updated
            log.append(dict(time=now(), action="edit", key=change.key, before=before, after=after,
                            note=request.note))
    saved = dict(data, name=name, rows=list(rows.values()), log=log, updated=now())
    if name != data["name"]:
        saved["created"] = now()
    write_atomic(version_path(name), saved)
    return version_info(saved)


class DeleteRequest(BaseModel):
    name: str


@router.post("/api/eval/gt/delete")
def delete_version(request: DeleteRequest) -> dict[str, Any]:
    path = version_path(request.name)
    if not path.exists():
        raise HTTPException(404, msg("version_missing", name=request.name))
    path.unlink()
    return {"deleted": request.name}


class ListRequest(BaseModel):
    path: str


@router.post("/api/eval/gt/list-status")
def gt_in_list(request: ListRequest) -> dict[str, Any]:
    """Does the list to classify (batch form) hold reference labels, and are they imported already?

    Read like an import (first sheet); any problem simply means "nothing to offer"."""
    ev = engine()
    source = Path(request.path.strip().strip('"')).expanduser()
    if not source.is_file() or source.suffix.lower() not in (".xlsx", ".xlsm"):
        return {"available": False}
    try:
        with ev.using(ev.scheme_for_gt_file(source)):
            rows, _ = ev.gt_rows(source)
    except Exception:  # no Ground Truth column, locked, not an Excel file
        return {"available": False}
    labelled = sum(1 for row in rows if row.get("primary"))
    if not labelled:
        return {"available": False}

    def same(other: str) -> bool:
        try:
            return bool(other) and Path(other).expanduser().resolve() == source.resolve()
        except OSError:
            return False
    imported = [info["name"] for info in list_versions() if same(info.get("source", ""))]
    return {"available": True, "path": str(source), "file": source.name, "rows": labelled,
            "imported_as": imported[0] if imported else ""}


@router.get("/api/template.xlsx")
def excel_template(lang: str = "en") -> Response:
    """One Excel template for the list to classify and the reference labels."""
    import excel_template as template
    classes = list(engine().scheme().classes)  # the thesis classes unless another scheme is active
    return Response(template.build(classes, lang),
                    media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    headers={"Content-Disposition": f'attachment; filename="{template.FILE_NAME}"'})


@router.get("/api/eval/gt/export")
def export_version(name: str, format: str = "md") -> FileResponse:
    ev = engine()
    data = read_version(name)
    out = folder("exports")
    if format == "md":
        path = out / f"{data['name']}.md"
        path.write_text(ev.gt_markdown(data["name"], data["rows"], data.get("log", [])), encoding="utf-8")
        media = "text/markdown"
    elif format == "xlsx":
        path = ev.write_gt_excel(out / f"{data['name']}.xlsx", data["name"], data["rows"], data.get("log", []))
        media = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    else:
        raise HTTPException(400, msg("invalid_option"))
    return FileResponse(path, media_type=media, filename=path.name)


class RunRequest(BaseModel):
    gt: str
    results: list[str] = Field(min_length=1, max_length=200)
    group_by: list[str] = ["model", "prompt", "mode"]
    statistic: str = "auto"
    stratify: bool = True
    labels: str = "en"
    matrix: str = "mean"


def prepare(request: RunRequest) -> tuple[Any, Any, list[Path], Any]:
    ev = engine()
    data = read_version(request.gt)
    if not set(request.group_by) <= {"model", "prompt", "mode", "folder"}:
        raise HTTPException(400, msg("invalid_option"))
    if request.statistic not in ("auto", "per-run", "per-bg") or request.labels not in ("en", "de") \
            or request.matrix not in ("mean", "sum", "both", "none"):
        raise HTTPException(400, msg("invalid_option"))
    paths = [Path(p.strip().strip('"')).expanduser() for p in request.results if p.strip()]
    missing = [str(p) for p in paths if not p.exists()]
    if missing:
        raise HTTPException(400, msg("not_found", paths="; ".join(missing)))
    active = version_scheme(data)
    problems = ev.check_abbreviations(active)
    if problems:
        raise HTTPException(400, msg("abbreviations", detail="; ".join(problems)))
    with ev.using(active):
        gt = ev.gt_from_rows(data["name"], data["rows"], data.get("issues", []))
    return ev, gt, paths, active


@router.post("/api/eval/scan")
def scan(request: RunRequest) -> dict[str, Any]:
    ev, gt, paths, active = prepare(request)
    with ev.using(active):
        found = ev.scan_results(gt, paths, request.group_by or ["model"], request.statistic)
        return ev.scan_summary(found)


@router.post("/api/eval/run")
def run(request: RunRequest) -> dict[str, Any]:
    ev, gt, paths, active = prepare(request)
    request.labels = ev.figure_labels(active, request.labels)  # other classes: language of their names
    with ev.using(active):
        return _run(ev, gt, paths, request)


def _run(ev: Any, gt: Any, paths: list[Path], request: RunRequest) -> dict[str, Any]:
    found = ev.scan_results(gt, paths, request.group_by or ["model"], request.statistic)
    if not found.files:
        raise HTTPException(400, msg("no_matching_results"))
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    run_id = f"{stamp}_{gt.name}"
    suffix = 1
    while (folder("results") / run_id).exists():
        suffix += 1
        run_id = f"{stamp}-{suffix}_{gt.name}"
    out = folder("results", run_id)
    evaluation = ev.evaluate(gt, paths, out, request.group_by or ["model"], request.statistic, request.stratify,
                             request.labels, request.matrix, draws_dir=folder("draws"), scan=found)
    result = ev.summary(evaluation, request.labels, total=request.matrix == "sum")
    result["run"] = run_id
    result["folder"] = str(out)
    result["files"] = [dict(kind=kind, name=path.name) for kind, path in evaluation.files.items()
                       if kind != "draws"]
    result["draws"]["path"] = str(evaluation.draws.path or "")
    (out / "summary.json").write_text(json.dumps(result, ensure_ascii=False), encoding="utf-8")
    return result


@router.get("/api/eval/file")
def result_file(run: str, name: str) -> FileResponse:
    if not RUN.match(run) or "/" in name or "\\" in name or name.startswith("."):
        raise HTTPException(400, msg("invalid_file"))
    path = folder("results") / run / name
    if not path.is_file():
        raise HTTPException(404, msg("file_not_found"))
    return FileResponse(path, filename=name)


# -- batch classification ---------------------------------------------------------

BATCH_CONNECTOR: Any = None  # tests replace the Farm connector class here
LOG_LINES = 400


class BatchLog(logging.Handler):
    """Collects the log lines of the batch modules for the page (and the run's log file)."""

    def __init__(self, sink: list[str], path: Path | None = None):
        super().__init__(logging.INFO)
        self.sink = sink
        self.setFormatter(logging.Formatter("%(asctime)s - %(levelname)s - %(message)s", "%H:%M:%S"))
        self.file = path.open("a", encoding="utf-8") if path else None

    def emit(self, record: logging.LogRecord) -> None:
        if Path(record.pathname).stem not in ("batch_classification", "batch_requests",
                                              "llm_connector_with_prompt_caching"):
            return
        line = self.format(record)
        self.sink.append(line)
        del self.sink[:-LOG_LINES]
        if self.file:
            self.file.write(line + "\n")
            self.file.flush()

    def close(self) -> None:
        if self.file:
            self.file.close()
        super().close()


class BatchState:
    def __init__(self) -> None:
        self.lock = threading.Lock()
        self.thread: threading.Thread | None = None
        self.stop = threading.Event()
        self.data: dict[str, Any] = {"status": "idle"}

    def snapshot(self) -> dict[str, Any]:
        with self.lock:
            data = json.loads(json.dumps(self.data, default=str))
        if data.get("started"):
            end = data.get("finished_at") or time.time()
            data["elapsed"] = round(end - data["started"], 1)
        return data

    def update(self, **values: Any) -> None:
        with self.lock:
            self.data.update(values)


BATCH = BatchState()


class BatchRequest(BaseModel):
    mode: str
    input_excel: str
    sheet_name: str = "Experiment_Dataset"
    prompt_file: str
    model: str
    temperature: float = 0.0
    max_output_tokens: int = 10000
    output_dir: str = ""
    max_rows: int | None = None
    max_workers: int = 4
    selection: str = "all"
    retry_rounds: int = 2
    text_input_dir: str = ""
    runs: int = 1
    resume: str = ""
    classes: list[str] = []


class RuleClassesRequest(BaseModel):
    rule_file: str
    model: str = ""
    refresh: bool = False


def _path(value: str, field: str, kind: str = "file") -> Path:
    """field: list, rules, text_dir or result (named in the reader's language)."""
    path = Path((value or "").strip().strip('"')).expanduser()
    label = msg("field." + field)
    if not str(value or "").strip():
        raise HTTPException(400, msg("field_missing", field=label))
    if kind == "file" and not path.is_file():
        raise HTTPException(400, msg("field_no_file", field=label, path=str(path)))
    if kind == "dir" and not path.is_dir():
        raise HTTPException(400, msg("field_no_folder", field=label, path=str(path)))
    return path


def batch_job(request: BatchRequest) -> Any:
    import batch_classification as bc
    if request.mode not in bc.MODES:
        raise HTTPException(400, msg("invalid_option"))
    if request.selection not in bc.SELECTIONS:
        raise HTTPException(400, msg("invalid_option"))
    if not request.model.strip() or not re.fullmatch(r"[A-Za-z0-9._@:/-]{1,120}", request.model.strip()):
        raise HTTPException(400, msg("model_id"))
    if not 1 <= request.runs <= 100 or not 1 <= request.max_workers <= 16 or not 0 <= request.retry_rounds <= 5 \
            or not 1 <= request.max_output_tokens <= 64000 or (request.max_rows is not None and request.max_rows < 1):
        raise HTTPException(400, msg("limits"))
    if _farm is None:
        raise HTTPException(503, msg("farm_unavailable"))
    try:
        key, base_url = _farm()
    except Exception as exc:  # missing key, unreadable .env, invalid endpoint
        raise HTTPException(400, exc if isinstance(exc, UIMessage) else msg("farm_failed", detail=str(exc) or type(exc).__name__)) from exc
    connector = BATCH_CONNECTOR
    if connector is None:
        from batch_requests import BatchConnector as connector
    output_dir = Path(request.output_dir.strip().strip('"')).expanduser() if request.output_dir.strip() \
        else bc.APP_DIR / "outputs"
    job = bc.BatchJob(
        mode=request.mode, input_excel=_path(request.input_excel, "list"),
        prompt_file=_path(request.prompt_file, "rules"), model=request.model.strip(),
        classes=rule_files.clean_classes(request.classes) or None,
        sheet_name=request.sheet_name.strip() or bc.DEFAULT_SHEET, temperature=request.temperature,
        max_output_tokens=request.max_output_tokens, output_dir=output_dir, max_rows=request.max_rows,
        max_workers=request.max_workers, selection=request.selection, retry_rounds=request.retry_rounds,
        text_input_dir=_path(request.text_input_dir, "text_dir", "dir") if request.mode == "text" else None,
        runs=request.runs, resume=_path(request.resume, "result") if request.resume.strip() else None,
        api_key=key, connector_factory=lambda model, api_key, session_id=None: connector(
            model, api_key, session_id=session_id, base_url=base_url))
    try:
        job.validate()
        rules = rule_files.read_rule_text(job.prompt_file)
        if not rule_files.has_answer_format(rules) and not job.classes:
            raise HTTPException(400, msg("no_answer_format"))
        bc.select_rows(bc.load_dataset(job.input_excel, job.sheet_name), job.selection, job.max_rows)
    except (ValueError, OSError, KeyError) as exc:
        raise HTTPException(400, engine_message(exc)) from exc
    return job


def _run_batch(job: Any) -> None:
    import batch_classification as bc
    lines: list[str] = []
    job.output_dir.mkdir(parents=True, exist_ok=True)
    (job.output_dir / "logs").mkdir(exist_ok=True)
    handler = BatchLog(lines, job.output_dir / "logs" / f"prompt_dev_{datetime.now():%Y%m%d_%H%M%S}.log")
    root = logging.getLogger()
    old_level = root.level
    root.addHandler(handler)
    if root.level > logging.INFO or root.level == logging.NOTSET:
        root.setLevel(logging.INFO)
    BATCH.update(log=lines)
    missing: list[dict[str, Any]] = []

    def progress(run: int, done: int, total: int) -> None:
        BATCH.update(run=run, done=done, total=total)

    def on_missing(run: int, path: Path, rows: list[dict[str, Any]]) -> None:
        missing.extend(dict(run=run, file=path.name, sap=bc.clean_cell_text(row.get("SAP-Nummer")),
                            teamcenter=bc.clean_cell_text(row.get("Teamcenter")),
                            folder=bc.clean_cell_text(row.get("Data_Folder_Path")),
                            status=bc.clean_cell_text(row.get("Processing_Status")))
                       for row in rows)
        BATCH.update(missing=list(missing))

    try:
        paths = bc.run_batch(job, progress=progress, stop=BATCH.stop, on_missing=on_missing)
        BATCH.update(status="stopped" if BATCH.stop.is_set() else "done", files=[str(p) for p in paths],
                     file_status=[_file_status(p, job.classes) for p in paths])
    except Exception as exc:  # shown on the page; details in the log
        logging.getLogger(bc.__name__).exception("Batch classification failed")
        BATCH.update(status="error", error=f"{type(exc).__name__}: {exc}")
    finally:
        BATCH.update(finished_at=time.time(), log=list(lines))
        root.removeHandler(handler)
        root.setLevel(old_level)
        handler.close()


def _file_status(path: Path, classes: list[str] | None = None) -> dict[str, Any]:
    """Completeness of one result file for the page; an unreadable file is reported, not raised.

    With the locked class list: answers outside it are counted (label -> rows); the file stays as it is."""
    import batch_classification as bc
    try:
        status = bc.result_file_status(path)
        if classes:
            allowed = {rule_files.class_key(name) for name in [*classes, rule_files.NO_CLASS_FALLBACK]}
            outside: dict[str, int] = {}
            for row in bc.load_dataset(path, "Sheet1").rows:
                label = bc.clean_cell_text(row.get("Predicted_Label"))
                if label and rule_files.class_key(label) not in allowed:
                    outside[label] = outside.get(label, 0) + 1
            status["outside"] = outside
        return status
    except Exception as exc:  # locked by Excel, deleted, not a result file
        return {"path": str(path), "name": path.name, "rows": 0, "missing": 0, "unanswerable": 0, "model": "",
                "error": f"{type(exc).__name__}: {exc}"}


class ResultFileRequest(BaseModel):
    path: str


@router.post("/api/batch/result-status")
def batch_result_status(request: ResultFileRequest) -> dict[str, Any]:
    """Rows still without an answer in an earlier result file (chosen by hand)."""
    path = _path(request.path, "result")
    status = _file_status(path)
    if status.get("error"):
        raise HTTPException(400, msg("not_result_file", file=path.name))
    return status


def _rule_text(value: str) -> tuple[Path, str]:
    path = _path(value, "rules")
    try:
        return path, rule_files.read_rule_text(path)
    except (ValueError, OSError) as exc:
        raise HTTPException(400, engine_message(exc)) from exc


def _rule_info(text: str) -> dict[str, Any]:
    tokens = rule_files.estimated_tokens(text)
    return {"has_format": rule_files.has_answer_format(text), "tokens": tokens, "chars": len(text),
            "long": tokens > rule_files.LONG_RULES_TOKENS}


@router.post("/api/batch/rules")
def rule_file_info(request: RuleClassesRequest) -> dict[str, Any]:
    """What the page shows after choosing a rule file: format found, size, classes already known."""
    _path_value, text = _rule_text(request.rule_file)
    cache = _state_home() / "rule_classes" / f"{rule_files.content_key(text)}.json"
    known: dict[str, Any] = {}
    if cache.is_file():
        try:
            known = {**json.loads(cache.read_text(encoding="utf-8")), "cached": True}
        except (OSError, ValueError):
            known = {}
    locked = _locked_path(text)
    if locked.is_file():
        try:
            known["locked_classes"] = rule_files.clean_classes(json.loads(locked.read_text(encoding="utf-8")).get("classes"))
        except (OSError, ValueError, AttributeError):
            pass
    return {**_rule_info(text), **known}


def _locked_path(text: str) -> Path:
    """The class list the user locked for this rule text (same content = same file, also after a restart)."""
    return _state_home() / "rule_classes" / f"{rule_files.content_key(text)}.locked.json"


class RuleLockRequest(BaseModel):
    rule_file: str
    classes: list[str] = []
    locked: bool = True


@router.post("/api/batch/rules/lock")
def rule_file_lock(request: RuleLockRequest) -> dict[str, Any]:
    """Lock (store) or unlock (forget) the class list of one rule text."""
    _path_value, text = _rule_text(request.rule_file)
    path = _locked_path(text)
    classes = rule_files.clean_classes(request.classes)
    if request.locked:
        if not classes:
            raise HTTPException(400, msg("classes_empty"))
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({"classes": classes}, ensure_ascii=False, indent=2), encoding="utf-8")
    elif path.is_file():
        path.unlink()
    return {"locked": request.locked, "classes": classes}


@router.post("/api/batch/rules/classes")
def rule_file_classes(request: RuleClassesRequest) -> dict[str, Any]:
    """Classes the rule file defines: one model request per file content (then cached)."""
    _path_value, text = _rule_text(request.rule_file)
    model = request.model.strip()
    if not model or not re.fullmatch(r"[A-Za-z0-9._@:/=-]{1,160}", model):
        raise HTTPException(400, msg("model_id"))
    if _farm is None:
        raise HTTPException(503, msg("farm_unavailable"))
    try:
        key, base_url = _farm()
    except Exception as exc:
        raise HTTPException(400, exc if isinstance(exc, UIMessage) else msg("farm_failed", detail=str(exc) or type(exc).__name__)) from exc
    connector = BATCH_CONNECTOR
    if connector is None:
        from batch_requests import BatchConnector as connector

    def ask(system: str, question: str) -> str:
        llm = connector(model, key, base_url=base_url)
        return llm.ask_about_files(file_paths=[], question=question, system_prompt=system,
                                   generation_config={"temperature": 0.0, "maxOutputTokens": 4000})

    try:
        found = rule_files.detect_classes(text, ask, _state_home() / "rule_classes", refresh=request.refresh)
    except ValueError as exc:
        raise HTTPException(400, engine_message(exc)) from exc
    return {**_rule_info(text), **found}


@router.post("/api/batch/start")
def batch_start(request: BatchRequest) -> dict[str, Any]:
    with BATCH.lock:
        if BATCH.thread is not None and BATCH.thread.is_alive():
            raise HTTPException(409, msg("batch_running"))
    job = batch_job(request)
    with BATCH.lock:
        if BATCH.thread is not None and BATCH.thread.is_alive():
            raise HTTPException(409, msg("batch_running"))
        BATCH.stop.clear()
        BATCH.data = dict(status="running", started=time.time(), run=1, runs=job.runs, done=0, total=0,
                          model=job.model, mode=job.mode, output_dir=str(job.output_dir), files=[], missing=[],
                          file_status=[], log=[], error="",
                          # settings of this job: "Re-run missing rows" sends exactly these again
                          request=request.model_dump(exclude={"resume"}))
        BATCH.thread = threading.Thread(target=_run_batch, args=(job,), name="batch-classification", daemon=True)
        BATCH.thread.start()
    return BATCH.snapshot()


@router.get("/api/batch/status")
def batch_status() -> dict[str, Any]:
    return BATCH.snapshot()


@router.post("/api/batch/stop")
def batch_stop() -> dict[str, Any]:
    with BATCH.lock:
        running = BATCH.thread is not None and BATCH.thread.is_alive()
        if running:
            BATCH.stop.set()
            BATCH.data["status"] = "stopping"
    return BATCH.snapshot()
