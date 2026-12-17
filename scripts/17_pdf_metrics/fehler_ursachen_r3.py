"""Fehlerhafte Baugruppen unter R3 mit Reasoning sammeln und mit der alten Ursachen-Kategorie verknüpfen (5.7).

Zwei Quellen (wie die alte Fehleranalyse):
  --input  Eingabevergleich: Einzelläufe mit P3 (02_Input_P3; alle Modelle und Eingaben, 185 BG)
  --zehn   Wiederholungsläufe der fünf Konfigurationen (03_Wiederholung_10runs)
Jede Vorhersage wird gegen R3 (zulässige Labelmenge) bewertet. Je Baugruppe: wo sie falsch war,
die alte Kategorie aus fehler_ursachen_alt.csv (aus thesis/error_cause_mapping.md, 58 BG) und
leere Spalten zum Ausfüllen. Je Baugruppe × Quelle ein Beispiel-Reasoning (häufigste falsche
Vorhersage, erster Lauf damit).

Ausgabe (Excel):
  BG_Liste   eine Zeile je fehlerhafter Baugruppe; Spalten „Ursache_neu“ und „Notiz“ zum Ausfüllen
             (nur nötig, wo Ursache_alt fehlt oder nicht mehr passt)
  Reasoning  Beispiel-Reasoning je Baugruppe × Quelle
  Kategorien Definitionen der fünf Kategorien

Aufruf (im Ordner 00_Skripte; braucht evaluate_r1.py, evaluate_r1_ergebnisse.py, evaluate_pdf_results.py usw.):
    python fehler_ursachen_r3.py --gt R3.md --input "..\\02_Input_P3" --zehn "..\\03_Wiederholung_10runs" --alt fehler_ursachen_alt.csv --out "..\\05_Ergebnisse_R3\\Fehler_Ursachen_R3.xlsx"
"""
import argparse
import sys
from collections import Counter, defaultdict
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import evaluate_r1 as R  # noqa: E402
import evaluate_r1_ergebnisse as X  # noqa: E402

E, cm = R.E, R.cm

KATEGORIEN = [
    ("Actuator miscounting", "Aktoren nach Codebook Abschnitt 3 falsch gezählt: passive Teile, Endeffektor-Antriebe "
     "oder nicht vorhandene Antriebe als Aktoren der Hauptfunktion gezählt (zu viele) bzw. Aktoren übersehen "
     "oder zwei Richtungen als eine gezählt (zu wenige)."),
    ("Information overload", "Hauptzeichnung geht in Zulieferer-Katalogen, Handbüchern, Angeboten oder Datenblättern "
     "unter; das Modell klassifiziert ein Kaufteil statt der Baugruppe."),
    ("Gantry test misapplied", "Gantry-Test (Codebook Abschnitt 4) falsch angewendet: beidseitige Führung und "
     "einseitiger Ausleger verwechselt, durch Teilenamen wie „Portalachse“ irregeführt."),
    ("Incomplete or inconsistent documentation", "Zeichnung und Stückliste widersprechen sich, 3D-Modell fehlerhaft "
     "oder die klassenbestimmende Komponente fehlt in den Unterlagen."),
    ("Other", "Sonstiges, z. B. Hauptfunktion nicht als Handhabung erkannt (S1)."),
]


def read_with_reason(path, gt, pe):
    """{BG: (Vorhersage, Reasoning)} – Zuordnung wie evaluate_r1.read_predictions."""
    xl = pd.ExcelFile(path)
    df = pd.read_excel(path, sheet_name=xl.sheet_names[0], dtype=str)
    cols = list(df.columns)
    c_sap, c_tc = E.find_col(cols, contains=["sap"]), E.find_col(cols, contains=["teamcenter"])
    c_pred = E.find_col(cols, contains=["predicted"])
    c_reas = E.find_col(cols, contains=["reason"]) or E.find_col(cols, contains=["begründ"])
    c_pe = E.find_col(cols, contains=["prompt", "engineer"])
    if not c_pred or not (c_sap or c_tc):
        return {}
    out = {}
    for _, r in df.iterrows():
        if c_pe and str(r[c_pe]).strip().lower() == "yes":
            continue
        k = cm.match_key(r[c_sap] if c_sap else None, r[c_tc] if c_tc else None)
        if k is None or k in pe or k not in gt or k in out:
            continue
        raw = "" if E.is_empty(r[c_pred]) else str(r[c_pred]).strip()
        if not raw or raw.upper() == "[EMPTY]":
            continue
        p = cm.canon(raw) or ("UNGÜLTIG:" + raw)
        reas = "" if not c_reas or E.is_empty(r[c_reas]) else str(r[c_reas]).strip()
        out[k] = (p, reas)
    return out


def files_by_model(root):
    """[(Modell, Datei)] für alle Ergebnisdateien unter root (Modell aus dem Ordnernamen)."""
    res = []
    for f in sorted(Path(root).rglob("*")):
        if f.suffix.lower() not in (".xlsx", ".xlsm") or E.is_output_or_backup(f):
            continue
        if any(p.lower() in R.SKIP_DIRS or p.lower().startswith("_backup_vor_merge") for p in f.parts):
            continue
        model = E.model_name(f.parent)
        if model not in X.MODELS:
            model = E.model_name(f)
        if model not in X.MODELS:
            continue
        res.append((model, f))
    return res


def short(m):
    return (m.replace("Gemini 2.5 ", "").replace("Claude ", "").replace(" 4.5", "").replace(" 4.8", "")
            .replace("DeepSeek-V4-Flash", "DeepSeek"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gt", required=True)
    ap.add_argument("--input", required=True, help="Ordner Eingabevergleich (P3, Einzelläufe)")
    ap.add_argument("--zehn", required=True, help="Ordner Wiederholungsläufe")
    ap.add_argument("--alt", default="fehler_ursachen_alt.csv")
    ap.add_argument("--out", default="Fehler_Ursachen_R3.xlsx")
    a = ap.parse_args()

    gt, pe, _ = R.load_gt(a.gt)
    alt = {}
    if Path(a.alt).exists():
        for _, r in pd.read_csv(a.alt, dtype=str).fillna("").iterrows():
            alt[r["Baugruppe"].strip()] = (r["Ursache_alt"], r["Begruendung_alt"])
    else:
        print(f"  ! {a.alt} nicht gefunden – Spalte Ursache_alt bleibt leer")

    # Quelle -> BG -> Liste (Vorhersage, Reasoning, korrekt)
    runs = defaultdict(lambda: defaultdict(list))
    seen_input = Counter()
    for model, f in files_by_model(a.input):
        _, pr, inp = X.tokens(f)
        if pr not in (None, "P3"):
            continue
        inp = inp or X.PREF.get(model, "pdf")
        src = f"Eingabe {short(model)}/{ {'pdf': 'PDF', 'image': 'Bild', 'text': 'Text'}.get(inp, inp) }"
        seen_input[src] += 1
        for k, (p, reas) in read_with_reason(f, gt, pe).items():
            runs[src][k].append((p, reas, R.correct(gt, k, p)))
    for src, n in sorted(seen_input.items()):
        if n > 2:   # 115 + 70 je eine Datei erwartet
            print(f"  ! {src}: {n} Dateien – bitte prüfen, ob nur P3-Einzelläufe im Ordner liegen")
    for model, f in files_by_model(a.zehn):
        src = f"10 runs {short(model)}"
        for k, (p, reas) in read_with_reason(f, gt, pe).items():
            runs[src][k].append((p, reas, R.correct(gt, k, p)))

    bg_rows, reas_rows = {}, []
    for src in sorted(runs):
        for k, lst in runs[src].items():
            wrong = [(p, r) for p, r, ok in lst if not ok]
            if not wrong:
                continue
            g, allowed = gt[k]
            row = bg_rows.setdefault(k, {
                "Baugruppe": k, "Datensatz": "115 BG" if k in set(cm.MAIN_115) else "70 BG",
                "Teilmenge": "mehrdeutig" if len(allowed) > 1 else "eindeutig",
                "Primärlabel (R3)": g, "weitere zulässige (R3)": ", ".join(sorted(allowed - {g})),
                "Fehler Eingabevergleich": [], "Fehler 10 runs": []})
            cnt = Counter(p for p, _ in wrong)
            preds = ", ".join(f"{p} × {n}" if n > 1 else p for p, n in cnt.most_common())
            if src.startswith("10 runs"):
                row["Fehler 10 runs"].append(f"{src[8:]} {len(wrong)}/{len(lst)}: {preds}")
            else:
                row["Fehler Eingabevergleich"].append(f"{src[8:]}: {preds}")
            top = cnt.most_common(1)[0][0]
            reas_rows.append({"Baugruppe": k, "Quelle": src, "falsch / Läufe": f"{len(wrong)}/{len(lst)}",
                              "Vorhersage": top,
                              "Reasoning": next(r for p, r in wrong if p == top)[:4000]})

    rows = []
    for k, row in bg_rows.items():
        u, b = alt.get(k, ("", ""))
        n_e, n_z = len(row["Fehler Eingabevergleich"]), len(row["Fehler 10 runs"])
        rows.append({**{c: v for c, v in row.items() if not isinstance(v, list)},
                     "Fehler Eingabevergleich": "; ".join(row["Fehler Eingabevergleich"]),
                     "Fehler 10 runs": "; ".join(row["Fehler 10 runs"]),
                     "in Eingabevergleich": "ja" if n_e else "", "in 10 runs": "ja" if n_z else "",
                     "Ursache_alt": u, "Begründung_alt": b, "Ursache_neu": "", "Notiz": ""})
    df = pd.DataFrame(rows).sort_values(["Ursache_alt", "Baugruppe"], key=lambda s: s.replace("", "~"))
    rdf = pd.DataFrame(reas_rows).sort_values(["Baugruppe", "Quelle"])

    n_e = (df["in Eingabevergleich"] == "ja").sum()
    n_z = (df["in 10 runs"] == "ja").sum()
    both = ((df["in Eingabevergleich"] == "ja") & (df["in 10 runs"] == "ja")).sum()
    print(f"\nQuellen eingelesen: {', '.join(sorted(runs))}")
    print(f"Fehlerhafte BG (unter R3): Eingabevergleich {n_e}, 10 runs {n_z}, beide {both}, gesamt {len(df)}")
    print(f"davon mit alter Kategorie: {(df['Ursache_alt'] != '').sum()}, ohne (neu zu kategorisieren): "
          f"{(df['Ursache_alt'] == '').sum()}")
    weg = sorted(set(alt) - set(df["Baugruppe"]))
    print(f"alte Fehler-BG, die unter R3 nicht mehr falsch sind: {len(weg)}" + (f" ({', '.join(weg)})" if weg else ""))
    print("\nalte Kategorien der aktuellen Fehler-BG:")
    print(df[df["Ursache_alt"] != ""]["Ursache_alt"].value_counts().to_string())

    with pd.ExcelWriter(a.out) as xw:
        df.to_excel(xw, sheet_name="BG_Liste", index=False)
        rdf.to_excel(xw, sheet_name="Reasoning", index=False)
        pd.DataFrame(KATEGORIEN, columns=["Kategorie", "Definition"]).to_excel(xw, sheet_name="Kategorien", index=False)
    print(f"\nAusgabe: {a.out}")


if __name__ == "__main__":
    main()
