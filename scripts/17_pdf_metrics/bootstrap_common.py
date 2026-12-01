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
        write_draws_xlsx(path)
        print(f"Bootstrap-Ziehungen erzeugt: {path} ({B} × {len(keys)}; 115 + {len(supp)} je Datensatz getrennt)")
    return Draws(main, supp, D)


def _styles():
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    return dict(Font=Font, fill=lambda c: PatternFill("solid", start_color=c, end_color=c),
                center=Alignment(horizontal="center", vertical="center", wrap_text=True),
                left=Alignment(horizontal="left", vertical="center"),
                sep=Border(left=Side(style="medium", color="808080")))


def _save(wb, path):
    try:
        wb.save(path)
        return Path(path)
    except PermissionError:
        import datetime
        alt = Path(path).with_name(f"{Path(path).stem}_{datetime.datetime.now():%H-%M-%S}.xlsx")
        wb.save(alt)
        return alt


def write_values(path, cols, info):
    """cols: {"Quelle | Datensatz | Teilmenge": (Punktschätzer, Array der B Bootstrap-Werte)} -> lesbare Excel:
    drei Kopfzeilen (Quelle / Datensatz / Teilmenge), darunter Punktschätzer und KI, dann Ziehung 1–B."""
    from openpyxl import Workbook
    from openpyxl.utils import get_column_letter
    S = _styles()
    names = list(cols)
    parts = [([x.strip() for x in n.split("|")] + ["", "", ""])[:3] for n in names]
    nb = len(next(iter(cols.values()))[1])
    wb = Workbook()
    ws = wb.active
    ws.title = "Bootstrap"
    ws.column_dimensions["A"].width = 15
    head_fill, stat_fill = S["fill"]("D9D9D9"), S["fill"]("DDEBF7")
    for i, lab in enumerate(["Quelle", "Datensatz", "Teilmenge"], start=1):
        c = ws.cell(i, 1, lab)
        c.font, c.fill = S["Font"](bold=True), head_fill
    for r, lab in ((4, "Punktschätzer"), (5, "KI 2,5 %"), (6, "KI 97,5 %")):
        c = ws.cell(r, 1, lab)
        c.font, c.fill = S["Font"](bold=True), stat_fill
    ws.cell(7, 1, "Ziehung").font = S["Font"](bold=True, italic=True, color="595959")
    for b in range(nb):
        ws.cell(8 + b, 1, b + 1).alignment = S["left"]
    for j, (n, (q, d, t)) in enumerate(zip(names, parts)):
        col = 2 + j
        ws.column_dimensions[get_column_letter(col)].width = 12
        for i, v in enumerate((q, f"{d} BG" if d.isdigit() else d, t), start=1):
            c = ws.cell(i, col, v)
            c.font, c.fill = S["Font"](bold=True), head_fill
            c.alignment = S["center"] if i == 3 else S["left"]
        point, boots = cols[n]
        lo, hi = ci(boots)
        for r, v in ((4, point), (5, lo), (6, hi)):
            c = ws.cell(r, col, None if v is None or (isinstance(v, float) and np.isnan(v)) else float(v))
            c.number_format, c.fill, c.font, c.alignment = "0.0%", stat_fill, S["Font"](bold=True), S["center"]
        for b, v in enumerate(boots):
            if not np.isnan(v):
                c = ws.cell(8 + b, col, float(v))
                c.number_format = "0.0%"
                c.alignment = S["center"]
    # gleiche Quelle / gleichen Datensatz zusammenfassen, Trennlinie bei neuer Quelle
    for row in (1, 2):
        start = 0
        for j in range(1, len(names) + 1):
            if j == len(names) or parts[j][:row] != parts[start][:row]:
                if j - start > 1:
                    ws.merge_cells(start_row=row, start_column=2 + start, end_row=row, end_column=1 + j)
                start = j
    for j in range(len(names)):
        if j == 0 or parts[j][0] != parts[j - 1][0]:
            for r in range(1, 8 + nb):
                ws.cell(r, 2 + j).border = S["sep"]
    ws.row_dimensions[1].height = 30
    ws.freeze_panes = "B8"
    wi = wb.create_sheet("Info")
    wi.column_dimensions["A"].width = 120
    wi.cell(1, 1, "Hinweise").font = S["Font"](bold=True, size=12)
    for i, t in enumerate(info + ["Werte als Anteil mit Prozentformat (0,85 wird als 85,0 % angezeigt; volle Genauigkeit "
                                  "in der Zelle). Mit pandas lesen: pd.read_excel(datei, header=[0, 1, 2], "
                                  "index_col=0, skiprows=[3, 4, 5, 6])."], start=2):
        wi.cell(i, 1, t).alignment = S["left"]
    return _save(wb, path)


def write_draws_xlsx(csv_path):
    """Lesbare Excel-Fassung der Ziehungen (neben der CSV, die von den Skripten gelesen wird)."""
    from openpyxl import Workbook
    from openpyxl.utils import get_column_letter
    S = _styles()
    df = pd.read_csv(csv_path, dtype=str)
    cols = [c for c in df.columns if c != "Ziehung"]
    keys = set()
    wb = Workbook()
    ws = wb.active
    ws.title = "Ziehungen"
    ws.column_dimensions["A"].width = 9
    head_fill = S["fill"]("D9D9D9")
    n_main = sum(1 for c in cols if int(c[1:]) <= 115)
    for c0, c1, lab in ((2, 1 + n_main, f"Hauptdatensatz ({n_main} Positionen)"),
                        (2 + n_main, 1 + len(cols), f"Ergänzung ({len(cols) - n_main} Positionen)")):
        if c1 >= c0:
            ws.merge_cells(start_row=1, start_column=c0, end_row=1, end_column=c1)
            c = ws.cell(1, c0, lab)
            c.font, c.fill, c.alignment = S["Font"](bold=True), head_fill, S["left"]
    c = ws.cell(2, 1, "Ziehung")
    c.font, c.fill = S["Font"](bold=True), head_fill
    for j, name in enumerate(cols):
        ws.column_dimensions[get_column_letter(2 + j)].width = 13
        c = ws.cell(2, 2 + j, name)
        c.font, c.fill, c.alignment = S["Font"](bold=True), head_fill, S["center"]
        if j == n_main:
            for r in range(1, len(df) + 3):
                ws.cell(r, 2 + j).border = S["sep"]
    for i, row in enumerate(df.itertuples(index=False)):
        ws.cell(3 + i, 1, int(row[0]))
        for j, v in enumerate(row[1:]):
            ws.cell(3 + i, 2 + j, v)
            keys.add(v)
    ws.freeze_panes = "B3"
    wi = wb.create_sheet("Info")
    wi.column_dimensions["A"].width = 120
    for i, t in enumerate([
            "Bootstrap-Ziehungen (B = 2000, Seed 42): Zeile = Ziehung, Zelle = gezogene Baugruppe (SAP-Nummer, "
            "TC: = nur Teamcenter-Nummer), mit Zurücklegen.",
            f"Positionen P001–P{n_main:03d}: aus dem Hauptdatensatz gezogen; danach aus der Ergänzung "
            "(je Datensatz getrennt gezogen).",
            "185 BG: alle Positionen; 115 BG: nur die Positionen des Hauptdatensatzes derselben Ziehung.",
            "Alle Bootstrap-Werte (Bootstrap_Werte_…xlsx) beruhen auf genau diesen Ziehungen.",
            "Die Skripte lesen die gleichnamige CSV-Datei; diese Excel-Datei dient nur zum Ansehen."], start=1):
        wi.cell(i, 1, t)
    return _save(wb, Path(csv_path).with_suffix(".xlsx"))


INFO = [
    "Zeile „Punktschätzer“ = Accuracy auf den Originaldaten; darunter 95%-KI; ab Zeile 8 die Accuracy in "
    "Bootstrap-Ziehung 1–2000.",
    "Alle Spalten aller Dateien beruhen auf denselben Ziehungen (Bootstrap_Ziehungen_<GT>.csv bzw. .xlsx): "
    "Ziehung b enthält überall dieselben Baugruppen.",
    "Differenz-Intervall: für zwei Spalten X, Y je Ziehung X_b − Y_b bilden, dann 2,5-%- und 97,5-%-Perzentil.",
    "185 BG: je Datensatz getrennt gezogen (115 + 70); 115 BG: nur der 115er-Teil derselben Ziehung.",
    "Teilmengen: Baugruppen der Teilmenge aus der gezogenen Menge (mit Häufigkeit); Größe schwankt je Ziehung.",
    "Leere Zelle: Ziehung enthält keine Baugruppe dieser Teilmenge (kleine Klassen); beim KI ignoriert.",
]
