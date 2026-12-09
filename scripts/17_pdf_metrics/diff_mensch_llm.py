"""
Differenz-Intervalle LLM − Mensch (je BG, Gl. 2) aus den gespeicherten Bootstrap-Werten, ohne neu zu rechnen.

Liest Bootstrap_Werte_Wiederhollaeufe_<GT>.xlsx (LLM, 10 Läufe) und Bootstrap_Werte_Mensch_<GT>.xlsx
(Spalten „Mensch je BG“). Je Modell und Teilmenge (alle / eindeutig / mehrdeutig): Differenz je Ziehung
X_b − Y_b, daraus Perzentil- und BCa-Intervall. BCa: Punktschätzer X − Y, Jackknife X_i − Y_i aus den Blättern
„Jackknife“ (BG fehlt in einer Spalte -> dort Punktschätzer dieser Spalte). Signifikant (5 %), wenn das
Intervall die 0 nicht enthält (eine Grenze, die bis auf Rundung genau 0 ist, zählt als „enthält 0“). Zusätzlich die Einzelintervalle (BCa) und die Überlappung Pro vs. andere Modelle.

Aufruf (in 00_Skripte):
  python diff_mensch_llm.py --dir "..\\05_Ergebnisse_R3" --gt-name R3 --scope 185
"""
import argparse
import sys
from pathlib import Path

import numpy as np
import openpyxl

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bootstrap_common as BC  # noqa: E402


EPS = 1e-9   # Rundungstoleranz für die Prüfung „0 im Intervall“


def read_values(path):
    """{(Quelle, Datensatz, Teilmenge): Boot} aus einer Bootstrap_Werte-Datei (Blätter Bootstrap + Jackknife)."""
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    rows = list(wb["Bootstrap"].iter_rows(values_only=True))
    head = [list(r) for r in rows[:3]]
    for h in head[:2]:                      # verbundene Zellen: Wert nach rechts fortschreiben
        for j in range(2, len(h)):
            if h[j] in (None, ""):
                h[j] = h[j - 1]
    start = next(i for i, r in enumerate(rows) if r[0] == "Ziehung") + 1
    draws = np.array([[np.nan if v is None else float(v) for v in r[1:]] for r in rows[start:]
                      if r[0] is not None], float)
    point_row = next(r for r in rows if r[0] == "Punktschätzer")
    jr = list(wb["Jackknife"].iter_rows(values_only=True))
    jhead = [r for r in jr[:3]]
    jstart = next(i for i, r in enumerate(jr) if r[0] == "ohne Baugruppe") + 1
    jkeys = [str(r[0]) for r in jr[jstart:] if r[0] is not None]
    out = {}
    for j in range(1, len(head[0])):
        key = (str(head[0][j]).strip(), str(head[1][j]).replace(" BG", "").strip(), str(head[2][j]).strip())
        jk = next((c for c in range(1, len(jhead[0]))
                   if (str(jhead[0][c]).strip(), str(jhead[1][c]).replace(" BG", "").strip(),
                       str(jhead[2][c]).strip()) == key), None)
        ks, jv = [], []
        if jk is not None:
            for i, k in enumerate(jkeys):
                v = jr[jstart + i][jk]
                if v is not None:
                    ks.append(k)
                    jv.append(float(v))
        p = point_row[j]
        out[key] = BC.Boot(draws[:, j - 1], np.nan if p is None else float(p), jv, ks)
    return out


def pct(x):
    return "" if x is None or np.isnan(x) else f"{x * 100:.1f}"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dir", required=True, help="Ordner mit den Bootstrap_Werte-Dateien")
    ap.add_argument("--gt-name", default="R3")
    ap.add_argument("--scope", default="185", choices=["185", "115"])
    a = ap.parse_args(argv)
    d = Path(a.dir)
    llm = read_values(d / f"Bootstrap_Werte_Wiederhollaeufe_{a.gt_name}.xlsx")
    hum = read_values(d / f"Bootstrap_Werte_Mensch_{a.gt_name}.xlsx")
    subs = ["alle", "eindeutig", "mehrdeutig"]
    models = list(dict.fromkeys(q for (q, s, t) in llm if s == a.scope))
    rows = []

    print(f"\nEinzelintervalle ({a.scope} BG), in %: Punktschätzer, BCa, Perzentil")
    for q in ["Mensch je BG"] + models:
        src = hum if q == "Mensch je BG" else llm
        for t in subs:
            b = src.get((q, a.scope, t))
            if b is None:
                continue
            lo, hi = BC.ci(b)
            plo, phi = BC.ci_perc(b)
            print(f"  {q:22s} {t:10s} {pct(b.point):>5}  BCa [{pct(lo)}; {pct(hi)}]  Perz. [{pct(plo)}; {pct(phi)}]")
            rows.append(("Einzel", q, t, b.point, lo, hi, plo, phi, ""))

    print(f"\nDifferenz LLM − Mensch je BG ({a.scope} BG), in Prozentpunkten; * = signifikant (0 nicht im Intervall)")
    n_sig = {"BCa": 0, "Perz.": 0}
    for q in models:
        for t in subs:
            x, y = llm.get((q, a.scope, t)), hum.get(("Mensch je BG", a.scope, t))
            if x is None or y is None:
                continue
            dd = BC.diff(x, y)
            lo, hi = BC.ci(dd)
            plo, phi = BC.ci_perc(dd)
            # Grenze genau 0 (bis auf Rundung, z. B. −4e−16) zählt als „0 im Intervall“ -> nicht signifikant
            s_b = not (lo <= EPS and hi >= -EPS)
            s_p = not (plo <= EPS and phi >= -EPS)
            n_sig["BCa"] += s_b
            n_sig["Perz."] += s_p
            flag = "" if s_b == s_p else "  <- Signifikanz unterschiedlich!"
            lo, hi, plo, phi = (0.0 if abs(v) < EPS else v for v in (lo, hi, plo, phi))
            print(f"  {q:22s} {t:10s} {dd.point * 100:+6.1f}  BCa [{lo * 100:+.1f}; {hi * 100:+.1f}]{'*' if s_b else ' '}"
                  f"  Perz. [{plo * 100:+.1f}; {phi * 100:+.1f}]{'*' if s_p else ' '}{flag}")
            rows.append(("Differenz LLM − Mensch", q, t, dd.point, lo, hi, plo, phi,
                         ("signifikant" if s_b else "n. s.") + ("" if s_b == s_p else " (Perzentil anders)")))
    print(f"  signifikant: BCa {n_sig['BCa']}, Perzentil {n_sig['Perz.']} von {len(models) * len(subs)}")

    pro = next((m for m in models if "Pro" in m), None)
    if pro:
        print(f"\nÜberlappung der Einzelintervalle (BCa, alle) mit {pro}:")
        plo_, phi_ = BC.ci(llm[(pro, a.scope, "alle")])
        for q in models:
            if q == pro:
                continue
            lo, hi = BC.ci(llm[(q, a.scope, "alle")])
            print(f"  {q:22s} [{lo * 100:.2f}; {hi * 100:.2f}] vs Pro [{plo_ * 100:.2f}; {phi_ * 100:.2f}]: "
                  f"{'überlappt' if hi >= plo_ and lo <= phi_ else 'keine Überlappung'}")

    from openpyxl import Workbook
    wb = Workbook()
    ws = wb.active
    ws.title = "Differenzen"
    ws.append(["Art", "Quelle", "Teilmenge", "Punktschätzer", "BCa 2,5 %", "BCa 97,5 %", "Perzentil 2,5 %",
               "Perzentil 97,5 %", "Signifikanz (BCa)"])
    for r in rows:
        ws.append([r[0], r[1], r[2]] + [None if v is None or np.isnan(v) else float(v) for v in r[3:8]] + [r[8]])
    for row in ws.iter_rows(min_row=2, min_col=4, max_col=8):
        for c in row:
            c.number_format = "0.0%"
    for col, w in zip("ABCDEFGHI", (24, 22, 12, 13, 11, 11, 14, 14, 26)):
        ws.column_dimensions[col].width = w
    out = BC._save(wb, d / f"Differenzen_Mensch_LLM_{a.gt_name}.xlsx")
    print(f"\n-> {out}")


if __name__ == "__main__":
    main()
