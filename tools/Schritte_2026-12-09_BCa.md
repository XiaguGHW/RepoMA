# 2026-12-09 · BCa-Intervalle（Jonas 12-09）

所有 95%-KI 改成 **BCa**（bias-corrected and accelerated）。用的还是同一组 2000 次抽样（`Bootstrap_Ziehungen_R3.csv` 不变、不重新生成），2000 个 Bootstrap 值也不变。Percentile 区间作为对照继续保留。

## 改了什么

- **BCa 的两个修正量：**
  - z0（偏差修正）：Bootstrap 值里小于点估计的比例。
  - a（加速项）：Jackknife，每次去掉一个 BG 重算同一个统计量。
- **结果表（Wiederhollaeufe、Ergebnisse_unter、Mensch_Accuracy、Klassen_Alpha）：** 列名还是 „95%-KI“，里面现在是 BCa；表下说明已改。
- **`Bootstrap_Werte_…_R3.xlsx`：**
  - 第 4 行：点估计。
  - 第 5–6 行：BCa 2.5 / 97.5 %。
  - 第 7–8 行：Percentile 2.5 / 97.5 %（灰色，对照）。
  - 第 10 行起：2000 个值（以前从第 8 行起）。
  - 新增 Blatt „Jackknife“：每行 = 去掉的那个 BG，第 4–6 行是点估计、a、z0。差值的 BCa 要用到它。
- **`Wiederhollaeufe_R3.xlsx` 的 Blatt „Werte“：** „KI unten/oben“ = BCa，另加 „Perzentil-KI unten/oben“。
- **`validate_r1.py`：** 用自己的代码独立算 BCa（不调用 `bootstrap_common`），也核对 Percentile。

## 步骤

1. **下载脚本。** 从 `scripts/17_pdf_metrics/` 重新下载以下 6 个文件，覆盖 `00_Skripte` 里的旧文件：
   - `bootstrap_common.py`
   - `evaluate_r1.py`
   - `validate_r1.py`
   - `evaluate_r1_ergebnisse.py`
   - `evaluate_mensch.py`
   - `evaluate_klassen_alpha.py`
2. **备份旧结果。** 把 `05_Ergebnisse_R3` 里的旧结果挪到子文件夹 `_alt_Perzentil`（以免 Excel 打开时被占用）：
   - `Bootstrap_Werte_*.xlsx`
   - `Wiederhollaeufe_R3.xlsx`
   - `Ergebnisse_unter_R3.xlsx`
   - `Mensch_Accuracy_R3.xlsx`
   - `Klassen_Alpha_R3.xlsx`

   **`Bootstrap_Ziehungen_R3.csv` 不要动。**
3. **在 `00_Skripte` 里依次运行：**

```
$ws = "..\06_Stammdaten\Ergebnis_WS1-4_gesamt_16TN_final.xlsx"
python evaluate_r1.py --dir "..\03_Wiederholung_10runs" --gt R3.md --out "..\05_Ergebnisse_R3"
python validate_r1.py --zehn "..\03_Wiederholung_10runs" --gt R3.md --werte "..\05_Ergebnisse_R3\Wiederhollaeufe_R3.xlsx"
python evaluate_r1_ergebnisse.py --gt R3.md --prompt "..\01_Prompt_P1-P4" --input "..\02_Input_P3" --zehn "..\03_Wiederholung_10runs" --out "..\05_Ergebnisse_R3"
python evaluate_mensch.py --gt R3.md --mensch $ws --blatt "Klassifikation_Übersicht_Gesamt" --out "..\05_Ergebnisse_R3"
python evaluate_klassen_alpha.py --gt R3.md --zehn "..\03_Wiederholung_10runs" --mensch $ws --blatt "Klassifikation_Übersicht_Gesamt" --out "..\05_Ergebnisse_R3"
```

## 检查

- 第一条命令开头应显示 „Bootstrap-Ziehungen gelesen“，**不能**是 „erzeugt“。
- validate 最后应显示 „OK – alle Werte unabhängig bestätigt“。现在核对的值更多（BCa + Percentile），所以数量比 210 多。
- 点估计（Accuracy）应和以前完全一样，只有区间变了。
- 接近 100 % 的值，BCa 的下限通常比 Percentile 低一些，这是正常的修正方向。
- 全部 Bootstrap 值都是 100 % 的格子（例如人工 E1），BCa 区间 = [100; 100]。

## 发给 Jonas

邮件：`messages/Mail_Jonas_BCa_2026-12-09.md`。附件（压缩成一个 ZIP）：

- `Wiederhollaeufe_R3.xlsx`
- `Ergebnisse_unter_R3.xlsx`
- `Mensch_Accuracy_R3.xlsx`
- `Klassen_Alpha_R3.xlsx`
- `Bootstrap_Werte_Wiederhollaeufe_R3.xlsx`
- `Bootstrap_Werte_Ergebnisse_R3.xlsx`
- `Bootstrap_Werte_Mensch_R3.xlsx`
- `Bootstrap_Werte_Klassen_R3.xlsx`

`Bootstrap_Ziehungen_R3` 没变，不用再发。

## 补充（12-09 晚）：Paper 里的区间和显著性检查

下载 `scripts/17_pdf_metrics/diff_mensch_llm.py`，在 `00_Skripte` 里运行（只读取已有的 Bootstrap 文件，不重新计算 Accuracy）：

```
python diff_mensch_llm.py --dir "..\05_Ergebnisse_R3" --gt-name R3 --scope 185
```

终端输出三部分，另存为 `05_Ergebnisse_R3\Differenzen_Mensch_LLM_R3.xlsx`：
1. 各自的区间（人工 je BG + 5 个模型 × alle/eindeutig/mehrdeutig）：BCa 和 Percentile。对应 Paper 里人工的 (86.7; 91.9) 等，以及 Figure 4。
2. LLM − 人工 je BG 的差值区间（BCa 和 Percentile）及是否显著。对应 Figure 5 和“6 个显著更好、Haiku 在 mehrdeutig 上显著更差、8 个不显著”。若某行 BCa 和 Percentile 的显著性不同，会标 „<- Signifikanz unterschiedlich!“。
3. Pro 和其他模型的区间是否重叠（Paper：Pro 和 Haiku、DeepSeek 不重叠）。
