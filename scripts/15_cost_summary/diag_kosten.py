"""diag_kosten.py – kurze Diagnose für summarize_costs.py (nur Konsole, keine Daten nach außen).

1) 140-Zeilen-Dateien: sind es 70 BG doppelt? Unterscheiden sich die beiden Zeilen (Token, Spalten)?
2) Haiku-Dateien vom 15.09.: warum nur 8 Zeilen mit lesbaren Token-Angaben?
Aufruf: python diag_kosten.py --dir "..\\03_Wiederholung_10runs"
"""
import argparse
from pathlib import Path

import pandas as pd

import summarize_costs as S

ap = argparse.ArgumentParser()
ap.add_argument("--dir", required=True)
ap.add_argument("--list", action="store_true", help="nur je Datei: Zeilen, Token lesbar")
a = ap.parse_args()
files = [f for f in sorted(Path(a.dir).rglob("*.xlsx")) if not f.name.startswith(("~$", "Kosten_", "Validation_"))]


def show(f, tag):
    xl = pd.ExcelFile(f)
    sheet = "Sheet1" if "Sheet1" in xl.sheet_names else xl.sheet_names[0]
    df = pd.read_excel(f, sheet_name=sheet, dtype=str)
    c_tok, c_sap = S.find_col(df.columns, "token_usage"), S.find_col(df.columns, "sap")
    print(f"\n=== {tag}: {f.parent.name}/{f.name}")
    print(f"Blätter: {xl.sheet_names} | Zeilen: {len(df)} | SAP eindeutig: {df[c_sap].nunique() if c_sap else '-'}")
    print("Spalten:", ", ".join(str(c) for c in df.columns))
    if c_tok is None:
        print("keine Token-Spalte")
        return
    ok = df[c_tok].map(lambda x: S.parse_usage(x) is not None)
    print(f"Token lesbar: {ok.sum()} / {len(df)}; leer: {df[c_tok].isna().sum()}")
    bad = df.loc[~ok & df[c_tok].notna(), c_tok]
    if len(bad):
        print("Beispiel nicht lesbar (gekürzt):", str(bad.iloc[0])[:300])
    d = df[df[c_sap].notna()] if c_sap else df.iloc[0:0]
    if len(d) and d[c_sap].duplicated().any():
        print("Zeilen je BG:", d[c_sap].value_counts().value_counts().to_dict(), "(Zeilen: Anzahl BG)")
        k = d.loc[d[c_sap].duplicated(), c_sap].iloc[0]
        sub = df[df[c_sap] == k]
        print(f"Beispiel doppelte BG ({len(sub)} Zeilen): Zeilennummern {list(sub.index)[:6]}")
        for c in df.columns:
            v = sub[c].astype(str).tolist()
            if len(set(v)) > 1:
                print(f"  unterschiedlich in '{c}':", " || ".join(x[:120] for x in v))


if a.list:
    for f in files:
        xl = pd.ExcelFile(f)
        df = pd.read_excel(f, sheet_name="Sheet1" if "Sheet1" in xl.sheet_names else 0, dtype=str)
        c_tok = S.find_col(df.columns, "token_usage")
        ok = 0 if c_tok is None else int(df[c_tok].map(lambda x: S.parse_usage(x) is not None).sum())
        print(f"{f.parent.name}/{f.name}: Zeilen {len(df)}, Token lesbar {ok}" + ("" if c_tok else " (keine Token-Spalte)"))
    raise SystemExit
shown = set()
for f in files:
    nm = f.name.lower()
    if "haiku" in nm and "2026-09-15" in nm and "haiku" not in shown:
        shown.add("haiku"); show(f, "Haiku 15.09.")
dup = []
for f in files:
    df = pd.read_excel(f, dtype=str)
    c_sap = S.find_col(df.columns, "sap")
    if c_sap is None:
        continue
    d = df[df[c_sap].notna()]
    if d[c_sap].duplicated().any():
        dup.append((f, len(df), len(d), d[c_sap].nunique()))
print(f"\nDateien mit doppelten BG: {len(dup)}")
for f, n, ns, nu in dup[:30]:
    print(f"  {f.parent.name}/{f.name}: Zeilen {n}, mit SAP {ns}, BG eindeutig {nu}")
if dup:
    show(dup[0][0], "Datei mit doppelten BG")
