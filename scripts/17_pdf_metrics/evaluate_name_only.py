"""Auswertung der Baseline „nur Benennung“ (P3, Einzellauf, 185 BG) gegen den P3-Einzellauf mit nativer Eingabe.

Je Modell: Accuracy (alle / eindeutig / mehrdeutig) mit BCa-Intervall für „nur Benennung“ und für P3 nativ
(GPT-5.5: Bild, DeepSeek: Text, sonst PDF; wie Tabelle 5.2/5.3), Differenz Benennung − nativ mit BCa-Intervall,
p-Wert (Umkehrung der BCa-Abbildung) und Holm über die Modelle. Dieselben Bootstrap-Ziehungen wie die übrigen
Auswertungen (Bootstrap_Ziehungen_<GT>.csv im Ergebnisordner).

Aufruf (in 00_Skripte):
  python evaluate_name_only.py --gt R3.md --names "..\\07_Name_only" --native "..\\01_Prompt_P1-P4" --native "..\\02_Input_P3" --draws-dir "..\\05_Ergebnisse_R3"
"""
import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import evaluate_r1 as R                    # noqa: E402
import evaluate_r1_ergebnisse as ER        # noqa: E402
import bootstrap_common as BC              # noqa: E402

EPS = 1e-12


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--gt", required=True)
    ap.add_argument("--gt-name", default=None)
    ap.add_argument("--names", action="append", required=True, help="Ordner mit name_only_P3_*.xlsx")
    ap.add_argument("--native", action="append", default=[], help="Ordner mit P3-Einzelläufen (Prompt- und Eingabevergleich)")
    ap.add_argument("--draws-dir", required=True, help="Ordner mit Bootstrap_Ziehungen_<GT>.csv (z. B. 05_Ergebnisse_R3)")
    ap.add_argument("--out", default=None)
    a = ap.parse_args(argv)
    gt_name = a.gt_name or Path(a.gt).stem
    gt, pe, _ = R.load_gt(a.gt)
    draws = BC.get_draws(gt, pe, set(R.cm.MAIN_115), a.draws_dir, gt_name)
    main_keys = set(R.cm.MAIN_115)
    issues = []

    # nur Benennung
    names = {}
    for f in ER.files_in(a.names):
        if "name_only" not in f.name.lower():
            continue
        m = R.E.model_name(f)
        if m not in ER.MODELS:
            print(f"  ! Modell nicht erkannt: {f.name}")
            continue
        run = R.read_predictions(f, "Sheet1", f"{m} | {f.name}", gt, pe, issues)
        if run:
            names[m] = (f, run)          # bei mehreren Dateien gilt die letzte (Dateiname sortiert = Zeitstempel)
    # nativ P3
    native_files = [f for f in ER.files_in(a.native) if "name_only" not in f.name.lower()]
    P, _ = ER.load_runs(native_files, gt, pe, issues, "prompt")
    I, _ = ER.load_runs(native_files, gt, pe, issues, "input")

    def native(m):
        out, src = {}, []
        for ds in ("main", "supp"):
            lst = P.get((m, "P3", ER.pref(m), ds)) or I.get((m, "P3", ER.pref(m), ds)) or []
            if lst:
                f, run = lst[-1]
                out[ds] = [run]
                src.append(f.name)
        return out, src

    filt = {"alle": None, "eindeutig": lambda k: len(gt[k][1]) == 1, "mehrdeutig": lambda k: len(gt[k][1]) > 1}
    rows, diffs = [], []
    for m in ER.MODELS:
        if m not in names:
            continue
        f, run = names[m]
        rb = {"main": [{k: v for k, v in run.items() if k in main_keys}], "supp": [{k: v for k, v in run.items() if k not in main_keys}]}
        rb = {k: v for k, v in rb.items() if v[0]}
        nb, nsrc = native(m)
        for sub, kf in filt.items():
            sN = ER.stats(gt, rb, kf, draws, "185")
            sP = ER.stats(gt, nb, kf, draws, "185") if nb else None
            row = dict(Modell=m, Teilmenge=sub, n=sN["n"] if sN else 0,
                       Benennung=sN["acc"] * 100 if sN else np.nan,
                       Benennung_lo=sN["lo"] * 100 if sN else np.nan, Benennung_hi=sN["hi"] * 100 if sN else np.nan,
                       Nativ=sP["acc"] * 100 if sP else np.nan,
                       Nativ_lo=sP["lo"] * 100 if sP else np.nan, Nativ_hi=sP["hi"] * 100 if sP else np.nan,
                       Datei_Benennung=f.name, Datei_nativ=", ".join(nsrc))
            if sN and sP:
                d = BC.diff(sN["boots"], sP["boots"])
                lo, hi = BC.ci(d)
                p = BC.p_bca(d, d.point, d.jack)
                row.update(Differenz=d.point * 100, Diff_lo=lo * 100, Diff_hi=hi * 100, p=p)
                if sub == "alle":
                    diffs.append(row)
            rows.append(row)
    for r, ph in zip(diffs, BC.holm([r["p"] for r in diffs])):
        r["p_Holm"] = ph
    print("\nNur Benennung vs. P3 nativ (Einzelläufe, 185 BG), Accuracy in %, 95 % BCa")
    for r in rows:
        line = (f"  {r['Modell']:18s} {r['Teilmenge']:10s} n={r['n']:3d}  Benennung {r['Benennung']:5.1f} "
                f"[{r['Benennung_lo']:.1f}; {r['Benennung_hi']:.1f}]   nativ {r['Nativ']:5.1f} [{r['Nativ_lo']:.1f}; {r['Nativ_hi']:.1f}]")
        if "Differenz" in r:
            line += f"   Diff {r['Differenz']:+5.1f} [{r['Diff_lo']:+.1f}; {r['Diff_hi']:+.1f}]"
            if "p_Holm" in r:
                line += f"  p {r['p']:.4f}  p_Holm {r['p_Holm']:.4f}{' H' if r['p_Holm'] < 0.05 else ''}"
        print(line)
    missing = [m for m in ER.MODELS if m not in names]
    if missing:
        print("  fehlende Modelle (keine name_only-Datei):", ", ".join(missing))
    probs = [i for i in issues if "name_only" in str(i.get("Modell", ""))]
    if probs:
        print(f"  Hinweise zu den name_only-Dateien: {len(probs)} (siehe Blatt Hinweise)")
    out = Path(a.out) if a.out else Path(a.draws_dir) / f"Name_only_{gt_name}.xlsx"
    with pd.ExcelWriter(out) as w:
        pd.DataFrame(rows).round(4).to_excel(w, sheet_name="Ergebnisse", index=False)
        pd.DataFrame(issues).to_excel(w, sheet_name="Hinweise", index=False)
    print(f"\nAusgabe: {out}")


if __name__ == "__main__":
    main()
