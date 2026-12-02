# 2026-12-02 晚上的步骤：按类别 Accuracy + Alpha、56 个 E1 表

目标：给 Jonas 补发
- `Klassen_Alpha_R3.xlsx` 和 `Bootstrap_Werte_Klassen_R3.xlsx`（昨晚邮件里说今天发）
- `E1_ohne_Review_R3_Bilder.xlsx`（Jonas 今天要的 56 个 E1）
- 邮件正文附上 R3 各类别数量（方便他改图）

---

## 1. 下载脚本和文件

从 GitHub `scripts/17_pdf_metrics/` 下载，放进 `R1_Auswertung\00_Skripte`：
- `evaluate_klassen_alpha.py`（更新版）
- `build_e1_rest_tabelle.py`（新）

Raw 链接（网页打不开时用，打开后 Ctrl+S 另存为 .py）：
- https://raw.githubusercontent.com/XiaguGHW/RepoMA/main/scripts/17_pdf_metrics/evaluate_klassen_alpha.py
- https://raw.githubusercontent.com/XiaguGHW/RepoMA/main/scripts/17_pdf_metrics/build_e1_rest_tabelle.py

把 Jonas 发的 `Finale_Referenz_E1_E2_M - v2.xlsx` 也放进 `00_Skripte`。

## 2. 打开终端，设置 `$ws`

```
conda activate thesis
cd C:\Users\wdu4fe\Downloads\R1_Auswertung\00_Skripte
$ws = "..\06_Stammdaten\Ergebnis_WS1-4_gesamt_16TN_final.xlsx"
```

## 3. 按类别 Accuracy + Krippendorffs Alpha

```
python evaluate_klassen_alpha.py --gt R3.md --zehn "..\03_Wiederholung_10runs" --mensch $ws --blatt "Klassifikation_Übersicht_Gesamt" --out "..\05_Ergebnisse_R3"
```

- 会覆盖昨晚的 `Klassen_Alpha_R3.xlsx` 和 `Bootstrap_Werte_Klassen_R3.xlsx`（同一组抽样）。
- 新结构：总览表“Klassenweise Accuracy”、`KM_Mensch_185/115`、`KM_Pro_185/115` 等（样式和 Wiederhollaeufe 的 KM_ 表一致，多一列 95%-KI，没有 Prec/Rec/F1）、“Krippendorffs Alpha”。
- 人工 Accuracy 按公式 (2)（每个 BG 等权）。
- 终端输出拍照发给 Claude。

## 4. 56 个 E1 的表

```
python build_e1_rest_tabelle.py --gt R3.md --dir "..\01_Prompt_P1-P4" --dir "..\02_Input_P3" --dir "..\03_Wiederholung_10runs" --mensch $ws --review "Finale_Referenz_E1_E2_M - v2.xlsx" --out "..\05_Ergebnisse_R3\E1_ohne_Review_R3.xlsx"
```

期望终端：
```
Ausgewählt: 56 E1-Baugruppen ohne Review; Review: 129 BG; zusammen 185 von 185
```
并且没有 „!“ 提示（有的话拍给 Claude）。

## 5. 给 E1 表加截图

```
python add_screenshots.py --quelle $ws --blatt "R1_Ground_Truth_Abb" --ziel "..\05_Ergebnisse_R3\E1_ohne_Review_R3.xlsx" --out "..\05_Ergebnisse_R3\E1_ohne_Review_R3_Bilder.xlsx"
```

打开 `E1_ohne_Review_R3_Bilder.xlsx`，看图片和 Begründung 是否正常。

## 6. 检查昨晚发的 KM_ 表

打开昨晚发出的 `Wiederhollaeufe_R3.xlsx`，看底部有没有 `KM_` 开头的工作表。被删掉的话，今晚把 `05_Ergebnisse_R3` 里原始的 `Wiederhollaeufe_R3.xlsx` 一起补发（不用重跑）。

## 7. Mensch je BG 回信

还没发的话，用 `messages/Mail_Jonas_Mensch_je_BG_2026-12-02.md` 的德语部分回复 Jonas（可以单独先发）。

## 8. 发邮件

把第 3–5 步的终端截图发给 Claude，核对后起草邮件。

附件：
- `Klassen_Alpha_R3.xlsx`
- `Bootstrap_Werte_Klassen_R3.xlsx`
- `E1_ohne_Review_R3_Bilder.xlsx`

正文附上 R3 各类别数量（改图用）：

| 类别 | R2（图上） | R3 |
|---|---|---|
| LU | 23 | 24 |
| RU | 20 | 19 |
| GR | 22 | 24 |
| MAS | 16 | 16 |
| RO | 23 | 23 |
| CU | 23 | 25 |
| NC | 27 | 27 |
| Ambiguous | 31 | 27 |

R3 多义组合：含 CU（17）：CU+LU 5、CU+RO 5、CU+MAS 3、CU+RU 3、CU+MAS+NC 1；不含 CU（10）：GR+NC 4、RU+GR 2、RU+NC 2、MAS+NC 2。
