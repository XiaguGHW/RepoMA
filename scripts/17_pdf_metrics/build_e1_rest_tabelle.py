"""
Übersicht der E1-Baugruppen, die nicht im Review waren (Wunsch Jonas, 02.12.2026), im Format der
Review-Tabellen, aber ohne Review-Spalten. Damit ist die Referenz vollständig in Excel abgebildet.

Auswahl: ausgewertete Baugruppen (ohne Label-Konfiguration) mit Register E1, bei denen kein LLM-Lauf ein
anderes Label vergeben hat (= Gegenstück zur Auswahl in build_review_template.py; erwartet: 56).
Optional --review: die finalen Review-Tabellen; dann werden genau die dort nicht enthaltenen Baugruppen
aufgenommen (Review + diese Liste = alle 185), und Abweichungen von der Regel oben werden gemeldet.

Eine Zeile je Baugruppe (bei E1 gibt es nur ein Label). Begründung = vollständiges Reasoning eines LLM-Laufs
mit diesem Label, gewählt wie in den Review-Tabellen (Gemini 2.5 Pro > Opus > Flash > GPT > Haiku > DeepSeek,
P3 bevorzugt, dann Dateiname). Da alle LLM-Läufe übereinstimmen, steht diese Begründung stellvertretend
für alle. Blatt „LLM-Reasoning“ enthält alle Begründungen zum Nachlesen.

Aufruf (in 00_Skripte):
  python build_e1_rest_tabelle.py --gt R3.md --dir "..\\01_Prompt_P1-P4" --dir "..\\02_Input_P3"
         --dir "..\\03_Wiederholung_10runs" --mensch $ws --out "..\\05_Ergebnisse_R3\\E1_ohne_Review_R3.xlsx"
Danach Screenshots:
  python add_screenshots.py --quelle $ws --blatt "R1_Ground_Truth_Abb" --ziel "..\\05_Ergebnisse_R3\\E1_ohne_Review_R3.xlsx"
         --out "..\\05_Ergebnisse_R3\\E1_ohne_Review_R3_Bilder.xlsx"
"""
import argparse
import re
import sys
from collections import Counter
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter as gl

sys.path.insert(0, str(Path(__file__).resolve().parent))
import evaluate_r1 as R                    # noqa: E402
import eval_input_regime_r1 as G           # noqa: E402
import fill_mehrdeutig_llm as F            # noqa: E402
import fill_mehrdeutig_mensch as H         # noqa: E402

cm = R.cm
CLS = ["Lineareinheit", "Rotationseinheit", "Greifer", "Multi-Achs-System (Gantry)", "Roboter",
       "Kombinierte Einheit", "Keine der verfügbaren Klassen"]


def njn(n, N):
    return "–" if not N else (f"ja ({n}/{N})" if n else f"nein (0/{N})")


def review_keys(paths):
    keys = set()
    for p in paths:
        wb = load_workbook(p, read_only=True, data_only=True)
        for ws in wb.worksheets:
            hr = col = None
            for i, row in enumerate(ws.iter_rows(min_row=1, max_row=15, values_only=True), 1):
                vals = [str(v).strip() if v is not None else "" for v in row]
                if "Referenz final" in vals and any(v.lower().startswith("sap") for v in vals):
                    hr, col = i, next(j for j, v in enumerate(vals) if v.lower().startswith("sap"))
                    break
            if hr is None:
                continue
            for row in ws.iter_rows(min_row=hr + 1, values_only=True):
                v = row[col] if col < len(row) else None
                if v:
                    k = cm.match_key(str(v).strip(), None) or cm.match_key(None, str(v).strip())
                    if k:
                        keys.add(k)
    return keys


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--gt", required=True, help="R3.md")
    ap.add_argument("--dir", action="append", required=True, help="LLM-Ergebnisordner (mehrfach)")
    ap.add_argument("--mensch", required=True, help="Workshop-Datei")
    ap.add_argument("--blatt-mensch", default=None)
    ap.add_argument("--review", action="append", default=[], help="Finale_Referenz_*.xlsx (optional, Kontrolle)")
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    gt_name = (re.match(r"(R\d+)", Path(a.gt).stem, re.I) or [Path(a.gt).stem])[0].upper()

    gt, pe, _ = R.load_gt(a.gt)
    reg = G.registers(a.gt)
    order, raw = [], {}
    L = Path(a.gt).read_text(encoding="utf-8").splitlines()
    hi = next(i for i, l in enumerate(L) if l.startswith("|") and "SAP" in l)
    for l in L[hi + 2:]:
        if l.startswith("|"):
            c = [x.strip() for x in l.strip().strip("|").split("|")] + [""] * 6
            k = cm.match_key(c[0] or None, c[1] or None)
            if k and k not in raw:
                raw[k] = (c[0], c[1])
                order.append(k)

    print("LLM-Ergebnisse lesen …")
    hits, _, nfiles = F.collect_llm(a.dir, set(gt))
    print(f"  {nfiles} Ergebnisdateien")
    ann, _ = H.read_mensch(a.mensch, a.blatt_mensch)

    rev = review_keys(a.review) if a.review else set()
    sel, warn = [], []
    for k in order:
        if k in pe or k in rev:
            continue
        llm = [x for x in hits.get(k, []) if x[4] and not str(x[4]).startswith("UNGÜLTIG")]
        dev = sum(1 for x in llm if x[4] != gt[k][0])
        hum = Counter(lab for _, lab, _, _ in ann.get(k, []))
        ok = reg.get(k) == "E1" and dev == 0
        if a.review:            # mit Review-Dateien: alle nicht reviewten BG, Abweichungen nur melden
            sel.append(k)
            if not ok:
                warn.append(f"{k}: nicht im Review, aber Register {reg.get(k)} / {dev} abweichende LLM-Läufe")
        elif ok:
            sel.append(k)
        if k in sel and set(hum) - {gt[k][0]}:
            warn.append(f"{k}: menschliche Labels {dict(hum)} nicht einstimmig")
    n_eval = sum(1 for k in order if k not in pe)
    print(f"Ausgewählt: {len(sel)} E1-Baugruppen ohne Review"
          + (f"; Review: {len(rev & set(order) - set(pe))} BG; zusammen {len(sel) + len(rev & set(order) - set(pe))} "
             f"von {n_eval}" if a.review else ""))
    for w in warn:
        print("  !", w)

    wb = Workbook()
    ws = wb.active
    ws.title = "E1 ohne Review"
    ws.sheet_view.showGridLines = False
    grey, blue = PatternFill("solid", fgColor="D9D9D9"), PatternFill("solid", fgColor="DDEBF7")
    thin = Side(style="thin", color="BFBFBF")
    box = Border(left=thin, right=thin, top=thin, bottom=thin)
    ws.cell(2, 2, f"Übersicht: E1-Baugruppen ohne Review (Ground Truth {gt_name})").font = Font(bold=True, size=14)
    ws.cell(3, 2, "Eine Zeile je Baugruppe. E1 = alle Workshop-Teilnehmenden und alle LLM-Läufe vergeben dasselbe Label; "
                  "daher nicht im Review. Begründung = vollständige LLM-Begründung für dieses Label "
                  "(stellvertretend für alle übereinstimmenden Läufe).").font = Font(italic=True, color="595959")
    head = ["Nr.", "SAP Nr", "Screenshot", "Label", "Begründung", "Teamcenter", "Datensatz",
            "von Mensch vergeben", "von LLM vergeben", f"Register ({gt_name})", "Begründung aus"]
    widths = [6, 14, 30, 22, 90, 13, 10, 13, 13, 11, 30]
    hr = 5
    for j, (h, w) in enumerate(zip(head, widths), start=2):
        c = ws.cell(hr, j, h)
        c.font, c.fill, c.border = Font(bold=True), grey, box
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        ws.column_dimensions[gl(j)].width = w
    ws.column_dimensions["A"].width = 2

    reasoning_rows = []
    sel.sort(key=lambda k: (CLS.index(gt[k][0]) if gt[k][0] in CLS else 99, raw[k][0] or raw[k][1]))
    for nr, k in enumerate(sel, 1):
        r = hr + nr
        sap, tc = raw[k]
        lab = gt[k][0]
        llm = [x for x in hits.get(k, []) if x[4]]
        hum = ann.get(k, [])
        cand = [x for x in llm if x[4] == lab and x[6] and len(str(x[6]).strip()) > 40]
        cand.sort(key=lambda x: (F.MODEL_PRIO.index(x[0]) if x[0] in F.MODEL_PRIO else 99, x[1] != "P3", x[3]))
        if cand:
            grund = re.sub(r"[ \t]+", " ", str(cand[0][6])).strip()
            quelle = f"{cand[0][0]}, {cand[0][1]}, {cand[0][2]}"
        else:
            grund, quelle = "Keine verwertbare LLM-Begründung vorhanden.", "–"
        ds = "115 BG" if k in set(cm.MAIN_115) else "70 BG"
        hum_n = sum(1 for _, l_, _, _ in hum if l_ == lab)
        llm_n = sum(1 for x in llm if x[4] == lab)
        vals = [nr, sap or tc, None, lab, grund, tc or None, ds, njn(hum_n, len(hum)), njn(llm_n, len(llm)),
                reg.get(k, ""), quelle]
        for j, v in enumerate(vals, start=2):
            c = F.put(ws, r, j, v) if isinstance(v, str) else ws.cell(r, j, v)
            c.border = box
            c.alignment = Alignment(vertical="top", wrap_text=(j == 6),
                                    horizontal="left" if j in (5, 6, 12) else "center")
        ws.cell(r, 5).fill = blue
        ws.row_dimensions[r].height = 150
        for m, p, i, fid, pr, pos, rea in llm:
            reasoning_rows.append([sap, tc, reg.get(k, ""), m, p, i, Path(fid).name, pr, rea])
    ws.freeze_panes = f"C{hr + 1}"
    ws.auto_filter.ref = f"B{hr}:{gl(1 + len(head))}{hr + len(sel)}"
    n = len(sel) + hr + 2
    for i, t in enumerate([
            f"{len(sel)} Baugruppen. Zusammen mit den Review-Tabellen (Final Data E1 E2, Final Data M) ist die Referenz "
            f"{gt_name} damit vollständig (185 ausgewertete Baugruppen, ohne Label-Konfiguration).",
            "von Mensch / LLM vergeben: Anzahl der Klassifikationen mit diesem Label / alle Klassifikationen der Baugruppe.",
            "Begründung aus: Modell, Prompt, Eingabe des Laufs, dessen Begründung übernommen wurde; alle Läufe im Blatt "
            "„LLM-Reasoning“."]):
        ws.cell(n + i, 2, t).font = Font(italic=True, size=9, color="595959")

    s = wb.create_sheet("LLM-Reasoning")
    hd = ["SAP Nr", "Teamcenter", "Register", "Modell", "Prompt", "Eingabe", "Datei", "Predicted_Label", "Reasoning"]
    for j, h in enumerate(hd, 1):
        c = s.cell(1, j, h)
        c.font, c.fill = Font(bold=True), grey
        s.column_dimensions[gl(j)].width = [14, 13, 9, 18, 7, 8, 30, 24, 110][j - 1]
    for i_, row in enumerate(reasoning_rows, 2):
        for j, v in enumerate(row, 1):
            F.put(s, i_, j, v)
    s.freeze_panes = "C2"
    s.auto_filter.ref = f"A1:I{max(len(reasoning_rows) + 1, 1)}"

    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out = F.save_safe(wb, out)
    print(f"Ausgabe: {out}  ({len(sel)} Baugruppen, {len(reasoning_rows)} LLM-Begründungen)")


if __name__ == "__main__":
    main()
