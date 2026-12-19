"""Gemeinsamer Stil für die Abbildungen der Arbeit: Arial, Textbreite 16 cm, eine Blau-Palette.
Alle Abbildungen werden in Endgröße gezeichnet (in Word mit 16 cm Breite einfügen, nicht skalieren)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Polygon, FancyArrowPatch

CM = 1 / 2.54
WIDTH = 16 * CM                      # Textbreite
DARK = "#1F4E79"                     # Rahmen, Titel, Hervorhebung
MID = "#2E75B6"                      # Pfeile, zweite Ebene
LIGHT = "#DEEBF7"                    # Füllung Kapitel / Hauptkästen
LIGHT2 = "#F2F7FC"                   # Füllung Module
GREY = "#595959"                     # Nebentext
LINE = "#8EA9C9"                     # feine Linien
FS = 9                               # Grundschrift (pt)

from matplotlib import font_manager as _fm
_FONT = next((f for f in ("Arial", "Liberation Sans") if any(x.name == f for x in _fm.fontManager.ttflist)), "DejaVu Sans")
plt.rcParams.update({
    "font.family": _FONT,
    "font.size": FS, "svg.fonttype": "none", "pdf.fonttype": 42,
    "figure.facecolor": "white", "savefig.facecolor": "white",
})


def canvas(height_cm, width_cm=16):
    fig = plt.figure(figsize=(width_cm * CM, height_cm * CM))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, width_cm)
    ax.set_ylim(0, height_cm)
    ax.axis("off")
    return fig, ax


def box(ax, x, y, w, h, text="", fill=LIGHT2, edge=DARK, lw=1.0, bold=False, color="#000000",
        fs=FS, r=0.12, sub=None, subfs=None, align="center", zorder=2, subcolor=None):
    """Kasten (x, y = links unten, cm). sub = zweite Zeile in Grau."""
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}",
                                fc=fill, ec=edge, lw=lw, zorder=zorder))
    ha = {"center": "center", "left": "left"}[align]
    tx = x + w / 2 if align == "center" else x + 0.25
    if sub:
        ax.text(tx, y + h * 0.62, text, ha=ha, va="center", fontsize=fs, fontweight="bold" if bold else "normal",
                color=color, zorder=zorder + 1, linespacing=1.15)
        ax.text(tx, y + h * 0.28, sub, ha=ha, va="center", fontsize=subfs or fs - 1.5, color=subcolor or GREY,
                zorder=zorder + 1, linespacing=1.15)
    else:
        ax.text(tx, y + h / 2, text, ha=ha, va="center", fontsize=fs, fontweight="bold" if bold else "normal",
                color=color, zorder=zorder + 1, linespacing=1.15)


def arrow(ax, p, q, color=MID, lw=1.2, head=7, ls="-", zorder=1, cs="arc3"):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle=f"-|>,head_length={head / 20},head_width={head / 40}",
                                 mutation_scale=10, color=color, lw=lw, ls=ls, zorder=zorder,
                                 connectionstyle=cs, shrinkA=0, shrinkB=0))


def block_arrow(ax, x, y, w, h, fill=LIGHT, edge=DARK):
    """breiter Blockpfeil nach unten (x, y = Mitte oben)."""
    pts = [(x - w * 0.3, y), (x + w * 0.3, y), (x + w * 0.3, y - h * 0.45), (x + w / 2, y - h * 0.45),
           (x, y - h), (x - w / 2, y - h * 0.45), (x - w * 0.3, y - h * 0.45)]
    ax.add_patch(Polygon(pts, closed=True, fc=fill, ec=edge, lw=1.0, zorder=2))


def diamond(ax, cx, cy, w, h, text, fs=FS - 0.5, fill="white", edge=DARK):
    ax.add_patch(Polygon([(cx, cy + h / 2), (cx + w / 2, cy), (cx, cy - h / 2), (cx - w / 2, cy)],
                         closed=True, fc=fill, ec=edge, lw=1.0, zorder=2))
    ax.text(cx, cy, text, ha="center", va="center", fontsize=fs, zorder=3, linespacing=1.1)


def save(fig, stem):
    fig.savefig(stem + ".png", dpi=300)
    fig.savefig(stem + ".svg")
    fig.savefig(stem + ".pdf")
    plt.close(fig)
    print("gespeichert:", stem + ".png/.svg/.pdf")


def tag(ax, x, y, text, fs=FS - 2):
    """kleines dunkles Etikett (x, y = rechte obere Ecke)."""
    t = ax.text(x - 0.08, y - 0.08, text, ha="right", va="top", fontsize=fs, color="white", fontweight="bold", zorder=5,
                bbox=dict(boxstyle="round,pad=0.25,rounding_size=0.15", fc=DARK, ec="none"))
    return t


def crop(fig, ax, bottom, top, width_cm=16):
    """Zeichenfläche auf [bottom, top] (cm) beschneiden, Figurhöhe anpassen."""
    ax.set_ylim(bottom, top)
    fig.set_size_inches(width_cm * CM, (top - bottom) * CM)
