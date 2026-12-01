"""
Erzeugt die finale Referenz (R3) aus R2.md und den finalen Reviews (Jonas, Duanni, David).

Review-Dateien: je Zeile eine Kombination Baugruppe × Label, Spalte „Referenz final“ = passed/failed
(Finale_Referenz_M.xlsx für die M-Baugruppen, Finale_Referenz_E1E2.xlsx für E2 und E1 mit abweichender
LLM-Vorhersage). Für jede reviewte Baugruppe gilt:

- zulässige Labelmenge = alle Labels mit „passed“;
- Primärlabel = Ground Truth aus R2, wenn es „passed“ ist, sonst das erste „passed“-Label der Datei;
- Register: mehr als ein zulässiges Label -> M; ein Label -> Register aus R2 (E1/E2), früheres M -> E2.

Nicht reviewte Baugruppen (E1, alle LLM-Vorhersagen gleich der GT) werden unverändert aus R2 übernommen.
Label-Konfiguration wird aus R2 übernommen.

Ausgabe: R3.md (199 BG), R3_185BG.md (ohne Label-Konfiguration), R3_Aenderungen_gegenueber_R2.md.

Beispiel:
  python make_gt_final.py --basis ..\\..\\thesis\\R2.md --review Finale_Referenz_M.xlsx
         --review Finale_Referenz_E1E2.xlsx --out ..\\..\\thesis
"""
import argparse
import re
import sys
from collections import Counter
from pathlib import Path

from openpyxl import load_workbook

sys.path.insert(0, str(Path(__file__).resolve().parent))
import evaluate_pdf_results as E  # noqa: E402

cm = E.cm
ABBR = {"Lineareinheit": "LE", "Rotationseinheit": "RE", "Greifer": "GR", "Multi-Achs-System (Gantry)": "MA",
        "Roboter": "RO", "Kombinierte Einheit": "KE", "Keine der verfügbaren Klassen": "SO"}
ORDER = list(ABBR)
COLS = ["SAP-Nummer", "Teamcenter", "Ground Truth", "Register", "Weitere zulässige Ground Truth (nur bei M)",
        "Label-Konfiguration"]


def read_md(path):
    head, rows = None, []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if not line.startswith("|") or set(line.replace("|", "").strip()) <= set("-: "):
            continue
        c = [x.strip() for x in line.strip().strip("|").split("|")]
        if head is None and any("SAP" in x for x in c):
            head = c
            continue
        if head and len(c) >= len(head) - 1:
            rows.append(dict(zip(head, c + [""] * (len(head) - len(c)))))
    return rows


def read_review(path):
    """[(schlüssel, label, passed/failed, excelzeile)]"""
    ws = load_workbook(path, data_only=True).active
    hr = col = None
    for row in ws.iter_rows(min_row=1, max_row=15):
        vals = {str(c.value).strip(): c.column for c in row if c.value is not None}
        if "Referenz final" in vals and "Label" in vals:
            hr, col = row[0].row, vals
            break
    if hr is None:
        raise SystemExit(f"{path}: Kopfzeile mit „Label“ und „Referenz final“ nicht gefunden")
    sap_c = next(v for k, v in col.items() if "sap" in k.lower())
    out = []
    for r in range(hr + 1, ws.max_row + 1):
        key = ws.cell(r, sap_c).value
        if key is None or str(key).strip() == "":
            continue
        lab = cm.canon(str(ws.cell(r, col["Label"]).value).strip())
        v = str(ws.cell(r, col["Referenz final"]).value or "").strip().lower()
        if v not in ("passed", "failed"):
            raise SystemExit(f"{path} Zeile {r}: „Referenz final“ = {v!r} (erwartet passed/failed)")
        out.append((str(key).strip(), lab, v, r))
    return out


def fmt_set(s):
    return "{" + ", ".join(ABBR[c] for c in ORDER if c in s) + "}"


def write_md(path, title, notes, rows, counts):
    L = [f"# {title}", ""] + [f"- {n}" for n in notes] + ["", "| Register | Anzahl |", "| --- | ---: |"]
    L += [f"| {k} | {counts.get(k, 0)} |" for k in ("E1", "E2", "M")] + [f"| Gesamt | {sum(counts.values())} |", ""]
    L += ["| " + " | ".join(COLS) + " |", "| " + " | ".join("---" for _ in COLS) + " |"]
    L += ["| " + " | ".join(r[c] for c in COLS) + " |" for r in rows]
    Path(path).write_text("\n".join(L) + "\n", encoding="utf-8")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--basis", required=True, help="R2.md")
    ap.add_argument("--review", action="append", required=True, help="Finale_Referenz_*.xlsx (mehrfach)")
    ap.add_argument("--name", default="R3")
    ap.add_argument("--out", default=".")
    a = ap.parse_args(argv)

    base = read_md(a.basis)
    idx = {}
    for i, r in enumerate(base):
        for k in (r["SAP-Nummer"], r["Teamcenter"]):
            if k:
                idx[k] = i
    rev = {}
    for f in a.review:
        for key, lab, v, xr in read_review(f):
            if key not in idx:
                raise SystemExit(f"{f} Zeile {xr}: {key} nicht in {a.basis}")
            if lab.startswith("UNGÜLTIG"):
                raise SystemExit(f"{f} Zeile {xr}: Label nicht erkannt")
            d = rev.setdefault(idx[key], {})
            if lab in d and d[lab] != v:
                raise SystemExit(f"{key}: Label {lab} widersprüchlich bewertet")
            d[lab] = v
    print(f"Reviews: {len(rev)} Baugruppen, {sum(len(d) for d in rev.values())} Label-Zeilen")

    rows, changes = [], []
    for i, r in enumerate(base):
        g = cm.canon(r["Ground Truth"])
        alts = [cm.canon(x.strip()) for x in re.split(r"[,;]", r["Weitere zulässige Ground Truth (nur bei M)"]) if x.strip()]
        old, reg = {g, *alts}, r["Register"]
        if i in rev:
            ps = [lab for lab, v in rev[i].items() if v == "passed"]
            if not ps:
                raise SystemExit(f"{r['SAP-Nummer'] or r['Teamcenter']}: kein Label „passed“")
            prim = g if g in ps else ps[0]
            new = set(ps)
            nreg = "M" if len(new) > 1 else (reg if reg in ("E1", "E2") else "E2")
            missing = old - set(rev[i])
            if missing:
                print(f"  Hinweis {r['SAP-Nummer']}: Label aus R2 nicht im Review, entfällt: {sorted(missing)}")
        else:
            prim, new, nreg = g, old, reg
        rows.append({**r, "Ground Truth": prim, "Register": nreg,
                     "Weitere zulässige Ground Truth (nur bei M)": ", ".join(c for c in ORDER if c in new - {prim})})
        if new != old or prim != g or nreg != reg:
            changes.append((r["SAP-Nummer"] or r["Teamcenter"], r["Teamcenter"], reg, fmt_set(old), nreg, fmt_set(new),
                            ABBR[g], ABBR[prim], r["Label-Konfiguration"] == "yes"))

    out = Path(a.out)
    n = a.name
    c199 = Counter(r["Register"] for r in rows)
    eval_rows = [r for r in rows if r["Label-Konfiguration"] != "yes"]
    c185 = Counter(r["Register"] for r in eval_rows)
    common = ["Register: E1 und E2 = eindeutig, M = mehrdeutig (weitere zulässige Labels in Spalte 5).",
              "Grundlage: R2.md; die 136 Baugruppen der finalen Reviews (35 M, 47 E2, 54 E1 mit abweichender "
              "LLM-Vorhersage) wurden je Label von Jonas und Duanni bewertet, bei Abweichung entschied David "
              "(Spalte „Referenz final“). Zulässig = alle Labels mit „passed“.",
              "Primärlabel = Ground Truth aus R2, wenn zulässig, sonst das erste zulässige Label. Früheres M mit "
              "nur noch einem zulässigen Label -> E2; E1/E2 mit mehreren zulässigen Labels -> M.",
              "Nicht reviewte Baugruppen (E1, alle LLM-Vorhersagen gleich der GT) unverändert aus R2.",
              f"Änderungen gegenüber R2: {n}_Aenderungen_gegenueber_R2.md."]
    write_md(out / f"{n}.md", f"Ground Truth {n} (finale Referenz)",
             ["199 Baugruppen wie R2.md.", *common,
              "Label-Konfiguration = yes: für Prompt Engineering / die Label-Konfiguration verwendet, in der "
              "Auswertung ausgeschlossen (14 Baugruppen)."], rows, c199)
    write_md(out / f"{n}_185BG.md", f"Ground Truth {n} – 185 ausgewertete Baugruppen",
             [f"Auszug aus {n}.md: ohne die 14 Baugruppen der Label-Konfiguration; 199 − 14 = 185.", *common],
             eval_rows, c185)

    old185 = Counter(r["Register"] for r in base if r["Label-Konfiguration"] != "yes")
    L = [f"# Änderungen {n} gegenüber R2", "",
         f"{len(changes)} Baugruppen geändert, davon {sum(1 for c in changes if not c[8])} unter den 185 "
         f"ausgewerteten (die übrigen gehören zur Label-Konfiguration).", "",
         "| Register (185 BG) | R2 | " + n + " |", "| --- | ---: | ---: |"]
    L += [f"| {k} | {old185.get(k, 0)} | {c185.get(k, 0)} |" for k in ("E1", "E2", "M")]
    L += [f"| Gesamt | {sum(old185.values())} | {sum(c185.values())} |", "",
          "| SAP | Teamcenter | Register R2 | Labels R2 | Register " + n + " | Labels " + n +
          " | Primärlabel R2 → " + n + " | Label-Konfig. |",
          "| --- | --- | --- | --- | --- | --- | --- | --- |"]
    for c in changes:
        L.append(f"| {c[0]} | {c[1]} | {c[2]} | {c[3]} | {c[4]} | {c[5]} | "
                 f"{c[6] if c[6] == c[7] else c[6] + ' → ' + c[7]} | {'yes' if c[8] else ''} |")
    L += ["", "LE = Lineareinheit, RE = Rotationseinheit, GR = Greifer, MA = Multi-Achs-System (Gantry), "
          "RO = Roboter, KE = Kombinierte Einheit, SO = Keine der verfügbaren Klassen"]
    (out / f"{n}_Aenderungen_gegenueber_R2.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"{n}: 199 BG {dict(c199)}; 185 BG {dict(c185)}; {len(changes)} Änderungen -> {out}")


if __name__ == "__main__":
    main()
