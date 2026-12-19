"""Abb. 5.1 Entstehung der Referenz (185 ausgewertete BG): Entwicklung (oben) und unabhängige Endprüfung (unten).
Zahlen: R1_185BG.md, R2_185BG.md, R3_Aenderungen_gegenueber_R2.md (Register E1/E2/M)."""
from figstyle import canvas, box, arrow, save, crop, DARK, LIGHT, LIGHT2, MID, GREY, FS
from matplotlib.patches import FancyBboxPatch

W, H = 16.5, 6.85
fig, ax = canvas(H, width_cm=W)
T, S = FS - 0.5, FS - 1.8


def band(y, h, title):
    ax.add_patch(FancyBboxPatch((0.05, y), W - 0.1, h, boxstyle="round,pad=0,rounding_size=0.15",
                                fc="#F7F9FC", ec=MID, lw=0.8, ls=(0, (4, 3)), zorder=0))
    ax.text(0.3, y + h - 0.15, title, ha="left", va="top", fontsize=T, fontweight="bold", color=DARK)


# oben: Entwicklung der Labels
band(3.8, 3.0, "Development of the labels")
bw, bh, y1, gap, x0 = 3.6, 2.0, 4.0, 0.55, 0.3
xs = [x0 + i * (bw + gap) for i in range(4)]
top = [("Initial labels", "designation and\ndocumentation (4.3)"),
       ("First reference", "workshop review\nagainst the codebook (4.4)\nE1 115 · E2 45 · M 25"),
       ("Interim reference", "non-blind check of\nLLM deviations: 12 changed\nE1 110 · E2 44 · M 31")]
for x, (t, s) in zip(xs, top):
    box(ax, x, y1, bw, bh, t, fill=LIGHT2, edge=MID, bold=True, fs=T, sub=s, subfs=S)
for i in range(2):
    arrow(ax, (xs[i] + bw, y1 + bh / 2), (xs[i + 1], y1 + bh / 2))
ax.text(xs[3] + 0.05, y1 + bh / 2, "superseded;\nnot used for the\nresults in Chapter 5",
        ha="left", va="center", fontsize=S, color=GREY, style="italic", linespacing=1.2)

# unten: unabhängige blinde Endprüfung
band(0.05, 3.0, "Independent final review")
y2 = 0.25
xb = [xs[0], xs[1], xs[2] + 0.0]
box(ax, xs[0], y2, bw, bh, "Label pool", fill=LIGHT2, edge=MID, bold=True, fs=T,
    sub="all labels assigned by\nparticipants or LLMs:\n382 assembly–label pairs", subfs=S)
box(ax, xs[1], y2, bw, bh, "Blind review", fill=LIGHT2, edge=MID, bold=True, fs=T,
    sub="two reviewers, source\nof the label unknown;\nthird decides (α = 0.952)", subfs=S)
wl = xs[3] + bw - xs[2]
box(ax, xs[2], y2, wl, bh, "Final reference (allowed label sets)", fill=DARK, edge=DARK, bold=True, fs=T,
    color="white", sub="used for all results in Chapter 5\nE1 105 · E2 53 · M 27  (unambiguous 158 · ambiguous 27)",
    subfs=S, subcolor="white")
arrow(ax, (xs[0] + bw, y2 + bh / 2), (xs[1], y2 + bh / 2))
arrow(ax, (xs[1] + bw, y2 + bh / 2), (xs[2], y2 + bh / 2))
# gestrichelt: nur das Primärlabel wird übernommen, falls zulässig
ax.annotate("", xy=(xs[2] + bw / 2, y2 + bh), xytext=(xs[2] + bw / 2, y1),
            arrowprops=dict(arrowstyle="-|>", color=GREY, lw=1.0, ls=(0, (3, 2)), shrinkA=0, shrinkB=0))
ax.text(xs[2] + bw / 2 + 0.12, 3.42, "primary label only,\nif admissible", ha="left", va="center",
        fontsize=S, color=GREY, style="italic", linespacing=1.15,
        bbox=dict(fc="white", ec="none", pad=0.5))
crop(fig, ax, 0, H, width_cm=W)
save(fig, "fig_5_1_reference_development")
