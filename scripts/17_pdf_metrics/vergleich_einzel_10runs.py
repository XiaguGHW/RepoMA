"""Einzellauf und Wiederholungsläufe je Baugruppe vergleichen (Prüfung Haiku, Abschnitt 5.5).

Beide Eingaben sind Detail-Dateien von detail_bg_r1.py (Blatt „alle BG“):
  --einzel  Detail des Einzellaufs (z. B. 01_Prompt_P1-P4 mit --p P3 --modell Haiku)
  --zehn    Detail der Wiederholungsläufe (Detail_BG_R3.xlsx)
Ausgabe: BG, bei denen der Einzellauf korrekt ist, die Wiederholungsläufe aber mehrheitlich falsch (und umgekehrt),
mit allen Vorhersagen. Daran sieht man, ob die Unterschiede an bestimmten BG hängen (z. B. lange PDFs).

Aufruf (im Ordner 00_Skripte):
    python detail_bg_r1.py --dir "..\\01_Prompt_P1-P4" --gt R3.md --p P3 --modell Haiku --out "..\\05_Ergebnisse_R3\\Detail_Haiku_P3_Einzel.xlsx"
    python vergleich_einzel_10runs.py --einzel "..\\05_Ergebnisse_R3\\Detail_Haiku_P3_Einzel.xlsx" --zehn "..\\05_Ergebnisse_R3\\Detail_BG_R3.xlsx" --modell Haiku --out "..\\05_Ergebnisse_R3\\Vergleich_Haiku_Einzel_10runs.xlsx"
"""
import argparse
from collections import Counter

import pandas as pd


def load(path, modell):
    df = pd.read_excel(path, sheet_name="alle BG")
    df = df[df["Modell"].astype(str).str.lower().str.contains(modell.lower())]
    if df.empty:
        raise SystemExit(f"{path}: keine Zeilen für Modell '{modell}'")
    lauf = [c for c in df.columns if str(c).startswith("Lauf ")]
    out = {}
    for _, r in df.iterrows():
        preds = [str(r[c]).strip() for c in lauf if pd.notna(r[c]) and str(r[c]).strip()]
        out[str(r["Baugruppe"])] = (int(r["korrekt"]), int(r["Läufe"]), preds, r["Teilmenge"], r["Datensatz"])
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--einzel", required=True)
    ap.add_argument("--zehn", required=True)
    ap.add_argument("--modell", required=True, help="z. B. Haiku")
    ap.add_argument("--out", default="Vergleich_Einzel_10runs.xlsx")
    a = ap.parse_args()

    e, z = load(a.einzel, a.modell), load(a.zehn, a.modell)
    gemeinsam = sorted(set(e) & set(z))
    print(f"BG im Einzellauf: {len(e)}, in den Wiederholungsläufen: {len(z)}, gemeinsam: {len(gemeinsam)}")
    rows = []
    for k in gemeinsam:
        ok_e, n_e, p_e, teil, ds = e[k]
        ok_z, n_z, p_z, _, _ = z[k]
        anteil_z = ok_z / n_z if n_z else 0
        if (ok_e == n_e and anteil_z < 0.5) or (ok_e == 0 and anteil_z >= 0.5):
            rows.append({"Baugruppe": k, "Datensatz": ds, "Teilmenge": teil,
                         "Einzellauf korrekt": "ja" if ok_e else "nein", "Einzellauf": ", ".join(p_e),
                         "10 runs korrekt": f"{ok_z}/{n_z}",
                         "10 runs Vorhersagen": ", ".join(f"{c} × {v}" for c, v in Counter(p_z).most_common())})
    df = pd.DataFrame(rows)
    acc_e = sum(e[k][0] / e[k][1] for k in gemeinsam) / len(gemeinsam) * 100
    acc_z = sum(z[k][0] / z[k][1] for k in gemeinsam) / len(gemeinsam) * 100
    print(f"Accuracy auf gemeinsamen BG: Einzellauf {acc_e:.1f} %, Mittel 10 runs {acc_z:.1f} %")
    if df.empty:
        print("Keine BG mit gegensätzlichem Ergebnis.")
    else:
        n_plus = (df["Einzellauf korrekt"] == "ja").sum()
        print(f"Einzellauf richtig, 10 runs mehrheitlich falsch: {n_plus}; umgekehrt: {len(df) - n_plus}\n")
        pd.set_option("display.width", 220, "display.max_colwidth", 60)
        print(df.to_string(index=False))
    df.to_excel(a.out, index=False)
    print(f"\nAusgabe: {a.out}")


if __name__ == "__main__":
    main()
