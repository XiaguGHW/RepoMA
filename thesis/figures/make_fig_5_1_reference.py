"""Abb. 5.1 Entstehung der finalen Referenz (185 BG). 27.12.: Mensch links, LLM rechts, Gemeinsames in der Mitte; frühere Fassungen nur im Text."""
from figstyle import canvas, arrow, save, DARK, LIGHT, MID, LIGHT2, FS
from matplotlib.patches import FancyBboxPatch
fig, ax = canvas(6.3)
S, TXT = FS - 1, "#333333"

def b(x, y, w, h, t, sub=(), fc="white", ec=MID, c="#000000", sc=TXT):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.1", fc=fc, ec=ec, lw=1.0, zorder=2))
    y0 = y + h / 2 + 0.2 * len(sub) - 0.12
    ax.text(x + w / 2, y0, t, ha="center", va="baseline", fontsize=FS, fontweight="bold", color=c, zorder=3)
    for i, l in enumerate(sub):
        ax.text(x + w / 2, y0 - 0.44 - 0.38 * i, l, ha="center", va="baseline", fontsize=S, color=sc, zorder=3)

def way(*p):
    for a, q in zip(p[:-2], p[1:-1]): ax.plot([a[0], q[0]], [a[1], q[1]], color=MID, lw=1.2, zorder=1.5, solid_capstyle="round")
    arrow(ax, p[-2], p[-1], zorder=1.5)

w, L, R, cx, cw = 4.2, 2.2, 13.8, 5.2, 5.6
b(cx, 5.15, cw, 1.05, "Codebook and documents")
b(L - w / 2, 3.35, w, 1.1, "Human labels", ["from the workshops"], fc=LIGHT)
b(R - w / 2, 3.35, w, 1.1, "LLM labels", ["from the experiments"], fc=LIGHT)
way((cx, 5.67), (L, 5.67), (L, 4.45)); way((cx + cw, 5.67), (R, 5.67), (R, 4.45))
b(cx, 1.75, cw, 1.6, "Blind review", ["382 assembly–label combinations", "2 reviewers in parallel, third decides"], fc=LIGHT)
way((L, 3.35), (L, 2.55), (cx, 2.55)); way((R, 3.35), (R, 2.55), (cx + cw, 2.55))
arrow(ax, (8, 5.15), (8, 3.35))
b(cx, 0.1, cw, 1.1, "Final reference", ["allowed labels of each assembly"], fc=DARK, ec=DARK, c="white", sc="white")
arrow(ax, (8, 1.75), (8, 1.2))
save(fig, "fig_5_1_reference_development")
