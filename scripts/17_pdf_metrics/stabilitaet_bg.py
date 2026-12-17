"""Baugruppen mit wechselnder Vorhersage über die Wiederholungsläufe (für Abschnitt 5.5).

Liest Detail_BG_R3.xlsx (Blatt „alle BG“, erzeugt von detail_bg_r1.py) und zählt je Modell:
  - BG, bei denen nicht alle Läufe dieselbe Klasse vorhersagen („wechselnd“),
  - davon mehrdeutige BG,
  - davon BG, bei denen „Kombinierte Einheit“ Primärlabel, zulässiges Label oder eine der Vorhersagen ist,
  - BG, die in allen Läufen falsch bzw. nur teilweise korrekt sind.
Zusätzlich die Liste der wechselnden BG mit ihren Vorhersagen.

Aufruf (im Ordner 00_Skripte):
    python stabilitaet_bg.py --detail "..\\05_Ergebnisse_R3\\Detail_BG_R3.xlsx" --out "..\\05_Ergebnisse_R3\\Stabilitaet_BG_R3.xlsx"
"""
import argparse
from collections import Counter

import pandas as pd


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--detail", required=True, help="Detail_BG_R3.xlsx")
    ap.add_argument("--blatt", default="alle BG")
    ap.add_argument("--out", default="Stabilitaet_BG_R3.xlsx")
    a = ap.parse_args()

    df = pd.read_excel(a.detail, sheet_name=a.blatt)
    lauf_cols = [c for c in df.columns if str(c).startswith("Lauf ")]
    if not lauf_cols:
        raise SystemExit("Keine Spalten 'Lauf 1' … gefunden – richtige Datei/Blatt?")
    prim = next(c for c in df.columns if str(c).startswith("Primärlabel"))
    weitere = next(c for c in df.columns if str(c).startswith("weitere zulässige"))

    rows, liste = [], []
    for modell, g in df.groupby("Modell", sort=False):
        n_bg = len(g)
        wechselnd = mehrd = ke = alle_falsch = teilweise = 0
        for _, r in g.iterrows():
            preds = [str(r[c]).strip() for c in lauf_cols
                     if pd.notna(r[c]) and str(r[c]).strip() != ""]
            if not preds:
                continue
            ok, n = int(r["korrekt"]), int(r["Läufe"])
            if ok == 0:
                alle_falsch += 1
            elif ok < n:
                teilweise += 1
            if len(set(preds)) > 1:
                wechselnd += 1
                is_m = r["Teilmenge"] == "mehrdeutig"
                labels = [str(r[prim]), str(r[weitere]) if pd.notna(r[weitere]) else ""] + preds
                has_ke = any("Kombin" in x for x in labels)
                mehrd += is_m
                ke += has_ke
                liste.append({"Modell": modell, "Baugruppe": r["Baugruppe"], "Teilmenge": r["Teilmenge"],
                              "Primärlabel": r[prim], "weitere zulässige": r[weitere] if pd.notna(r[weitere]) else "",
                              "korrekt": ok, "Läufe": n,
                              "Vorhersagen": ", ".join(f"{k} × {v}" for k, v in Counter(preds).most_common()),
                              "Kombinierte Einheit beteiligt": "ja" if has_ke else ""})
        rows.append({"Modell": modell, "BG": n_bg, "wechselnd": wechselnd, "davon mehrdeutig": mehrd,
                     "davon mit Kombinierte Einheit": ke,
                     "teilweise korrekt (1..n-1)": teilweise, "in allen Läufen falsch": alle_falsch})

    summ = pd.DataFrame(rows)
    pd.set_option("display.width", 200)
    print(summ.to_string(index=False))
    with pd.ExcelWriter(a.out) as xw:
        summ.to_excel(xw, sheet_name="Summen", index=False)
        pd.DataFrame(liste).to_excel(xw, sheet_name="wechselnde BG", index=False)
    print(f"\nAusgabe: {a.out}")


if __name__ == "__main__":
    main()
