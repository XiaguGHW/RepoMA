"""Abb. 4.4 Beispiele der drei Ambiguitätsregime (E1, E2, M) – Stil wie figstyle.py, 16 cm.

Die CAD-Bilder bleiben auf dem Firmenrechner: ohne --bilder werden Platzhalter gezeichnet,
mit --bilder <E1.png> <E2.png> <M.png> werden die Bilder lokal in die Zellen gesetzt.
  python make_fig_4_4_v2.py --bilder roboter.png befestigung.png hubeinheit.png
"""
import argparse
from figstyle import canvas, save, crop, DARK, LIGHT, LIGHT2, MID, GREY, FS
from matplotlib.patches import Rectangle, FancyBboxPatch
import matplotlib.image as mpimg

ap = argparse.ArgumentParser()
ap.add_argument("--bilder", nargs=3, default=None, help="drei Bilddateien in der Reihenfolge E1, E2, M")
ap.add_argument("--out", default="fig_4_4_regime_examples_v2")
a = ap.parse_args()

T = FS - 0.5
cols = [("Example", 3.1), ("Initial label", 2.1), ("Participant\nvotes", 2.75), ("Review finding", 3.45),
        ("Allowed labels\nafter review", 2.85), ("Regime", 1.65)]
rows = [
    ("Articulated robot", "Robot", "Robot (3/3)",
     "Unanimous; label\nconsistent with\nthe codebook", "{Robot}", "E1"),
    ("Mounting part", "None of the\nclasses", "None of the\nclasses (2/3)\nGripper (1/3)",
     "Dissenting vote not\nsupported: no gripping\nfunction (R = 0, T = 0)", "{None of the\nclasses}", "E2"),
    ("Lifting unit", "Linear unit", "Linear unit (2/3)\nCombined unit (1/3)",
     "Secondary rotary\ncomponent; both classes\nconsistent with the\ncodebook", "{Linear unit,\nCombined unit}", "M"),
]
# Regime-Kennzeichnung: zunehmende Mehrdeutigkeit = zunehmend dunkles Blau
REG = {"E1": (LIGHT2, DARK, MID), "E2": (LIGHT, DARK, MID), "M": (DARK, "white", DARK)}

HH, RH = 1.0, 3.2
H = HH + 3 * RH + 0.1
fig, ax = canvas(H)
x0, top = 0.05, H - 0.05
xs = [x0]
for _, w in cols:
    xs.append(xs[-1] + w)

for (name, w), x in zip(cols, xs):                     # Kopfzeile
    ax.add_patch(Rectangle((x, top - HH), w, HH, fc=DARK, ec="white", lw=1.5))
    ax.text(x + w / 2, top - HH / 2, name, ha="center", va="center", fontsize=T, color="white",
            fontweight="bold", linespacing=1.1)

for i, r in enumerate(rows):
    y = top - HH - (i + 1) * RH
    for j, (_, w) in enumerate(cols):
        ax.add_patch(Rectangle((xs[j], y), w, RH, fc="white", ec="#C9D6E6", lw=0.8))
    # Bildzelle
    bx, bw = xs[0] + 0.15, cols[0][1] - 0.3
    by, bh = y + 0.55, RH - 0.7
    if a.bilder:
        img = mpimg.imread(a.bilder[i])
        ih, iw = img.shape[:2]
        s = min(bw / iw, bh / ih)
        w2, h2 = iw * s, ih * s
        ax.imshow(img, extent=(bx + (bw - w2) / 2, bx + (bw + w2) / 2, by + (bh - h2) / 2, by + (bh + h2) / 2),
                  zorder=3, interpolation="lanczos", aspect="auto")
        ax.set_xlim(0, 16); ax.set_ylim(0, H)
    else:
        ax.add_patch(Rectangle((bx + 0.5, by + 0.2), bw - 1.0, bh - 0.4, fc="#E8EDF3", ec="#B8C4D2", lw=0.8))
        ax.text(bx + bw / 2, by + bh / 2, "CAD image", ha="center", va="center", fontsize=FS - 2,
                color="#8A97A8", style="italic")
    ax.text(xs[0] + cols[0][1] / 2, y + 0.28, r[0], ha="center", va="center", fontsize=FS - 1, style="italic")
    cy = y + RH / 2
    for j in (1, 2, 3):
        ax.text(xs[j] + cols[j][1] / 2, cy, r[j], ha="center", va="center", fontsize=FS - 1, linespacing=1.25)
    ax.text(xs[4] + cols[4][1] / 2, cy, r[4], ha="center", va="center", fontsize=FS - 1, fontweight="bold",
            color=DARK, linespacing=1.25)
    fc, tc, ec = REG[r[5]]
    rx = xs[5] + cols[5][1] / 2
    ax.add_patch(FancyBboxPatch((rx - 0.45, cy - 0.28), 0.9, 0.56, boxstyle="round,pad=0,rounding_size=0.1",
                                fc=fc, ec=ec, lw=1.0, zorder=3))
    ax.text(rx, cy, r[5], ha="center", va="center", fontsize=T, fontweight="bold", color=tc, zorder=4)

ax.add_patch(Rectangle((x0, top - HH - 3 * RH), xs[-1] - x0, HH + 3 * RH, fc="none", ec=DARK, lw=1.0, zorder=5))
crop(fig, ax, 0, H)
save(fig, a.out)
