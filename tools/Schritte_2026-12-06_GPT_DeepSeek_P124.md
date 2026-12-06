# 2026-12-06：GPT-5.5 和 DeepSeek 的 P1/P2/P4 加进结果表

结果表 `Ergebnisse_unter_R3.xlsx` 里 GPT 5.5 和 Deepseek 的 P1、P2、P4 原来是 „?“（可选，还没跑）。现在单次运行已经跑完（每个模型 × 每个 Prompt：115 BG 一个 Excel、70 BG 一个 Excel，共 12 个文件）。

脚本不用改：`evaluate_r1_ergebnisse.py` 会自动识别并把 „?“ 换成数值（带 95%-KI，用同一组 Bootstrap 抽样）。

## 1. 放文件

把 12 个结果 Excel 放进 `R1_Auswertung\01_Prompt_P1-P4`（可以放在子文件夹里，比如 `01_Prompt_P1-P4\GPT_DeepSeek_P124\`）。

脚本靠文件名（或往上 3 层文件夹名）识别，所以请检查每个文件名：

| 要识别的 | 文件名里要有 | 例子 |
|---|---|---|
| 模型 | `gpt` 或 `deepseek` | `gpt-5.5_…`、`deepseek_…` |
| Prompt | 正好一个 `P1` / `P2` / `P4` | `…_P1_…` |
| 输入（可省略） | `image` / `bild`（GPT）、`text`（DeepSeek） | 不写时自动用 GPT=image、DeepSeek=text |

- 115 BG 和 70 BG 不用在文件名里区分，脚本按 BG 自动分。
- 结果在工作表 `Sheet1`（和其他结果文件一样）。
- 文件名里不要同时出现两个不同的 P（比如 `P1` 和 `P3`），否则认不出 Prompt。

## 2. 重跑结果表

```
conda activate thesis
cd C:\Users\wdu4fe\Downloads\R1_Auswertung\00_Skripte
python evaluate_r1_ergebnisse.py --gt R3.md --prompt "..\01_Prompt_P1-P4" --input "..\02_Input_P3" --zehn "..\03_Wiederholung_10runs" --out "..\05_Ergebnisse_R3"
```

（先关掉 Excel 里打开的 `Ergebnisse_unter_R3.xlsx` 和 `Bootstrap_Werte_Ergebnisse_R3.xlsx`。）

## 3. 检查终端

- 开头 „Prompt: …“ 列表里应出现 `GPT 5.5/P1/image/115×1`、`…/70×1`、`Deepseek/P1/text/115×1` 等（P1、P2、P4 各两份）。
- 如果出现 „Modell nicht erkannt“ 或 „Prompt nicht erkannt“：文件名不符合上表，改名后重跑。
- 最后的 185 BG / 115 BG 表里，GPT 5.5 和 Deepseek 的 P1、P2、P4 不再是 „fehlt“/„?“，而是数值。

把终端截图发给 Claude 核对。

## 4. 会覆盖的文件

- `Ergebnisse_unter_R3.xlsx`：GPT/DeepSeek 的 P1、P2、P4 有了数值，其他格子不变
- `Bootstrap_Werte_Ergebnisse_R3.xlsx`：多了这些新列，原有列的数值完全不变（同一组抽样）

其他文件（Wiederhollaeufe、Mensch、Klassen_Alpha）不受影响，不用重跑。

## 5. 发给 Jonas

附件：`Ergebnisse_unter_R3.xlsx` 和 `Bootstrap_Werte_Ergebnisse_R3.xlsx`。核对后再起草邮件。
