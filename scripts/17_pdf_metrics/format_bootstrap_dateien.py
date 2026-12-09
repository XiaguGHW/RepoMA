"""
Bringt bereits erzeugte Bootstrap-Dateien in die lesbare Form (ohne neu zu rechnen; die Werte bleiben gleich):
- Bootstrap_Werte_*.xlsx: drei Kopfzeilen (Quelle / Datensatz / Teilmenge), Punktschätzer und KI hervorgehoben,
  Prozentformat, fixierte Kopfzeilen, Trennlinien zwischen Quellen
- Bootstrap_Ziehungen_<GT>.csv: zusätzlich Bootstrap_Ziehungen_<GT>.xlsx mit echten Spalten (die CSV bleibt,
  die Skripte lesen sie)

Neu erzeugte Dateien haben dieses Format bereits; das Skript ist nur für Dateien von vor dem 01.12.2026 (22:50).
Alte Dateien enthalten keine Jackknife-Werte: dort bleiben die BCa-Zeilen leer (nur Perzentil-KI).
Für BCa die Auswertungsskripte neu laufen lassen.

Aufruf (in 00_Skripte):
  python format_bootstrap_dateien.py --dir "..\\05_Ergebnisse_R3"
"""
import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bootstrap_common as BC  # noqa: E402


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dir", required=True)
    a = ap.parse_args(argv)
    d = Path(a.dir)
    for f in sorted(d.glob("Bootstrap_Werte_*.xlsx")):
        if f.name.startswith("~$"):
            continue
        xl = pd.ExcelFile(f)
        first = pd.read_excel(f, sheet_name="Bootstrap", header=None, nrows=1)
        if str(first.iloc[0, 0]).strip() == "Quelle":
            print(f"schon lesbar: {f.name}")
            continue
        df = pd.read_excel(f, sheet_name="Bootstrap", index_col=0)
        info = pd.read_excel(f, sheet_name="Info")["Hinweis"].astype(str).tolist() if "Info" in xl.sheet_names else []
        idx = [str(i) for i in df.index]
        p = idx.index("Punktschätzer")
        draws = [i for i, x in enumerate(idx) if x.isdigit()]
        cols = {c: (float(df[c].iloc[p]), df[c].iloc[draws].astype(float).to_numpy()) for c in df.columns}
        info = info[:1] + BC.INFO
        out = BC.write_values(f, cols, info)
        # Kontrolle: Werte unverändert
        chk = pd.read_excel(out, sheet_name="Bootstrap", header=None, skiprows=9).iloc[:, 1:].to_numpy(float)
        ok = np.allclose(np.nan_to_num(chk, nan=-1), np.nan_to_num(df.iloc[draws].to_numpy(float), nan=-1))
        print(f"umformatiert: {out.name} ({len(cols)} Spalten, {len(draws)} Ziehungen) – Werte {'gleich' if ok else 'ABWEICHEND!'}")
    for f in sorted(d.glob("Bootstrap_Ziehungen_*.csv")):
        out = BC.write_draws_xlsx(f)
        print(f"Ziehungen als Excel: {out.name}")


if __name__ == "__main__":
    main()
