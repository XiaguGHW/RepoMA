"""Die 9 nur sporadisch falschen Baugruppen (5.7): in welchem Lauf, welche Vorhersage, volle Begründung.

Aufruf (im Ordner 00_Skripte, neben fehler_ursachen_r3.py):
    python sporadische_fehler.py --gt R3.md --input "..\\02_Input_P3" --zehn "..\\03_Wiederholung_10runs" --out "..\\05_Ergebnisse_R3\\Sporadische_Fehler_R3.xlsx"
"""
import argparse
from pathlib import Path

import pandas as pd

import fehler_ursachen_r3 as F

BGS = ["0804CH8012", "0804CW9430", "0804GR4842", "0804KU2401", "0804JU4254",
       "0804JF2622", "0804KA8953", "0804KC4801", "0804LL3638"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gt", required=True)
    ap.add_argument("--input", required=True)
    ap.add_argument("--zehn", required=True)
    ap.add_argument("--out", default="Sporadische_Fehler_R3.xlsx")
    ap.add_argument("--bg", nargs="*", default=BGS)
    a = ap.parse_args()
    gt, pe, _ = F.R.load_gt(a.gt)
    rows = []
    for quelle, root in (("Eingabevergleich", a.input), ("10 runs", a.zehn)):
        for model, f in F.files_by_model(root):
            eingabe = ""
            if quelle == "Eingabevergleich":
                _, pr, inp = F.X.tokens(f)
                if pr not in (None, "P3"):
                    continue
                eingabe = inp or F.X.PREF.get(model, "pdf")
            pred = F.read_with_reason(f, gt, pe)
            for b in a.bg:
                if b in pred and not F.R.correct(gt, b, pred[b][0]):
                    rows.append({"Baugruppe": b, "Referenz (R3)": ", ".join(sorted(gt[b][1])), "Quelle": quelle,
                                 "Modell": model, "Eingabe": eingabe, "Datei (= Lauf)": str(f.relative_to(root)),
                                 "Vorhersage": pred[b][0], "Begründung": pred[b][1]})
    df = pd.DataFrame(rows)
    if df.empty:
        print("Keine Fehler gefunden – Pfade prüfen.")
        return
    df = df.sort_values(["Baugruppe", "Quelle", "Datei (= Lauf)"])
    for _, r in df.iterrows():
        print(f"\n{r['Baugruppe']} | {r['Quelle']} | {r['Modell']} {r['Eingabe']} | {r['Datei (= Lauf)']}")
        print(f"   {r['Referenz (R3)']}  ->  {r['Vorhersage']}")
    print(f"\n{len(df)} falsche Läufe, {df['Baugruppe'].nunique()} von {len(a.bg)} BG")
    df.to_excel(a.out, index=False)
    print(f"Ausgabe (mit voller Begründung): {Path(a.out)}")


if __name__ == "__main__":
    main()
