"""
Gemeinsame Bootstrap-Ziehungen für alle Auswertungen (LLM-Läufe, Einzelläufe, Menschen).

Vorgabe Betreuer (01.12.2026): alle Intervalle mit denselben Baugruppen-Mengen, d. h. Ziehung b enthält
in jeder Rechnung dieselben Baugruppen; alle 2000 Bootstrap-Werte werden gespeichert, damit Differenzen
(z. B. Mensch − LLM) je Ziehung gebildet und daraus wieder ein Intervall bestimmt werden kann.

Ziehungen: B = 2000, Seed 42, Baugruppen mit Zurücklegen, getrennt nach Datensatz gezogen
(115 aus dem Hauptdatensatz, 70 aus der Ergänzung; zusammen 185). Für „115 BG“ wird nur der
115er-Teil derselben Ziehung verwendet. Für Teilmengen (eindeutig, mehrdeutig, E1, E2, M, Klassen)
werden aus der gezogenen Menge die Baugruppen der Teilmenge genommen (mit ihrer Häufigkeit),
die Größe der Teilmenge schwankt daher je Ziehung.

Datei: Bootstrap_Ziehungen_<GT>.csv im Ausgabeordner (Zeile = Ziehung, Spalten P001–P185 = SAP-Schlüssel;
P001–P115 Hauptdatensatz, P116–P185 Ergänzung). Existiert sie, wird sie gelesen (und geprüft), sonst erzeugt.
So verwenden evaluate_r1.py, evaluate_r1_ergebnisse.py und evaluate_mensch.py garantiert dieselben Ziehungen.
"""
from pathlib import Path

import numpy as np
import pandas as pd

B, SEED = 2000, 42


class Draws:
    def __init__(self, main_keys, supp_keys, D):
        self.keys = list(main_keys) + list(supp_keys)
        self.n_main = len(main_keys)
        self.pos = {k: i for i, k in enumerate(self.keys)}
        self.D = D
        n = len(self.keys)
        self.C = {"185": np.stack([np.bincount(r, minlength=n) for r in D]).astype(float),
                  "115": np.stack([np.bincount(r[:self.n_main], minlength=n) for r in D]).astype(float)}

    def counts(self, scope, keys):
        """Matrix B × len(keys): wie oft jede Baugruppe in Ziehung b vorkommt (0 für fremde Schlüssel)."""
        C = self.C[scope]
        cols = [C[:, self.pos[k]] if k in self.pos else np.zeros(C.shape[0]) for k in keys]
        return np.stack(cols, axis=1) if cols else np.zeros((C.shape[0], 0))

    def boot_runs(self, scope, keys, M):
        """M: Baugruppen × Läufe (1/0, NaN = keine gültige Vorhersage). Statistik je Ziehung wie der
        Punktschätzer: Accuracy je Lauf über die gezogenen BG, dann Mittel über die Läufe."""
        W = self.counts(scope, keys)
        valid = ~np.isnan(M)
        import warnings
        with np.errstate(all="ignore"), warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            acc = (W @ np.nan_to_num(M)) / (W @ valid.astype(float))
            return np.nanmean(acc, axis=1)

    def boot_ratio(self, scope, keys, num, den):
        """Summe(num)/Summe(den) über die gezogenen BG (z. B. korrekte / alle menschlichen Klassifikationen)."""
        W = self.counts(scope, keys)
        with np.errstate(all="ignore"):
            return (W @ np.asarray(num, float)) / (W @ np.asarray(den, float))


def ci(boots):
    b = np.asarray(boots, float)
    if np.all(np.isnan(b)):
        return np.nan, np.nan
    return float(np.nanpercentile(b, 2.5)), float(np.nanpercentile(b, 97.5))


def get_draws(gt, pe, main_set, out_dir, gt_name):
    """Ziehungen laden oder (deterministisch) erzeugen und speichern."""
    ev = [k for k in gt if k not in pe]
    main = sorted(k for k in ev if k in main_set)
    supp = sorted(k for k in ev if k not in main_set)
    path = Path(out_dir) / f"Bootstrap_Ziehungen_{gt_name}.csv"
    if path.exists():
        df = pd.read_csv(path, dtype=str).set_index("Ziehung")
        cols = list(df.columns)
        nm = sum(1 for c in cols if int(c[1:]) <= len(main))
        fm = sorted(set(df[cols[:nm]].values.ravel()))
        fs = sorted(set(df[cols[nm:]].values.ravel()))
        if not (set(fm) <= set(main) and set(fs) <= set(supp)) or len(cols) != len(main) + len(supp):
            raise SystemExit(f"{path.name} passt nicht zur Ground Truth (andere Baugruppen). Datei löschen oder "
                             f"anderen --out-Ordner verwenden.")
        pos = {k: i for i, k in enumerate(main + supp)}
        D = np.vectorize(pos.__getitem__)(df.values)
        print(f"Bootstrap-Ziehungen gelesen: {path} ({D.shape[0]} × {D.shape[1]})")
    else:
        rng = np.random.default_rng(SEED)
        D = np.concatenate([rng.integers(0, len(main), (B, len(main))),
                            len(main) + rng.integers(0, len(supp), (B, len(supp)))], axis=1)
        keys = main + supp
        df = pd.DataFrame([[keys[i] for i in row] for row in D],
                          columns=[f"P{i + 1:03d}" for i in range(len(keys))])
        df.insert(0, "Ziehung", range(1, B + 1))
        Path(out_dir).mkdir(parents=True, exist_ok=True)
        df.to_csv(path, index=False)
        print(f"Bootstrap-Ziehungen erzeugt: {path} ({B} × {len(keys)}; 115 + {len(supp)} je Datensatz getrennt)")
    return Draws(main, supp, D)


def write_values(path, cols, info):
    """cols: {Spaltenname: (Punktschätzer, Array der B Bootstrap-Werte)} -> Excel, Zeile = Ziehung."""
    names = list(cols)
    data = {n: [cols[n][0]] + list(cols[n][1]) for n in names}
    df = pd.DataFrame(data, index=["Punktschätzer"] + list(range(1, len(next(iter(cols.values()))[1]) + 1)))
    df.index.name = "Ziehung"
    ci_rows = pd.DataFrame({n: list(ci(cols[n][1])) for n in names}, index=["KI 2,5 %", "KI 97,5 %"])
    try:
        with pd.ExcelWriter(path) as w:
            pd.concat([df.iloc[:1], ci_rows, df.iloc[1:]]).to_excel(w, sheet_name="Bootstrap")
            pd.DataFrame({"Hinweis": info}).to_excel(w, sheet_name="Info", index=False)
    except PermissionError:
        import datetime
        path = Path(path).with_name(f"{Path(path).stem}_{datetime.datetime.now():%H-%M-%S}.xlsx")
        return write_values(path, cols, info)
    return path


INFO = [
    "Zeile „Punktschätzer“ = Accuracy auf den Originaldaten; Zeilen 1–2000 = Accuracy in Bootstrap-Ziehung b.",
    "Alle Spalten aller Dateien beruhen auf denselben Ziehungen (Bootstrap_Ziehungen_<GT>.csv): "
    "Ziehung b enthält überall dieselben Baugruppen.",
    "Differenz-Intervall: für zwei Spalten X, Y je Ziehung X_b − Y_b bilden, dann 2,5-%- und 97,5-%-Perzentil.",
    "185 BG: je Datensatz getrennt gezogen (115 + 70); 115 BG: nur der 115er-Teil derselben Ziehung.",
    "Teilmengen: Baugruppen der Teilmenge aus der gezogenen Menge (mit Häufigkeit); Größe schwankt je Ziehung.",
    "Accuracy in %-Anteilen als Dezimalzahl (0,85 = 85 %).",
    "Leere Zelle: Ziehung enthält keine Baugruppe dieser Teilmenge (kleine Klassen); beim KI ignoriert.",
]
