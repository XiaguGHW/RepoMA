"""Abb. 1.1 Structure of the thesis (Stil wie Anja Bullinger, Abb. 1.1; Palette figstyle.py)."""
from figstyle import canvas, box, block_arrow, save, tag, crop, DARK, LIGHT, LIGHT2, MID, GREY, FS

W, H = 16, 17.2
fig, ax = canvas(H)
L, LW = 0.05, 4.6          # linke Spalte (Kapitel)
RX, RW = 5.0, 10.95        # rechte Spalte (Module)
GAP = 0.18


def chapter(y, h, title, full=False, sub=None):
    box(ax, L, y, W - 0.1 if full else LW, h, title, fill=LIGHT, edge=DARK, lw=1.4, bold=True, fs=FS + 0.5, sub=sub)


def modules(y, h, items):
    n = len(items)
    w = (RW - GAP * (n - 1)) / n
    for i, it in enumerate(items):
        t, s = it[0], it[1]
        x = RX + i * (w + GAP)
        box(ax, x, y, w, h, t, fill=LIGHT2, edge=MID, sub=s or None, fs=FS - 0.5, subfs=FS - 2)
        # RQ-Etiketten bewusst weggelassen (it[2] wird ignoriert)


y = H - 1.1
chapter(y, 1.0, "Chapter 2: State of the Art", full=True,
        sub="reuse · technical documentation · LLMs and prompting · human annotation · metrics · related work")
y -= 1.3
chapter(y, 1.0, "Chapter 3: Methodology", full=True, sub="industrial partner · situation analysis · research approach")

# Kapitel 4
y4 = y - 0.3 - 2.6
chapter(y4, 2.6, "Chapter 4:\nClassification Framework\nand Ground Truth")
modules(y4 + 1.4, 1.2, [("Codebook", "seven classes, decision logic", "RQ1"), ("Dataset", "199 assemblies")])
modules(y4, 1.2, [("Labeling workshop", "16 participants", "RQ1"), ("Review and agreement", "ambiguity regimes, α", "RQ1")])
block_arrow(ax, L + LW / 2, y4 - 0.05, 2.6, 0.75)

# Kapitel 5
y5 = y4 - 0.9 - 3.0
chapter(y5, 3.0, "Chapter 5:\nExperimental Evaluation")
modules(y5 + 1.6, 1.4, [("Prompt variants", "P1–P4, six models", "RQ3"), ("Input representations", "PDF, image, text", "RQ3"),
                        ("Repeated runs", "ten runs, five configurations", "RQ2")])
modules(y5, 1.4, [("Comparison with humans", "LLMs vs. workshop", "RQ2"), ("Error analysis", "causes of misclassification", "RQ2"),
                  ("Cost and time", "per assembly")])
block_arrow(ax, L + LW / 2, y5 - 0.05, 2.6, 0.75)

# Kapitel 6
y6 = y5 - 0.9 - 2.2
chapter(y6, 2.2, "Chapter 6:\nDiscussion")
ax.annotate("", xy=(RX + RW / 2, y6 + 1.95), xytext=(RX + RW / 2, y5 - 0.05),
            arrowprops=dict(arrowstyle="-|>", color=MID, lw=1.2))
modules(y6 + 0.3, 1.6, [("Answers to RQ1–RQ3", ""), ("Limitations", ""), ("Implications for BMG", "Bosch Assembly Assistant")])

y7 = y6 - 0.3 - 1.0
chapter(y7, 1.0, "Chapter 7: Summary and Outlook", full=True)
crop(fig, ax, y7 - 0.05, H)
save(fig, "fig_1_1_structure")
