"""plot_km_r3.py – Abb. 5.1 (R3): Konfusionsmatrizen der fünf Konfigurationen (Mittel je Lauf, 185 BG)
und der Workshop-Urteile, aus thesis/Konfusionsmatrizen_R3_185.md.
Stil nach Kommentar 107: weißer Hintergrund, schwarze Trennlinien, nur farbige fette Zahlen
(grün = zulässige Vorhersage, rot = Fehler), Nullen leer.
Aufruf: python plot_km_r3.py --md thesis/Konfusionsmatrizen_R3_185.md --out fig_5_1_konfusion_r3.png
"""
import argparse
import re

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# Reihenfolge und Abkürzungen wie im ICED-Paper (Abb. 6): MAS RU RO GR LU CU NC
COLS = ["MA", "RE", "RO", "GR", "LE", "KE", "SO"]
EN = {"LE": "LU", "RE": "RU", "GR": "GR", "MA": "MAS", "RO": "RO", "KE": "CU", "SO": "NC"}
ROW_ORDER = ["MAS", "RU", "RO", "GR", "LU", "CU", "NC",
             "{MAS, CU}", "{MAS, CU, NC}", "{MAS, NC}", "{RU, GR}", "{RU, CU}", "{RU, NC}",
             "{RO, CU}", "{GR, NC}", "{LU, CU}"]
PANELS = [("Gemini 2.5 Pro", "Gemini 2.5 Pro (PDF)"), ("Gemini 2.5 Flash", "Gemini 2.5 Flash (PDF)"),
          ("Claude Haiku 4.5", "Claude Haiku 4.5 (PDF)"), ("GPT-5.5", "GPT-5.5 (image)"),
          ("DeepSeek-V4-Flash", "DeepSeek-V4-Flash (text)"), ("Menschen", "Workshop annotations")]
GREEN, RED = "#1a7f37", "#c0392b"
# Farbschema; mit --breite-cm auf die Palette von thesis/figures/figstyle.py umgestellt
ST = {"ok": GREEN, "err": RED, "frame": "black", "grid": "#d9d9d9", "okfill": None, "title": "black", "bold_title": False}


def parse(md):
    txt = open(md, encoding="utf-8").read()
    out = {}
    for key, _ in PANELS:
        i = txt.index("## " + key)
        rows = []
        for line in txt[i:].splitlines()[2:]:
            if line.startswith("## "):
                break
            if not line.startswith("|") or line.startswith("| ---") or line.startswith("| Referenz") or line.startswith("| Summe"):
                continue
            c = [x.strip() for x in line.strip("|").split("|")]
            ref = c[0]
            allowed = set(re.findall(r"[A-Z]{2}", ref))
            raw = dict(zip(["LE", "RE", "GR", "MA", "RO", "KE", "SO"], (float(x) for x in c[1:8])))
            vals = [raw[k] for k in COLS]
            n = int(float(c[8]))
            rows.append((ref, allowed, vals, n))
        rows.sort(key=lambda r: ROW_ORDER.index(label(r[0])))
        out[key] = rows
    return out


def label(ref):
    if not ref.startswith("{"):
        return EN[ref]
    codes = re.findall(r"[A-Z]{2}", ref)
    codes.sort(key=COLS.index)
    return "{" + ", ".join(EN[a] for a in codes) + "}"


FS = [1.0]


def draw(ax, rows, title, show_rows):
    f = FS[0]
    nr, nc = len(rows), len(COLS)
    n_uni = sum(1 for r in rows if not r[0].startswith("{"))
    for i, (ref, allowed, vals, n) in enumerate(rows):
        if ST.get("errfill"):
            for j, v in enumerate(vals):
                if round(v, 1) and COLS[j] not in allowed:
                    ax.add_patch(plt.Rectangle((j, i), 1, 1, fc=ST["errfill"], ec="none", zorder=-1))
        if ST["okfill"]:
            for j, c in enumerate(COLS):
                if c in allowed:
                    ax.add_patch(plt.Rectangle((j, i), 1, 1, fc=ST["okfill"], ec="none", zorder=-1))
        for j, v in enumerate(vals):
            if round(v, 1) == 0:
                continue
            ok = COLS[j] in allowed
            ax.text(j + 0.5, i + 0.5, f"{v:.1f}", ha="center", va="center", fontsize=7.5 * f,
                    fontweight="bold", color=ST["ok"] if ok else ST["err"])
        ax.text(nc + 0.5, i + 0.5, str(n), ha="center", va="center", fontsize=7 * f, color="#333333")
        corr = sum(v for v, c in zip(vals, COLS) if c in allowed)
        ax.text(nc + 1.5, i + 0.5, f"{100 * corr / n:.0f}", ha="center", va="center", fontsize=7 * f, color="#333333")
    W = nc + 2  # n und % als eigene Spalten innerhalb des Rahmens
    for i in range(nr + 1):
        ax.plot([0, W], [i, i], color=ST["grid"], lw=0.6, zorder=0)
    for j in range(W + 1):
        ax.plot([j, j], [0, nr], color=ST["grid"], lw=0.6, zorder=0)
    ax.plot([0, W, W, 0, 0], [0, 0, nr, nr, 0], color=ST["frame"], lw=1.2, clip_on=False, solid_joinstyle="miter")
    ax.plot([nc, nc], [0, nr], color=ST["frame"], lw=1.2)
    ax.plot([0, W], [n_uni, n_uni], color=ST["frame"], lw=1.2, solid_capstyle="butt")
    ax.set_xlim(0, W)
    ax.set_ylim(nr, 0)
    ax.set_xticks([j + 0.5 for j in range(nc)] + [nc + 0.5, nc + 1.5])
    ax.set_xticklabels([EN[c] for c in COLS] + ["n", "%"], fontsize=7.5 * f)
    ax.xaxis.tick_top()
    ax.set_yticks([i + 0.5 for i in range(nr)])
    ax.set_yticklabels([label(r[0]) for r in rows] if show_rows else [], fontsize=7.5 * f)
    ax.tick_params(length=0)
    for sp in ax.spines.values():
        sp.set_visible(False)
    # Titel über der ganzen Tabelle zentrieren
    ax.annotate(title, xy=(W / 2, 1), xycoords=("data", "axes fraction"), xytext=(0, 18 * f),
                textcoords="offset points", ha="center", va="bottom", fontsize=9 * f, color=ST["title"],
                fontweight="bold" if ST["bold_title"] else "normal", annotation_clip=False)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--md", required=True)
    ap.add_argument("--out", default="fig_5_1_konfusion_r3.png")
    ap.add_argument("--hoch", action="store_true", help="Hochformat: 3 Zeilen x 2 Spalten (für die Word-Seite)")
    ap.add_argument("--iced", action="store_true", help="Farben wie im ICED-Paper: Blau = zulässig, Orange hinterlegt = Fehler")
    ap.add_argument("--breite-cm", type=float, default=0,
                    help="mit --hoch: in Endgröße zeichnen (z. B. 16 = Textbreite), Schrift dann in echten pt")
    a = ap.parse_args()
    data = parse(a.md)
    nrow, ncol = (3, 2) if a.hoch else (2, 3)
    FS[0] = 0.95 if a.hoch else 1.0
    if a.hoch and a.breite_cm:
        plt.rcParams["font.family"] = next((f for f in ("Arial", "Liberation Sans") if any(
            x.name == f for x in __import__("matplotlib").font_manager.fontManager.ttflist)), "DejaVu Sans")
        FS[0] = 0.93
        ST.update(ok="#1F4E79", err="#C0392B", frame="black", grid="black", okfill="#DEEBF7",
                  title="#1F4E79", bold_title=True)
        if a.iced:
            FS[0] = 1.07
            ST.update(ok="#00519E", err="#000000", errfill="#F9C9A5", okfill="#CCDCEB", frame="#3E444C", grid="#A0A0A0", title="black")
        w = a.breite_cm / 2.54
        fig, axes = plt.subplots(nrow, ncol, figsize=(w, w * (1.30 if a.iced else 1.32)), facecolor="white")
        for k, ((key, title), ax) in enumerate(zip(PANELS, axes.flat)):
            draw(ax, data[key], title, show_rows=(k % ncol == 0))
        fig.tight_layout(pad=0.2, h_pad=0.8, w_pad=1.6)
        stem = a.out.rsplit(".", 1)[0]
        fig.savefig(a.out, dpi=400 if a.iced else 300, facecolor="white")
        fig.savefig(stem + ".svg", facecolor="white")
        fig.savefig(stem + ".pdf", facecolor="white")
        print("gespeichert:", a.out)
        return
    fig, axes = plt.subplots(nrow, ncol, figsize=(7.6, 11.0) if a.hoch else (15, 11), facecolor="white")
    for k, ((key, title), ax) in enumerate(zip(PANELS, axes.flat)):
        draw(ax, data[key], title, show_rows=(k % ncol == 0))
    if a.hoch:
        fig.tight_layout(rect=(0, 0, 1, 1))
        fig.savefig(a.out, dpi=220, facecolor="white")
        fig.savefig(a.out.rsplit(".", 1)[0] + ".svg", facecolor="white")
        print("gespeichert:", a.out)
        return
    fig.text(0.5, 0.015, "Rows: reference (single class or set of allowed labels); columns: prediction. "
             "Green: allowed prediction, red: misclassification; empty: 0. n: assemblies; %: accuracy.\n"
             "MAS Multi-axis system (gantry), RU Rotary unit, RO Robot, GR Gripper, LU Linear unit, "
             "CU Combined unit, NC None of the classes. Models: mean per run over ten runs; "
             "workshop: judgements per assembly weighted 1/k.", ha="center", fontsize=8)
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    fig.savefig(a.out, dpi=200, facecolor="white")
    fig.savefig(a.out.rsplit(".", 1)[0] + ".svg", facecolor="white")
    print("gespeichert:", a.out)


if __name__ == "__main__":
    main()
