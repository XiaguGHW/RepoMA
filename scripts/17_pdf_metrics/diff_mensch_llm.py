"""
Differenz-Intervalle LLM − Mensch (je BG, Gl. 2) aus den gespeicherten Bootstrap-Werten, ohne neu zu rechnen.

Liest Bootstrap_Werte_Wiederhollaeufe_<GT>.xlsx (LLM, 10 Läufe) und Bootstrap_Werte_Mensch_<GT>.xlsx
(Spalten „Mensch je BG“). Je Modell und Teilmenge (alle / eindeutig / mehrdeutig): Differenz je Ziehung
X_b − Y_b, daraus Perzentil- und BCa-Intervall. BCa: Punktschätzer X − Y, Jackknife X_i − Y_i aus den Blättern
„Jackknife“ (BG fehlt in einer Spalte -> dort Punktschätzer dieser Spalte). Signifikant (5 %), wenn das
Intervall die 0 nicht enthält (eine Grenze, die bis auf Rundung genau 0 ist, zählt als „enthält 0“). Zusätzlich die Einzelintervalle (BCa) und die Überlappung Pro vs. andere Modelle.

Neu (16.12.2026): auch Differenzen zwischen den LLMs (alle Paare) und p-Werte mit Holm-Korrektur.
p-Wert: zweiseitig, aus der Umkehrung der BCa-Abbildung (bootstrap_common.p_bca), d. h. p < 0,05 genau dann,
wenn 0 nicht im 95-%-BCa-Intervall liegt (bis auf Grenzfälle durch die Quantil-Interpolation, die gemeldet werden).
Holm (1979) je Familie = Art des Vergleichs × Teilmenge: LLM − Mensch (5 Tests je Teilmenge) und LLM − LLM
(10 Tests je Teilmenge), getrennt für alle / eindeutig / mehrdeutig.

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
            rows.append(("Einzel", q, t, b.point, lo, hi, plo, phi))

    def compare(art, pairs):
        """pairs: [(Name, x, y)] -> Zeilen mit BCa, Perzentil, p, p_Holm (Holm je Teilmenge)."""
        res = []
        for name, t, x, y in pairs:
            dd = BC.diff(x, y)
            lo, hi = BC.ci(dd)
            plo, phi = BC.ci_perc(dd)
            p = BC.p_bca(dd, dd.point, dd.jack)
            # Grenze genau 0 (bis auf Rundung) -> nicht signifikant; fehlende Werte (NaN) -> nicht signifikant
            s_b = bool(np.isfinite(lo) and np.isfinite(hi) and not (lo <= EPS and hi >= -EPS))
            s_p = bool(np.isfinite(plo) and np.isfinite(phi) and not (plo <= EPS and phi >= -EPS))
            res.append(dict(art=art, name=name, t=t, d=dd, lo=lo, hi=hi, plo=plo, phi=phi, p=p, s_b=s_b, s_p=s_p))
        for t in subs:
            fam = [r for r in res if r["t"] == t]
            for r, ph in zip(fam, BC.holm([r["p"] for r in fam])):
                r["ph"] = ph
        return res

    def show(title, res):
        print(f"\n{title} ({a.scope} BG), in Prozentpunkten; * = 0 nicht im BCa-Intervall; "
              f"p = BCa-p-Wert, p_Holm = Holm je Teilmenge; H = signifikant nach Holm")
        for r in res:
            lo, hi, plo, phi = (0.0 if abs(v) < EPS else v for v in (r["lo"], r["hi"], r["plo"], r["phi"]))
            warn = []
            if r["s_b"] != r["s_p"]:
                warn.append("Perzentil anders")
            if np.isfinite(r["p"]) and r["s_b"] != (r["p"] < 0.05):
                warn.append("Grenzfall p/Intervall")
            print(f"  {r['name']:42s} {r['t']:10s} {r['d'].point * 100:+6.1f}  BCa [{lo * 100:+.1f}; {hi * 100:+.1f}]"
                  f"{'*' if r['s_b'] else ' '}  p {r['p']:.4f}  p_Holm {r['ph']:.4f}{' H' if r['ph'] < 0.05 else '  '}"
                  f"{'  <- ' + ', '.join(warn) if warn else ''}")
            rows.append((r["art"], r["name"], r["t"], r["d"].point, lo, hi, plo, phi, r["p"], r["ph"],
                         ("signifikant" if r["s_b"] else "n. s."), ("signifikant" if r["ph"] < 0.05 else "n. s."),
                         ", ".join(warn)))
        for t in subs:
            fam = [r for r in res if r["t"] == t]
            print(f"  {t}: ohne Korrektur {sum(r['s_b'] for r in fam)}, nach Holm {sum(r['ph'] < 0.05 for r in fam)}"
                  f" von {len(fam)} signifikant")

    pairs_h = [(q, t, llm[(q, a.scope, t)], hum[("Mensch je BG", a.scope, t)]) for q in models for t in subs
               if (q, a.scope, t) in llm and ("Mensch je BG", a.scope, t) in hum]
    show("Differenz LLM − Mensch je BG", compare("Differenz LLM − Mensch", pairs_h))
    pairs_l = [(f"{q1} − {q2}", t, llm[(q1, a.scope, t)], llm[(q2, a.scope, t)])
               for i, q1 in enumerate(models) for q2 in models[i + 1:] for t in subs
               if (q1, a.scope, t) in llm and (q2, a.scope, t) in llm]
    show("Differenz LLM − LLM", compare("Differenz LLM − LLM", pairs_l))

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
               "Perzentil 97,5 %", "p (BCa)", "p (Holm)", "Signifikanz ohne Korrektur", "Signifikanz nach Holm",
               "Hinweis"])
    num = lambda v: None if v is None or (isinstance(v, float) and np.isnan(v)) else float(v)  # noqa: E731
    for r in rows:
        if r[0] == "Einzel":
            ws.append([r[0], r[1], r[2]] + [num(v) for v in r[3:8]])
        else:
            ws.append([r[0], r[1], r[2]] + [num(v) for v in r[3:10]] + list(r[10:13]))
    for row in ws.iter_rows(min_row=2, min_col=4, max_col=8):
        for c in row:
            c.number_format = "0.0%"
    for row in ws.iter_rows(min_row=2, min_col=9, max_col=10):
        for c in row:
            c.number_format = "0.0000"
    for col, w in zip("ABCDEFGHIJKLM", (24, 42, 12, 13, 11, 11, 14, 14, 10, 10, 24, 22, 26)):
        ws.column_dimensions[col].width = w
    out = BC._save(wb, d / f"Differenzen_Mensch_LLM_{a.gt_name}.xlsx")
    print(f"\n-> {out}")


if __name__ == "__main__":
    main()
