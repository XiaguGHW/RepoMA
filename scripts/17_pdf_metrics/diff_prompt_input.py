"""
Differenz-Intervalle zwischen Prompt-Varianten und zwischen Eingabeformen (Einzelläufe, 185 BG), aus den
gespeicherten Bootstrap-Werten – ohne neu zu rechnen (Frage aus dem Review, 18.12.2026).

Liest Bootstrap_Werte_Ergebnisse_<GT>.xlsx (von evaluate_r1_ergebnisse.py; Spalten „Modell | Datensatz | P1…P4 /
pdf / Bild / text“, alle BG). Je Modell:
  Prompt:  P2 − P1, P3 − P2, P4 − P3   (jeweils mit der nativen Eingabe, wie Tabelle 5.2)
  Eingabe: Bild − pdf, text − pdf, text − Bild   (P3, soweit vorhanden, wie Tabelle 5.3)
Differenz je Ziehung auf denselben Baugruppen, BCa-Intervall, p-Wert durch Umkehrung der BCa-Abbildung
(bootstrap_common.p_bca), Holm-Korrektur je Familie (Prompt-Vergleiche / Eingabe-Vergleiche, jeweils über alle Modelle).
Achtung: Einzelläufe – die Intervalle erfassen die Unsicherheit durch die Auswahl der Baugruppen, nicht die
Streuung zwischen Läufen.

Aufruf (in 00_Skripte):
  python diff_prompt_input.py --dir "..\\05_Ergebnisse_R3" --gt-name R3 --scope 185
"""
import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bootstrap_common as BC          # noqa: E402
from diff_mensch_llm import EPS, read_values   # noqa: E402

PROMPT_PAIRS = [("P2", "P1"), ("P3", "P2"), ("P4", "P3")]
INPUT_PAIRS = [("Bild", "pdf"), ("text", "pdf"), ("text", "Bild")]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dir", required=True)
    ap.add_argument("--gt-name", default="R3")
    ap.add_argument("--scope", default="185", choices=["185", "115"])
    ap.add_argument("--out", default=None)
    a = ap.parse_args(argv)
    d = Path(a.dir)
    vals = read_values(d / f"Bootstrap_Werte_Ergebnisse_{a.gt_name}.xlsx")
    models = list(dict.fromkeys(q for (q, s, t) in vals if s == a.scope))
    print("gefundene Spalten:", ", ".join(sorted({t for (q, s, t) in vals if s == a.scope})))

    def run(fam, pairs):
        res = []
        for m in models:
            for x, y in pairs:
                bx, by = vals.get((m, a.scope, x)), vals.get((m, a.scope, y))
                if bx is None or by is None:
                    continue
                dd = BC.diff(bx, by)
                lo, hi = BC.ci(dd)
                p = BC.p_bca(dd, dd.point, dd.jack)
                sig = bool(np.isfinite(lo) and np.isfinite(hi) and not (lo <= EPS and hi >= -EPS))
                res.append(dict(Familie=fam, Modell=m, Vergleich=f"{x} − {y}", Differenz=dd.point * 100,
                                lo=lo * 100, hi=hi * 100, p=p, sig=sig))
        for r, ph in zip(res, BC.holm([r["p"] for r in res])):
            r["p_Holm"] = ph
        return res

    rows = run("Prompt", PROMPT_PAIRS) + run("Eingabe", INPUT_PAIRS)
    for fam in ("Prompt", "Eingabe"):
        sub = [r for r in rows if r["Familie"] == fam]
        print(f"\n{fam} ({a.scope} BG, Einzelläufe), Prozentpunkte; * = 0 nicht im BCa-Intervall; H = nach Holm signifikant")
        for r in sub:
            print(f"  {r['Modell']:14s} {r['Vergleich']:10s} {r['Differenz']:+6.1f}  BCa [{r['lo']:+.1f}; {r['hi']:+.1f}]"
                  f"{'*' if r['sig'] else ' '}  p {r['p']:.4f}  p_Holm {r['p_Holm']:.4f}{' H' if r['p_Holm'] < 0.05 else ''}")
        print(f"  signifikant: ohne Korrektur {sum(r['sig'] for r in sub)}, nach Holm "
              f"{sum(r['p_Holm'] < 0.05 for r in sub)} von {len(sub)}")
    out = Path(a.out) if a.out else d / f"Differenzen_Prompt_Eingabe_{a.gt_name}.xlsx"
    df = pd.DataFrame([{**{k: v for k, v in r.items() if k not in ("lo", "hi", "sig")},
                        "BCa 2,5 %": r["lo"], "BCa 97,5 %": r["hi"],
                        "signifikant ohne Korrektur": "ja" if r["sig"] else "nein",
                        "signifikant nach Holm": "ja" if r["p_Holm"] < 0.05 else "nein"} for r in rows])
    df.round(4).to_excel(out, index=False)
    print(f"\nAusgabe: {out}")


if __name__ == "__main__":
    main()
