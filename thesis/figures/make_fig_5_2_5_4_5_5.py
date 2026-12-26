"""Abb. 5.2, 5.4, 5.5 (Kap. 5) im Stil von figstyle.py, 16 cm Textbreite.
Werte aus thesis/chapter_5_R3.md (Tab. 5.4–5.7, Stand 19.12.2026); nur aggregierte Kennzahlen.
  5.2 Genauigkeit der fünf Konfigurationen (Mittel über zehn Läufe, 95 %-BCa) und Workshop
  5.4 Primäre Fehlerursachen (Anzahl BG)
  5.5 Kosten je BG (log) vs. Genauigkeit
"""
import matplotlib.pyplot as plt
from figstyle import save, CM, DARK, MID, LIGHT, GREY, FS

plt.rcParams.update({"axes.edgecolor": "#8EA9C9", "axes.linewidth": 0.8, "xtick.color": "#333333",
                     "ytick.color": "#333333", "xtick.labelsize": FS - 1, "ytick.labelsize": FS - 1})
HUM = "#7F7F7F"

# ---------- Abb. 5.2 ----------
cfg = ["Claude Haiku 4.5 (PDF)", "Gemini 2.5 Flash (PDF)", "Gemini 2.5 Pro (PDF)", "GPT-5.5 (image)",
       "DeepSeek-V4-Flash (text)"]  # Reihenfolge wie Tab. 5.4
acc = {  # (Mittel, untere, obere Grenze) je Teilmenge: all, unambiguous, ambiguous
    "Gemini 2.5 Pro (PDF)": [(97.2, 94.6, 98.6), (96.8, 93.7, 98.4), (99.3, 96.0, 100.0)],
    "Gemini 2.5 Flash (PDF)": [(95.7, 93.1, 97.5), (95.3, 92.3, 97.2), (98.5, 92.2, 100.0)],
    "GPT-5.5 (image)": [(92.6, 88.5, 95.6), (93.7, 89.3, 96.7), (86.7, 70.1, 96.5)],
    "DeepSeek-V4-Flash (text)": [(91.2, 86.6, 94.5), (91.6, 86.6, 94.9), (88.9, 72.7, 97.0)],
    "Claude Haiku 4.5 (PDF)": [(89.1, 84.4, 93.1), (90.3, 85.0, 94.2), (82.2, 63.8, 93.6)],
}
hum = [(89.3, 86.4, 91.7), (88.5, 85.3, 91.2), (94.0, 84.5, 98.2)]
titles = ["All (n = 185)", "Unambiguous (n = 158)", "Ambiguous (n = 27)"]
xr = [(80, 100.6), (80, 100.6), (60, 101.2)]

fig, axes = plt.subplots(1, 3, figsize=(16 * CM, 6.9 * CM), sharey=True,
                         gridspec_kw=dict(width_ratios=[1, 1, 2]))
labels = ["Human annotators"] + cfg
ys = list(range(len(labels)))[::-1]
for k, ax in enumerate(axes):
    ax.axvline(hum[k][0], color=HUM, lw=0.8, ls=(0, (3, 2)), zorder=1)
    for y, name in zip(ys, labels):
        m, l, u = hum[k] if name == "Human annotators" else acc[name][k]
        c = HUM if name == "Human annotators" else DARK
        ax.plot([l, u], [y, y], color=c, lw=1.6, solid_capstyle="round", zorder=2)
        ax.plot(m, y, "D", ms=6.5, color=c, mec="white", mew=0.8, zorder=3, clip_on=False)
    ax.set_xlim(*xr[k])
    ax.set_xticks(range(int(xr[k][0]), 101, 10 if k == 2 else 5))
    ax.set_title(titles[k], fontsize=FS, color=DARK, fontweight="bold", pad=4)
    ax.grid(axis="x", color="#E3E9F1", lw=0.6, zorder=0)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.tick_params(length=2)
    ax.set_xlabel("Accuracy (%)", fontsize=FS - 1)
axes[0].set_yticks(ys)
axes[0].set_yticklabels(labels, fontsize=FS - 1)
axes[0].set_ylim(-0.6, len(labels) - 0.4)
fig.tight_layout(pad=0.3, w_pad=0.8, rect=(0, 0.09, 1, 1))
from matplotlib.lines import Line2D
fig.legend(handles=[Line2D([], [], color="#222222", marker="D", ms=5, lw=0, label="Accuracy (LLMs: mean over ten runs)"),
                    Line2D([], [], color="#222222", lw=1.6, label="95 % BCa interval"),
                    Line2D([], [], color=HUM, lw=0.8, ls=(0, (3, 2)), label="Human accuracy for comparison")],
           loc="lower center", ncol=3, frameon=False, fontsize=FS - 1, handlelength=1.8, columnspacing=2.2, handletextpad=0.5)
save(fig, "fig_5_2_accuracy_ci")

# ---------- Abb. 5.3 ----------
causes = [("Actuator miscounting", 36), ("Information overload", 12), ("Gantry test misapplied", 10),
          ("Incomplete or inconsistent documentation", 6), ("Main function misjudged", 4),
          ("Occasional errors, not analysed", 9)]
fig, ax = plt.subplots(figsize=(16 * CM, 5.0 * CM))
yy = list(range(len(causes)))[::-1]
for y, (name, v) in zip(yy, causes):
    occ = name.startswith("Occasional")
    ax.barh(y, v, height=0.62, color="white" if occ else DARK, edgecolor=GREY if occ else DARK,
            hatch="////" if occ else None, lw=0.8)
    ax.text(v + 0.6, y, f"{v}", va="center", ha="left", fontsize=FS - 1, color="#222222")
ax.set_yticks(yy)
ax.set_yticklabels([c[0] for c in causes], fontsize=FS - 1)
ax.set_xlim(0, 40)
ax.set_xlabel("Assemblies (n = 77)", fontsize=FS - 1)
ax.grid(axis="x", color="#E3E9F1", lw=0.6)
ax.set_axisbelow(True)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
ax.tick_params(length=2)
fig.tight_layout(pad=0.3)
save(fig, "fig_5_4_error_causes")

# ---------- Abb. 5.4 ----------
pts = [("DeepSeek-V4-Flash (text)", 0.0038, 91.2, False, (6, 9)),
       ("Gemini 2.5 Flash (PDF)", 0.0068, 95.7, False, (6, 4)),
       ("Gemini 2.5 Pro (PDF)", 0.0311, 97.2, False, (-6, 6)),
       ("Claude Haiku 4.5 (PDF)", 0.0527, 89.1, False, (6, -11)),
       ("GPT-5.5 (image)", 0.0892, 92.6, False, (6, 4)),
       ("Claude Opus 4.8 (PDF, single run)", 0.2825, 97.3, True, (-6, -12))]
fig, ax = plt.subplots(figsize=(16 * CM, 6.5 * CM))
ax.axhspan(86.4, 91.7, color="#EDEDED", lw=0, zorder=0)
ax.axhline(89.3, color=HUM, lw=0.8, ls=(0, (3, 2)), zorder=1)
ax.text(0.47, 89.0, "Human annotators (89.3 %)", fontsize=FS - 1.5, color=HUM, va="top", ha="right")
for name, c, a, single, off in pts:
    ax.plot(c, a, "o", ms=6, color="white" if single else DARK, mec=DARK, mew=1.2, zorder=3)
    ax.annotate(name, (c, a), xytext=off, textcoords="offset points", fontsize=FS - 1.5,
                ha="right" if off[0] < 0 else "left", va="center", color="#222222")
ax.set_xscale("log")
ax.set_xlim(0.0025, 0.5)
ax.set_ylim(86, 99)
ax.set_xticks([0.005, 0.01, 0.02, 0.05, 0.1, 0.2])
ax.set_xticklabels(["0.005", "0.01", "0.02", "0.05", "0.1", "0.2"])
ax.minorticks_off()
ax.set_xlabel("Cost per assembly (USD, log scale)", fontsize=FS - 1)
ax.set_ylabel("Accuracy (%)", fontsize=FS - 1)
ax.grid(color="#E3E9F1", lw=0.6)
ax.set_axisbelow(True)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
ax.tick_params(length=2)
fig.tight_layout(pad=0.3)
save(fig, "fig_5_5_cost_accuracy")
