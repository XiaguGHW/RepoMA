"""Abb. 5.1 Entstehung der finalen Referenz (185 BG): Hauptweg oben, frühere Fassungen klein darunter.
27.12.: vereinfacht (vorher zwei gleichrangige Bänder)."""
from figstyle import canvas, arrow, save, DARK, LIGHT, MID, GREY, LINE, FS
from matplotlib.patches import FancyBboxPatch
fig, ax = canvas(5.35)
S = FS - 1
TXT = "#333333"  # Nebentext dunkler als GREY

def b(x, y, w, h, t, sub=(), fc=LIGHT, ec=MID, c="#000000", sc=TXT, bold=True, ls="-"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.12", fc=fc, ec=ec, lw=1.0, ls=ls, zorder=2))
    n = len(sub); y0 = y + h / 2 + (0.2 * n) - 0.12
    ax.text(x + w / 2, y0, t, ha="center", va="baseline", fontsize=FS if bold else S, fontweight="bold" if bold else "normal", color=c, zorder=3)
    for i, l in enumerate(sub):
        ax.text(x + w / 2, y0 - 0.44 - 0.38 * i, l, ha="center", va="baseline", fontsize=S, color=sc, zorder=3)

w, g = 3.4, 0.75
X = [0.1 + i * (w + g) for i in range(4)]
X[3] = 15.9 - w
yh, yl, h = 4.2, 2.85, 1.05
b(X[0], yh, w, h, "Human labels")
b(X[0], yl, w, h, "LLM labels")
m = (yh + h + yl) / 2; H = 1.8; y = m - H / 2
b(X[1], y, w, H, "All labels", ["382 assembly–label", "combinations"])
b(X[2], y, w, H, "Blind review", ["two reviewers,", "third if they disagree"])
b(X[3], y, w, H, "Final reference", ["allowed labels"], fc=DARK, ec=DARK, c="white", sc="white")
e, k = X[0] + w, (X[0] + w + X[1]) / 2
for q in (yh + h / 2, yl + h / 2):
    ax.plot([e, k], [q, q], color=MID, lw=1.2, zorder=1)
ax.plot([k, k], [yl + h / 2, yh + h / 2], color=MID, lw=1.2, zorder=1)
arrow(ax, (k, m), (X[1], m)); arrow(ax, (X[1] + w, m), (X[2], m)); arrow(ax, (X[2] + w, m), (X[3], m))
# frühere Fassungen
ax.text(0.1, 1.5, "Earlier versions", fontsize=S, color=TXT, va="baseline")
D = (0, (4, 2)); hh = 0.8
for x, t in ((X[0], "Initial labels"), (X[1], "First reference"), (X[2], "Interim reference")):
    b(x, 0.3, w, hh, t, fc="white", ec=LINE, bold=False, c=TXT, ls=D)
ym = 0.3 + hh / 2
for i in range(2): arrow(ax, (X[i] + w, ym), (X[i + 1], ym), color=GREY, lw=0.9)
xe = X[3] + w / 2
ax.plot([X[2] + w, xe], [ym, ym], color=GREY, lw=0.9, ls=(0, (3, 2)), zorder=1)
arrow(ax, (xe, ym), (xe, y), color=GREY, lw=0.9, ls=(0, (3, 2)))
ax.text(xe - 0.15, 1.5, "primary label only", fontsize=S, color=TXT, va="baseline", ha="right")
save(fig, "fig_5_1_reference_development")
