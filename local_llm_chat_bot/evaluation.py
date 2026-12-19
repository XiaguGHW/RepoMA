"""Evaluation of batch classification results against a ground-truth version.

Ports the thesis evaluation (``scripts/17_pdf_metrics/evaluate_r1.py`` and
``bootstrap_common.py``) and gives the same numbers for the same input
(``tests/test_evaluation_parity.py``).  Generalised as agreed (see
``docs/batch_classification_spec.md``, "Evaluation"):

* any number of Baugruppen and runs (1 or N); no fixed 115/70 datasets;
* runs are grouped by Run_Model + Prompt_Config + input mode (``--group-by``);
* a *batch* is a set of result files with the same Baugruppen (runs of one
  batch).  Several batches are combined: one overall result plus one result
  per batch, all from the same stratified bootstrap draws (each draw resamples
  within every batch);
* statistic "per run" (accuracy per run, mean over runs; as in the thesis)
  when every batch has the same number of runs, otherwise "per BG" (share of
  correct runs per Baugruppe, mean over Baugruppen);
* all groups share one set of draws, saved per ground-truth version and
  Baugruppen set (``Bootstrap_Ziehungen_<GT>_<n>BG_<hash>.csv``);
* outputs: Excel (overview, values, runs, stability, checks, confusion
  matrices), an SVG figure in the supervisor's style and the bootstrap values
  (CSV); class abbreviations German (LE ... SO) or English (MAS ... NC).

Rules kept from the thesis: empty prediction -> left out of that run;
unrecognised prediction -> wrong; duplicate Baugruppe -> first row; ambiguous
= at least one further allowed label; Macro-P/R/F1 on unambiguous Baugruppen;
BCa interval (B = 2000, seed 42, jackknife acceleration) and percentile
interval.

Command line::

    python evaluation.py --gt thesis/R1.md --results outputs --out evaluation_R1
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import re
import sys
import unicodedata
import warnings
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass, field
from pathlib import Path
from statistics import NormalDist
from typing import Any, Iterable, Iterator, Sequence

try:
    import numpy as np
except ImportError as exc:  # numpy is not part of a plain Python installation
    _HINT = ("The evaluation needs the Python package numpy (listed in requirements.txt). Install it into this "
             f'Python environment:\n  "{sys.executable}" -m pip install numpy')
    if __name__ == "__main__":
        sys.exit(_HINT)
    raise ImportError(_HINT) from exc

B, SEED = 2000, 42
TOL = 1e-10
_NORMAL = NormalDist()

GANTRY = "Multi-Achs-System (Gantry)"
COMBINED = "Kombinierte Einheit"
NONE_CLASS = "Keine der verfügbaren Klassen"
CLASSES = ("Lineareinheit", "Rotationseinheit", "Greifer", GANTRY, "Roboter", COMBINED, NONE_CLASS)
INVALID = "UNGÜLTIG:"
SUBSETS = ("all", "unambiguous", "ambiguous")

ABBREVIATIONS: dict[str, dict[str, Any]] = {
    "de": {"order": CLASSES,
           "abbr": {"Lineareinheit": "LE", "Rotationseinheit": "RE", "Greifer": "GR", GANTRY: "MA",
                    "Roboter": "RO", COMBINED: "KE", NONE_CLASS: "SO"}},
    "en": {"order": (GANTRY, "Rotationseinheit", "Roboter", "Greifer", "Lineareinheit", COMBINED, NONE_CLASS),
           "abbr": {GANTRY: "MAS", "Rotationseinheit": "RU", "Roboter": "RO", "Greifer": "GR",
                    "Lineareinheit": "LU", COMBINED: "CU", NONE_CLASS: "NC"}},
}

TEXT = {
    "en": {
        "overview": "Overview", "values": "Values", "runs": "Runs", "stability": "Stability", "checks": "Checks",
        "all": "All Baugruppen", "unambiguous": "Unambiguous", "ambiguous": "Ambiguous",
        "group": "Group", "scope": "Scope", "overall": "all batches", "batch": "batch", "n_runs": "Runs",
        "statistic": "Statistic", "per_run": "per run", "per_bg": "per BG", "mean": "Mean", "sd": "SD (pp)",
        "ci": "95% CI (BCa)", "macro": "Unambiguous: macro values", "precision": "Precision", "recall": "Recall",
        "f1": "F1", "n_bg": "n BG", "file": "File", "rows": "Rows", "valid": "Valid", "empty": "Empty",
        "invalid": "Not recognised", "bg": "Baugruppe", "name": "Name", "allowed": "Allowed labels",
        "correct_runs": "Correct runs", "predictions": "Predictions", "type": "Type", "detail": "Detail",
        "folder": "Data_Folder_Path", "status": "Processing_Status", "reference": "Reference / prediction",
        "missing": "missing", "not_valid": "invalid", "correct": "correct", "accuracy": "Accuracy",
        "unamb_rows": "UNAMBIGUOUS", "amb_rows": "AMBIGUOUS", "acc_line": "Allowed accuracy",
        "legend_ok": "correct", "legend_wrong": "misclassified (dark: ≥ 1)",
        "mean_runs": "mean of {r} runs, n = {n}", "sum_runs": "sum over {r} runs, n = {n}",
        "per_bg_runs": "each BG split over its runs, n = {n}", "one_run": "1 run, n = {n}",
        "note_mean": "Values are mean counts per run (each Baugruppe counts 1, split over its predictions).",
        "note_sum": "Values are counts summed over all runs.",
    },
    "de": {
        "overview": "Übersicht", "values": "Werte", "runs": "Läufe", "stability": "Stabilität", "checks": "Prüfungen",
        "all": "Alle Baugruppen", "unambiguous": "Eindeutig", "ambiguous": "Mehrdeutig",
        "group": "Gruppe", "scope": "Umfang", "overall": "alle Batches", "batch": "Batch", "n_runs": "Läufe",
        "statistic": "Statistik", "per_run": "je Lauf", "per_bg": "je BG", "mean": "Mittelwert", "sd": "SD (pp)",
        "ci": "95%-KI (BCa)", "macro": "Eindeutig: Macro-Werte", "precision": "Precision", "recall": "Recall",
        "f1": "F1", "n_bg": "n BG", "file": "Datei", "rows": "Zeilen", "valid": "Gültig", "empty": "Leer",
        "invalid": "Nicht erkannt", "bg": "Baugruppe", "name": "Benennung", "allowed": "Zulässige Labels",
        "correct_runs": "Korrekte Läufe", "predictions": "Vorhersagen", "type": "Typ", "detail": "Detail",
        "folder": "Data_Folder_Path", "status": "Processing_Status", "reference": "Referenz ↓ / Vorhersage →",
        "missing": "fehlt", "not_valid": "ungültig", "correct": "korrekt", "accuracy": "Accuracy",
        "unamb_rows": "EINDEUTIG", "amb_rows": "MEHRDEUTIG", "acc_line": "Allowed-Label-Set Accuracy",
        "legend_ok": "korrekt", "legend_wrong": "falsch klassifiziert (dunkel: ≥ 1)",
        "mean_runs": "Mittel aus {r} Läufen, n = {n}", "sum_runs": "Summe über {r} Läufe, n = {n}",
        "per_bg_runs": "jede BG auf ihre Läufe verteilt, n = {n}", "one_run": "1 Lauf, n = {n}",
        "note_mean": "Werte = mittlere Anzahl je Lauf (jede Baugruppe zählt 1, verteilt auf ihre Vorhersagen).",
        "note_sum": "Werte = Anzahl, summiert über alle Läufe.",
    },
}


# -- class names --------------------------------------------------------------

_SYNONYMS = {
    "gantry": GANTRY, "umsetzeinheit": COMBINED, "keine der verfgbaren klassen": NONE_CLASS,
    "multi-achs-system": GANTRY, "multi-achs system": GANTRY, "multi-achs-system gantry": GANTRY,
    "multi-axis system (gantry)": GANTRY, "multi-axis system": GANTRY, "portal": GANTRY,
    "kombinierte einheit (umsetzeinheit)": COMBINED, "umsetzeinheit (kombinierte einheit)": COMBINED,
    "combined unit": COMBINED, "rotary unit": "Rotationseinheit", "robot": "Roboter", "gripper": "Greifer",
    "linear unit": "Lineareinheit", "none of the available classes": NONE_CLASS,
}


def _norm(text: Any) -> str:
    value = unicodedata.normalize("NFC", str(text)).replace(" ", " ")
    return re.sub(r"\s+", " ", value).strip().lower()


def _collapse(text: str) -> str:
    return re.sub(r"[^a-z]", "", text)


_LOOKUP = {_norm(name): name for name in CLASSES}
_LOOKUP.update({_norm(key): value for key, value in _SYNONYMS.items()})
_COLLAPSED = {_collapse(key): value for key, value in _LOOKUP.items()}


# -- class schemes ----------------------------------------------------------------
# The thesis classes (above, with synonyms and the two abbreviation tables) are one
# scheme; a ground truth with other class names brings its own (stored with the GT
# version).  The active scheme is set per evaluation with ``using()``.

FULL_NAME_LIMIT = 12  # longer names get an abbreviation by default


@dataclass(frozen=True)
class ClassScheme:
    classes: tuple[str, ...]
    abbr: tuple[tuple[str, str], ...] = ()  # class -> abbreviation; thesis: overrides of its tables
    full_names: bool = False  # matrices show class names instead of abbreviations
    thesis: bool = False

    def table(self, labels: str = "de") -> dict[str, Any]:
        """Order and labels of the matrix columns for the language ``labels``."""
        if self.thesis:
            base = ABBREVIATIONS["de" if labels == "de" else "en"]
            order, abbr = base["order"], {**base["abbr"], **dict(self.abbr)}
        else:
            order, abbr = self.classes, {**auto_abbr(self.classes), **dict(self.abbr)}
        if self.full_names:
            abbr = {c: c for c in order}
        return {"order": order, "abbr": abbr}

    def lookups(self) -> tuple[dict[str, str], dict[str, str]]:
        if self.thesis:
            return _LOOKUP, _COLLAPSED
        lookup = {_norm(name): name for name in self.classes}
        return lookup, {_collapse(key): value for key, value in lookup.items() if _collapse(key)}


THESIS_SCHEME = ClassScheme(CLASSES, thesis=True)
_SCHEME: ContextVar[ClassScheme] = ContextVar("class_scheme", default=THESIS_SCHEME)


def scheme() -> ClassScheme:
    return _SCHEME.get()


@contextmanager
def using(active: ClassScheme | None) -> Iterator[ClassScheme]:
    """Evaluate with this class scheme (None: the thesis classes)."""
    token = _SCHEME.set(active or THESIS_SCHEME)
    try:
        yield _SCHEME.get()
    finally:
        _SCHEME.reset(token)


def auto_abbr(classes: Sequence[str]) -> dict[str, str]:
    """Short labels for a matrix: initials of several words (Multi-Achs-System -> MAS), else the
    first two letters.  When every name has at most FULL_NAME_LIMIT characters, the names stay.  Unique."""
    out: dict[str, str] = {}
    used: set[str] = set()
    keep = all(len(name) <= FULL_NAME_LIMIT for name in classes)
    for name in classes:
        clean = re.sub(r"\(.*?\)", " ", name).strip() or name
        if keep:
            label = name
        else:
            words = [w for w in re.split(r"[^0-9A-Za-zÄÖÜäöüß]+", clean) if w]
            label = "".join(w[0] for w in words).upper() if len(words) > 1 else (words[0][:2] if words else name[:2]).upper()
        candidate, number = label, 2
        while candidate.casefold() in used:
            candidate, number = f"{label}{number}", number + 1
        used.add(candidate.casefold())
        out[name] = candidate
    return out


GERMAN_HINTS = re.compile(r"[äöüß]|\b(und|mit|ohne|der|die|das|keine|für)\b|"
                          r"(achse|teller|einheit|antrieb|greifer|klasse|sonstig|zylinder|spindel|halter|platte|"
                          r"schlitten|förder|vorrichtung|baugruppe)", re.I)


def figure_language(active: ClassScheme) -> str:
    """Language of the figure texts for a scheme of its own: German when the class names are German,
    else English (the thesis classes keep the choice on the page)."""
    hits = sum(1 for name in active.classes if GERMAN_HINTS.search(name))
    return "de" if hits * 2 >= len(active.classes) and hits else "en"


def figure_labels(active: ClassScheme, requested: str) -> str:
    return requested if active.thesis else figure_language(active)


def scheme_from_data(data: dict[str, Any] | None) -> ClassScheme:
    """Scheme stored with a GT version: {"classes", "abbr", "full_names", "thesis"}; missing = thesis."""
    if not data:
        return THESIS_SCHEME
    thesis = bool(data.get("thesis")) or not data.get("classes")
    classes = CLASSES if thesis else tuple(str(c) for c in data["classes"])
    abbr = tuple((str(k), str(v)) for k, v in (data.get("abbr") or {}).items() if k in classes and str(v).strip())
    return ClassScheme(classes, abbr, bool(data.get("full_names")), thesis)


def scheme_data(active: ClassScheme) -> dict[str, Any]:
    return {"thesis": active.thesis, "classes": [] if active.thesis else list(active.classes),
            "abbr": dict(active.abbr), "full_names": active.full_names}


def scheme_view(active: ClassScheme) -> dict[str, Any]:
    """For the page: classes with the abbreviation per language."""
    de, en = active.table("de"), active.table("en")
    plain = ClassScheme(active.classes, active.abbr, False, active.thesis)
    return {"thesis": active.thesis, "full_names": active.full_names, "language": figure_language(active),
            "order": {"de": list(de["order"]), "en": list(en["order"])},
            "classes": [{"name": c, "abbr_de": plain.table("de")["abbr"][c], "abbr_en": plain.table("en")["abbr"][c]}
                        for c in active.classes]}


def check_abbreviations(active: ClassScheme) -> list[str]:
    """Problems that keep a matrix from being readable: empty or repeated labels."""
    if active.full_names:
        return []
    problems = []
    for labels in ("de", "en") if active.thesis else ("de",):
        table = active.table(labels)
        seen: dict[str, str] = {}
        for c in table["order"]:
            label = str(table["abbr"].get(c, "")).strip()
            if not label:
                problems.append(f"{c}: abbreviation missing")
            elif label.casefold() in seen:
                problems.append(f"{c}: abbreviation {label} also used for {seen[label.casefold()]}")
            else:
                seen[label.casefold()] = c
    return problems


def gt_raw_labels(path: Path | str) -> list[str]:
    """Class names written in a GT file (Ground Truth and further allowed labels), in order of appearance."""
    rows = _table_rows(Path(path))
    columns = list(rows[0]) if rows else []
    gt_col = find_col(columns, exact="Ground Truth")
    alt_col = find_col(columns, contains=["weitere"])
    out: list[str] = []
    for row in rows:
        values = [row.get(gt_col)] if gt_col else []
        values += re.split(r"[,;\n|]", str(row.get(alt_col) or "")) if alt_col else []
        for value in values:
            if is_empty(value):
                continue
            text = re.sub(r"^\[[A-Ga-g]\]\s*", "", str(value).strip()).strip()
            if text and _norm(text) not in {_norm(x) for x in out}:
                out.append(text)
    return out


def scheme_for_gt_file(path: Path | str) -> ClassScheme:
    """Thesis classes when every GT label is one of them (or a synonym); else the file's own classes."""
    labels = gt_raw_labels(path)
    with using(THESIS_SCHEME):
        if all(is_valid(canon(label)) for label in labels):
            return THESIS_SCHEME
    return ClassScheme(tuple(labels))


def is_empty(value: Any) -> bool:
    if value is None:
        return True
    if isinstance(value, float) and value != value:
        return True
    text = str(value).strip()
    return text == "" or text.lower() in {"nan", "none", "—", "-"}


def canon(value: Any) -> str | None:
    """Canonical class name; None when empty; "UNGÜLTIG:<text>" when not recognised."""
    if is_empty(value):
        return None
    text = re.sub(r"^\[[A-Ga-g]\]\s*", "", str(value).strip())
    norm = _norm(text)
    active = scheme()
    lookup, collapsed_lookup = active.lookups()
    if norm in lookup:
        return lookup[norm]
    if active.thesis and norm.startswith("keine der"):
        return NONE_CLASS
    collapsed = _collapse(norm)
    if collapsed and collapsed in collapsed_lookup:
        return collapsed_lookup[collapsed]
    if active.thesis and collapsed.startswith("keineder"):
        return NONE_CLASS
    return INVALID + text


def is_valid(prediction: str | None) -> bool:
    return prediction is not None and not prediction.startswith(INVALID)


# -- ground truth -------------------------------------------------------------

def find_col(columns: Sequence[str], exact: str | None = None, contains: Sequence[str] = ()) -> str | None:
    if exact:
        for name in columns:
            if str(name).strip().lower() == exact.lower():
                return name
    if contains:
        for name in columns:
            if all(part.lower() in str(name).lower() for part in contains):
                return name
    return None


def clean_sap(value: Any) -> str:
    text = re.sub(r"\s+", "", str(value))
    if re.fullmatch(r"\d+\.0+", text):
        text = text.split(".")[0]
    return text


@dataclass
class GroundTruth:
    name: str
    labels: dict[str, tuple[str, frozenset[str]]] = field(default_factory=dict)
    excluded: set[str] = field(default_factory=set)
    issues: list[str] = field(default_factory=list)
    _stripped: dict[str, str] = field(default_factory=dict)
    _teamcenter: dict[str, str] = field(default_factory=dict)

    def add(self, key: str, primary: str, allowed: frozenset[str], teamcenter: str = "") -> None:
        self.labels[key] = (primary, allowed)
        if not key.startswith("TC:"):
            self._stripped[key.lstrip("0")] = key
        if teamcenter:
            self._teamcenter["TC:" + teamcenter] = key

    def match(self, sap: Any, teamcenter: Any = None) -> str | None:
        """Ground-truth key: SAP number (leading zeros, Excel ".0", spaces), else Teamcenter."""
        if not is_empty(sap):
            text = clean_sap(sap)
            if text in self.labels or text in self.excluded:
                return text
            if text.lstrip("0") in self._stripped:
                return self._stripped[text.lstrip("0")]
        if teamcenter is not None and not is_empty(teamcenter):
            key = "TC:" + str(teamcenter).strip()
            if key in self.labels or key in self.excluded:
                return key
            if key in self._teamcenter:
                return self._teamcenter[key]
        return None

    def ambiguous(self, key: str) -> bool:
        return len(self.labels[key][1]) > 1

    def correct(self, key: str, prediction: str | None) -> bool:
        return is_valid(prediction) and prediction in self.labels[key][1]


def _table_rows(path: Path) -> list[dict[str, Any]]:
    if path.suffix.lower() == ".md":
        rows, head = [], None
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line.startswith("|") or set(line.replace("|", "").strip()) <= set("-: "):
                continue
            cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
            if head is None and any("SAP" in cell for cell in cells):
                head = cells
                continue
            if head and len(cells) >= len(head) - 1:
                rows.append(dict(zip(head, cells + [""] * (len(head) - len(cells)))))
        return rows
    from openpyxl import load_workbook
    book = load_workbook(path, read_only=True, data_only=True)
    try:
        values = list(book.worksheets[0].iter_rows(values_only=True))
    finally:
        book.close()
    if not values:
        return []
    head = [str(cell).strip() if cell is not None else "" for cell in values[0]]
    return [{name: cell for name, cell in zip(head, row) if name} for row in values[1:]
            if row and any(not is_empty(cell) for cell in row)]


def gt_name_from_path(path: Path | str) -> str:
    found = re.match(r"(R\d+)", Path(path).stem, re.I)
    return found.group(1).upper() if found else Path(path).stem


def _exclusion_col(columns: list[str]) -> str | None:
    """Column whose "yes" leaves a row out of the evaluation (thesis: prompt_engineering)."""
    return find_col(columns, contains=["prompt"]) or find_col(columns, contains=["konfig"])


def exclusion_column(path: Path | str) -> str | None:
    """Name of the exclusion column of a ground-truth file, or None when it has none."""
    rows = _table_rows(Path(path))
    return _exclusion_col(list(rows[0])) if rows else None


def gt_rows(path: Path | str) -> tuple[list[dict[str, Any]], list[str]]:
    """Rows of a ground-truth file (R1.md or Excel) for evaluation and the editor.

    Each row: key, sap, teamcenter, name, register, primary (canonical class or "" when not recognised),
    raw (the file's Ground Truth text), allowed (classes in CLASSES order), excluded (prompt_engineering /
    Label-Konfiguration = yes).  Later duplicates replace earlier rows (as in the thesis)."""
    path = Path(path)
    rows = _table_rows(path)
    columns = list(rows[0]) if rows else []
    col = dict(sap=find_col(columns, contains=["sap"]), tc=find_col(columns, contains=["teamcenter"]),
               gt=find_col(columns, exact="Ground Truth"), alt=find_col(columns, contains=["weitere"]),
               pe=_exclusion_col(columns),
               register=find_col(columns, exact="Register"), name=find_col(columns, contains=["benennung"]))
    if not col["gt"] or not (col["sap"] or col["tc"]):
        raise ValueError(f"{path.name}: columns SAP-Nummer/Teamcenter and Ground Truth are needed ({columns})")
    out: dict[str, dict[str, Any]] = {}
    issues: list[str] = []
    for row in rows:
        sap = row.get(col["sap"]) if col["sap"] else None
        teamcenter = row.get(col["tc"]) if col["tc"] else None
        if not is_empty(sap):
            key = clean_sap(sap)
        elif not is_empty(teamcenter):
            key = "TC:" + str(teamcenter).strip()
        else:
            issues.append(f"GT row without SAP-Nummer/Teamcenter: {row}")
            continue
        excluded = bool(col["pe"]) and str(row.get(col["pe"] or "") or "").strip().lower() == "yes"
        raw = "" if is_empty(row.get(col["gt"])) else str(row.get(col["gt"])).strip()
        primary = canon(raw) or ""
        if primary.startswith(INVALID):
            primary = ""
        if not primary and not excluded:
            issues.append(f"GT label not recognised: {key}: {raw}")
        others = row.get(col["alt"]) if col["alt"] else ""
        alts = {canon(part.strip()) for part in re.split(r"[,;\n|]", str(others or "")) if part.strip()}
        allowed = {primary} | {a for a in alts if a and not a.startswith(INVALID)} if primary else set()
        if key in out:
            issues.append(f"GT row repeated, last one used: {key}")
            del out[key]
        out[key] = dict(key=key, sap="" if is_empty(sap) else clean_sap(sap),
                        teamcenter="" if is_empty(teamcenter) else str(teamcenter).strip(),
                        name="" if not col["name"] or is_empty(row.get(col["name"])) else str(row.get(col["name"])),
                        register="" if not col["register"] or is_empty(row.get(col["register"]))
                        else str(row.get(col["register"])).strip(),
                        primary=primary, raw=raw, allowed=[c for c in scheme().classes if c in allowed],
                        excluded=excluded)
    return list(out.values()), issues


def gt_from_rows(name: str, rows: Iterable[dict[str, Any]], issues: Iterable[str] = ()) -> GroundTruth:
    gt = GroundTruth(name, issues=list(issues))
    for row in rows:
        if row.get("excluded"):
            gt.excluded.add(row["key"])
        elif row.get("primary") in scheme().classes:
            classes = scheme().classes
            allowed = frozenset(c for c in row.get("allowed", []) if c in classes) | {row["primary"]}
            gt.add(row["key"], row["primary"], allowed, row.get("teamcenter", ""))
    return gt


def load_gt(path: Path | str, name: str | None = None) -> GroundTruth:
    """Ground truth from a Markdown table (R1.md) or Excel file: SAP-Nummer, Teamcenter, Ground Truth,
    Weitere zulässige Ground Truth; rows marked "yes" in prompt_engineering / Label-Konfiguration are excluded."""
    rows, issues = gt_rows(path)
    return gt_from_rows(name or gt_name_from_path(path), rows, issues)


GT_MD_HEAD = ("SAP-Nummer", "Teamcenter", "Ground Truth", "Register", "Weitere zulässige Ground Truth (nur bei M)",
              "Label-Konfiguration")


def gt_table(rows: Iterable[dict[str, Any]]) -> list[list[str]]:
    """Rows in the R1.md column order (for Markdown and Excel export)."""
    return [[row.get("sap", ""), row.get("teamcenter", ""), row.get("primary") or row.get("raw", ""),
             row.get("register", ""), ", ".join(c for c in row.get("allowed", []) if c != row.get("primary")),
             "yes" if row.get("excluded") else ""] for row in rows]


def gt_markdown(name: str, rows: Iterable[dict[str, Any]], log: Iterable[dict[str, Any]] = ()) -> str:
    lines = [f"# Ground Truth {name}", "", "| " + " | ".join(GT_MD_HEAD) + " |",
             "|" + "|".join("---" for _ in GT_MD_HEAD) + "|"]
    lines += ["| " + " | ".join(cell.replace("|", "/") for cell in cells) + " |" for cells in gt_table(rows)]
    log = list(log)
    if log:
        lines += ["", "## Änderungen / Changes", ""]
        lines += [f"- {e.get('time', '')} {e.get('key', '')}: {e.get('before', '')} → {e.get('after', '')}"
                  + (f" ({e['note']})" if e.get("note") else "") for e in log if e.get("action") == "edit"]
    return "\n".join(lines) + "\n"


def write_gt_excel(path: Path, name: str, rows: Iterable[dict[str, Any]], log: Iterable[dict[str, Any]] = ()) -> Path:
    from openpyxl import Workbook
    book = Workbook()
    ws = book.active
    ws.title = re.sub(r"[\[\]:*?/\\]", "_", name)[:31] or "Ground Truth"
    _table(ws, list(GT_MD_HEAD), gt_table(rows), widths={1: 16, 2: 16, 3: 30, 4: 10, 5: 50, 6: 18})
    log = [e for e in log if e.get("action") == "edit"]
    if log:
        _table(book.create_sheet("Changes"), ["Time", "Baugruppe", "Before", "After", "Note"],
               [[e.get("time", ""), e.get("key", ""), e.get("before", ""), e.get("after", ""), e.get("note", "")]
                for e in log], widths={1: 20, 2: 16, 3: 40, 4: 40, 5: 40})
    book.save(path)
    return path


# -- result files ---------------------------------------------------------------

MODE_PATTERN = re.compile(r"_(pdf|image|text)_only", re.I)
OWN_OUTPUT_PREFIXES = ("~$", "Evaluation_", "Auswertung_", "Bootstrap_")


@dataclass
class ResultFile:
    path: Path
    model: str = ""
    prompt: str = ""
    mode: str = ""
    keys: list[str] = field(default_factory=list)             # Baugruppen of the file (with empty ones)
    predictions: dict[str, str] = field(default_factory=dict)  # valid or unrecognised predictions
    empty: list[str] = field(default_factory=list)
    invalid: list[str] = field(default_factory=list)
    names: dict[str, str] = field(default_factory=dict)

    def group_key(self, group_by: Sequence[str]) -> str:
        parts = {"model": self.model, "prompt": self.prompt, "mode": self.mode, "folder": self.path.parent.name}
        return " | ".join(parts[name] for name in group_by if parts[name]) or self.path.stem


def _first(values: Iterable[Any]) -> str:
    for value in values:
        if not is_empty(value):
            return str(value).strip()
    return ""


def read_result_file(path: Path, gt: GroundTruth, issues: list[dict[str, Any]],
                     sheet: str = "Sheet1") -> ResultFile | None:
    """Reads identification and prediction only; labels in the file are ignored."""
    from openpyxl import load_workbook
    book = load_workbook(path, read_only=True, data_only=True)
    try:
        ws = book[sheet] if sheet in book.sheetnames else book.worksheets[0]
        values = list(ws.iter_rows(values_only=True))
    finally:
        book.close()
    if not values:
        return None
    head = [str(cell).strip() if cell is not None else "" for cell in values[0]]
    col = dict(sap=find_col(head, contains=["sap"]), tc=find_col(head, contains=["teamcenter"]),
               pred=find_col(head, contains=["predicted"]), pe=find_col(head, contains=["prompt", "engineer"]),
               model=find_col(head, exact="Run_Model"), prompt=find_col(head, exact="Prompt_Config"),
               folder=find_col(head, exact="Data_Folder_Path"), status=find_col(head, exact="Processing_Status"),
               name_d=find_col(head, exact="Benennung (D)"), name_e=find_col(head, exact="Benennung (E)"))
    if not col["pred"] or not (col["sap"] or col["tc"]):
        return None
    rows = [dict(zip(head, row)) for row in values[1:] if row and any(not is_empty(cell) for cell in row)]
    found = MODE_PATTERN.search(path.name)
    result = ResultFile(path, model=_first(row.get(col["model"]) for row in rows) if col["model"] else "",
                        prompt=_first(row.get(col["prompt"]) for row in rows) if col["prompt"] else "",
                        mode=found.group(1).lower() if found else "")
    if not result.model:
        result.model = path.parent.name
    seen: set[str] = set()
    for row in rows:
        if col["pe"] and str(row.get(col["pe"]) or "").strip().lower() == "yes":
            continue
        sap = row.get(col["sap"]) if col["sap"] else None
        teamcenter = row.get(col["tc"]) if col["tc"] else None
        key = gt.match(sap, teamcenter)
        info = dict(file=path.name, folder=str(row.get(col["folder"]) or "") if col["folder"] else "",
                    status=str(row.get(col["status"]) or "") if col["status"] else "")
        if key is None:
            if not (is_empty(sap) and is_empty(teamcenter)):
                issues.append(dict(type="not_in_gt", bg=str(sap if not is_empty(sap) else teamcenter), **info))
            continue
        if key in gt.excluded:
            continue
        if key not in seen:
            seen.add(key)
            result.keys.append(key)
            name = _first(row.get(c) for c in (col["name_d"], col["name_e"]) if c)
            if name:
                result.names[key] = name
        raw = "" if is_empty(row.get(col["pred"])) else str(row.get(col["pred"])).strip()
        if not raw or raw.upper() == "[EMPTY]":
            result.empty.append(key)
            issues.append(dict(type="empty", bg=key, **info))
            continue
        prediction = canon(raw)
        if prediction is None or prediction.startswith(INVALID):
            issues.append(dict(type="invalid", bg=key, detail=raw, **info))
            prediction = INVALID + raw
            result.invalid.append(key)
        if key in result.predictions:
            issues.append(dict(type="duplicate", bg=key, **info))
            continue
        result.predictions[key] = prediction
    for key in result.predictions:
        if key in result.empty:
            result.empty.remove(key)
    return result if result.keys else None


def find_result_files(paths: Iterable[Path | str]) -> list[Path]:
    files: list[Path] = []
    for item in paths:
        item = Path(item)
        candidates = [item] if item.is_file() else sorted(item.rglob("*"))
        for path in candidates:
            if (path.is_file() and path.suffix.lower() in (".xlsx", ".xlsm")
                    and not path.name.startswith(OWN_OUTPUT_PREFIXES)
                    and not any(part.lower() in ("logs", "__pycache__") for part in path.parts)):
                files.append(path)
    return sorted(dict.fromkeys(files))


# -- bootstrap ------------------------------------------------------------------

class Boot(np.ndarray):
    """Bootstrap values with point estimate and jackknife values (for BCa)."""

    point: float | None
    jack: np.ndarray | None
    jack_keys: list[str] | None

    def __new__(cls, boots: Any, point: float, jack: Any, jack_keys: Iterable[str]) -> "Boot":
        obj = np.asarray(boots, float).view(cls)
        obj.point, obj.jack, obj.jack_keys = float(point), np.asarray(jack, float), list(jack_keys)
        return obj

    def __array_finalize__(self, obj: Any) -> None:
        self.point, self.jack, self.jack_keys = None, None, None


class Draws:
    """B draws of Baugruppen with replacement, one block per stratum (batch)."""

    def __init__(self, strata: list[list[str]], matrix: np.ndarray, path: Path | None = None):
        self.strata = strata
        self.keys = [key for stratum in strata for key in stratum]
        self.pos = {key: index for index, key in enumerate(self.keys)}
        self.D = matrix
        self.path = path
        size = len(self.keys)
        self.C = np.stack([np.bincount(row, minlength=size) for row in matrix]).astype(float)

    def counts(self, keys: Sequence[str]) -> np.ndarray:
        cols = [self.C[:, self.pos[k]] if k in self.pos else np.zeros(self.C.shape[0]) for k in keys]
        return np.stack(cols, axis=1) if cols else np.zeros((self.C.shape[0], 0))

    def base(self, keys: Sequence[str]) -> np.ndarray:
        return np.array([1.0 if k in self.pos else 0.0 for k in keys])

    def _with_jack(self, keys: list[str], weights: np.ndarray, stat: Any) -> Boot:
        b0 = self.base(keys)
        idx = np.flatnonzero(b0)
        jack = np.tile(b0, (len(idx), 1))
        jack[np.arange(len(idx)), idx] = 0.0
        return Boot(stat(weights), stat(b0[None, :])[0], stat(jack) if len(idx) else [], [keys[i] for i in idx])

    def boot_runs(self, keys: Sequence[str], matrix: Any) -> Boot:
        """matrix: Baugruppen x runs (1/0, NaN = no valid prediction).  Statistic per draw: accuracy per run
        over the drawn Baugruppen, then the mean over the runs."""
        M = np.asarray(matrix, float)
        valid = (~np.isnan(M)).astype(float)
        filled = np.nan_to_num(M)

        def stat(W: np.ndarray) -> np.ndarray:
            with np.errstate(all="ignore"), warnings.catch_warnings():
                warnings.simplefilter("ignore", RuntimeWarning)
                return np.nanmean((W @ filled) / (W @ valid), axis=1)
        return self._with_jack(list(keys), self.counts(keys), stat)

    def boot_shares(self, keys: Sequence[str], shares: Sequence[float]) -> Boot:
        """Statistic per draw: mean share of correct runs over the drawn Baugruppen."""
        values = np.asarray(shares, float)
        ones = np.ones(len(values))

        def stat(W: np.ndarray) -> np.ndarray:
            with np.errstate(all="ignore"):
                return (W @ values) / (W @ ones)
        return self._with_jack(list(keys), self.counts(keys), stat)


def make_draws(strata: list[list[str]], seed: int = SEED, b: int = B) -> np.ndarray:
    rng = np.random.default_rng(seed)
    blocks, offset = [], 0
    for stratum in strata:
        blocks.append(offset + rng.integers(0, len(stratum), (b, len(stratum))))
        offset += len(stratum)
    return np.concatenate(blocks, axis=1)


def draws_file(out_dir: Path, gt_name: str, strata: list[list[str]], seed: int = SEED, b: int = B) -> Path:
    digest = hashlib.sha1(repr((strata, seed, b)).encode("utf-8")).hexdigest()[:8]
    size = sum(len(stratum) for stratum in strata)
    return out_dir / f"Bootstrap_Ziehungen_{gt_name}_{size}BG_{digest}.csv"


def get_draws(strata: list[list[str]], out_dir: Path, gt_name: str, seed: int = SEED, b: int = B) -> Draws:
    """Read the saved draws for this ground truth and Baugruppen set, or create and save them."""
    path = draws_file(out_dir, gt_name, strata, seed, b)
    keys = [key for stratum in strata for key in stratum]
    pos = {key: index for index, key in enumerate(keys)}
    if path.exists():
        with path.open(encoding="utf-8", newline="") as handle:
            rows = list(csv.reader(handle))
        try:
            matrix = np.array([[pos[value] for value in row[1:]] for row in rows[1:]], dtype=np.int64)
            expected = make_draws(strata, seed, b)
            if matrix.shape == expected.shape and np.array_equal(matrix, expected):
                return Draws(strata, matrix, path)
        except (KeyError, ValueError):
            pass
    matrix = make_draws(strata, seed, b)
    out_dir.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["Ziehung"] + [f"S{s + 1}_P{i + 1:03d}" for s, stratum in enumerate(strata)
                                       for i in range(len(stratum))])
        for index, row in enumerate(matrix, start=1):
            writer.writerow([index] + [keys[i] for i in row])
    return Draws(strata, matrix, path)


def ci_perc(boots: Any) -> tuple[float, float]:
    values = np.asarray(boots, float)
    if np.all(np.isnan(values)):
        return np.nan, np.nan
    return float(np.nanpercentile(values, 2.5)), float(np.nanpercentile(values, 97.5))


def bca_params(boots: Any, point: float, jack: Any) -> tuple[float, float]:
    values = np.asarray(boots, float)
    values = values[~np.isnan(values)]
    tie = np.abs(values - point) <= TOL
    share = (np.sum((values < point) & ~tie) + 0.5 * np.sum(tie)) / len(values)
    share = min(max(share, 0.5 / len(values)), 1 - 0.5 / len(values))
    z0 = _NORMAL.inv_cdf(share)
    j = np.asarray(jack, float)
    j = j[~np.isnan(j)]
    if len(j) < 2:
        return z0, 0.0
    d = j.mean() - j
    den = 6.0 * np.sum(d ** 2) ** 1.5
    return z0, float(np.sum(d ** 3) / den) if den > 0 else 0.0


def ci_bca(boots: Any, point: float | None, jack: Any, alpha: float = 0.05) -> tuple[float, float]:
    values = np.asarray(boots, float)
    values = values[~np.isnan(values)]
    if not len(values) or point is None or np.isnan(point):
        return np.nan, np.nan
    if np.all(np.abs(values - point) <= TOL):
        return float(point), float(point)
    z0, a = bca_params(values, point, jack)
    out = []
    for q in (alpha / 2, 1 - alpha / 2):
        z = _NORMAL.inv_cdf(q)
        den = 1 - a * (z0 + z)
        if den <= 0:
            return ci_perc(values)
        out.append(float(np.percentile(values, 100 * _NORMAL.cdf(z0 + (z0 + z) / den))))
    return out[0], out[1]


def ci(boots: Any) -> tuple[float, float]:
    if isinstance(boots, Boot) and boots.jack is not None:
        return ci_bca(boots, boots.point, boots.jack)
    return ci_perc(boots)


# -- metrics --------------------------------------------------------------------

def macro_prf(pairs: Iterable[tuple[str, str]]) -> tuple[float, float, float]:
    """Macro precision (over predicted classes), recall (over reference classes) and F1."""
    index = {name: i for i, name in enumerate(scheme().classes)}
    size = len(index)
    gtc, pc, tp = np.zeros(size), np.zeros(size), np.zeros(size)
    for reference, prediction in pairs:
        gtc[index[reference]] += 1
        if prediction in index:
            pc[index[prediction]] += 1
            if prediction == reference:
                tp[index[prediction]] += 1
    with np.errstate(divide="ignore", invalid="ignore"), warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        precision = np.where(pc > 0, tp / pc, np.nan)
        recall = np.where(gtc > 0, tp / gtc, np.nan)
        f1 = np.where(gtc + pc > 0, 2 * tp / (gtc + pc), np.nan)
        return float(np.nanmean(precision)), float(np.nanmean(recall)), float(np.nanmean(f1))


def subset_keys(gt: GroundTruth, keys: Iterable[str], which: str) -> list[str]:
    if which == "all":
        return list(keys)
    ambiguous = which == "ambiguous"
    return [key for key in keys if gt.ambiguous(key) == ambiguous]


def _nanmean(values: Sequence[float]) -> float:
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        return float(np.nanmean(values)) if len(values) else np.nan


def evaluate_runs(gt: GroundTruth, runs: list[dict[str, str]], draws: Draws) -> dict[str, dict[str, Any]] | None:
    """Statistic "per run" (thesis): accuracy per run over its valid predictions, mean over the runs."""
    if not runs:
        return None
    allkeys = sorted(set().union(*runs))
    result: dict[str, dict[str, Any]] = {}
    for which in SUBSETS:
        keys = subset_keys(gt, allkeys, which)
        accs = []
        for run in runs:
            present = [k for k in keys if k in run]
            if present:
                accs.append(np.mean([gt.correct(k, run[k]) for k in present]))
        share = {k: np.mean([gt.correct(k, run[k]) for run in runs if k in run]) for k in keys
                 if any(k in run for run in runs)}
        bgs = list(share)
        matrix = (np.array([[float(gt.correct(k, run[k])) if k in run else np.nan for run in runs] for k in bgs])
                  if bgs else np.empty((0, len(runs))))
        boots = draws.boot_runs(bgs, matrix) if bgs else np.full(draws.D.shape[0], np.nan)
        lo, hi = ci(boots)
        p_lo, p_hi = ci_perc(boots)
        row: dict[str, Any] = dict(
            statistic="per_run", n=len(share), runs=len(runs), acc=float(np.mean(accs)) if accs else np.nan,
            sd=float(np.std(accs, ddof=1) * 100) if len(accs) > 1 else np.nan, ci_lo=lo, ci_hi=hi,
            p_lo=p_lo, p_hi=p_hi, acc_bg=float(np.mean(list(share.values()))) if share else np.nan, boots=boots)
        if which == "unambiguous":
            prf = [macro_prf([(gt.labels[k][0], run[k]) for k in keys if k in run]) for run in runs]
            row["prec"], row["rec"], row["f1"] = (_nanmean([x[i] for x in prf]) for i in range(3))
        result[which] = row
    return result


def evaluate_per_bg(gt: GroundTruth, predictions: dict[str, list[str | None]],
                    draws: Draws) -> dict[str, dict[str, Any]] | None:
    """Statistic "per BG": share of correct runs per Baugruppe, mean over the Baugruppen (runs may differ)."""
    valid = {k: [p for p in preds if p is not None] for k, preds in predictions.items()}
    allkeys = sorted(k for k, preds in valid.items() if preds)
    if not allkeys:
        return None
    counts = sorted({len(preds) for preds in predictions.values()})
    result: dict[str, dict[str, Any]] = {}
    for which in SUBSETS:
        keys = subset_keys(gt, allkeys, which)
        shares = [float(np.mean([gt.correct(k, p) for p in valid[k]])) for k in keys]
        boots = draws.boot_shares(keys, shares) if keys else np.full(draws.D.shape[0], np.nan)
        lo, hi = ci(boots)
        p_lo, p_hi = ci_perc(boots)
        acc = float(np.mean(shares)) if shares else np.nan
        row: dict[str, Any] = dict(statistic="per_bg", n=len(keys),
                                   runs=f"{counts[0]}–{counts[-1]}" if len(counts) > 1 else counts[0],
                                   acc=acc, sd=np.nan, ci_lo=lo, ci_hi=hi, p_lo=p_lo, p_hi=p_hi, acc_bg=acc,
                                   boots=boots)
        if which == "unambiguous":
            row["prec"], row["rec"], row["f1"] = macro_prf(
                [(gt.labels[k][0], p) for k in keys for p in valid[k]])
        result[which] = row
    return result


def run_accuracy(gt: GroundTruth, run: dict[str, str]) -> tuple[list[float], float]:
    """Accuracy of one run for all / unambiguous / ambiguous Baugruppen, and its macro F1 (unambiguous)."""
    accs = []
    for which in SUBSETS:
        keys = subset_keys(gt, sorted(run), which)
        accs.append(float(np.mean([gt.correct(k, run[k]) for k in keys])) if keys else np.nan)
    pairs = [(gt.labels[k][0], run[k]) for k in subset_keys(gt, sorted(run), "unambiguous")]
    return accs, macro_prf(pairs)[2] if pairs else np.nan


# -- groups and batches ---------------------------------------------------------

@dataclass
class Batch:
    keys: list[str]
    files: list[ResultFile]

    @property
    def runs(self) -> list[dict[str, str]]:
        return [f.predictions for f in self.files]


@dataclass
class Group:
    name: str
    batches: list[Batch]
    statistic: str = "per_run"
    notes: list[str] = field(default_factory=list)

    @property
    def keys(self) -> list[str]:
        return sorted({k for batch in self.batches for k in batch.keys})

    def merged_runs(self) -> list[dict[str, str]]:
        count = min(len(batch.files) for batch in self.batches)
        merged = []
        for i in range(count):
            run: dict[str, str] = {}
            for batch in self.batches:
                run.update(batch.files[i].predictions)
            merged.append(run)
        return merged

    def predictions_per_bg(self) -> dict[str, list[str | None]]:
        """All predictions of each Baugruppe over every run of every batch it is in (None = empty)."""
        if self.statistic == "per_run":
            runs = self.merged_runs()
            keys = sorted(set().union(*runs)) if runs else []
            return {k: [run.get(k) for run in runs] for k in keys}
        out: dict[str, list[str | None]] = {}
        for batch in self.batches:
            for f in batch.files:
                for k in batch.keys:
                    out.setdefault(k, []).append(f.predictions.get(k))
        return {k: preds for k, preds in sorted(out.items()) if any(p is not None for p in preds)}


def split_batches(files: list[ResultFile]) -> tuple[list[Batch], list[str]]:
    """Files with the same Baugruppen are runs of one batch; a file with a subset joins that batch."""
    notes: list[str] = []
    batches: list[Batch] = []
    for f in sorted(files, key=lambda x: (-len(x.keys), x.path.name)):
        keys = set(f.keys)
        target = next((b for b in batches if set(b.keys) == keys), None)
        if target is None:
            target = next((b for b in batches if keys < set(b.keys)), None)
            if target is not None:
                notes.append(f"{f.path.name}: only {len(keys)} of {len(target.keys)} Baugruppen of its batch")
        if target is None:
            batches.append(Batch(sorted(keys), [f]))
        else:
            target.files.append(f)
    for batch in batches:
        batch.files.sort(key=lambda x: x.path.name)
    batches.sort(key=lambda b: (-len(b.keys), b.keys))
    return batches, notes


def build_groups(files: list[ResultFile], group_by: Sequence[str], statistic: str = "auto") -> list[Group]:
    grouped: dict[str, list[ResultFile]] = {}
    for f in files:
        grouped.setdefault(f.group_key(group_by), []).append(f)
    groups = []
    for name in sorted(grouped):
        batches, notes = split_batches(grouped[name])
        group = Group(name, batches, notes=notes)
        seen: dict[str, int] = {}
        overlap = set()
        for index, batch in enumerate(batches):
            for k in batch.keys:
                if k in seen:
                    overlap.add(k)
                seen.setdefault(k, index)
        if overlap:
            group.notes.append(f"{len(overlap)} Baugruppen are in more than one batch; their runs are pooled "
                               f"({', '.join(sorted(overlap)[:10])}{' …' if len(overlap) > 10 else ''})")
        same_runs = len({len(batch.files) for batch in batches}) == 1
        if statistic == "auto":
            group.statistic = "per_run" if same_runs and not overlap else "per_bg"
        else:
            group.statistic = statistic.replace("-", "_")
            if group.statistic == "per_run" and not same_runs:
                group.notes.append("batches have different run counts; per run uses the first "
                                   f"{min(len(b.files) for b in batches)} runs of each batch")
        groups.append(group)
    return groups


def strata_for(groups: list[Group], stratify: bool = True) -> list[list[str]]:
    """Strata for the shared draws: Baugruppen that are in exactly the same batches form one stratum
    (two disjoint batches -> two strata, also when another file contains both); largest stratum first."""
    if not stratify:
        return [sorted({k for g in groups for k in g.keys})]
    batch_sets = sorted({tuple(batch.keys) for g in groups for batch in g.batches})
    signature: dict[str, list[int]] = {}
    for index, keys in enumerate(batch_sets):
        for key in keys:
            signature.setdefault(key, []).append(index)
    atoms: dict[tuple[int, ...], list[str]] = {}
    for key, members in signature.items():
        atoms.setdefault(tuple(members), []).append(key)
    return sorted((sorted(keys) for keys in atoms.values()), key=lambda s: (-len(s), s))


def evaluate_group(gt: GroundTruth, group: Group, draws: Draws) -> dict[str, Any]:
    if group.statistic == "per_run":
        overall = evaluate_runs(gt, group.merged_runs(), draws)
        batches = [evaluate_runs(gt, batch.runs, draws) for batch in group.batches]
    else:
        overall = evaluate_per_bg(gt, group.predictions_per_bg(), draws)
        batches = [evaluate_runs(gt, batch.runs, draws) for batch in group.batches]
    return {"overall": overall, "batches": batches}


# -- confusion matrix -------------------------------------------------------------

def set_label(allowed: Iterable[str], labels: str = "de") -> str:
    table = scheme().table(labels)
    return "{" + ", ".join(table["abbr"][c] for c in table["order"] if c in allowed) + "}"


def confusion_data(gt: GroundTruth, predictions: dict[str, list[str | None]], total: bool = False,
                   labels: str = "de") -> tuple[list[tuple[str, dict[str, Any]]], list[tuple[frozenset[str], dict[str, Any]]]]:
    """Rows: unambiguous classes (primary label) and ambiguous label sets; columns: prediction.
    total=False: each Baugruppe counts 1, split over its runs (= mean per run); total=True: counts summed."""
    rows: dict[tuple[str, Any], dict[str, Any]] = {}
    for key in sorted(predictions):
        preds = predictions[key]
        weight = 1.0 if total else 1 / len(preds)
        primary, allowed = gt.labels[key]
        row_key = ("E", primary) if len(allowed) == 1 else ("M", allowed)
        row = rows.setdefault(row_key, {"cnt": {c: 0.0 for c in scheme().classes}, "inv": 0.0, "miss": 0.0, "n": 0,
                                        "correct": 0.0, "allowed": allowed})
        row["n"] += len(preds) if total else 1
        for prediction in preds:
            if prediction is None:
                row["miss"] += weight
                continue
            if prediction in row["cnt"]:
                row["cnt"][prediction] += weight
            else:
                row["inv"] += weight
            if gt.correct(key, prediction):
                row["correct"] += weight
    order = scheme().table(labels)["order"]
    unambiguous = [(c, rows[("E", c)]) for c in order if ("E", c) in rows]
    ambiguous = sorted([(k[1], v) for k, v in rows.items() if k[0] == "M"],
                       key=lambda x: (-x[1]["n"], set_label(x[0], labels)))
    return unambiguous, ambiguous


def class_metrics(unambiguous: list[tuple[str, dict[str, Any]]]) -> list[tuple[str, float, float, float,
                                                                                float | None, float | None,
                                                                                float | None]]:
    """Per class TP, predicted, reference, precision, recall, F1 from the unambiguous rows."""
    rows = dict(unambiguous)
    out = []
    for c in scheme().classes:
        tp = rows[c]["cnt"][c] if c in rows else 0.0
        predicted = sum(v["cnt"][c] for _, v in unambiguous)
        reference = (sum(rows[c]["cnt"].values()) + rows[c]["inv"]) if c in rows else 0.0
        out.append((c, tp, predicted, reference, tp / predicted if predicted else None,
                    tp / reference if reference else None,
                    2 * tp / (predicted + reference) if predicted + reference else None))
    return out


def _fmt_cell(value: float) -> str:
    if abs(value) < 1e-12:
        return "0"
    text = f"{value:.1f}"
    return text[:-2] if text.endswith(".0") else text


def _xml(text: Any) -> str:
    return str(text).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def confusion_svg(gt: GroundTruth, panels: list[dict[str, Any]], labels: str = "en", total: bool = False) -> str:
    """Supervisor-style matrices side by side.  panels: {"title", "predictions", "result", "runs"}."""
    t = TEXT[labels]
    table = scheme().table(labels)
    order, abbr = table["order"], table["abbr"]
    data = [confusion_data(gt, p["predictions"], total, labels) for p in panels]
    unamb_rows = [c for c in order if any(c in dict(u) for u, _ in data)]
    amb_sizes: dict[frozenset[str], int] = {}
    for _, amb in data:
        for allowed, row in amb:
            amb_sizes[allowed] = max(amb_sizes.get(allowed, 0), row["n"])
    amb_rows = sorted(amb_sizes, key=lambda a: (-amb_sizes[a], set_label(a, labels)))
    cw, ch = 46, 30
    longest = max(len(str(abbr[c])) for c in order)
    slanted = longest > 4  # long column labels are written at an angle
    top = 118 + (int(longest * 6.5) if slanted else 0)
    unamb_w = max([len(str(abbr[c])) * 9 + 40 for c in unamb_rows] or [0])
    label_w = max([90, unamb_w] + [len(set_label(a, labels)) * 9 + 30 for a in amb_rows])
    block_w = len(order) * cw + 40
    width = max(label_w + block_w * len(panels) + 10, 760)
    nrows = len(unamb_rows) + len(amb_rows) + (1 if unamb_rows else 0) + (1 if amb_rows else 0)
    items = [] if scheme().full_names else [f"{abbr[c]} = {c}" for c in order]
    legend_lines = [items[i:i + 4] for i in range(0, len(items), 4)]
    height = top + nrows * ch + 144 + 18 * len(legend_lines)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
           f'viewBox="0 0 {width} {height}" font-family="Times New Roman, serif">',
           f'<rect width="{width}" height="{height}" fill="white"/>']
    for m, (panel, (unamb, amb)) in enumerate(zip(panels, data)):
        x0 = label_w + m * block_w
        cx = x0 + len(order) * cw / 2
        n = sum(v["n"] for _, v in unamb) + sum(v["n"] for _, v in amb)
        runs = panel.get("runs")
        sub = (t["sum_runs" if total else "mean_runs"].format(r=runs, n=n) if isinstance(runs, int) and runs > 1
               else t["one_run"].format(n=n) if runs == 1 else t["per_bg_runs"].format(n=n))
        out.append(f'<text x="{cx}" y="34" font-size="22" font-weight="bold" text-anchor="middle">'
                   f'{_xml(panel["title"])}</text>')
        out.append(f'<text x="{cx}" y="60" font-size="16" text-anchor="middle">{_xml(sub)}</text>')
        for j, c in enumerate(order):
            hx = x0 + j * cw + cw / 2
            if slanted:
                out.append(f'<text x="{hx}" y="{top - 10}" font-size="14" font-weight="bold" text-anchor="start" '
                           f'transform="rotate(-50 {hx} {top - 10})">{_xml(abbr[c])}</text>')
            else:
                out.append(f'<text x="{hx}" y="{top - 12}" font-size="15" font-weight="bold" '
                           f'text-anchor="middle">{_xml(abbr[c])}</text>')
        rows_u, rows_a = dict(unamb), dict(amb)
        y = top
        sections: list[tuple[str, list[Any], dict[Any, Any]]] = [("U", unamb_rows, rows_u),
                                                                  ("A", amb_rows, rows_a)]
        for kind, keys, found in sections:
            if not keys:
                continue
            if m == 0:
                out.append(f'<text x="14" y="{y + 20}" font-size="15" font-weight="bold">'
                           f'{t["unamb_rows" if kind == "U" else "amb_rows"]}</text>')
            y += ch
            for key in keys:
                allowed = frozenset({key}) if kind == "U" else key
                if m == 0:
                    label = abbr[key] if kind == "U" else set_label(key, labels)
                    out.append(f'<text x="22" y="{y + 20}" font-size="15" font-weight="bold">{_xml(label)}</text>')
                cells_row: dict[str, Any] | None = found.get(key)
                for j, c in enumerate(order):
                    if cells_row is None:
                        continue
                    value = cells_row["cnt"][c]
                    ok = c in allowed
                    if ok and kind == "U":
                        fill, colour = "#1f3c88", "white"
                    elif ok:
                        fill, colour = "#b4c3dc", "#1f2937"
                    elif value >= 1:
                        fill, colour = "#c8873e", "#1f2937"
                    elif value > 1e-12:
                        fill, colour = "#ecd2b2", "#1f2937"
                    else:
                        fill, colour = "none", "#374151"
                    xx = x0 + j * cw
                    if fill != "none":
                        out.append(f'<rect x="{xx + 2}" y="{y + 3}" width="{cw - 4}" height="{ch - 6}" '
                                   f'fill="{fill}"/>')
                    bold = ' font-weight="bold"' if ok and kind == "U" else ""
                    out.append(f'<text x="{xx + cw / 2}" y="{y + 20}" font-size="15" text-anchor="middle" '
                               f'fill="{colour}"{bold}>{_fmt_cell(value)}</text>')
                y += ch
        res = (panel.get("result") or {}).get("all")
        if res and not np.isnan(res["acc"]):
            out.append(f'<text x="{cx}" y="{y + 28}" font-size="15" text-anchor="middle">'
                       f'{t["acc_line"]} {res["acc"] * 100:.1f} %</text>')
            parts = []
            if not np.isnan(res["sd"]):
                parts.append(f'SD {res["sd"]:.1f} pp')
            if not np.isnan(res["ci_lo"]):
                parts.append(f'95 % {"KI" if labels == "de" else "CI"} [{res["ci_lo"] * 100:.1f}; '
                             f'{res["ci_hi"] * 100:.1f}]')
            out.append(f'<text x="{cx}" y="{y + 48}" font-size="14" text-anchor="middle" fill="#374151">'
                       f'{", ".join(parts)}</text>')
    y = height - 60 - 18 * len(legend_lines)
    lx = width / 2 - 240
    out.append(f'<rect x="{lx}" y="{y}" width="18" height="18" fill="#b4c3dc"/>'
               f'<rect x="{lx + 20}" y="{y}" width="18" height="18" fill="#1f3c88"/>'
               f'<text x="{lx + 46}" y="{y + 15}" font-size="16">{t["legend_ok"]}</text>'
               f'<rect x="{lx + 180}" y="{y}" width="18" height="18" fill="#ecd2b2"/>'
               f'<rect x="{lx + 200}" y="{y}" width="18" height="18" fill="#c8873e"/>'
               f'<text x="{lx + 226}" y="{y + 15}" font-size="16">{_xml(t["legend_wrong"])}</text>')
    for i, line in enumerate(legend_lines):
        out.append(f'<text x="{width / 2}" y="{height - 34 - 18 * (len(legend_lines) - 1 - i)}" font-size="13" '
                   f'text-anchor="middle">{_xml(" | ".join(line))}</text>')
    out.append(f'<text x="{width / 2}" y="{height - 12}" font-size="13" text-anchor="middle" fill="#6b7280">'
               f'{_xml(t["note_sum" if total else "note_mean"])}</text>')
    out.append("</svg>")
    return "\n".join(out)


# -- Excel ------------------------------------------------------------------------

HEAD_FILL = "D9D9D9"


def _style() -> dict[str, Any]:
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    thin = Side(style="thin", color="BFBFBF")
    return dict(Font=Font, fill=lambda c: PatternFill("solid", start_color=c, end_color=c),
                border=Border(left=thin, right=thin, top=thin, bottom=thin),
                center=Alignment(horizontal="center", vertical="center", wrap_text=True),
                left=Alignment(horizontal="left", vertical="center"),
                right=Alignment(horizontal="right", vertical="center"))


def _clean(value: Any) -> Any:
    if isinstance(value, (float, np.floating)):
        return None if np.isnan(value) else float(value)
    if isinstance(value, np.integer):
        return int(value)
    return value


def _table(ws: Any, head: list[str], rows: list[list[Any]], formats: dict[int, str] | None = None,
           widths: dict[int, float] | None = None) -> None:
    from openpyxl.utils import get_column_letter
    S = _style()
    ws.append(head)
    for cell in ws[1]:
        cell.font, cell.fill, cell.border, cell.alignment = S["Font"](bold=True), S["fill"](HEAD_FILL), \
            S["border"], S["center"]
    for row in rows:
        ws.append([_clean(v) for v in row])
    for index in range(1, len(head) + 1):
        letter = get_column_letter(index)
        ws.column_dimensions[letter].width = (widths or {}).get(index, max(10, min(45, len(head[index - 1]) + 2)))
        if formats and index in formats:
            for cell in ws[letter][1:]:
                cell.number_format = formats[index]
    ws.freeze_panes = "A2"
    if rows:
        ws.auto_filter.ref = ws.dimensions


def _scope_rows(group: Group, res: dict[str, Any]) -> list[tuple[str, Batch | None, dict[str, Any] | None]]:
    rows: list[tuple[str, Batch | None, dict[str, Any] | None]] = [("overall", None, res["overall"])]
    if len(group.batches) > 1:
        rows += [(f"batch {i + 1}", batch, r) for i, (batch, r) in enumerate(zip(group.batches, res["batches"]))]
    return rows


def run_rows(gt: GroundTruth, groups: list[Group]) -> list[list[Any]]:
    """One row per result file: group, batch, file, rows, valid, empty, unrecognised, accuracy all /
    unambiguous / ambiguous, macro F1 (unambiguous)."""
    rows = []
    for group in groups:
        for b, batch in enumerate(group.batches, start=1):
            for f in batch.files:
                accs, f1 = run_accuracy(gt, f.predictions)
                rows.append([group.name, b, f.path.name, len(f.keys), len(f.predictions), len(f.empty),
                             len(f.invalid), *accs, f1])
    return rows


def stability_rows(gt: GroundTruth, groups: list[Group]) -> list[list[Any]]:
    """Baugruppen whose prediction changes between runs: group, key, name, allowed, k/n correct, predictions."""
    rows = []
    for group in groups:
        names = {k: v for batch in group.batches for f in batch.files for k, v in f.names.items()}
        for key, preds in group.predictions_per_bg().items():
            valid = [p for p in preds if p is not None]
            distinct = sorted(set(valid), key=lambda p: (-valid.count(p), p))
            if len(distinct) < 2:
                continue
            correct = sum(gt.correct(key, p) for p in valid)
            rows.append([group.name, key, names.get(key, ""), ", ".join(sorted(gt.labels[key][1])),
                         f"{correct}/{len(valid)}", "; ".join(f"{p} ×{valid.count(p)}" for p in distinct)])
    return rows


def checks_rows(gt: GroundTruth, groups: list[Group], issues: list[dict[str, Any]]) -> list[list[Any]]:
    """Ground-truth problems, group notes and file issues: group, type, BG, file, detail, folder, status."""
    rows: list[list[Any]] = [["", "gt", "", "", note, "", ""] for note in gt.issues]
    for group in groups:
        rows += [[group.name, "note", "", "", note, "", ""] for note in group.notes]
    for issue in issues:
        rows.append([issue.get("group", ""), issue.get("type", ""), issue.get("bg", ""), issue.get("file", ""),
                     issue.get("detail", ""), issue.get("folder", ""), issue.get("status", "")])
    return rows


def write_excel(path: Path, gt: GroundTruth, groups: list[Group], results: dict[str, dict[str, Any]],
                issues: list[dict[str, Any]], labels: str = "en", matrix: str = "mean") -> Path:
    from openpyxl import Workbook
    S = _style()
    t = TEXT[labels]
    book = Workbook()
    ws = book.active
    ws.title = t["overview"]
    head = [t["group"], t["scope"], t["n_runs"], t["statistic"]]
    for which in SUBSETS:
        head += [f"{t[which]}: {t['mean']}", f"{t[which]}: {t['sd']}", f"{t[which]}: {t['ci']}",
                 f"{t[which]}: {t['n_bg']}"]
    head += [f"{t['macro']}: {t['precision']}", f"{t['macro']}: {t['recall']}", f"{t['macro']}: {t['f1']}"]
    rows, values = [], []
    for group in groups:
        res = results[group.name]
        for scope, batch, r in _scope_rows(group, res):
            if not r:
                continue
            label = t["overall"] if scope == "overall" else f"{t['batch']} {scope.split()[1]} ({len(batch.keys)} BG)" \
                if batch else scope
            row: list[Any] = [group.name, label, r["all"]["runs"], t[r["all"]["statistic"]]]
            for which in SUBSETS:
                x = r[which]
                row += [x["acc"], x["sd"], f"[{x['ci_lo'] * 100:.1f}; {x['ci_hi'] * 100:.1f}]"
                        if not np.isnan(x["ci_lo"]) else None, x["n"]]
            x = r["unambiguous"]
            row += [x["prec"], x["rec"], x["f1"]]
            rows.append(row)
            for which in SUBSETS:
                x = r[which]
                values.append([group.name, label, which, x["n"], x["runs"], t[x["statistic"]], x["acc"], x["sd"],
                               x["ci_lo"], x["ci_hi"], x["p_lo"], x["p_hi"], x["acc_bg"], x.get("prec"),
                               x.get("rec"), x.get("f1")])
    pct = {i: "0.0%" for i in (5, 9, 13, 17, 18, 19)}
    pct.update({i: "0.00" for i in (6, 10, 14)})
    _table(ws, head, rows, pct, {1: 40, 2: 22})
    notes = [
        "Mean: allowed-label-set accuracy per run, mean over the runs (statistic per run); per BG: share of correct "
        "runs per Baugruppe, mean over the Baugruppen (used when batches have different run counts).",
        "95% CI: BCa bootstrap over Baugruppen (2000 draws, seed 42, with replacement, each Baugruppe with all its "
        "runs; stratified by batch; acceleration from the jackknife). Percentile CI in sheet "
        f"'{t['values']}'.",
        "Unambiguous: no further allowed label. Macro precision/recall/F1 on unambiguous Baugruppen (per run, "
        "averaged; per BG: pooled over all runs).",
        f"Ground truth: {gt.name}. Empty predictions are left out of their run (sheet '{t['checks']}').",
    ]
    start = len(rows) + 3
    for i, note in enumerate(notes):
        ws.cell(start + i, 1, note).font = S["Font"](italic=True, size=9, color="595959")

    head_v = [t["group"], t["scope"], "subset", t["n_bg"], t["n_runs"], t["statistic"], "accuracy", "sd_pp",
              "bca_lo", "bca_hi", "percentile_lo", "percentile_hi", "accuracy_mean_per_bg", "macro_precision",
              "macro_recall", "macro_f1"]
    _table(book.create_sheet(t["values"]), head_v, values,
           {i: "0.0000" for i in range(7, 17) if i != 8}, {1: 40, 2: 22})

    runs_rows = run_rows(gt, groups)
    _table(book.create_sheet(t["runs"]),
           [t["group"], t["batch"], t["file"], t["rows"], t["valid"], t["empty"], t["invalid"], t["all"],
            t["unambiguous"], t["ambiguous"], f"{t['macro']}: {t['f1']}"], runs_rows,
           {i: "0.0%" for i in (8, 9, 10, 11)}, {1: 40, 3: 60})

    stab = stability_rows(gt, groups)
    _table(book.create_sheet(t["stability"]),
           [t["group"], t["bg"], t["name"], t["allowed"], t["correct_runs"], t["predictions"]], stab,
           widths={1: 40, 2: 16, 3: 30, 4: 40, 6: 70})

    check_rows = checks_rows(gt, groups, issues)
    _table(book.create_sheet(t["checks"]),
           [t["group"], t["type"], t["bg"], t["file"], t["detail"], t["folder"], t["status"]], check_rows,
           widths={1: 30, 2: 14, 3: 16, 4: 50, 5: 50, 6: 60, 7: 40})

    used: set[str] = set()
    for group in groups:
        for total in ([False] if matrix == "mean" else [True] if matrix == "sum" else
                      [False, True] if matrix == "both" else []):
            base = re.sub(r"[^A-Za-z0-9._-]+", "_", group.name)[:24]
            name = f"{'KMS' if total else 'KM'}_{base}"[:31]
            suffix = 2
            while name in used:
                name = f"{name[:28]}_{suffix}"
                suffix += 1
            used.add(name)
            write_confusion_sheet(book.create_sheet(name), gt, group, results[group.name], total, labels)
    path.parent.mkdir(parents=True, exist_ok=True)
    book.save(path)
    return path


def write_confusion_sheet(ws: Any, gt: GroundTruth, group: Group, res: dict[str, Any], total: bool,
                          labels: str) -> None:
    S = _style()
    t = TEXT[labels]
    table = scheme().table(labels)
    order, abbr = table["order"], table["abbr"]
    predictions = group.predictions_per_bg()
    unamb, amb = confusion_data(gt, predictions, total, labels)
    runs = (res.get("overall") or {}).get("all", {}).get("runs", "")
    fmt = "0" if total or runs == 1 else "0.0"
    has_inv = any(v["inv"] > 0 for _, v in unamb + amb)
    has_miss = any(v["miss"] > 0 for _, v in unamb + amb)
    cols = [abbr[c] for c in order] + ([t["not_valid"]] if has_inv else []) + ([t["missing"]] if has_miss else [])
    head = [t["reference"]] + cols + ["n", t["correct"], t["accuracy"]]
    title = f"{group.name} – " + (t["sum_runs"] if total else t["mean_runs"] if isinstance(runs, int) and runs > 1
                                  else t["one_run"] if runs == 1 else t["per_bg_runs"]).format(
        r=runs, n=sum(v["n"] for _, v in unamb + amb)) + f", GT {gt.name}"
    ws.cell(1, 1, title).font = S["Font"](bold=True, size=13)
    for j, h in enumerate(head, start=1):
        cell = ws.cell(3, j, h)
        cell.font, cell.fill, cell.border, cell.alignment = S["Font"](bold=True), S["fill"](HEAD_FILL), \
            S["border"], S["center"]
        ws.column_dimensions[cell.column_letter].width = 34 if j == 1 else 10
    r = 4
    for section, items in ((t["unamb_rows"], [(abbr[c], frozenset({c}), v) for c, v in unamb]),
                           (t["amb_rows"], [(set_label(a, labels), a, v) for a, v in amb])):
        ws.cell(r, 1, section).font = S["Font"](bold=True, italic=True)
        r += 1
        for label, allowed, v in items:
            ws.cell(r, 1, label).border = S["border"]
            vals = [v["cnt"][c] for c in order] + ([v["inv"]] if has_inv else []) + ([v["miss"]] if has_miss else [])
            for j, x in enumerate(vals):
                cell = ws.cell(r, 2 + j, x)
                cell.number_format, cell.alignment, cell.border = fmt, S["center"], S["border"]
                if j < len(order) and order[j] in allowed:
                    cell.font = S["Font"](bold=True, color="1F4E9E")
            base = 2 + len(vals)
            valid_n = v["n"] - v["miss"]
            for j, (x, f) in enumerate(((v["n"], "0"), (v["correct"], fmt),
                                        (v["correct"] / valid_n if valid_n > 0 else None, "0.0%"))):
                cell = ws.cell(r, base + j, x)
                cell.number_format, cell.alignment, cell.border = f, S["right"], S["border"]
            r += 1
    r += 1
    metric_head = [t["precision"] + " / " + t["recall"] + " / " + t["f1"] + f" ({t['unambiguous']})", "TP",
                   "predicted", "reference", t["precision"], t["recall"], t["f1"]]
    for j, h in enumerate(metric_head, start=1):
        cell = ws.cell(r, j, h)
        cell.font, cell.fill, cell.border = S["Font"](bold=True), S["fill"](HEAD_FILL), S["border"]
    r += 1
    metrics = class_metrics(unamb)
    for c, tp, predicted, reference, p, rec, f1 in metrics:
        cells: list[tuple[Any, str | None]] = [(f"{abbr[c]} – {c}", None), (tp, fmt), (predicted, fmt),
                                               (reference, fmt), (p, "0.0%"), (rec, "0.0%"), (f1, "0.0%")]
        for j, (value, number_format) in enumerate(cells, start=1):
            cell = ws.cell(r, j, value if value is not None else "–")
            cell.border = S["border"]
            if number_format:
                cell.number_format = number_format
        r += 1
    macro = [_nanmean([float(m[i]) for m in metrics if m[i] is not None]) for i in (4, 5, 6)]  # type: ignore[arg-type]
    for j, x in enumerate(["Macro", None, None, None, *macro], start=1):
        cell = ws.cell(r, j, _clean(x))
        cell.font, cell.border = S["Font"](bold=True), S["border"]
        if j > 4:
            cell.number_format = "0.0%"
    r += 2
    legend = "" if scheme().full_names else ", ".join(f"{abbr[c]} = {c}" for c in order)
    for i, note in enumerate([n for n in (legend, t["note_sum" if total else "note_mean"]) if n]):
        ws.cell(r + i, 1, note).font = S["Font"](italic=True, size=9, color="595959")
    ws.freeze_panes = "B4"


def write_bootstrap_values(path: Path, gt: GroundTruth, groups: list[Group], results: dict[str, Any],
                           draws: Draws) -> Path:
    """All bootstrap values (one column per group | scope | subset) on the shared draws."""
    columns = []
    for group in groups:
        for scope, _, r in _scope_rows(group, results[group.name]):
            if r:
                for which in SUBSETS:
                    columns.append((f"{group.name} | {scope} | {which}", r[which]))
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.writer(handle, delimiter=";")
        writer.writerow([f"GT {gt.name}; draws {draws.path.name if draws.path else ''}"] + [c for c, _ in columns])
        for label, key in (("point", "acc"), ("bca_lo", "ci_lo"), ("bca_hi", "ci_hi"), ("percentile_lo", "p_lo"),
                           ("percentile_hi", "p_hi")):
            writer.writerow([label] + [_csv_number(x[key]) for _, x in columns])
        for b in range(draws.D.shape[0]):
            writer.writerow([f"draw {b + 1}"] + [_csv_number(x["boots"][b]) for _, x in columns])
    return path


def _csv_number(value: Any) -> str:
    return "" if value is None or (isinstance(value, float) and np.isnan(value)) else repr(float(value))


# -- run ----------------------------------------------------------------------------

@dataclass
class Evaluation:
    gt: GroundTruth
    groups: list[Group]
    results: dict[str, dict[str, Any]]
    issues: list[dict[str, Any]]
    draws: Draws
    files: dict[str, Path] = field(default_factory=dict)


@dataclass
class Scan:
    files: list[ResultFile]
    groups: list[Group]
    issues: list[dict[str, Any]]


def scan_results(gt: GroundTruth, result_paths: Iterable[Path | str],
                 group_by: Sequence[str] = ("model", "prompt", "mode"), statistic: str = "auto",
                 sheet: str = "Sheet1") -> Scan:
    """Read the result files and form groups and batches (no bootstrap yet)."""
    issues: list[dict[str, Any]] = []
    files = []
    for path in find_result_files(result_paths):
        try:
            f = read_result_file(path, gt, issues, sheet)
        except Exception as exc:  # a broken or locked workbook must not stop the others
            issues.append(dict(type="skipped", file=path.name, detail=f"{type(exc).__name__}: {exc}"))
            continue
        if f is None:
            issues.append(dict(type="skipped", file=path.name, detail="no SAP/Teamcenter + Predicted_Label rows "
                                                                    "matching the ground truth"))
        else:
            files.append(f)
    groups = build_groups(files, group_by, statistic) if files else []
    by_file = {f.path.name: g.name for g in groups for b in g.batches for f in b.files}
    for issue in issues:
        issue.setdefault("group", by_file.get(issue.get("file", ""), ""))
    return Scan(files, groups, issues)


def evaluate(gt: GroundTruth, result_paths: Iterable[Path | str], out_dir: Path | str | None = None,
             group_by: Sequence[str] = ("model", "prompt", "mode"), statistic: str = "auto",
             stratify: bool = True, labels: str = "en", matrix: str = "mean", sheet: str = "Sheet1",
             draws_dir: Path | str | None = None, scan: Scan | None = None) -> Evaluation:
    scan = scan or scan_results(gt, result_paths, group_by, statistic, sheet)
    if not scan.files:
        raise ValueError("No result files with Baugruppen of the ground truth found.")
    groups, issues = scan.groups, scan.issues
    out = Path(out_dir) if out_dir else Path.cwd()
    draws = get_draws(strata_for(groups, stratify), Path(draws_dir) if draws_dir else out, gt.name)
    results = {g.name: evaluate_group(gt, g, draws) for g in groups}
    evaluation = Evaluation(gt, groups, results, issues, draws)
    if out_dir is not None:
        evaluation.files["excel"] = write_excel(out / f"Evaluation_{gt.name}.xlsx", gt, groups, results, issues,
                                                labels, matrix)
        svg = out / f"Evaluation_{gt.name}_confusion.svg"
        svg.write_text(evaluation_svg(evaluation, labels, total=matrix == "sum"), encoding="utf-8")
        evaluation.files["svg"] = svg
        evaluation.files["bootstrap"] = write_bootstrap_values(out / f"Bootstrap_Werte_{gt.name}.csv", gt, groups,
                                                               results, draws)
        evaluation.files["draws"] = draws.path or out
    return evaluation


def evaluation_svg(evaluation: Evaluation, labels: str = "en", total: bool = False) -> str:
    panels = [dict(title=g.name, predictions=g.predictions_per_bg(), result=evaluation.results[g.name]["overall"],
                   runs=(evaluation.results[g.name]["overall"] or {}).get("all", {}).get("runs"))
              for g in evaluation.groups]
    return confusion_svg(evaluation.gt, panels, labels, total)


def _json(value: Any) -> Any:
    if isinstance(value, dict):
        return {k: _json(v) for k, v in value.items() if k != "boots"}
    if isinstance(value, (list, tuple)):
        return [_json(v) for v in value]
    return _clean(value)


def summary(evaluation: Evaluation, labels: str = "en", total: bool = False) -> dict[str, Any]:
    """Everything the evaluation page shows, JSON-ready (NaN -> null)."""
    gt = evaluation.gt
    groups = []
    for group in evaluation.groups:
        res = evaluation.results[group.name]
        scopes = []
        for scope, batch, r in _scope_rows(group, res):
            if r:
                scopes.append(dict(scope=scope, n_bg=len(batch.keys) if batch else len(group.keys),
                                   runs=r["all"]["runs"], statistic=r["all"]["statistic"],
                                   subsets={w: _json(r[w]) for w in SUBSETS}))
        groups.append(dict(name=group.name, statistic=group.statistic, notes=group.notes,
                           batches=[dict(n_bg=len(b.keys), runs=len(b.files), files=[f.path.name for f in b.files])
                                    for b in group.batches], scopes=scopes))
    return _json(dict(gt=gt.name, n_gt=len(gt.labels), groups=groups, runs=run_rows(gt, evaluation.groups),
                      stability=stability_rows(gt, evaluation.groups),
                      checks=checks_rows(gt, evaluation.groups, evaluation.issues),
                      svg=evaluation_svg(evaluation, labels, total),
                      draws=dict(strata=[len(s) for s in evaluation.draws.strata], b=int(evaluation.draws.D.shape[0]),
                                 file=evaluation.draws.path.name if evaluation.draws.path else "")))


def scan_summary(scan: Scan) -> dict[str, Any]:
    """What the page shows before the evaluation: groups, batches, runs and missing predictions."""
    count = {kind: sum(1 for i in scan.issues if i.get("type") == kind) for kind in
             ("empty", "invalid", "duplicate", "not_in_gt", "skipped")}
    return dict(groups=[dict(name=g.name, statistic=g.statistic, notes=g.notes,
                             batches=[dict(n_bg=len(b.keys), runs=len(b.files), files=[f.path.name for f in b.files])
                                      for b in g.batches]) for g in scan.groups],
                files=len(scan.files), counts=count,
                empty=[dict(group=i.get("group", ""), file=i.get("file", ""), bg=i.get("bg", ""),
                            folder=i.get("folder", ""), status=i.get("status", ""))
                       for i in scan.issues if i.get("type") == "empty"],
                skipped=[dict(file=i.get("file", ""), detail=i.get("detail", ""))
                         for i in scan.issues if i.get("type") == "skipped"])


def _pct(value: float) -> str:
    return "–" if value is None or np.isnan(value) else f"{value * 100:.1f} %"


def _num(value: float) -> str:
    return "–" if value is None or np.isnan(value) else f"{value:.2f}"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Evaluate batch classification results against a ground truth.")
    parser.add_argument("--gt", required=True, type=Path, help="R1.md or Excel with the ground truth")
    parser.add_argument("--gt-name", help="default from the file name (R2.md -> R2)")
    parser.add_argument("--results", required=True, nargs="+", type=Path, help="result files or folders")
    parser.add_argument("--out", type=Path, default=Path("evaluation"))
    parser.add_argument("--group-by", default="model,prompt,mode",
                        help="comma list of model, prompt, mode, folder (default model,prompt,mode)")
    parser.add_argument("--statistic", choices=["auto", "per-run", "per-bg"], default="auto")
    parser.add_argument("--no-stratify", action="store_true", help="draw over all Baugruppen together")
    parser.add_argument("--labels", choices=["en", "de"], default="en",
                        help="abbreviations and texts: en (MAS, RU, ...) or de (LE, RE, ...)")
    parser.add_argument("--matrix", choices=["mean", "sum", "both", "none"], default="mean")
    parser.add_argument("--sheet", default="Sheet1")
    args = parser.parse_args(argv)
    group_by = [part.strip() for part in args.group_by.split(",") if part.strip()]
    if not set(group_by) <= {"model", "prompt", "mode", "folder"}:
        parser.error("--group-by: use model, prompt, mode, folder")
    gt = load_gt(args.gt, args.gt_name)
    for text in gt.issues:
        print("! " + text)
    print(f"GT {gt.name}: {len(gt.labels)} Baugruppen ({sum(gt.ambiguous(k) for k in gt.labels)} ambiguous)"
          + (f", {len(gt.excluded)} excluded" if gt.excluded else ""))
    ev = evaluate(gt, args.results, args.out, group_by, args.statistic, not args.no_stratify, args.labels,
                  args.matrix, args.sheet)
    for group in ev.groups:
        res = ev.results[group.name]
        print(f"\n{group.name}: {len(group.batches)} batch(es), runs "
              f"{', '.join(str(len(b.files)) for b in group.batches)}, statistic {group.statistic}")
        for scope, batch, r in _scope_rows(group, res):
            if r:
                x = r["all"]
                print(f"  {scope:9s} n={x['n']:4d}: accuracy {_pct(x['acc'])} (SD {_num(x['sd'])} pp, "
                      f"CI {_pct(x['ci_lo'])}–{_pct(x['ci_hi'])}), unambiguous {_pct(r['unambiguous']['acc'])}, "
                      f"ambiguous {_pct(r['ambiguous']['acc'])}")
        for note in group.notes:
            print(f"  ! {note}")
    empty = [i for i in ev.issues if i["type"] == "empty"]
    if empty:
        print(f"\n! {len(empty)} empty predictions (left out of their run) - see sheet Checks; "
              "re-run them first with batch_classification.py --resume <result file>:")
        for issue in empty[:30]:
            print(f"   {issue['group']} | {issue['file']} | {issue['bg']} | {issue.get('folder', '')}")
        if len(empty) > 30:
            print(f"   … {len(empty) - 30} more")
    print()
    for kind, path in ev.files.items():
        print(f"{kind}: {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
