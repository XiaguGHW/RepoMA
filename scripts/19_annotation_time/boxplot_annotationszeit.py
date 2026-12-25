"""Box-Plot und Kennzahlen der Annotationszeit (Engineers / Students).

Beispiel:
  python scripts/19_annotation_time/boxplot_annotationszeit.py --datei "C:\\...\\Zeiten.xlsx" --blatt "Tabelle1" --engineers A2:A300 --students B2:B900

Mehrere Bereiche je Gruppe mit Komma trennen: A2:A100,D2:D50
Es werden nur Zeiten gelesen. Ausgegeben werden Kennzahlen und eine Grafik,
gespeichert neben der Excel-Datei. Die Excel-Datei wird nicht verändert.
"""
import argparse
import datetime as dt
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.lines import Line2D
import numpy as np
from openpyxl import load_workbook


def roh(ws, bereiche):
    for b in bereiche.split(","):
        zellen = ws[b.strip()]
        if not isinstance(zellen, tuple):
            zellen = ((zellen,),)
        for zeile in zellen:
            yield from (zeile if isinstance(zeile, tuple) else (zeile,))


def lies(ws, bereiche, einheit):
    """Zeiten in Sekunden; nicht lesbare Zellen werden gemeldet."""
    werte, leer, schlecht = [], 0, []
    for c in roh(ws, bereiche):
        v = c.value
        if v is None or v == "":
            leer += 1
        elif isinstance(v, dt.timedelta):
            werte.append(v.total_seconds())
        elif isinstance(v, dt.datetime):
            schlecht.append(c.coordinate)  # Zeitpunkt, keine Dauer
        elif isinstance(v, dt.time):
            werte.append(v.hour * 3600 + v.minute * 60 + v.second + v.microsecond / 1e6)
        elif isinstance(v, (int, float)) and not isinstance(v, bool):
            werte.append(float(v) * {"s": 1, "min": 60, "tag": 86400}[einheit])
        else:
            m = re.fullmatch(r"\s*(?:(\d+):)?(\d+):(\d+(?:[.,]\d+)?)\s*", str(v))
            z = re.fullmatch(r"\s*(\d+(?:[.,]\d+)?)\s*(?:s|sec|sek)?\.?\s*", str(v), re.I)
            if m:
                werte.append(int(m[1] or 0) * 3600 + int(m[2]) * 60 + float(m[3].replace(",", ".")))
            elif z:
                werte.append(float(z[1].replace(",", ".")))
            else:
                schlecht.append(c.coordinate)
    return np.array(werte), leer, schlecht


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--datei", required=True)
    p.add_argument("--blatt", help="Name des Tabellenblatts (Standard: erstes Blatt)")
    p.add_argument("--engineers", required=True, help="Zellbereich, z. B. A2:A300")
    p.add_argument("--students", required=True, help="Zellbereich, z. B. B2:B900")
    p.add_argument("--einheit", choices=["s", "min", "tag"], default="s",
                   help="Einheit reiner Zahlen (Standard: Sekunden)")
    p.add_argument("--max", type=float, help="Obergrenze der Zeitachse in s (nur Darstellung)")
    a = p.parse_args()

    datei = Path(a.datei)
    wb = load_workbook(datei, data_only=True)
    ws = wb[a.blatt] if a.blatt else wb.worksheets[0]
    gruppen = {"Engineers": a.engineers, "Students": a.students}
    daten = {}
    print(f"{'Gruppe':<10}{'n':>6}{'Mittel':>9}{'Median':>9}{'Q1':>8}{'Q3':>8}{'Min':>8}{'Max':>9}{'>5 min':>8}{'<=0':>5}")
    for name, bereich in gruppen.items():
        w, leer, schlecht = lies(ws, bereich, a.einheit)
        if not len(w):
            raise SystemExit(f"{name}: keine Zeiten in {bereich} gefunden. Bereich und Blatt prüfen.")
        daten[name] = w
        q1, med, q3 = np.percentile(w, [25, 50, 75])
        print(f"{name:<10}{len(w):>6}{w.mean():>9.1f}{med:>9.1f}{q1:>8.1f}{q3:>8.1f}{w.min():>8.1f}{w.max():>9.1f}{(w > 300).sum():>8}{(w <= 0).sum():>5}")
        if leer:
            print(f"  {leer} leere Zellen übersprungen")
        if schlecht:
            print(f"  {len(schlecht)} Zellen nicht lesbar, z. B. {', '.join(schlecht[:5])}")

    # Stil wie Abb. 5.2 / 5.4 / 5.5 (thesis/figures/figstyle.py): 16 cm breit, Blau-Palette
    vorhanden = {f.name for f in font_manager.fontManager.ttflist}
    schrift = next((f for f in ("Arial", "Liberation Sans") if f in vorhanden), "DejaVu Sans")
    dunkel, mittel, linie, gitter, fs = "#1F4E79", "#2E75B6", "#8EA9C9", "#E3E9F1", 9
    plt.rcParams.update({"font.family": schrift, "font.size": fs, "axes.edgecolor": linie, "axes.linewidth": 0.8,
                         "xtick.color": "#333333", "ytick.color": "#333333",
                         "xtick.labelsize": fs - 1, "ytick.labelsize": fs - 1})
    grau = "#7F7F7F"
    fig, ax = plt.subplots(figsize=(16 / 2.54, 6.2 / 2.54))
    rng = np.random.default_rng(0)  # nur für die senkrechte Streuung der Punkte
    for y, w in zip((2, 1), daten.values()):
        q1, med, q3 = np.percentile(w, [25, 50, 75])
        iqr = q3 - q1
        lo, hi = w[w >= q1 - 1.5 * iqr].min(), w[w <= q3 + 1.5 * iqr].max()
        # alle Einzelwerte als Punkte unter dem Balken
        ax.scatter(w, y - 0.27 + rng.uniform(-0.10, 0.10, len(w)), s=7, color=mittel, alpha=0.28, linewidths=0, zorder=2)
        # dünne Linie = Whisker (1,5 x IQR), dicker Balken = mittlere 50 %, Kreis = Median, Raute = Mittelwert
        ax.plot([lo, hi], [y, y], color=dunkel, lw=1.0, solid_capstyle="round", zorder=3)
        ax.plot([q1, q3], [y, y], color=dunkel, lw=7, solid_capstyle="butt", zorder=4)
        ax.plot(w.mean(), y, marker="D", ms=6.5, mfc=grau, mec="white", mew=1.1, zorder=5)
        ax.plot(med, y, marker="o", ms=8, mfc="white", mec=dunkel, mew=1.8, zorder=6)
        ax.text(q1, y + 0.17, f"Median {med:.0f} s,  mean {w.mean():.0f} s", ha="left", va="bottom",
                fontsize=fs - 1, color="#333333")
    ax.set_yticks([2, 1])
    ax.set_yticklabels([f"{k}\n(n = {len(v)})" for k, v in daten.items()], fontsize=fs)
    ax.set_ylim(0.5, 2.62)
    ax.set_xlabel("Annotation time per assembly (s)", fontsize=fs)
    ax.set_xlim(0, a.max)
    if a.max:
        oben = [int((v > a.max).sum()) for v in daten.values()]
        print(f"Oberhalb von {a.max:g} s nicht dargestellt: Engineers {oben[0]}, Students {oben[1]} (in der Bildunterschrift nennen)")
    ax.grid(axis="x", color=gitter, lw=0.6)
    ax.set_axisbelow(True)
    ax.spines[["top", "right"]].set_visible(False)
    ax.tick_params(length=2)
    leg = [Line2D([], [], color=dunkel, lw=7, solid_capstyle="butt"),
           Line2D([], [], ls="none", marker="o", ms=8, mfc="white", mec=dunkel, mew=1.8),
           Line2D([], [], ls="none", marker="D", ms=6.5, mfc=grau, mec="white", mew=1.1),
           Line2D([], [], ls="none", marker="o", ms=3.5, mfc=mittel, mec="none", alpha=0.6)]
    ax.legend(leg, ["Middle 50 %", "Median", "Mean", "Single classification"], loc="lower center",
              bbox_to_anchor=(0.46, 1.0), ncols=4, fontsize=fs - 1, frameon=False, handlelength=1.3,
              columnspacing=1.8, handletextpad=0.6, borderaxespad=0.1)
    fig.tight_layout(pad=0.3)
    ziel = datei.with_name("Boxplot_Annotationszeit.png")
    fig.savefig(ziel, dpi=300)
    print("Gespeichert:", ziel)


if __name__ == "__main__":
    main()
