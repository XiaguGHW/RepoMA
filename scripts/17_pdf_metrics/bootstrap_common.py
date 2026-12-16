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

KI (Nachtrag 09.12.2026, Wunsch Betreuer): BCa-Intervall (bias-corrected and accelerated, Efron 1987)
auf denselben Ziehungen. Bias-Korrektur z0 aus dem Anteil der Bootstrap-Werte unter dem Punktschätzer
(Gleichstände zur Hälfte, Toleranz 1e-10), Beschleunigung a aus dem Jackknife (je eine Baugruppe weggelassen, gleiche Statistik).
Das Perzentil-Intervall (2,5/97,5 %) wird zum Vergleich weiter ausgegeben.

Datei: Bootstrap_Ziehungen_<GT>.csv im Ausgabeordner (Zeile = Ziehung, Spalten P001–P185 = SAP-Schlüssel;
P001–P115 Hauptdatensatz, P116–P185 Ergänzung). Existiert sie, wird sie gelesen (und geprüft), sonst erzeugt.
So verwenden evaluate_r1.py, evaluate_r1_ergebnisse.py und evaluate_mensch.py garantiert dieselben Ziehungen.
"""
from pathlib import Path
from statistics import NormalDist

import numpy as np
import pandas as pd

B, SEED = 2000, 42
_N = NormalDist()
TOL = 1e-10   # Toleranz für Gleichstand Bootstrap-Wert = Punktschätzer (Gleitkomma)


class Boot(np.ndarray):
    """Bootstrap-Werte (Länge B) mit Punktschätzer (.point) und Jackknife-Werten (.jack, .jack_keys) für BCa.
    Abgeleitete Arrays (z. B. Differenzen) verlieren die Zusatzinfo bewusst (dann Perzentil-KI)."""

    def __new__(cls, boots, point, jack, jack_keys):
        obj = np.asarray(boots, float).view(cls)
        obj.point, obj.jack, obj.jack_keys = float(point), np.asarray(jack, float), list(jack_keys)
        return obj

    def __array_finalize__(self, obj):
        self.point, self.jack, self.jack_keys = None, None, None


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

    def base(self, scope, keys):
        """Gewicht 1 für jede Baugruppe, die im Datensatz `scope` liegt (Originaldaten), sonst 0."""
        lim = len(self.keys) if scope == "185" else self.n_main
        return np.array([1.0 if k in self.pos and self.pos[k] < lim else 0.0 for k in keys])

    def _with_jack(self, scope, keys, W, stat):
        """Bootstrap-Werte + Punktschätzer (Gewicht 1) + Jackknife (je eine enthaltene BG weggelassen)."""
        b0 = self.base(scope, keys)
        idx = np.flatnonzero(b0)
        J = np.tile(b0, (len(idx), 1))
        J[np.arange(len(idx)), idx] = 0.0
        return Boot(stat(W), stat(b0[None, :])[0], stat(J) if len(idx) else [], [keys[i] for i in idx])

    def boot_runs(self, scope, keys, M):
        """M: Baugruppen × Läufe (1/0, NaN = keine gültige Vorhersage). Statistik je Ziehung wie der
        Punktschätzer: Accuracy je Lauf über die gezogenen BG, dann Mittel über die Läufe."""
        M = np.asarray(M, float)
        valid = ~np.isnan(M)
        import warnings

        def stat(W):
            with np.errstate(all="ignore"), warnings.catch_warnings():
                warnings.simplefilter("ignore", RuntimeWarning)
                return np.nanmean((W @ np.nan_to_num(M)) / (W @ valid.astype(float)), axis=1)
        return self._with_jack(scope, list(keys), self.counts(scope, keys), stat)

    def boot_ratio(self, scope, keys, num, den):
        """Summe(num)/Summe(den) über die gezogenen BG (z. B. korrekte / alle menschlichen Klassifikationen)."""
        num, den = np.asarray(num, float), np.asarray(den, float)

        def stat(W):
            with np.errstate(all="ignore"):
                return (W @ num) / (W @ den)
        return self._with_jack(scope, list(keys), self.counts(scope, keys), stat)


def ci_perc(boots):
    """Perzentil-Intervall 2,5 / 97,5 % (leere Ziehungen = NaN werden ignoriert)."""
    b = np.asarray(boots, float)
    if np.all(np.isnan(b)):
        return np.nan, np.nan
    return float(np.nanpercentile(b, 2.5)), float(np.nanpercentile(b, 97.5))


def bca_params(boots, point, jack):
    """z0 und a für BCa. z0: Anteil der Bootstrap-Werte < Punktschätzer (Gleichstände zur Hälfte);
    a: aus den Jackknife-Werten, a = Σ(m − θ_i)³ / (6 · (Σ(m − θ_i)²)^1,5)."""
    b = np.asarray(boots, float)
    b = b[~np.isnan(b)]
    tie = np.abs(b - point) <= TOL     # Gleichstand trotz Rundung (z. B. 0,85 aus verschiedenen Summen)
    p = (np.sum((b < point) & ~tie) + 0.5 * np.sum(tie)) / len(b)
    p = min(max(p, 0.5 / len(b)), 1 - 0.5 / len(b))
    z0 = _N.inv_cdf(p)
    j = np.asarray(jack, float)
    j = j[~np.isnan(j)]
    if len(j) < 2:
        return z0, 0.0
    d = j.mean() - j
    den = 6.0 * np.sum(d ** 2) ** 1.5
    return z0, float(np.sum(d ** 3) / den) if den > 0 else 0.0


def ci_bca(boots, point, jack, alpha=0.05):
    """BCa-Intervall auf denselben Bootstrap-Werten. Fallen alle Werte auf den Punktschätzer
    (z. B. 100 % in jeder Ziehung), ist das Intervall [Punktschätzer; Punktschätzer]."""
    b = np.asarray(boots, float)
    b = b[~np.isnan(b)]
    if not len(b) or point is None or np.isnan(point):
        return np.nan, np.nan
    if np.all(np.abs(b - point) <= TOL):
        return float(point), float(point)
    z0, a = bca_params(b, point, jack)
    out = []
    for q in (alpha / 2, 1 - alpha / 2):
        z = _N.inv_cdf(q)
        den = 1 - a * (z0 + z)
        if den <= 0:            # extreme Beschleunigung: BCa nicht definiert -> Perzentil-Intervall
            return ci_perc(b)
        out.append(float(np.percentile(b, 100 * _N.cdf(z0 + (z0 + z) / den))))
    return out[0], out[1]


def p_bca(boots, point, jack, null=0.0):
    """Zweiseitiger p-Wert passend zum BCa-Intervall: kleinstes alpha, bei dem das BCa-Intervall
    den Wert `null` gerade nicht mehr enthält (Umkehrung der BCa-Quantilabbildung).
    q0 = Anteil der Bootstrap-Werte < null bzw. ≤ null (Gleichstände mit null: der größere p-Wert gilt,
    passend zur Regel „Grenze genau 0 = nicht signifikant“), begrenzt auf [0,5/B; 1 − 0,5/B];
    w = Φ⁻¹(q0) − z0, v = w / (1 + a·w), z = v − z0, p = 2 · min(Φ(z), 1 − Φ(z)).
    Damit gilt (bis auf die Interpolation der Quantile): p < 0,05  <=>  0 liegt nicht im 95-%-BCa-Intervall.
    Fallen alle Werte auf den Punktschätzer: p = 1, wenn dieser gleich `null` ist, sonst p = 1/B."""
    b = np.asarray(boots, float)
    b = b[~np.isnan(b)]
    if not len(b) or point is None or np.isnan(point):
        return np.nan
    B = len(b)
    if np.all(np.abs(b - point) <= TOL):
        return 1.0 if abs(point - null) <= TOL else 1.0 / B
    tie = np.abs(b - null) <= TOL
    below = np.sum((b < null) & ~tie)
    z0, a = bca_params(b, point, jack)
    ps = []
    for q0 in (below / B, (below + np.sum(tie)) / B):   # Gleichstände konservativ: größerer p-Wert zählt
        q0 = min(max(q0, 0.5 / B), 1 - 0.5 / B)
        w = _N.inv_cdf(q0) - z0
        den = 1 + a * w
        if den <= 0:            # BCa-Abbildung nicht umkehrbar -> Perzentil-p-Wert
            ps.append(2 * min(q0, 1 - q0))
            continue
        z = w / den - z0
        ps.append(2 * min(_N.cdf(z), 1 - _N.cdf(z)))
    return float(min(1.0, max(ps)))


def holm(pvals):
    """Holm-adjustierte p-Werte (Holm, 1979) für eine Familie von Tests; NaN bleibt NaN."""
    p = np.asarray(pvals, float)
    out = np.full(len(p), np.nan)
    idx = [i for i in np.argsort(p) if not np.isnan(p[i])]
    m, run = len(idx), 0.0
    for r, i in enumerate(idx):
        run = max(run, min(1.0, (m - r) * p[i]))
        out[i] = run
    return out


def ci(boots):
    """Standard-KI der Tabellen: BCa, wenn Punktschätzer und Jackknife vorliegen (Boot-Objekt), sonst Perzentil."""
    if isinstance(boots, Boot) and boots.jack is not None:
        return ci_bca(boots, boots.point, boots.jack)
    return ci_perc(boots)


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
    perc_fill = S["fill"]("F2F2F2")
    for r, lab in ((4, "Punktschätzer"), (5, "BCa 2,5 %"), (6, "BCa 97,5 %"), (7, "Perzentil 2,5 %"),
                   (8, "Perzentil 97,5 %")):
        c = ws.cell(r, 1, lab)
        c.font, c.fill = S["Font"](bold=r < 7), stat_fill if r < 7 else perc_fill
    ws.cell(9, 1, "Ziehung").font = S["Font"](bold=True, italic=True, color="595959")
    R0 = 10
    for b in range(nb):
        ws.cell(R0 + b, 1, b + 1).alignment = S["left"]
    for j, (n, (q, d, t)) in enumerate(zip(names, parts)):
        col = 2 + j
        ws.column_dimensions[get_column_letter(col)].width = 12
        for i, v in enumerate((q, f"{d} BG" if d.isdigit() else d, t), start=1):
            c = ws.cell(i, col, v)
            c.font, c.fill = S["Font"](bold=True), head_fill
            c.alignment = S["center"] if i == 3 else S["left"]
        point, boots = cols[n]
        lo, hi = ci(boots) if isinstance(boots, Boot) and boots.jack is not None else (None, None)
        plo, phi = ci_perc(boots)
        for r, v in ((4, point), (5, lo), (6, hi), (7, plo), (8, phi)):
            c = ws.cell(r, col, None if v is None or (isinstance(v, float) and np.isnan(v)) else float(v))
            c.number_format, c.alignment = "0.0%", S["center"]
            c.fill, c.font = (stat_fill, S["Font"](bold=True)) if r < 7 else (perc_fill, S["Font"]())
        for b, v in enumerate(boots):
            if not np.isnan(v):
                c = ws.cell(R0 + b, col, float(v))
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
            for r in range(1, R0 + nb):
                ws.cell(r, 2 + j).border = S["sep"]
    ws.row_dimensions[1].height = 30
    ws.freeze_panes = f"B{R0}"
    _jack_sheet(wb, names, parts, cols, S)
    wi = wb.create_sheet("Info")
    wi.column_dimensions["A"].width = 120
    wi.cell(1, 1, "Hinweise").font = S["Font"](bold=True, size=12)
    for i, t in enumerate(info + ["Werte als Anteil mit Prozentformat (0,85 wird als 85,0 % angezeigt; volle Genauigkeit "
                                  "in der Zelle). Mit pandas lesen: pd.read_excel(datei, header=[0, 1, 2], "
                                  "index_col=0, skiprows=[3, 4, 5, 6, 7, 8])."], start=2):
        wi.cell(i, 1, t).alignment = S["left"]
    return _save(wb, path)


def _jack_sheet(wb, names, parts, cols, S):
    """Blatt „Jackknife“: Statistik ohne die jeweilige Baugruppe (Zeile = weggelassene BG). Daraus die
    Beschleunigung a des BCa-Intervalls; für Differenzen X − Y: je Zeile X − Y bilden (leere Zelle = BG nicht
    in der Teilmenge, Wert dann = Punktschätzer der Spalte)."""
    from openpyxl.utils import get_column_letter
    js = [(n, cols[n][1]) for n in names]
    keys = []
    for _, b in js:
        for k in (getattr(b, "jack_keys", None) or []):
            if k not in keys:
                keys.append(k)
    if not keys:
        return
    ws = wb.create_sheet("Jackknife")
    head_fill, stat_fill = S["fill"]("D9D9D9"), S["fill"]("DDEBF7")
    ws.column_dimensions["A"].width = 18
    for i, lab in enumerate(["Quelle", "Datensatz", "Teilmenge"], start=1):
        c = ws.cell(i, 1, lab)
        c.font, c.fill = S["Font"](bold=True), head_fill
    for r, lab in ((4, "Punktschätzer"), (5, "Beschleunigung a"), (6, "Bias-Korrektur z0")):
        c = ws.cell(r, 1, lab)
        c.font, c.fill = S["Font"](bold=True), stat_fill
    ws.cell(7, 1, "ohne Baugruppe").font = S["Font"](bold=True, italic=True, color="595959")
    row = {k: 8 + i for i, k in enumerate(keys)}
    for k, r in row.items():
        ws.cell(r, 1, k)
    for j, ((n, b), (q, d, t)) in enumerate(zip(js, parts)):
        col = 2 + j
        ws.column_dimensions[get_column_letter(col)].width = 12
        for i, v in enumerate((q, f"{d} BG" if d.isdigit() else d, t), start=1):
            c = ws.cell(i, col, v)
            c.font, c.fill, c.alignment = S["Font"](bold=True), head_fill, S["center"]
        if not isinstance(b, Boot) or b.jack is None or not len(b.jack):
            continue
        bb = np.asarray(b, float)
        z0, a = bca_params(bb, b.point, b.jack) if np.any(~np.isnan(bb)) else (np.nan, np.nan)
        for r, v, fmt in ((4, b.point, "0.0%"), (5, a, "0.0000"), (6, z0, "0.000")):
            c = ws.cell(r, col, None if v is None or np.isnan(v) else float(v))
            c.number_format, c.fill, c.font, c.alignment = fmt, stat_fill, S["Font"](bold=True), S["center"]
        for k, v in zip(b.jack_keys, b.jack):
            if not np.isnan(v):
                c = ws.cell(row[k], col, float(v))
                c.number_format, c.alignment = "0.000%", S["center"]
    ws.freeze_panes = "B8"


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
    "Zeile „Punktschätzer“ = Accuracy auf den Originaldaten; darunter das 95%-KI als BCa-Intervall (in den "
    "Ergebnistabellen verwendet) und zum Vergleich das Perzentil-Intervall; ab Zeile 10 die Accuracy in "
    "Bootstrap-Ziehung 1–2000.",
    "BCa: Bias-Korrektur z0 = Φ⁻¹(Anteil der Bootstrap-Werte unter dem Punktschätzer, Gleichstände zur Hälfte); "
    "Beschleunigung a aus dem Jackknife (Blatt „Jackknife“: Statistik ohne die jeweilige Baugruppe); "
    "Grenzen = Perzentile der Bootstrap-Werte bei Φ(z0 + (z0 + z)/(1 − a(z0 + z))), z = ±1,96.",
    "Alle Spalten aller Dateien beruhen auf denselben Ziehungen (Bootstrap_Ziehungen_<GT>.csv bzw. .xlsx): "
    "Ziehung b enthält überall dieselben Baugruppen.",
    "Differenz-Intervall: für zwei Spalten X, Y je Ziehung X_b − Y_b bilden; Perzentil: 2,5-%- und 97,5-%-Perzentil "
    "davon; BCa: zusätzlich Punktschätzer X − Y und Jackknife-Werte X_i − Y_i (Blatt „Jackknife“) verwenden.",
    "185 BG: je Datensatz getrennt gezogen (115 + 70); 115 BG: nur der 115er-Teil derselben Ziehung.",
    "Teilmengen: Baugruppen der Teilmenge aus der gezogenen Menge (mit Häufigkeit); Größe schwankt je Ziehung.",
    "Leere Zelle: Ziehung enthält keine Baugruppe dieser Teilmenge (kleine Klassen); beim KI ignoriert.",
]


def diff(x, y):
    """Differenz zweier Bootstrap-Spalten (gleiche Ziehungen) als Boot-Objekt: Punktschätzer x − y,
    Jackknife je weggelassener Baugruppe x_i − y_i (fehlt eine BG in einer Teilmenge, gilt dort deren Punktschätzer)."""
    keys = list(dict.fromkeys(list(x.jack_keys) + list(y.jack_keys)))
    jx, jy = dict(zip(x.jack_keys, x.jack)), dict(zip(y.jack_keys, y.jack))
    jack = [jx.get(k, x.point) - jy.get(k, y.point) for k in keys]
    return Boot(np.asarray(x, float) - np.asarray(y, float), x.point - y.point, jack, keys)
