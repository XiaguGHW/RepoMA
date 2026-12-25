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


def achse(ax, f):
    ax.set_axisbelow(True)
    ax.spines[["top", "right"]].set_visible(False)
    ax.tick_params(length=2)


def zeichne_balken(daten, xmax, f):
    """Breiter Balken = mittlere 50 %, Strich = Median, Raute = Mittelwert."""
    fs = f["fs"]
    fig, ax = plt.subplots(figsize=(16 / 2.54, 5.2 / 2.54))
    for y, w in zip((2, 1), daten.values()):
        q1, med, q3 = np.percentile(w, [25, 50, 75])
        ax.barh(y, q3 - q1, left=q1, height=0.46, color=f["hell"], edgecolor=f["dunkel"], lw=1.0, zorder=3)
        ax.plot([med, med], [y - 0.23, y + 0.23], color=f["dunkel"], lw=3, solid_capstyle="butt", zorder=4)
        ax.plot(w.mean(), y, marker="D", ms=7, mfc=f["grau"], mec="white", mew=1.1, zorder=5)
        ax.text(med, y + 0.28, f"Median {med:.0f} s", ha="center", va="bottom", fontsize=fs - 1, color=f["dunkel"])
        ax.text(w.mean(), y - 0.28, f"Mean {w.mean():.0f} s", ha="center", va="top", fontsize=fs - 1, color="#595959")
        ax.text(q3 + 0.8, y, f"middle 50 %: {q1:.0f}\u2013{q3:.0f} s", ha="left", va="center", fontsize=fs - 1, color="#333333")
    ax.set_yticks([2, 1])
    ax.set_yticklabels([f"{k}\n(n = {len(v)})" for k, v in daten.items()], fontsize=fs)
    ax.set_ylim(0.45, 2.6)
    ax.set_xlim(0, xmax or 1.45 * max(np.percentile(v, 75) for v in daten.values()))
    ax.set_xlabel("Annotation time per assembly (s)", fontsize=fs)
    ax.grid(axis="x", color=f["gitter"], lw=0.6)
    achse(ax, f)
    fig.tight_layout(pad=0.3)
    return fig


def zeichne_histogramm(daten, xmax, f):
    """Anteil der Klassifikationen je 10-s-Intervall, eine Fläche je Gruppe."""
    fs, breite = f["fs"], 10
    ende = xmax or np.ceil(max(v.max() for v in daten.values()) / 20) * 20
    fig, axs = plt.subplots(1, 2, figsize=(16 / 2.54, 5.6 / 2.54), sharey=True)
    hoehe = 0
    for ax, (k, w) in zip(axs, daten.items()):
        h, kanten = np.histogram(w, bins=np.arange(0, ende + breite, breite))
        anteil = h / len(w) * 100
        hoehe = max(hoehe, anteil.max())
        ax.bar(kanten[:-1], anteil, width=breite * 0.88, align="edge", color=f["mittel"], zorder=3)
        ax.set_title(f"{k} (n = {len(w)})", fontsize=fs + 0.5, fontweight="bold", color=f["dunkel"], pad=5)
        ax.set_xlim(0, ende)
        ax.set_xticks(np.arange(0, ende + 1, 40))
        ax.set_xlabel("Annotation time per assembly (s)", fontsize=fs)
        ax.grid(axis="y", color=f["gitter"], lw=0.6)
        achse(ax, f)
        ax.text(0.97, 0.90, f"Median {np.median(w):.0f} s\nMean {w.mean():.0f} s", transform=ax.transAxes, ha="right",
                va="top", fontsize=fs, color="#333333", linespacing=1.5)
    axs[0].set_ylim(0, hoehe * 1.12)
    axs[0].set_ylabel("Share of classifications (%)", fontsize=fs)
    fig.tight_layout(pad=0.3, w_pad=1.6)
    return fig


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--datei", required=True)
    p.add_argument("--blatt", help="Name des Tabellenblatts (Standard: erstes Blatt)")
    p.add_argument("--engineers", required=True, help="Zellbereich, z. B. A2:A300")
    p.add_argument("--students", required=True, help="Zellbereich, z. B. B2:B900")
    p.add_argument("--einheit", choices=["s", "min", "tag"], default="s",
                   help="Einheit reiner Zahlen (Standard: Sekunden)")
    p.add_argument("--art", choices=["histogramm", "balken"], default="histogramm", help="Darstellung")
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
    hell, grau = "#DEEBF7", "#7F7F7F"
    art = {"balken": zeichne_balken, "histogramm": zeichne_histogramm}[a.art]
    fig = art(daten, a.max, dict(dunkel=dunkel, mittel=mittel, hell=hell, grau=grau, gitter=gitter, fs=fs))
    if a.max:
        oben = [int((v > a.max).sum()) for v in daten.values()]
        print(f"Oberhalb von {a.max:g} s nicht dargestellt: Engineers {oben[0]}, Students {oben[1]} (in der Bildunterschrift nennen)")
    ziel = datei.with_name("Boxplot_Annotationszeit.png")
    fig.savefig(ziel, dpi=300)
    print("Gespeichert:", ziel)


if __name__ == "__main__":
    main()
