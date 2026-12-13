"""Evaluation page of the Workbench: ground-truth versions and evaluation runs.

Served at ``/evaluation`` (``static/evaluation.html``).  Data lives in the
program state folder::

    AI_Bot_State/evaluation/ground_truth/<version>.json   rows + change log
    AI_Bot_State/evaluation/draws/                        bootstrap draws (reused)
    AI_Bot_State/evaluation/results/<time>_<version>/     Excel, SVG, CSV of one run

The calculations are in ``evaluation.py``; it needs numpy, which is imported
only when a page action needs it, so the chat starts without it.
"""

from __future__ import annotations

import json
import os
import re
import tempfile
from datetime import datetime
from pathlib import Path
from typing import Any, Callable

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse, HTMLResponse
from pydantic import BaseModel, Field

STATIC = Path(__file__).resolve().parent / "static" / "evaluation.html"
NAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9 _.\-]{0,59}$")
RUN = re.compile(r"^\d{8}-\d{6}(?:-\d+)?_[A-Za-z0-9 _.\-]{1,60}$")
CLASS_NAMES = ("Lineareinheit", "Rotationseinheit", "Greifer", "Multi-Achs-System (Gantry)", "Roboter",
               "Kombinierte Einheit", "Keine der verfügbaren Klassen")

router = APIRouter()
_state_home: Callable[[], Path] = lambda: Path.cwd() / "AI_Bot_State"  # noqa: E731


def configure(state_home: Callable[[], Path]) -> None:
    global _state_home
    _state_home = state_home


def folder(*parts: str) -> Path:
    path = _state_home().joinpath("evaluation", *parts)
    path.mkdir(parents=True, exist_ok=True)
    return path


def engine() -> Any:
    """evaluation.py, or a clear message when numpy is missing."""
    try:
        import evaluation
    except ImportError as exc:
        raise HTTPException(503, str(exc)) from exc
    return evaluation


def now() -> str:
    return datetime.now().isoformat(timespec="seconds")


def check_name(name: str) -> str:
    name = (name or "").strip()
    if not NAME.match(name):
        raise HTTPException(400, "Version name: 1-60 letters, digits, space, _ . - (first a letter or digit).")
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
        raise HTTPException(404, f"Ground-truth version not found: {name}")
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
    return dict(info=version_info(data), rows=data.get("rows", []), log=data.get("log", []),
                issues=data.get("issues", []), classes=list(CLASS_NAMES))


class ImportRequest(BaseModel):
    path: str = Field(min_length=1, max_length=2000)
    name: str = Field(default="", max_length=60)


@router.post("/api/eval/gt/import")
def import_version(request: ImportRequest) -> dict[str, Any]:
    ev = engine()
    source = Path(request.path.strip().strip('"')).expanduser()
    if not source.is_file() or source.suffix.lower() not in (".md", ".xlsx", ".xlsm"):
        raise HTTPException(400, f"Choose a .md or .xlsx ground-truth file: {source}")
    name = check_name(request.name or ev.gt_name_from_path(source))
    path = version_path(name)
    if path.exists():
        raise HTTPException(409, f"Version {name} exists already; choose another name.")
    try:
        rows, issues = ev.gt_rows(source)
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    if not rows:
        raise HTTPException(400, f"No ground-truth rows found in {source.name}.")
    data = dict(name=name, source=str(source), created=now(), updated=now(), rows=rows, issues=issues,
                log=[dict(time=now(), action="import", key="", before="", after=str(source), note="")])
    write_atomic(path, data)
    return version_info(data)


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
    if name != data["name"] and version_path(name).exists():
        raise HTTPException(409, f"Version {name} exists already; choose another name.")
    rows = {row["key"]: row for row in data["rows"]}
    log = list(data.get("log", []))
    if name != data["name"]:
        log.append(dict(time=now(), action="copy", key="", before=data["name"], after=name, note=request.note))
    for change in request.changes:
        row = rows.get(change.key)
        if row is None:
            raise HTTPException(400, f"Unknown Baugruppe: {change.key}")
        if change.primary and change.primary not in CLASS_NAMES:
            raise HTTPException(400, f"Unknown class: {change.primary}")
        if not change.excluded and not change.primary:
            raise HTTPException(400, f"{change.key}: choose a ground-truth class or exclude the Baugruppe.")
        allowed = {c for c in change.allowed if c in CLASS_NAMES} | ({change.primary} if change.primary else set())
        updated = dict(row, primary=change.primary, excluded=change.excluded,
                       allowed=[c for c in CLASS_NAMES if c in allowed])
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
        raise HTTPException(404, f"Ground-truth version not found: {request.name}")
    path.unlink()
    return {"deleted": request.name}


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
        raise HTTPException(400, "format: md or xlsx")
    return FileResponse(path, media_type=media, filename=path.name)


class RunRequest(BaseModel):
    gt: str
    results: list[str] = Field(min_length=1, max_length=200)
    group_by: list[str] = ["model", "prompt", "mode"]
    statistic: str = "auto"
    stratify: bool = True
    labels: str = "en"
    matrix: str = "mean"


def prepare(request: RunRequest) -> tuple[Any, Any, list[Path]]:
    ev = engine()
    data = read_version(request.gt)
    if not set(request.group_by) <= {"model", "prompt", "mode", "folder"}:
        raise HTTPException(400, "group_by: model, prompt, mode, folder")
    if request.statistic not in ("auto", "per-run", "per-bg") or request.labels not in ("en", "de") \
            or request.matrix not in ("mean", "sum", "both", "none"):
        raise HTTPException(400, "Invalid option.")
    paths = [Path(p.strip().strip('"')).expanduser() for p in request.results if p.strip()]
    missing = [str(p) for p in paths if not p.exists()]
    if missing:
        raise HTTPException(400, "Not found: " + "; ".join(missing))
    gt = ev.gt_from_rows(data["name"], data["rows"], data.get("issues", []))
    return ev, gt, paths


@router.post("/api/eval/scan")
def scan(request: RunRequest) -> dict[str, Any]:
    ev, gt, paths = prepare(request)
    found = ev.scan_results(gt, paths, request.group_by or ["model"], request.statistic)
    return ev.scan_summary(found)


@router.post("/api/eval/run")
def run(request: RunRequest) -> dict[str, Any]:
    ev, gt, paths = prepare(request)
    found = ev.scan_results(gt, paths, request.group_by or ["model"], request.statistic)
    if not found.files:
        raise HTTPException(400, "No result files with Baugruppen of this ground truth found.")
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
        raise HTTPException(400, "Invalid file.")
    path = folder("results") / run / name
    if not path.is_file():
        raise HTTPException(404, "File not found.")
    return FileResponse(path, filename=name)
