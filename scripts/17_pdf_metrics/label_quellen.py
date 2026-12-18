"""Herkunft der Labels in der finalen Referenz (Frage aus dem Review, 18.12.2026).

Für jede ausgewertete Baugruppe werden alle vergebenen Labels gesammelt:
  - Mensch: alle Klassifikationen des Workshops (TN-Spalten)
  - LLM: alle vorhergesagten Klassen aller Läufe (Prompt-Vergleich, Eingabevergleich, Wiederholungsläufe)
Jede Kombination Baugruppe × Label bekommt eine Herkunft (nur Mensch / nur LLM / beide) und wird mit der
Referenz (zulässige Labelmenge) verglichen. Ergebnis: wie viele zulässige Labels nur von LLMs stammen,
nur von Menschen, oder von beiden – gesamt sowie für eindeutige und mehrdeutige Baugruppen.
Die Summe der Kombinationen sollte zu den 382 reviewten Kombinationen passen (Abweichungen werden gemeldet:
z. B. nicht erkannte Klassennamen oder Kombinationen außerhalb des Reviews).

Hinweis: gezählt werden nur die vorhergesagten Klassen (Predicted_Label), nicht die optional angegebenen
Alternativklassen, und nur gültige Klassennamen.

Aufruf (in 00_Skripte):
  python label_quellen.py --gt R3.md --mensch $ws --blatt "Klassifikation_Übersicht_Gesamt" --dir "..\\01_Prompt_P1-P4" --dir "..\\02_Input_P3" --dir "..\\03_Wiederholung_10runs" --out "..\\05_Ergebnisse_R3\\Label_Quellen_R3.xlsx"
"""
import argparse
import sys
from collections import Counter, defaultdict
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import evaluate_r1 as R                 # noqa: E402
import fill_mehrdeutig_llm as F         # noqa: E402
import fill_mehrdeutig_mensch as FM     # noqa: E402

cm = R.cm
VALID = set(cm.CLASSES)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--gt", required=True)
    ap.add_argument("--mensch", required=True)
    ap.add_argument("--blatt", default=None)
    ap.add_argument("--dir", action="append", required=True)
    ap.add_argument("--out", default="Label_Quellen.xlsx")
    a = ap.parse_args(argv)

    gt, pe, issues = R.load_gt(a.gt)
    for i in issues:
        print("  !", i)
    keys = [k for k in gt if k not in pe]
    ann, info = FM.read_mensch(a.mensch, a.blatt)
    hits, _, nfiles = F.collect_llm(a.dir, set(keys))
    print(f"Mensch: {sum(len(ann.get(k, [])) for k in keys)} Klassifikationen; LLM: {nfiles} Ergebnisdateien")

    rows, invalid = [], Counter()
    for k in keys:
        prim, allowed = gt[k]
        hum = Counter(lab for _, lab, _, _ in ann.get(k, []) if lab in VALID)
        llm = Counter(h[4] for h in hits.get(k, []) if h[4] in VALID)
        invalid["Mensch"] += sum(1 for _, lab, _, _ in ann.get(k, []) if lab not in VALID)
        invalid["LLM"] += sum(1 for h in hits.get(k, []) if h[4] and h[4] not in VALID)
        amb = "mehrdeutig" if len(allowed) > 1 else "eindeutig"
        for lab in sorted(set(hum) | set(llm) | set(allowed)):
            src = ("beide" if lab in hum and lab in llm else "nur Mensch" if lab in hum
                   else "nur LLM" if lab in llm else "von niemandem vergeben")
            rows.append({"Baugruppe": k, "Teilmenge": amb, "Label": lab, "Herkunft": src,
                         "zulässig": "ja" if lab in allowed else "nein", "Primärlabel": "ja" if lab == prim else "",
                         "Mensch (Anzahl)": hum.get(lab, 0), "LLM (Anzahl Läufe)": llm.get(lab, 0)})
    df = pd.DataFrame(rows)
    vergeben = df[df["Herkunft"] != "von niemandem vergeben"]
    print(f"\nKombinationen Baugruppe × Label (vergeben): {len(vergeben)} (Review: 382)")
    print(f"  davon zulässig: {(vergeben['zulässig'] == 'ja').sum()} (Review: 213), "
          f"unzulässig: {(vergeben['zulässig'] == 'nein').sum()} (Review: 169)")
    nie = df[df["Herkunft"] == "von niemandem vergeben"]
    if len(nie):
        print(f"  ! {len(nie)} zulässige Labels, die niemand vergeben hat (z. B. Primärlabel aus früherer GT): "
              f"{', '.join(nie['Baugruppe'] + ' ' + nie['Label'])}")
    if sum(invalid.values()):
        print(f"  Hinweis: ungültige / nicht erkannte Klassennamen nicht gezählt: {dict(invalid)}")

    order = ["beide", "nur Mensch", "nur LLM"]
    tabs = {}
    for name, sub in [("alle", vergeben), ("eindeutig", vergeben[vergeben["Teilmenge"] == "eindeutig"]),
                      ("mehrdeutig", vergeben[vergeben["Teilmenge"] == "mehrdeutig"])]:
        t = pd.crosstab(sub["Herkunft"], sub["zulässig"]).reindex(index=order, columns=["ja", "nein"], fill_value=0)
        t.loc["Summe"] = t.sum()
        t.columns = ["zulässig", "unzulässig"]
        tabs[name] = t
        print(f"\n{name}:\n{t.to_string()}")

    only_llm = vergeben[(vergeben["Herkunft"] == "nur LLM") & (vergeben["zulässig"] == "ja")]
    print(f"\nZulässige Labels nur von LLMs: {len(only_llm)} in {only_llm['Baugruppe'].nunique()} Baugruppen")
    if len(only_llm):
        print(only_llm[["Baugruppe", "Teilmenge", "Label", "LLM (Anzahl Läufe)"]].to_string(index=False))
    # Baugruppen, deren einziges zulässiges Label nur von LLMs kam (für die Menschen dort 0 % möglich)
    bg_only = [k for k in keys if all(r["Herkunft"] == "nur LLM" for _, r in
               vergeben[(vergeben["Baugruppe"] == k) & (vergeben["zulässig"] == "ja")].iterrows())
               and ((vergeben["Baugruppe"] == k) & (vergeben["zulässig"] == "ja")).any()]
    print(f"Baugruppen, deren zulässige Labels alle nur von LLMs stammen: {len(bg_only)}"
          + (f" ({', '.join(bg_only)})" if bg_only else ""))

    with pd.ExcelWriter(a.out) as xw:
        r0 = 0
        for name, t in tabs.items():
            pd.DataFrame([[name]]).to_excel(xw, sheet_name="Übersicht", startrow=r0, index=False, header=False)
            t.to_excel(xw, sheet_name="Übersicht", startrow=r0 + 1)
            r0 += len(t) + 4
        df.to_excel(xw, sheet_name="Kombinationen", index=False)
        only_llm.to_excel(xw, sheet_name="zulässig nur LLM", index=False)
    print(f"\nAusgabe: {a.out}")


if __name__ == "__main__":
    main()
