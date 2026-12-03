# 2026-12-03：人工混淆矩阵按 BG 归一化（Jonas 要求）

Jonas：把人工混淆矩阵按每个 BG 的判断数归一化，使总和为 185，这样可以直接验算按类别的 Accuracy。

## 改了什么（evaluate_klassen_alpha.py）

只影响 `Klassen_Alpha_R3.xlsx` 里的 `KM_Mensch_185` 和 `KM_Mensch_115`：

| | 原来 | 现在 |
|---|---|---|
| 格子里的数 | 原始判断条数（如 141） | 每个判断计 1/k_i（如 20.54） |
| 每行合计 | 判断条数 | = 该行 BG 数（n BG） |
| 矩阵合计 | 1146 | **185**（115 BG 表为 115） |
| korrekt / n BG | ≠ Accuracy | **= Accuracy**（公式 2） |
| 最下面 | 无 | 新增 „Summe“ 行 |

Accuracy、KI、Bootstrap 值都不变。列名已是 Rater / eindeutige BG / Urteile（不用再手动改）。

## 步骤

### 1. 下载脚本

从 GitHub 重新下载 `scripts/17_pdf_metrics/evaluate_klassen_alpha.py`，覆盖 `R1_Auswertung\00_Skripte` 里的旧文件。

Raw 链接：
https://raw.githubusercontent.com/XiaguGHW/RepoMA/main/scripts/17_pdf_metrics/evaluate_klassen_alpha.py

### 2. 运行

先关掉 Excel 里打开的 `Klassen_Alpha_R3.xlsx`。

```
conda activate thesis
cd C:\Users\wdu4fe\Downloads\R1_Auswertung\00_Skripte
$ws = "..\06_Stammdaten\Ergebnis_WS1-4_gesamt_16TN_final.xlsx"
python evaluate_klassen_alpha.py --gt R3.md --zehn "..\03_Wiederholung_10runs" --mensch $ws --blatt "Klassifikation_Übersicht_Gesamt" --out "..\05_Ergebnisse_R3"
```

### 3. 检查

打开 `05_Ergebnisse_R3\Klassen_Alpha_R3.xlsx` → 工作表 `KM_Mensch_185`：
- 最下面 „Summe“ 行：7 个类别列加起来 = 185，n BG 列 = 185
- 任选一行：korrekt ÷ n BG = Accuracy（如 LE 行）

### 4. 发给 Jonas

只发新的 `Klassen_Alpha_R3.xlsx`（Bootstrap 文件不用重发）。

邮件正文：

> Hallo Jonas,
>
> anbei die aktualisierte Klassen_Alpha_R3.xlsx. In KM_Mensch_185 und KM_Mensch_115 sind die Urteile jetzt je Baugruppe normiert: Jedes Urteil zählt 1/k_i, sodass jede Baugruppe insgesamt 1 beiträgt. Die Zeilensumme entspricht damit n BG, die Summe der Matrix ist 185 (bzw. 115), und korrekt / n BG ergibt direkt die klassenweise Accuracy nach Gleichung (2). Die Summenzeile steht unter der Matrix.
>
> Die Spalte „n Urteile“ zeigt weiterhin die Anzahl der Urteile ohne Normierung. Accuracy, KI und Bootstrap-Werte sind unverändert.
>
> Viele Grüße
> Duanni

中文：附件是更新后的 Klassen_Alpha_R3.xlsx。KM_Mensch_185 和 KM_Mensch_115 里的判断现在按 BG 归一化：每个判断计 1/k_i，每个 BG 合计贡献 1。所以每行合计等于 n BG，整个矩阵合计 185（或 115），korrekt / n BG 直接就是按公式 (2) 的类别 Accuracy。合计行在矩阵下面。“n Urteile”列仍是未归一化的判断数。Accuracy、置信区间和 Bootstrap 值不变。
