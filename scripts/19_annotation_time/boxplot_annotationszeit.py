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


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--datei", required=True)
    p.add_argument("--blatt", help="Name des Tabellenblatts (Standard: erstes Blatt)")
    p.add_argument("--engineers", required=True, help="Zellbereich, z. B. A2:A300")
    p.add_argument("--students", required=True, help="Zellbereich, z. B. B2:B900")
    p.add_argument("--einheit", choices=["s", "min", "tag"], default="s",
                   help="Einheit reiner Zahlen (Standard: Sekunden)")
    p.add_argument("--ymax", type=float, help="Obergrenze der y-Achse in s (nur Darstellung)")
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

    vorhanden = {f.name for f in font_manager.fontManager.ttflist}
    schrift = next((f for f in ("Arial", "Liberation Sans") if f in vorhanden), "DejaVu Sans")
    plt.rcParams.update({"font.family": schrift, "font.size": 10})
    fig, ax = plt.subplots(figsize=(4.8, 3.6))
    ax.boxplot(list(daten.values()), widths=0.45, showmeans=True, patch_artist=True,
               boxprops=dict(facecolor="#D6E4F0", edgecolor="black"),
               medianprops=dict(color="black", linewidth=1.6),
               meanprops=dict(marker="D", markerfacecolor="white", markeredgecolor="black", markersize=6),
               flierprops=dict(marker="o", markersize=3, markerfacecolor="none", markeredgecolor="#666666"))
    ax.set_xticks([1, 2], [f"{k}\n(n = {len(v):,})" for k, v in daten.items()])
    ax.set_ylabel("Annotation time per assembly (s)")
    ax.set_ylim(0, a.ymax)
    if a.ymax:
        oben = [int((v > a.ymax).sum()) for v in daten.values()]
        print(f"Oberhalb von {a.ymax:g} s nicht dargestellt: Engineers {oben[0]}, Students {oben[1]} (in der Bildunterschrift nennen)")
    ax.yaxis.grid(True, color="#DDDDDD", linewidth=0.6)
    ax.set_axisbelow(True)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    ziel = datei.with_name("Boxplot_Annotationszeit.png")
    fig.savefig(ziel, dpi=300)
    print("Gespeichert:", ziel)


if __name__ == "__main__":
    main()
