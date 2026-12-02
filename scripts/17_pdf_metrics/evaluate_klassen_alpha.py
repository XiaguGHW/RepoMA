"""
Klassenweise Accuracy (mit Bootstrap) und Krippendorffs Alpha – Menschen und 10-Run-Konfigurationen.

Absprache mit dem Betreuer (01.12.2026):
- Klassenweise Accuracy nur auf eindeutigen Baugruppen (genau ein zulässiges Label), gruppiert nach diesem Label
  (= Anteil korrekter Klassifikationen je Referenzklasse). Mehrdeutige Baugruppen als Liste darunter
  (Zeile je Labelmenge, Verteilung der Vorhersagen), wie in den Konfusionsmatrizen. Kein Prec/Rec/F1.
- Bootstrap mit den gemeinsamen Ziehungen (bootstrap_common.py); alle 2000 Werte je Klasse werden gespeichert.
- Krippendorffs Alpha (nominal) und klassenweises Alpha (je Klasse binär: Klasse vs. Rest) auf den eindeutigen
  Baugruppen: Einheiten = Baugruppen, Kodierer = Workshop-Teilnehmende (Menschen) bzw. die 10 Läufe (LLM).
  Fehlende Werte erlaubt; Baugruppen mit weniger als zwei Werten fallen heraus. Nicht erkannte Labels zählen
  als eigener Wert.

Menschen: Accuracy je BG gleich gewichtet (Anteil korrekter Klassifikationen je BG, Mittel über die BG;
entspricht „Mensch je BG“ in Mensch_Accuracy und Gl. (2) im Paper). LLM: Accuracy je Lauf über die BG der Klasse, dann Mittel
über die Läufe (wie evaluate_r1.py). 185 BG: Lauf i (115) und Lauf i (70) bilden Kodierer i.

Aufruf (in 00_Skripte):
  python evaluate_klassen_alpha.py --gt R3.md --zehn "..\\03_Wiederholung_10runs" --mensch $ws
         --blatt "Klassifikation_Übersicht_Gesamt" --out "..\\05_Ergebnisse_R3"
Ausgabe: Klassen_Alpha_R3.xlsx, Bootstrap_Werte_Klassen_R3.xlsx
"""
import argparse
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bootstrap_common as BC  # noqa: E402
import evaluate_pdf_results as E  # noqa: E402
import evaluate_r1 as R  # noqa: E402
import fill_mehrdeutig_mensch as FM  # noqa: E402

cm = R.cm
CL = R.COL_ORDER
AB = R.ABBR


# ------------------------------------------------------------------ Krippendorff
def alpha_nominal(units):
    """units: Liste von Wertelisten je Einheit (nur vorhandene Werte). Nominales Alpha nach Krippendorff."""
    o = defaultdict(float)
    for vals in units:
        m = len(vals)
        if m < 2:
            continue
        cnt = Counter(vals)
        for c in cnt:
            for k in cnt:
                o[c, k] += cnt[c] * (cnt[k] - (c == k)) / (m - 1)
    nc = defaultdict(float)
    for (c, k), v in o.items():
        nc[c] += v
    n = sum(nc.values())
    if n <= 1:
        return np.nan, 0
    do = sum(v for (c, k), v in o.items() if c != k) / n
    de = sum(nc[c] * nc[k] for c in nc for k in nc if c != k) / (n * (n - 1))
    return (1 - do / de if de > 0 else np.nan), n


def alpha_block(units):
    """Gesamt-Alpha und klassenweises (binäres) Alpha."""
    a, n = alpha_nominal(units)
    res = {"gesamt": (a, n, sum(1 for u in units if len(u) >= 2))}
    for c in CL:
        ab, _ = alpha_nominal([[v == c for v in u] for u in units])
        res[c] = (ab, sum(1 for u in units for v in u if v == c))
    return res


# ------------------------------------------------------------------ Daten
def human_source(ann, keys):
    """{BG: [(Kodierer, Label)]}"""
    return {k: [(p, lab) for p, lab, _, _ in ann.get(k, [])] for k in keys if ann.get(k)}


def llm_source(runs, keys):
    return {k: [(i, run[k]) for i, run in enumerate(runs) if k in run] for k in keys
            if any(k in run for run in runs)}


def class_table(gt, src, keys, scope, draws, kind, nruns=None):
    """Klassenweise Accuracy (eindeutig) + Liste der mehrdeutigen Labelmengen + Gesamtwerte."""
    eind = [k for k in keys if len(gt[k][1]) == 1 and k in src]
    rows, boots = [], {}

    def acc_boot(ks):
        if not ks:
            return np.nan, np.full(BC.B, np.nan)
        if kind == "mensch":
            # je BG gleich gewichtet (Gl. (2) im Paper): Anteil korrekter Urteile je BG, dann Mittel über die BG
            share = np.array([sum(R.correct(gt, k, lab) for _, lab in src[k]) / len(src[k]) for k in ks], float)
            return float(share.mean()), draws.boot_ratio(scope, ks, share, np.ones(len(ks)))
        M = np.full((len(ks), nruns), np.nan)
        for i, k in enumerate(ks):
            for r, lab in src[k]:
                M[i, r] = float(R.correct(gt, k, lab))
        with np.errstate(all="ignore"):
            point = float(np.nanmean(np.nanmean(M, axis=0)))
        return point, draws.boot_runs(scope, ks, M)

    for c in CL:
        ks = [k for k in eind if gt[k][0] == c]
        if not ks:
            continue
        cnt = Counter(lab for k in ks for _, lab in src[k])
        acc, b = acc_boot(ks)
        lo, hi = BC.ci(b)
        rows.append(dict(label=AB[c], allowed={c}, n=len(ks), cnt=cnt, nkl=sum(cnt.values()),
                         acc=acc, lo=lo, hi=hi))
        boots[AB[c]] = (acc, b)
    sets = defaultdict(list)
    for k in keys:
        if len(gt[k][1]) > 1 and k in src:
            sets[frozenset(gt[k][1])].append(k)
    mehr = []
    for s, ks in sorted(sets.items(), key=lambda x: (-len(x[1]), R.set_label(x[0]))):
        cnt = Counter(lab for k in ks for _, lab in src[k])
        # Anteil korrekter Urteile je BG, Mittel über die BG (bei LLM gleich, da jede BG gleich viele Läufe hat)
        acc = float(np.mean([sum(R.correct(gt, k, lab) for _, lab in src[k]) / len(src[k]) for k in ks]))
        mehr.append(dict(label=R.set_label(s), allowed=set(s), n=len(ks), cnt=cnt, nkl=sum(cnt.values()), acc=acc))
    summ = {}
    for name, ks in (("Acc strict (eindeutig)", eind),
                     ("Acc LS (mehrdeutig)", [k for k in keys if len(gt[k][1]) > 1 and k in src]),
                     ("Acc LS (alle)", [k for k in keys if k in src])):
        acc, b = acc_boot(ks)
        summ[name] = (acc, *BC.ci(b), len(ks))
        boots[name] = (acc, b)
    return rows, mehr, summ, boots


# ------------------------------------------------------------------ Excel
def write_excel(path, blocks, alphas, gt_name):
    from openpyxl import Workbook
    from openpyxl.utils import get_column_letter
    St = E.styles()
    Font, fill = St["Font"], St["fill"]
    blue, grey = fill("#0B4F9C"), fill("#D9D9D9")
    wb = Workbook()
    ws = wb.active
    ws.title = "Klassenweise Accuracy"
    ws.sheet_view.showGridLines = False
    ws.column_dimensions["A"].width = 2
    ws.column_dimensions["B"].width = 26
    for j in range(len(CL) + 6):
        ws.column_dimensions[get_column_letter(3 + j)].width = 9
    ws.column_dimensions[get_column_letter(3 + len(CL) + 2)].width = 11
    ws.column_dimensions[get_column_letter(3 + len(CL) + 3)].width = 16
    r = 2
    for title, rows, mehr, summ, kind in blocks:
        ws.cell(r, 2, title).font = Font(bold=True, size=13)
        r += 1
        unit = "n Klassif." if kind == "mensch" else "n Vorh. (Σ Läufe)"
        # „nicht erkannt“ nur zeigen, wenn es in diesem Block nicht erkannte Labels gibt
        has_other = any(k not in CL for x in rows + mehr for k in x["cnt"])
        head = (["Referenz ↓ / Vorhersage →"] + [AB[c] for c in CL] + (["nicht erkannt"] if has_other else [])
                + ["n BG", unit, "Accuracy", "95%-KI"])
        for j, h in enumerate(head):
            c = ws.cell(r, 2 + j, h)
            c.font = Font(bold=True)
            c.fill = grey
            c.alignment = St["center"]
        r += 1
        for part, lst in (("eindeutig", rows), ("mehrdeutig", mehr)):
            ws.cell(r, 2, "Eindeutig (Klasse = Referenz)" if part == "eindeutig" else
                    "Mehrdeutig (Labelmenge, nur Verteilung)").font = Font(bold=True, italic=True, color="595959")
            r += 1
            for x in lst:
                ws.cell(r, 2, x["label"]).font = Font(bold=True)
                for j, c in enumerate(CL):
                    v = x["cnt"].get(c, 0)
                    cell = ws.cell(r, 3 + j, v)
                    cell.alignment = St["center"]
                    if c in x["allowed"]:
                        cell.fill = blue
                        cell.font = Font(bold=True, color="FFFFFF")
                other = sum(v for k, v in x["cnt"].items() if k not in CL)
                vals = ([other] if has_other else []) + [x["n"], x["nkl"], f"{x['acc'] * 100:.1f} %"]
                if part == "eindeutig":
                    vals.append(f"[{x['lo'] * 100:.1f}; {x['hi'] * 100:.1f}]")
                for j, v in enumerate(vals):
                    ws.cell(r, 3 + len(CL) + j, v).alignment = St["center"]
                r += 1
        for name, (acc, lo, hi, n) in summ.items():
            ws.cell(r, 2, name).font = Font(bold=True, color="0B4F9C")
            ws.cell(r, 3, f"{acc * 100:.1f} %").font = Font(bold=True)
            ws.cell(r, 4, f"[{lo * 100:.1f}; {hi * 100:.1f}]")
            ws.cell(r, 6, f"n BG = {n}").font = Font(color="595959")
            r += 1
        r += 2
    notes = [f"Ground Truth {gt_name}; Label-Konfigurations-Baugruppen ausgeschlossen. Blau = zulässiges Label.",
             "Klassenweise Accuracy nur für eindeutige Baugruppen (Anteil korrekter Klassifikationen je Referenzklasse); "
             "mehrdeutige Baugruppen nur als Verteilung mit Allowed-Label-Set Accuracy.",
             "Menschen: Anteil korrekter Klassifikationen je BG, gemittelt über die BG (jede BG gleich gewichtet). "
             "LLM: Accuracy je Lauf, dann Mittel über die Läufe; "
             "Zellen = Anzahl Vorhersagen summiert über alle Läufe.",
             "95%-KI: gemeinsame Bootstrap-Ziehungen (Bootstrap_Ziehungen_<GT>.csv); alle 2000 Werte in "
             "Bootstrap_Werte_Klassen_<GT>.xlsx.", R.LEGEND]
    for i, t in enumerate(notes):
        ws.cell(r + i, 2, t).font = Font(italic=True, size=9, color="595959")

    wa = wb.create_sheet("Krippendorffs Alpha")
    wa.sheet_view.showGridLines = False
    wa.column_dimensions["A"].width = 2
    wa.column_dimensions["B"].width = 30
    head = ["Quelle", "Datensatz", "Kodierer", "BG (≥ 2 Werte)", "Werte", "α gesamt"] + [f"α {AB[c]}" for c in CL]
    for j, w in enumerate([30, 10, 10, 14, 9, 10] + [9] * len(CL)):
        wa.column_dimensions[get_column_letter(2 + j)].width = w
    wa.cell(2, 2, f"Krippendorffs Alpha (nominal) auf eindeutigen Baugruppen – Ground Truth {gt_name}").font = \
        Font(bold=True, size=13)
    for j, h in enumerate(head):
        c = wa.cell(4, 2 + j, h)
        c.font = Font(bold=True)
        c.fill = grey
        c.alignment = St["center"]
    r = 5
    for (name, scope, ncod), res in alphas:
        a, n, nu = res["gesamt"]
        vals = [name, scope, ncod, nu, int(round(n)), a] + [res[c][0] for c in CL]
        for j, v in enumerate(vals):
            cell = wa.cell(r, 2 + j, v if not (isinstance(v, float) and np.isnan(v)) else "–")
            cell.alignment = St["left"] if j == 0 else St["center"]
            if j >= 5 and isinstance(v, float) and not np.isnan(v):
                cell.number_format = "0.000"
        r += 1
    r += 1
    for i, t in enumerate([
            "Einheiten = eindeutige Baugruppen; Kodierer = Workshop-Teilnehmende (Mensch) bzw. Läufe 1–10 (LLM). "
            "Fehlende Werte zulässig; BG mit < 2 Werten fallen heraus.",
            "α gesamt: nominal über alle Klassen. α je Klasse: binär (Klasse vs. Rest) auf denselben Daten.",
            "Nicht erkannte Labels zählen als eigener Wert. „Werte“ = paarbare Werte n (Krippendorff).",
            "Kein Bezug zur Referenz: Alpha misst die Übereinstimmung der Kodierer untereinander.", R.LEGEND]):
        wa.cell(r + i, 2, t).font = Font(italic=True, size=9, color="595959")
    try:
        wb.save(path)
    except PermissionError:
        path = FM.save_safe(wb, Path(path)) or path
    return path


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--gt", required=True)
    ap.add_argument("--gt-name", default=None)
    ap.add_argument("--zehn", action="append", default=[], help="Ordner mit den 10-Run-Konfigurationen")
    ap.add_argument("--mensch", default=None, help="Workshop-Auswertung (TN-Spalten)")
    ap.add_argument("--blatt", default=None)
    ap.add_argument("--sheet", default="Sheet1")
    ap.add_argument("--klassen-modell", action="append", default=None,
                    help="Klassenweise Accuracy für diese Modelle (Teil des Namens); Standard: alle")
    ap.add_argument("--out", default=".")
    a = ap.parse_args(argv)
    if not a.gt_name:
        a.gt_name = (re.match(r"(R\d+)", Path(a.gt).stem, re.I) or [Path(a.gt).stem])[0].upper()
    gt, pe, gi = R.load_gt(a.gt)
    for i in gi:
        print("  !", i)
    draws = BC.get_draws(gt, pe, set(cm.MAIN_115), a.out, a.gt_name)
    s115 = set(cm.MAIN_115)
    keys = {"185": [k for k in gt if k not in pe]}
    keys["115"] = [k for k in keys["185"] if k in s115]

    blocks, alphas, bcols = [], [], {}
    if a.mensch:
        ann, info = FM.read_mensch(a.mensch, a.blatt)
        print(f"Mensch: {len(info['tn_cols'])} TN-Spalten, {sum(len(v) for v in ann.values())} Klassifikationen")
        for scope in ("185", "115"):
            src = human_source(ann, keys[scope])
            rows, mehr, summ, boots = class_table(gt, src, keys[scope], scope, draws, "mensch")
            blocks.append((f"Menschen (Workshop) – {scope} Baugruppen", rows, mehr, summ, "mensch"))
            for n, v in boots.items():
                bcols[f"Mensch | {scope} | {n}"] = v
            units = [[lab for _, lab in src[k]] for k in keys[scope] if len(gt[k][1]) == 1 and k in src]
            alphas.append((("Menschen (Workshop)", scope, len(info["tn_cols"])), alpha_block(units)))
    if a.zehn:
        issues = []
        data, _ = R.collect(a.zehn, a.sheet, gt, pe, issues)
        order = [m for m in R.MODEL_ORDER if m in data] + [m for m in data if m not in R.MODEL_ORDER]
        for m in order:
            for scope in ("185", "115"):
                rm, rs = data[m]["main"], data[m]["supp"]
                if not rm or (scope == "185" and not rs):
                    continue
                runs = R.build_runs(rm, rs, scope)
                src = llm_source(runs, keys[scope])
                units = [[lab for _, lab in src[k]] for k in keys[scope] if len(gt[k][1]) == 1 and k in src]
                alphas.append(((f"{m} (10 runs)", scope, len(runs)), alpha_block(units)))
                if a.klassen_modell is None or any(x.lower() in m.lower() for x in a.klassen_modell):
                    rows, mehr, summ, boots = class_table(gt, src, keys[scope], scope, draws, "llm", len(runs))
                    blocks.append((f"{m} – {scope} Baugruppen, {len(runs)} Läufe", rows, mehr, summ, "llm"))
                    for n, v in boots.items():
                        bcols[f"{m} | {scope} | {n}"] = v
    for (name, scope, ncod), res in alphas:
        g = res["gesamt"]
        print(f"  α {name:32} {scope}: {g[0]:.3f} (BG {g[2]}, Kodierer {ncod}) | "
              + " ".join(f"{AB[c]} {res[c][0]:.2f}" for c in CL if not np.isnan(res[c][0])))
    for title, rows, mehr, summ, _ in blocks:
        print(f"  {title}: " + ", ".join(f"{x['label']} {x['acc'] * 100:.1f}%" for x in rows))
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    p = write_excel(out / f"Klassen_Alpha_{a.gt_name}.xlsx", blocks, alphas, a.gt_name)
    print(f"-> {p}")
    if bcols:
        vp = BC.write_values(out / f"Bootstrap_Werte_Klassen_{a.gt_name}.xlsx", bcols,
                             [f"Ground Truth {a.gt_name}; Spalte = Quelle | Datensatz | Klasse (eindeutige BG) "
                              "bzw. Gesamtwert."] + BC.INFO)
        print(f"Bootstrap-Werte: {vp}")


if __name__ == "__main__":
    main()
