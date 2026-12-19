"""Abb. 3.1 Research approach – quer, volle Textbreite (Palette figstyle.py)."""
from figstyle import canvas, box, arrow, save, crop, DARK, LIGHT2, MID, FS
from matplotlib.patches import FancyBboxPatch

W, H = 16, 5.4
fig, ax = canvas(H)


def band(y, h, title):
    ax.add_patch(FancyBboxPatch((0.05, y), W - 0.1, h, boxstyle="round,pad=0,rounding_size=0.15",
                                fc="#F7F9FC", ec=MID, lw=0.8, ls=(0, (4, 3)), zorder=0))
    ax.text(0.3, y + h - 0.15, title, ha="left", va="top", fontsize=FS - 0.5, fontweight="bold", color=DARK)


gap, x0 = 0.4, 0.3
bw = (W - 2 * x0 - 3 * gap) / 4
xs = [x0 + i * (bw + gap) for i in range(4)]
bh = 1.45
T, S = FS - 0.5, FS - 2

band(3.05, 2.3, "Chapter 4  Classification framework and ground truth")
y4 = 3.25
items4 = [("Codebook", "seven classes,\ndecision logic (4.1)"), ("Dataset", "199 assemblies with\ndocumentation (4.2)"),
          ("Labeling workshop", "16 participants apply\nthe codebook (4.3)"), ("Review and agreement", "ambiguity regimes,\nKrippendorff's α (4.4, 4.5)")]
for x, (t, s) in zip(xs, items4):
    box(ax, x, y4, bw, bh, t, fill=LIGHT2, edge=MID, bold=True, fs=T, sub=s, subfs=S)
for i in range(3):
    arrow(ax, (xs[i] + bw, y4 + bh / 2), (xs[i + 1], y4 + bh / 2))

band(0.05, 2.2, "Chapter 5  Experimental evaluation")
y5 = 0.3
wl = 2 * bw + gap
box(ax, xs[0], y5, wl, bh, "LLM experiments", fill=LIGHT2, edge=MID, bold=True, fs=T,
    sub="six models · prompt variants P1–P4 · PDF, image and text input ·\nten repeated runs (5.1, 5.3–5.5)", subfs=S)
box(ax, xs[2], y5, bw, bh, "Final review", fill=LIGHT2, edge=MID, bold=True, fs=T,
    sub="all assigned labels, blind;\nallowed label sets (5.2)", subfs=S)
box(ax, xs[3], y5, bw, bh, "Evaluation", fill=DARK, edge=DARK, bold=True, fs=T, color="white",
    sub="accuracy vs. humans, errors,\ncost and time (5.6–5.8)", subfs=S, subcolor="white")
arrow(ax, (xs[0] + wl, y5 + bh / 2), (xs[2], y5 + bh / 2))
arrow(ax, (xs[2] + bw, y5 + bh / 2), (xs[3], y5 + bh / 2))
arrow(ax, (xs[1] + bw / 2, y4), (xs[1] + bw / 2, y5 + bh))                       # Datensatz -> LLM
arrow(ax, (xs[2] + bw / 2, y4), (xs[2] + bw / 2, y5 + bh))                       # Workshop-Labels -> Endreview
arrow(ax, (xs[3] + bw / 2, y4), (xs[3] + bw / 2, y5 + bh), ls=(0, (3, 2)))       # menschliche Urteile -> Vergleich
for x, lab in ((xs[1], "assemblies"), (xs[2], "human labels"), (xs[3], "agreement")):
    ax.text(x + bw / 2 + 0.12, 2.65, lab, ha="left", va="center", fontsize=S, color="#595959", style="italic")
crop(fig, ax, 0, H)
save(fig, "fig_3_1_research_approach_v2")
