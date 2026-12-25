"""Box-Plot und Kennzahlen der Annotationszeit (Engineers / Students).

Beispiel:
  python scripts/19_annotation_time/boxplot_annotationszeit.py --datei "C:\\...\\Zeiten.xlsx" --blatt "Tabelle1" --engineers A2:A300 --students B2:B900

Mehrere Bereiche je Gruppe mit Komma trennen: A2:A100,D2:D50
Es werden nur Zeiten gelesen. Ausgegeben werden Kennzahlen und eine Grafik,
gespeichert neben der Excel-Datei. Die Excel-Datei wird nicht verändert.
"""
import argparse
import datetime as dt
import inspect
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
    dunkel, hell, linie, gitter, fs = "#1F4E79", "#DEEBF7", "#8EA9C9", "#E3E9F1", 9
    plt.rcParams.update({"font.family": schrift, "font.size": fs, "axes.edgecolor": linie, "axes.linewidth": 0.8,
                         "xtick.color": "#333333", "ytick.color": "#333333",
                         "xtick.labelsize": fs - 1, "ytick.labelsize": fs - 1})
    fig, ax = plt.subplots(figsize=(16 / 2.54, 4.8 / 2.54))
    quer = {"orientation": "horizontal"} if "orientation" in inspect.signature(ax.boxplot).parameters else {"vert": False}
    b = ax.boxplot(list(daten.values()), positions=[2, 1], **quer, widths=0.5, showmeans=True, patch_artist=True,
                   boxprops=dict(facecolor=hell, edgecolor=dunkel, linewidth=1.0),
                   medianprops=dict(color=dunkel, linewidth=2.0, solid_capstyle="butt"),
                   whiskerprops=dict(color=dunkel, linewidth=1.0), capprops=dict(color=dunkel, linewidth=1.0),
                   meanprops=dict(marker="D", markerfacecolor=dunkel, markeredgecolor="white", markeredgewidth=0.8,
                                  markersize=5.5),
                   flierprops=dict(marker="o", markersize=3, markerfacecolor="none", markeredgecolor=linie,
                                   markeredgewidth=0.7))
    ax.set_yticks([2, 1])
    ax.set_yticklabels([f"{k} (n = {len(v)})" for k, v in daten.items()], fontsize=fs - 1)
    ax.set_ylim(0.5, 2.5)
    ax.set_xlabel("Annotation time per assembly (s)", fontsize=fs - 1)
    ax.set_xlim(0, a.max)
    if a.max:
        oben = [int((v > a.max).sum()) for v in daten.values()]
        print(f"Oberhalb von {a.max:g} s nicht dargestellt: Engineers {oben[0]}, Students {oben[1]} (in der Bildunterschrift nennen)")
    ax.grid(axis="x", color=gitter, lw=0.6)
    ax.set_axisbelow(True)
    ax.spines[["top", "right"]].set_visible(False)
    ax.tick_params(length=2)
    # Median im Diagramm senkrecht -> auch in der Legende als senkrechter Strich
    med_legende = Line2D([], [], linestyle="none", marker="|", markersize=10, markeredgewidth=2.0, color=dunkel)
    ax.legend([med_legende, b["means"][0]], ["Median", "Mean"], loc="upper right", ncols=2, fontsize=fs - 1.5,
              frameon=False, handlelength=0.8, borderaxespad=0.2)
    fig.tight_layout(pad=0.3)
    ziel = datei.with_name("Boxplot_Annotationszeit.png")
    fig.savefig(ziel, dpi=300)
    print("Gespeichert:", ziel)


if __name__ == "__main__":
    main()
