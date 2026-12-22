"""Abb. 4.2 Decision logic of the codebook – volle Textbreite (ersetzt fig_4_2_decision_flowchart.dot)."""
from figstyle import canvas, box, arrow, diamond, save, crop, DARK, LIGHT, LIGHT2, MID, GREY, FS
from matplotlib.patches import Rectangle

W, H = 16, 8.6
fig, ax = canvas(H)
T, S = FS - 0.5, FS - 1.5


def res(x, y, w, text):                                   # Ergebnis-Kasten (Klasse)
    box(ax, x, y, w, 0.85, text, fill=LIGHT, edge=DARK, lw=1.2, bold=True, fs=T)


def lab(x, y, t, ha="left"):
    ax.text(x, y, t, ha=ha, va="center", fontsize=S, color=GREY, style="italic")


def textbox(x, y, w, h, title, lines):
    box(ax, x, y, w, h, "", fill=LIGHT2, edge=MID)
    ax.text(x + 0.2, y + h - 0.22, title, ha="left", va="top", fontsize=T, fontweight="bold", zorder=4)
    ax.text(x + 0.2, y + h - 0.68, lines, ha="left", va="top", fontsize=S, color=GREY, zorder=4, linespacing=1.3)


# linke Spalte
LX, LW = 0.1, 5.0
cx = LX + LW / 2
textbox(LX, 6.95, LW, 1.6, "Step 1", "Identify the motion sequence\nand the main function")
arrow(ax, (cx, 6.95), (cx, 6.35))
textbox(LX, 3.75, LW, 2.6, "Step 2", "Count the actuators realising the\nmain function: R rotary, T translational\n"
        "– auxiliary functions, end effectors\n   and manual axes excluded\n– same-direction actuators count as one")
arrow(ax, (cx, 3.75), (cx, 3.35))
diamond(ax, cx, 2.45, 4.4, 1.8, "Main function covered\nby a class definition?")
arrow(ax, (cx, 1.55), (cx, 0.95))
lab(cx + 0.15, 1.25, "no")
res(LX, 0.1, LW, "None of the classes")

# Step 3 Tabelle
TX, TY = 6.0, 8.0                     # links, Oberkante Kopfzeile
RL, CW, HH, RH = 1.6, (W - 0.1 - 6.0 - 1.6) / 3, 0.6, 0.75
ax.text(TX, 8.33, "Step 3: Assign the class from the actuator counts", ha="left", va="center", fontsize=T,
        fontweight="bold")
cells = [["Combined unit", "Combined unit", "Robot"], ["Combined unit", "Combined unit", "Rotary unit"],
         ["Case B", "Linear unit", "Case A"]]
heads, rows = ["T ≥ 2", "T = 1", "T = 0"], ["R ≥ 2", "R = 1", "R = 0"]
for j, hname in enumerate(heads):
    x = TX + RL + j * CW
    ax.add_patch(Rectangle((x, TY - HH), CW, HH, fc=DARK, ec="white", lw=1.5))
    ax.text(x + CW / 2, TY - HH / 2, hname, ha="center", va="center", fontsize=T, color="white", fontweight="bold")
ax.add_patch(Rectangle((TX, TY - HH), RL, HH, fc=DARK, ec="white", lw=1.5))
for i, rname in enumerate(rows):
    y = TY - HH - (i + 1) * RH
    ax.add_patch(Rectangle((TX, y), RL, RH, fc=LIGHT, ec="white", lw=1.5))
    ax.text(TX + RL / 2, y + RH / 2, rname, ha="center", va="center", fontsize=T, fontweight="bold", color=DARK)
    for j in range(3):
        x = TX + RL + j * CW
        case = cells[i][j].startswith("Case")
        ax.add_patch(Rectangle((x, y), CW, RH, fc="white" if not case else "#FFF4E0", ec=LINE_C if False else "#C9D6E6", lw=0.8))
        ax.text(x + CW / 2, y + RH / 2, cells[i][j], ha="center", va="center", fontsize=T,
                fontweight="bold" if case else "normal", color="#000000")
TB = TY - HH - 3 * RH                   # Unterkante Tabelle
ax.add_patch(Rectangle((TX, TB), W - 0.1 - TX, TY - TB, fc="none", ec=DARK, lw=1.0, zorder=3))
# Ja-Pfeil Raute -> Tabelle
ax.plot([cx + 2.2, 5.5, 5.5], [2.45, 2.45, (TY + TB) / 2], color=MID, lw=1.2, solid_capstyle="butt")
arrow(ax, (5.5, (TY + TB) / 2), (TX, (TY + TB) / 2))
lab(cx + 2.3, 2.65, "yes")

# Fälle
xB = TX + RL + CW / 2
xA = TX + RL + 2.5 * CW
bB = (TX, 1.75, 5.0, 2.0)
textbox(*bB, "Case B: Gantry test passed?", "(a) axes orthogonal\n(b) ≥ 2 horizontal axes (X, Y)\n(c) X-axis guided on both sides")
arrow(ax, (xB, TB), (xB, bB[1] + bB[3]))
res(TX, 0.1, 2.4, "Multi-axis\nsystem (Gantry)")
res(TX + 2.6, 0.1, 2.4, "Combined unit")
arrow(ax, (TX + 1.2, 1.75), (TX + 1.2, 0.95)); lab(TX + 1.35, 1.35, "yes")
arrow(ax, (TX + 3.8, 1.75), (TX + 3.8, 0.95)); lab(TX + 3.95, 1.35, "no")

bA = (11.3, 2.85, W - 0.1 - 11.3, 0.9)
box(ax, *bA, "Case A: Gripping function?", fill=LIGHT2, edge=MID, bold=True, fs=T)
arrow(ax, (xA, TB), (xA, bA[1] + bA[3]))
ga, gb = 11.3, 11.3 + (bA[2] + 0.2) / 2
wr = (bA[2] - 0.2) / 2
res(ga, 0.1, wr, "Gripper")
res(gb, 0.1, wr, "None of the\nclasses")
arrow(ax, (ga + wr / 2, 2.85), (ga + wr / 2, 0.95)); lab(ga + wr / 2 + 0.15, 1.9, "yes")
arrow(ax, (gb + wr / 2, 2.85), (gb + wr / 2, 0.95)); lab(gb + wr / 2 + 0.15, 1.9, "no")
crop(fig, ax, 0, H)
save(fig, "fig_4_2_decision_logic_v2")
