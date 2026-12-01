"""
Allowed-Label-Set Accuracy der menschlichen Annotation (Workshop) mit 95%-Bootstrap-KI, gleiche Ground Truth
und gleiche Teilmengen wie die LLM-Auswertung (evaluate_r1.py).

Mensch: jede nicht leere Zelle in einer Spalte „TN…“ des Blatts „Klassifikation_Übersicht_Gesamt“ ist eine
Klassifikation (wie fill_mehrdeutig_mensch.py). Nicht erkannte Klassennamen zählen als falsch.

Kennzahlen je Datensatz (185 / 115 BG) und Teilmenge (alle / eindeutig / mehrdeutig, dazu E1 / E2 / M):
- Accuracy = korrekte Klassifikationen / alle Klassifikationen (jede Klassifikation gleich gewichtet)
- Accuracy je BG = Mittel über die Baugruppen des Anteils korrekter Klassifikationen (jede BG gleich gewichtet)
- 95%-KI: Bootstrap über Baugruppen (B = 2000, Seed 42; bei 185 je Datensatz 115/70 getrennt gezogen, wie
  evaluate_r1.py); gezogen wird je BG mit allen ihren Klassifikationen
- Macro-P/R/F1 nur eindeutige BG, alle Klassifikationen gepoolt (wie evaluate_r1.macro_prf)
Prompt-Engineering-/Label-Konfigurations-Baugruppen sind ausgeschlossen.

Beispiel (in 00_Skripte):
  python evaluate_mensch.py --gt R3.md --mensch $ws --blatt "Klassifikation_Übersicht_Gesamt" --out "..\\05_Ergebnisse_R3"
"""
import argparse
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import evaluate_pdf_results as E  # noqa: E402
import evaluate_r1 as R  # noqa: E402
import fill_mehrdeutig_mensch as FM  # noqa: E402

cm = R.cm
B, SEED = R.B, R.SEED
SUBSETS = ["alle", "eindeutig", "mehrdeutig", "E1", "E2", "M"]


def register_map(gt_path):
    """{schlüssel: Register} aus der GT-Datei (für E1/E2/M)."""
    regs = {}
    head = None
    for line in Path(gt_path).read_text(encoding="utf-8").splitlines():
        if not line.startswith("|") or set(line.replace("|", "").strip()) <= set("-: "):
            continue
        c = [x.strip() for x in line.strip().strip("|").split("|")]
        if head is None and any("SAP" in x for x in c):
            head = c
            continue
        if head:
            d = dict(zip(head, c))
            k = cm.match_key(d.get("SAP-Nummer") or None, d.get("Teamcenter") or None)
            if k:
                regs[k] = d.get("Register", "")
    return regs


def evaluate(gt, regs, ann, keys, strata, rng):
    res = {}
    for which in SUBSETS:
        if which in ("alle", "eindeutig", "mehrdeutig"):
            ks = R.subset_keys(gt, keys, which)
        else:
            ks = [k for k in keys if regs.get(k) == which]
        ks = [k for k in ks if ann.get(k)]
        if not ks:
            res[which] = None
            continue
        corr = np.array([sum(R.correct(gt, k, lab) for _, lab, _, _ in ann[k]) for k in ks], float)
        tot = np.array([len(ann[k]) for k in ks], float)
        groups = [np.array([i for i, k in enumerate(ks) if (k in s)]) for s in strata]
        groups = [g for g in groups if len(g)]
        boot = np.empty(B)
        boot_bg = np.empty(B)
        share = corr / tot
        for b in range(B):
            sel = np.concatenate([g[rng.integers(0, len(g), len(g))] for g in groups])
            boot[b] = corr[sel].sum() / tot[sel].sum()
            boot_bg[b] = share[sel].mean()
        row = dict(n=len(ks), n_kl=int(tot.sum()), acc=corr.sum() / tot.sum(),
                   lo=float(np.percentile(boot, 2.5)), hi=float(np.percentile(boot, 97.5)),
                   acc_bg=float(share.mean()), lo_bg=float(np.percentile(boot_bg, 2.5)),
                   hi_bg=float(np.percentile(boot_bg, 97.5)))
        if which == "eindeutig":
            pairs = [(gt[k][0], lab) for k in ks for _, lab, _, _ in ann[k]]
            row["prec"], row["rec"], row["f1"] = R.macro_prf(pairs)
        res[which] = row
    return res


def write_excel(path, results, gt_name):
    from openpyxl import Workbook
    from openpyxl.utils import get_column_letter
    St = E.styles()
    Font = St["Font"]
    wb = Workbook()
    ws = wb.active
    ws.title = "Mensch"
    ws.sheet_view.showGridLines = False
    ws.column_dimensions["A"].width = 2
    hd = ["Teilmenge", "n BG", "n Klassif.", "Accuracy", "95%-KI", "Accuracy je BG", "95%-KI je BG",
          "Macro-P", "Macro-R", "Macro-F1"]
    for j, w in enumerate([14, 8, 11, 11, 18, 15, 18, 10, 10, 10]):
        ws.column_dimensions[get_column_letter(2 + j)].width = w
    r = 2
    for scope, res in results:
        ws.cell(r, 2, f"Menschliche Annotation (Workshop), {scope} Baugruppen – Ground Truth {gt_name}, "
                      f"Allowed-Label-Set Accuracy").font = Font(bold=True, size=13)
        r += 1
        for j, h in enumerate(hd):
            c = ws.cell(r, 2 + j, h)
            c.font = Font(bold=True)
            c.fill = St["fill"]("#D9D9D9")
            c.alignment = St["center"]
        r += 1
        for which in SUBSETS:
            x = res.get(which)
            if not x:
                continue
            vals = [which, x["n"], x["n_kl"], f"{x['acc'] * 100:.1f} %",
                    f"[{x['lo'] * 100:.1f}; {x['hi'] * 100:.1f}]", f"{x['acc_bg'] * 100:.1f} %",
                    f"[{x['lo_bg'] * 100:.1f}; {x['hi_bg'] * 100:.1f}]"]
            if "f1" in x:
                vals += [f"{x['prec'] * 100:.1f} %", f"{x['rec'] * 100:.1f} %", f"{x['f1'] * 100:.1f} %"]
            for j, v in enumerate(vals):
                c = ws.cell(r, 2 + j, v)
                c.alignment = St["left"] if j == 0 else St["center"]
                c.font = Font(bold=which == "alle")
            r += 1
        r += 2
    notes = [f"Ground Truth: {gt_name}; Label-Konfigurations-Baugruppen ausgeschlossen. "
             "Jede Klassifikation einer Person (TN-Spalte) zählt einzeln; nicht erkannte Klassennamen zählen als falsch.",
             "Accuracy = korrekte / alle Klassifikationen; Accuracy je BG = Mittel der Anteile je Baugruppe.",
             f"95%-KI: Bootstrap über Baugruppen (B = {B}, Seed {SEED}), bei 185 BG getrennt für 115 und 70 BG gezogen.",
             "Macro-P/R/F1 nur eindeutige Baugruppen (gepoolt über alle Klassifikationen)."]
    for i, t in enumerate(notes):
        ws.cell(r + i, 2, t).font = Font(italic=True, size=9, color="595959")
    try:
        wb.save(path)
    except PermissionError:
        FM.save_safe(wb, Path(path))
    return path


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--gt", required=True)
    ap.add_argument("--gt-name", default=None)
    ap.add_argument("--mensch", required=True, help="Workshop-Auswertung (Excel mit TN-Spalten)")
    ap.add_argument("--blatt", default=None)
    ap.add_argument("--out", default=".")
    a = ap.parse_args(argv)
    if not a.gt_name:
        a.gt_name = (re.match(r"(R\d+)", Path(a.gt).stem, re.I) or [Path(a.gt).stem])[0].upper()

    gt, pe, issues = R.load_gt(a.gt)
    for i in issues:
        print("  !", i)
    regs = register_map(a.gt)
    ann, info = FM.read_mensch(a.mensch, a.blatt)
    print(f"Mensch: Blatt „{info['sheet']}“, {len(info['tn_cols'])} TN-Spalten, "
          f"{sum(len(v) for v in ann.values())} Klassifikationen zu {len(ann)} Baugruppen")
    if info["unk_names"]:
        print(f"  ! nicht erkannte Klassennamen (als falsch gezählt): {dict(info['unk_names'])}")
    if info["dup"]:
        print(f"  ! {len(info['dup'])} doppelte Klassifikationen derselben Person (erste gezählt)")
    fremd = [k for k in ann if k not in gt]
    if fremd:
        print(f"  ! {len(fremd)} Baugruppen der Workshop-Tabelle nicht in der GT: {fremd[:10]}")

    s115 = set(cm.MAIN_115)
    all_keys = [k for k in gt if k not in pe]
    k115 = [k for k in all_keys if k in s115]
    ohne = [k for k in all_keys if not ann.get(k)]
    if ohne:
        print(f"  ! {len(ohne)} ausgewertete Baugruppen ohne menschliche Klassifikation: {ohne[:10]}")
    rng = np.random.default_rng(SEED)
    results = [("185", evaluate(gt, regs, ann, all_keys, [s115, set(all_keys) - s115], rng)),
               ("115", evaluate(gt, regs, ann, k115, [s115], rng))]
    for scope, res in results:
        for which in SUBSETS:
            x = res.get(which)
            if x:
                print(f"  {scope} {which:10} n={x['n']:3} Klassif.={x['n_kl']:4}  Acc {x['acc'] * 100:5.1f} % "
                      f"[{x['lo'] * 100:.1f}; {x['hi'] * 100:.1f}]  je BG {x['acc_bg'] * 100:5.1f} %")
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    p = write_excel(out / f"Mensch_Accuracy_{a.gt_name}.xlsx", results, a.gt_name)
    print(f"-> {p}")


if __name__ == "__main__":
    main()
