"""Unabhängige Gegenrechnung zu evaluate_r1.py (Blatt „Werte“ in Wiederhollaeufe_R1.xlsx).

Nutzt KEINEN Code aus evaluate_r1.py / evaluate_pdf_results.py / Skript 12/13: eigene Einlese-Logik für
R1.md und die Ergebnisdateien, eigene Label-Erkennung, eigene Berechnung. Verglichen werden je Modell,
Datensatz (115/185) und Teilmenge (alle/eindeutig/mehrdeutig): Anzahl BG, Läufe, Accuracy-Mittel, SD,
Macro-P/R/F1 (eindeutig) und Bootstrap-KI – exakt (±0,01). Für das KI werden dieselben Ziehungen gelesen
(Bootstrap_Ziehungen_<GT>.csv, von evaluate_r1.py erzeugt) und mit eigener Logik ausgewertet.

Erwartete Ordnerstruktur wie besprochen: <zehn>\\115BG\\<Konfiguration>\\*.xlsx und <zehn>\\70BG\\<Konfiguration>\\*.xlsx
(Datensatz aus dem Ordnernamen 115BG/70BG). Backups (_backup_vor_merge*), nachlauf_*-Dateien werden übersprungen.

Aufruf:
    python validate_r1.py --zehn "..\\03_Wiederholung_10runs" --gt R1.md --werte "..\\05_Ergebnisse_R1\\Wiederhollaeufe_R1.xlsx"
"""

import argparse
import math
import re
from pathlib import Path

import numpy as np
import pandas as pd

LABELS = ["Linear", "Rotation", "Greifer", "Gantry", "Roboter", "Kombi", "Keine"]


def label(x):
    """Eigene, einfache Label-Erkennung (unabhängig von canon())."""
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return None
    t = str(x).strip().lower()
    if not t or t in ("nan", "[empty]"):
        return None
    for keys, lab in ((("gantry", "multi-achs", "mehrachs", "portal"), "Gantry"), (("rotation", "dreh"), "Rotation"),
                      (("robot",), "Roboter"), (("greif", "gripper"), "Greifer"), (("linear", "hub"), "Linear"),
                      (("kombin", "combined"), "Kombi"), (("keine", "none", "sonstig"), "Keine")):
        if any(k in t for k in keys):
            return lab
    return "?"


def norm(s):
    s = "" if s is None or (isinstance(s, float) and np.isnan(s)) else str(s)
    return re.sub(r"[^0-9A-Z]", "", s.upper()).lstrip("0")


def bg_key(sap, tc):
    return ("S", norm(sap)) if norm(sap) else (("T", norm(tc)) if norm(tc) else None)


def read_r1(path):
    rows, head = [], None
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if not line.startswith("|") or re.fullmatch(r"[|\-: ]+", line.strip()):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if head is None:
            if any("SAP" in c for c in cells):
                head = cells
            continue
        rows.append(dict(zip(head, cells + [""] * (len(head) - len(cells)))))
    col = lambda *ks: next(c for c in head if all(k.lower() in c.lower() for k in ks))  # noqa: E731
    c_sap, c_tc, c_gt, c_alt = col("SAP"), col("Teamcenter"), col("Ground Truth"), col("weitere")
    c_pe = next((c for c in head if "prompt" in c.lower() or "konfig" in c.lower()), None)
    gt = {}
    for r in rows:
        k = bg_key(r[c_sap], r[c_tc])
        if k is None or (c_pe and r[c_pe].strip().lower() == "yes"):
            continue
        g = label(r[c_gt])
        alts = {label(a) for a in re.split(r"[,;]", r[c_alt]) if a.strip()} - {g, None}
        gt[k] = (g, {g} | alts)
    return gt


def read_run(path):
    df = pd.read_excel(path, sheet_name="Sheet1" if "Sheet1" in pd.ExcelFile(path).sheet_names else 0, dtype=str)
    cs = next((c for c in df.columns if "sap" in str(c).lower()), None)
    ct = next((c for c in df.columns if "teamcenter" in str(c).lower()), None)
    cp = next((c for c in df.columns if "predicted" in str(c).lower()), None)
    ce = next((c for c in df.columns if "prompt" in str(c).lower() and "engineer" in str(c).lower()), None)
    run = {}
    for _, r in df.iterrows():
        if ce and str(r[ce]).strip().lower() == "yes":
            continue
        k = bg_key(r[cs] if cs else None, r[ct] if ct else None)
        p = label(r[cp])
        if k and p is not None and k not in run:
            run[k] = p
    return run


def model_of(name):
    t = name.lower()
    for k, m in (("deepseek", "DeepSeek-V4-Flash"), ("haiku", "Claude Haiku 4.5"), ("opus", "Claude Opus 4.8"),
                 ("gpt", "GPT-5.5")):
        if k in t:
            return m
    if "gemini" in t:
        return "Gemini 2.5 Flash" if "flash" in t else "Gemini 2.5 Pro"
    return None


def macro(pairs):
    P, R, F = [], [], []
    for c in LABELS:
        tp = sum(1 for g, p in pairs if g == c and p == c)
        pc = sum(1 for g, p in pairs if p == c)
        gc = sum(1 for g, p in pairs if g == c)
        if pc:
            P.append(tp / pc)
        if gc:
            R.append(tp / gc)
        if pc or gc:
            F.append(2 * tp / (pc + gc))
    return np.mean(P) * 100, np.mean(R) * 100, np.mean(F) * 100


def _phi(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def _phi_inv(p):
    lo, hi = -10.0, 10.0
    for _ in range(200):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if _phi(mid) < p else (lo, mid)
    return (lo + hi) / 2


def bca(boots, theta, jack):
    """Eigene BCa-Rechnung (Efron): z0 aus Anteil < theta (Gleichstände halb), a aus Jackknife."""
    b = boots[~np.isnan(boots)]
    if np.allclose(b, theta, atol=1e-10, rtol=0):
        return theta, theta
    p = (np.sum(b < theta - 1e-10) + 0.5 * np.sum(np.abs(b - theta) <= 1e-10)) / len(b)
    p = min(max(p, 0.5 / len(b)), 1 - 0.5 / len(b))
    z0 = _phi_inv(p)
    d = jack.mean() - jack if len(jack) > 1 else np.zeros(1)
    a = np.sum(d ** 3) / (6 * np.sum(d ** 2) ** 1.5) if np.sum(d ** 2) > 0 else 0.0
    q = [_phi(z0 + (z0 + z) / (1 - a * (z0 + z))) for z in (_phi_inv(0.025), _phi_inv(0.975))]
    return np.percentile(b, 100 * q[0]), np.percentile(b, 100 * q[1])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--zehn", required=True)
    ap.add_argument("--gt", required=True)
    ap.add_argument("--werte", required=True, help="Wiederhollaeufe_R1.xlsx von evaluate_r1.py")
    ap.add_argument("--ziehungen", default=None, help="Bootstrap_Ziehungen_<GT>.csv (Standard: neben --werte)")
    a = ap.parse_args()
    gt = read_r1(a.gt)
    data = {}  # model -> ds -> [run]
    for f in sorted(Path(a.zehn).rglob("*.xlsx")):
        parts = [p.lower() for p in f.parts]
        if f.name.startswith("~$") or f.name.lower().startswith("nachlauf_") or any(p.startswith("_backup_vor_merge") for p in parts):
            continue
        ds = "70" if any("70bg" in p for p in parts) else "115"
        m = model_of(f.parent.name)
        if m:
            data.setdefault(m, {}).setdefault(ds, []).append(read_run(f))
    ref = pd.read_excel(a.werte, sheet_name="Werte")
    zpath = Path(a.ziehungen) if a.ziehungen else Path(a.werte).parent / f"Bootstrap_Ziehungen_{Path(a.gt).stem.upper()}.csv"
    if not zpath.exists():
        raise SystemExit(f"Ziehungen nicht gefunden: {zpath} (wird von evaluate_r1.py erzeugt; sonst --ziehungen angeben)")
    Z = pd.read_csv(zpath, dtype=str).drop(columns="Ziehung")
    zkey = lambda v: ("T", norm(v[3:])) if str(v).upper().startswith("TC:") else bg_key(v, None)  # noqa: E731
    Zk = {c: [zkey(v) for v in Z[c]] for c in Z.columns}
    main_all = set().union(*[set().union(*d["115"]) for d in data.values() if d.get("115")])
    n_main = 0
    for c in Z.columns:
        if any(k in main_all for k in Zk[c]):
            n_main += 1
        else:
            break
    print(f"Ziehungen: {zpath.name}, {len(Z)} × {len(Z.columns)} (davon {n_main} Hauptdatensatz)")
    ok = bad = 0
    for m, d in data.items():
        if not d.get("115"):
            print(f"HINWEIS {m}: keine 115-BG-Läufe gefunden – übersprungen")
            continue
        for scope in ("115", "185"):
            if scope == "115":
                runs = d.get("115", [])
            else:
                if not d.get("70"):
                    continue
                n = min(len(d["115"]), len(d["70"]))
                runs = [{**d["115"][i], **d["70"][i]} for i in range(n)]
            for sub in ("alle", "eindeutig", "mehrdeutig"):
                keys = [k for k in gt if sub == "alle" or (len(gt[k][1]) > 1) == (sub == "mehrdeutig")]
                keys = [k for k in keys if any(k in r for r in runs)]
                if not keys or not runs:
                    continue
                accs = [np.mean([r[k] in gt[k][1] for k in keys if k in r]) * 100 for r in runs]
                mine = {"n BG": len(keys), "Läufe": len(runs), "Accuracy Mittel (%)": np.mean(accs),
                        "SD (pp)": np.std(accs, ddof=1) if len(accs) > 1 else np.nan}
                if sub == "eindeutig":
                    prf = [macro([(gt[k][0], r[k]) for k in keys if k in r]) for r in runs]
                    mine.update({"Macro-P (%)": np.mean([x[0] for x in prf]), "Macro-R (%)": np.mean([x[1] for x in prf]),
                                 "Macro-F1 (%)": np.mean([x[2] for x in prf])})
                # eigenes Bootstrap (je Datensatz getrennt bei 185); Statistik wie der Mittelwert:
                # Accuracy je Lauf über die gezogenen BG, dann Mittel über die Läufe
                M = np.array([[float(r[k] in gt[k][1]) if k in r else np.nan for r in runs] for k in keys])
                # Bootstrap mit denselben Ziehungen wie evaluate_r1 (Datei Bootstrap_Ziehungen_<GT>.csv), eigene Rechnung:
                # Gewicht = Häufigkeit der BG in Ziehung b; Accuracy je Lauf über die gezogenen BG, dann Mittel
                cols_used = Z.columns if scope == "185" else Z.columns[:n_main]
                W = np.zeros((len(Z), len(keys)))
                kpos = {k: j for j, k in enumerate(keys)}
                for c in cols_used:
                    for i, k in enumerate(Zk[c]):
                        if k in kpos:
                            W[i, kpos[k]] += 1
                with np.errstate(all="ignore"):
                    acc_b = (W @ np.nan_to_num(M)) / (W @ (~np.isnan(M)).astype(float))
                    boots = np.nanmean(acc_b, axis=1) * 100
                mine["Perzentil-KI unten (%)"] = np.nanpercentile(boots, 2.5)
                mine["Perzentil-KI oben (%)"] = np.nanpercentile(boots, 97.5)
                # BCa, eigene Rechnung: Punktschätzer = Mittel der Lauf-Accuracies; Jackknife = dieselbe Statistik
                # ohne jeweils eine Baugruppe (bei 115 nur BG des Hauptdatensatzes)
                in_scope = keys  # bei 115 enthalten die Läufe nur BG des Hauptdatensatzes

                def stat(ks):
                    return np.mean([np.mean([r[k] in gt[k][1] for k in ks if k in r]) for r in runs
                                    if any(k in r for k in ks)]) * 100
                theta = stat(in_scope)
                jack = np.array([stat([k for k in in_scope if k != x]) for x in in_scope]) if len(in_scope) > 1 else np.array([])
                mine["KI unten (%)"], mine["KI oben (%)"] = bca(boots, theta, jack)
                row = ref[(ref["Modell"] == m) & (ref["Datensatz"].astype(str) == scope) & (ref["Teilmenge"] == sub)]
                if row.empty:
                    print(f"FEHLT in Werte: {m} {scope} {sub}")
                    bad += 1
                    continue
                row = row.iloc[0]
                for col, v in mine.items():
                    if col not in row or (isinstance(v, float) and np.isnan(v)):
                        continue
                    if abs(float(row[col]) - float(v)) <= 0.011:
                        ok += 1
                    else:
                        bad += 1
                        print(f"ABWEICHUNG {m} {scope} {sub} {col}: evaluate_r1 {row[col]} / Gegenrechnung {v:.3f}")
    for m in sorted(set(ref["Modell"]) - set(data)):
        print(f"HINWEIS: {m} steht in Werte, aber unter --zehn wurden keine Läufe gefunden")
        bad += 1
    print(f"\nGegenrechnung: {ok} Werte übereinstimmend, {bad} Abweichungen.")
    if bad == 0:
        print("OK – alle Werte unabhängig bestätigt.")


if __name__ == "__main__":
    main()
