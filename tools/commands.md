# 常用命令（复制用）

最新的放最上面。在公司电脑上打开 GitHub 这个页面，点代码块右上角的复制按钮即可。

---

## 29.12.2026 – 图 E.1 重画（新样式）
先从 GitHub 下载新版 `scripts/19_annotation_time/boxplot_annotationszeit.py`，覆盖旧版。在脚本所在的文件夹打开终端：
```powershell
conda activate thesis
```
找 Excel 的文件名：
```powershell
dir "..\06_Stammdaten\*.xlsx"
```
画图（把 `<用时表>` 换成文件名；数据不在第一个工作表时，后面加 `--blatt "工作表名"`）：
```powershell
python boxplot_annotationszeit.py --datei "..\06_Stammdaten\<用时表>.xlsx" --engineers E2:E171 --students K2:K685
```
核对平均值：Engineers 约 31 秒，Students 约 42 秒。图 `Boxplot_Annotationszeit.png` 在 Excel 旁边。

## 29.12.2026 – Gemini-Prompt：在 Vajna 2018 里找第 10、11 条的出处

上传 Vajna 2018 的 PDF（只上传这本书），然后粘贴：

```text
Du hilfst mir, Belegstellen in dem hochgeladenen Fachbuch (Vajna et al. 2018, CAx für Ingenieure) zu finden. Verwende NUR dieses Buch, kein eigenes Wissen.

Suche Textstellen zu diesen Fragen:
1. Was ist technische Dokumentation bzw. welche technischen Unterlagen beschreiben ein Produkt (z. B. technische Zeichnung, Stückliste, Berechnung, Arbeitsplan)?
2. Wie wird die Stückliste definiert, und welche Informationen enthält sie?
3. Welche Informationen enthält eine technische Zeichnung?
4. Was ist ein Produktmodell bzw. ein CAD-Modell, und welche Informationen enthält es (Geometrie, Toleranzen, Werkstoff, Struktur)?
5. Sagt das Buch, dass CAD-Modelle vor allem Geometrie beschreiben und die Funktion oder Konstruktionsabsicht nicht oder nur teilweise enthalten?
6. Wie verwaltet PDM diese Dokumente?

Gib für jede Frage höchstens 3 Stellen an, die beste zuerst, als Tabelle:
| Frage | wörtliches Zitat (1-3 Sätze, unverändert, Deutsch) | gedruckte Seitenzahl im Buch | Seite in der PDF-Datei | Kapitel (Nummer und Titel) |

Regeln:
- Zitate exakt aus dem Buch übernehmen, nichts zusammenfassen oder umformulieren.
- Definitionen haben Vorrang vor bloßen Erwähnungen.
- Wenn es zu einer Frage keine passende Stelle gibt, schreibe "nicht gefunden". Nichts erfinden.
```

之后：在 PDF 里用 Ctrl+F 搜每条引文的几个词，确认原话和印刷页码都对，再把核对过的页拍下来。

## 28.12.2026 – 9 个偶发错误 BG：具体是哪一次运行
在 GitHub 打开 `scripts/17_pdf_metrics/sporadische_fehler.py` → Download raw file，放到 `00_Skripte`（和 `fehler_ursachen_r3.py` 同一个文件夹；其他辅助文件 18.12. 已经在那里）。
```powershell
conda activate thesis
cd C:\Users\wdu4fe\Downloads\R1_Auswertung\00_Skripte
python sporadische_fehler.py --gt R3.md --input "..\02_Input_P3" --zehn "..\03_Wiederholung_10runs" --out "..\05_Ergebnisse_R3\Sporadische_Fehler_R3.xlsx"
```
- 终端：每个错误一条（BG、模型、输入方式、文件名 = 哪一次运行、参考标准 → 预测）；最后一行应为 “10 falsche Läufe, 9 von 9 BG”
- Excel：同样的内容，加上完整理由

## 25.12.2026 – 纯名称基线（Name-only，P3，每个模型一次，185 BG）
**1) 分类**：在 GitHub 打开 `scripts/18_name_only/run_name_only_p3.py` → Download raw file，放到 `Experimente\Task3_Prompt_Development`（`run_prompt_development_with_text_only.py`、`llm_connector_with_prompt_caching.py` 和 `prompts` 所在的文件夹）。
- 提问的措辞和文本实验一样，只去掉资料全文那一段；P3 默认读 `prompts\P3_original.txt`
- 只读编号和德 / 英文名称，不读 Ground Truth；自动跳过 14 个 prompt_engineering=yes

a) 只检查（每个模型一条很短的测试请求），应显示 “zusammen 185 BG”，六个模型都是 ok：
```powershell
cd C:\Users\wdu4fe\Documents\Python_Projects\Experimente\Task3_Prompt_Development
python run_name_only_p3.py --input "input\classification_experiment_dataset_v2.xlsx" --input "C:\Users\wdu4fe\Downloads\70BG_Experimente\input\Experiment_Dataset_70BG.xlsx" --check
```
b) 试跑 5 个 BG（结果放在单独的文件夹）：
```powershell
python run_name_only_p3.py --input "input\classification_experiment_dataset_v2.xlsx" --input "C:\Users\wdu4fe\Downloads\70BG_Experimente\input\Experiment_Dataset_70BG.xlsx" --models gemini-pro --max-bgs 5 --output-dir "C:\Users\wdu4fe\Downloads\R1_Auswertung\07_Name_only_Test"
```
c) 全部运行：
```powershell
python run_name_only_p3.py --input "input\classification_experiment_dataset_v2.xlsx" --input "C:\Users\wdu4fe\Downloads\70BG_Experimente\input\Experiment_Dataset_70BG.xlsx" --models all --output-dir "C:\Users\wdu4fe\Downloads\R1_Auswertung\07_Name_only"
```
- 找不到输入表：改成实际路径；找不到 P3：加 `--prompt-file "<P3 文件路径>"`
- 模型 ID 和正式运行不同：`--models gpt --model-id <ID>`（一次一个模型）

**2) 评估**（先从 GitHub 下载 `scripts/17_pdf_metrics/evaluate_name_only.py`，25.12. 17:50 后的新版，覆盖 00_Skripte 里的旧版；终端要先 `conda activate thesis`。在 00_Skripte，和其他评估用同一组 Bootstrap 抽样）：
```powershell
python evaluate_name_only.py --gt R3.md --names "..\07_Name_only" --native "..\01_Prompt_P1-P4" --native "..\02_Input_P3" --draws-dir "..\05_Ergebnisse_R3"
```
终端：每个模型 名称-only / P3 原生输入 的准确率（全部 / 单义 / 多义，BCa），差值 + p + Holm；另有按名称分组的准确率。Excel 新增工作表 Je BG、Je Benennung、Je Gruppe。拍终端即可。

## 25.12.2026 – 标注用时箱线图（Engineers / Students）
1. 在 GitHub 打开 `scripts/19_annotation_time/boxplot_annotationszeit.py`，点 “Download raw file”，和用时 Excel 放在同一个文件夹（仓库是私有的，`Invoke-WebRequest` 下载不了）。
2. 在这个文件夹打开终端，按实际情况改文件名、工作表名和单元格范围（只选用时，不选表头）：
```powershell
python boxplot_annotationszeit.py --datei "..\06_Stammdaten\<用时表>.xlsx" --engineers E2:E171 --students K2:K685
```
- 样式：默认柱状分布图；加 `--art balken` 画加宽的长条
- 一组分成几段：`--engineers A2:A100,D2:D50`
- 纯数字默认是秒；分钟加 `--einheit min`，Excel 的天数小数（如 0.00032）加 `--einheit tag`
- 极端值把图压扁时加 `--max 200`（只影响显示，平均值和中位数不变）
3. 图 `Boxplot_Annotationszeit.png` 存在 Excel 旁边。把终端里的数字拍下来：平均值应约为 31 / 42 秒。

## 2026-12-09 · ★ BCa-Intervalle（Jonas 12-09）

步骤和检查见 `tools/Schritte_2026-12-09_BCa.md`（6 个脚本重新下载，第 1、2、3、5 步重跑，`Bootstrap_Ziehungen_R3.csv` 不动）。

## 2026-12-02 · E1-Baugruppen ohne Review als Excel（Jonas 12-02）

下载 `scripts/17_pdf_metrics/build_e1_rest_tabelle.py` 放进 00_Skripte。把 Jonas 发的 `Finale_Referenz_E1_E2_M - v2.xlsx` 也放进 00_Skripte（用来核对：Review + 这张表 = 185）。

```
$ws = "..\06_Stammdaten\Ergebnis_WS1-4_gesamt_16TN_final.xlsx"
python build_e1_rest_tabelle.py --gt R3.md --dir "..\01_Prompt_P1-P4" --dir "..\02_Input_P3" --dir "..\03_Wiederholung_10runs" --mensch $ws --review "Finale_Referenz_E1_E2_M - v2.xlsx" --out "..\05_Ergebnisse_R3\E1_ohne_Review_R3.xlsx"
python add_screenshots.py --quelle $ws --blatt "R1_Ground_Truth_Abb" --ziel "..\05_Ergebnisse_R3\E1_ohne_Review_R3.xlsx" --out "..\05_Ergebnisse_R3\E1_ohne_Review_R3_Bilder.xlsx"
```

期望终端：„Ausgewählt: 56 E1-Baugruppen ohne Review; Review: 129 BG; zusammen 185 von 185“，并且没有 „!“ 提示（有的话发我看）。发给 Jonas 的是 `E1_ohne_Review_R3_Bilder.xlsx`。

## 2026-12-01 · ★ R3（最终参考，Jonas/Duanni/David）：全部 Accuracy 和 Bootstrap 区间重算

R3 = R2 + 两个最终 Review 表（Finale_Referenz_M / Finale_Referenz_E1E2）的 „Referenz final“。共改了 18 个 BG（185 个里 16 个），见 `thesis/R3_Aenderungen_gegenueber_R2.md`。185 BG：E1 105 / E2 53 / M 27。

准备（`R1_Auswertung\00_Skripte`）：
- 从 GitHub 下载 `thesis/R3.md` 放进 00_Skripte
- 从 `scripts/17_pdf_metrics/` 下载（12-01 晚更新）：`bootstrap_common.py`（新）、`evaluate_mensch.py`（新）、`evaluate_r1.py`、`evaluate_r1_ergebnisse.py`、`validate_r1.py`
- 新建文件夹 `05_Ergebnisse_R3`；所有命令的输出都放这个文件夹

**Bootstrap（Jonas 12-01 要求）：** 所有区间用同一组 2000 次抽样（第 b 次抽样在所有计算里是同一批 BG）。第一个运行的脚本生成 `05_Ergebnisse_R3\Bootstrap_Ziehungen_R3.csv`，其余脚本读取它（固定 Seed 42，重新生成也完全相同）。每个脚本另存全部 2000 个 Accuracy 值：`Bootstrap_Werte_Wiederhollaeufe_R3.xlsx`、`Bootstrap_Werte_Ergebnisse_R3.xlsx`、`Bootstrap_Werte_Mensch_R3.xlsx`（行 = 抽样，列 = 模型/人 | 185/115 | 子集）。差值区间：两列逐行相减，取 2.5 % 和 97.5 % 分位数。

**1. 重复运行（主结果）+ 独立验证：**

```
python evaluate_r1.py --dir "..\03_Wiederholung_10runs" --gt R3.md --out "..\05_Ergebnisse_R3"
python validate_r1.py --zehn "..\03_Wiederholung_10runs" --gt R3.md --werte "..\05_Ergebnisse_R3\Wiederhollaeufe_R3.xlsx"
```

期望最后：„OK – alle Werte unabhängig bestätigt“（现在 KI 也用同一组抽样精确核对，不再是容差范围）。

**2. 结果总表（P1–P4、pdf/Bild/text、eindeutig/mehrdeutig/Gesamt）+ 图：**

```
python evaluate_r1_ergebnisse.py --gt R3.md --prompt "..\01_Prompt_P1-P4" --input "..\02_Input_P3" --zehn "..\03_Wiederholung_10runs" --out "..\05_Ergebnisse_R3"
python plot_wiederholung_r1.py --dir "..\03_Wiederholung_10runs" --gt R3.md --out "..\05_Ergebnisse_R3\Diagramme"
```

**3. 人工标注（Workshop）的 Accuracy + Bootstrap 区间（新）：**

```
$ws = "..\06_Stammdaten\Ergebnis_WS1-4_gesamt_16TN_final.xlsx"
python evaluate_mensch.py --gt R3.md --mensch $ws --blatt "Klassifikation_Übersicht_Gesamt" --out "..\05_Ergebnisse_R3"
```

输出 `Mensch_Accuracy_R3.xlsx`：185 / 115 BG，alle / eindeutig / mehrdeutig / E1 / E2 / M；Accuracy（每次分类等权）和 Accuracy je BG（每个 BG 等权），都带 95%-Bootstrap-KI（按 BG 抽样，B = 2000，Seed 42，和 LLM 一样）。终端会列出没识别的类名、重复分类、没有人工分类的 BG。

**4. 按 Teilmengen（可选，和 R1 时一样）：**

```
python eval_input_regime_r1.py --input "..\02_Input_P3" --gt R3.md --out "..\05_Ergebnisse_R3\Input_P3_Teilmengen_R3.xlsx"
python eval_prompt_p3_regime_r1.py --prompt "..\01_Prompt_P1-P4" --gt R3.md --out "..\05_Ergebnisse_R3\Prompt_P3_Teilmengen_R3.xlsx"
python detail_bg_r1.py --dir "..\03_Wiederholung_10runs" --gt R3.md --out "..\05_Ergebnisse_R3\Detail_BG_R3.xlsx"
```

**5. 按类别的 Accuracy + Krippendorffs Alpha（Jonas 12-01 晚）：**

下载新脚本 `evaluate_klassen_alpha.py`，并重新下载 `bootstrap_common.py`（小改动）。

```
python evaluate_klassen_alpha.py --gt R3.md --zehn "..\03_Wiederholung_10runs" --mensch $ws --blatt "Klassifikation_Übersicht_Gesamt" --out "..\05_Ergebnisse_R3"
```

输出 `Klassen_Alpha_R3.xlsx`（12-02 更新）：
- 第一张表“Klassenweise Accuracy”：总览，每行一个来源（人工 / 各模型）× 185/115，每个类别的 Accuracy 和 95%-KI（只算单义 BG）。
- `KM_Mensch_185/115`、`KM_Pro_185/115` 等：混淆矩阵，样式和 Wiederhollaeufe 里的 KM_ 表一致（多义 BG 列在下面），多了一列 95%-KI，没有 Prec/Rec/F1。人工的 Accuracy 按公式 (2)（每个 BG 等权）。只要 Gemini Pro 就加 `--klassen-modell Pro`。
- 第二张表：Krippendorffs Alpha（nominal）和每个类别的 Alpha（该类 vs 其余），只算单义 BG；人工的编码者是各位 TN，LLM 的编码者是 10 次运行。
- 另存 `Bootstrap_Werte_Klassen_R3.xlsx`（每个类别的 2000 个值，抽样组和前面相同）。

**6. Bootstrap 文件排版（12-01 22:50，不重新计算，数值不变）：**

下载 `format_bootstrap_dateien.py` 和新的 `bootstrap_common.py`，然后：

```
python format_bootstrap_dateien.py --dir "..\05_Ergebnisse_R3"
```

- `Bootstrap_Werte_…_R3.xlsx`：表头拆成三行（Quelle / Datensatz / Teilmenge），点估计和 KI 高亮，百分比格式，冻结表头，不同来源之间有分隔线；每个文件末尾会核对“Werte gleich”。
- 另生成 `Bootstrap_Ziehungen_R3.xlsx`（真正分列，标出主数据集/补充部分）；CSV 保留给脚本读取。发给 Jonas 时用 xlsx。
- 以后新跑的脚本直接输出这种格式。

发给 Jonas：`Wiederhollaeufe_R3.xlsx`（不带 KM_ 表）、`Ergebnisse_unter_R3.xlsx`、`Mensch_Accuracy_R3.xlsx`、`Diagramme\Diagramme_Wiederholung_R3.xlsx`，以及 `Klassen_Alpha_R3.xlsx`、`Bootstrap_Ziehungen_R3.xlsx` 和四个 `Bootstrap_Werte_…_R3.xlsx`。

（R3.md 由 `make_gt_final.py --basis R2.md --review Finale_Referenz_M.xlsx --review Finale_Referenz_E1E2.xlsx --out thesis` 生成，已在 repo 里，公司电脑上不用再跑。）

## 2026-11-16 · Anaconda 被移除后，直接用 thesis 环境

在 VS Code 的 PowerShell 终端里"手动激活" thesis（之后直接输入 `python` 即可，只对当前终端有效）：

```
$t="C:\Users\wdu4fe\.conda\envs\thesis"; $env:Path="$t;$t\Scripts;$t\Library\bin;"+$env:Path; function prompt {"(thesis) PS $PWD> "}
```

测试 thesis 环境是否还能用（cmd 或 PowerShell）：

```
C:\Users\wdu4fe\.conda\envs\thesis\python.exe -c "import pandas; print(pandas.__version__)"
```

用 thesis 环境运行脚本（把 `脚本.py` 换成实际文件名）：

```
C:\Users\wdu4fe\.conda\envs\thesis\python.exe 脚本.py
```

VS Code：Select Python Interpreter → Enter interpreter path → 粘贴：

```
C:\Users\wdu4fe\.conda\envs\thesis\python.exe
```

给 thesis 环境装包（不需要 conda）：

```
C:\Users\wdu4fe\.conda\envs\thesis\python.exe -m pip install 包名
```

检查 Anaconda 安装目录是否还在：

```
dir "C:\Program Files\Anaconda3"
```

（诊断脚本见 `tools/env_check/`）

## 2026-11-23 · R1-Auswertung: Vollständigkeit prüfen und Nachlauf-Tabellen erzeugen

在 `R1_Auswertung\00_Skripte` 里运行。`<…>` 换成真实路径。

**115BG：**

```
python find_incomplete_runs.py `
  --root "..\01_Prompt_P1-P4\115BG" --root "..\02_Input_P3\115BG" --root "..\03_Wiederholung_10runs\115BG" `
  --reference "<完整的 115 文件>" `
  --input-dataset "<classification_experiment_dataset_v2.xlsx>" --pro-modell `
  --rerun-out "..\04_Nachlauf\115BG"
```

**70BG：**

```
python find_incomplete_runs.py `
  --root "..\01_Prompt_P1-P4\70BG" --root "..\02_Input_P3\70BG" --root "..\03_Wiederholung_10runs\70BG" `
  --reference "<完整的 70 文件>" `
  --input-dataset "<classification_experiment_dataset_v2.xlsx>" --pro-modell `
  --rerun-out "..\04_Nachlauf\70BG"
```

只检查、不生成补跑表：去掉 `--input-dataset …`、`--pro-modell` 和 `--rerun-out …` 这几行。

## 2026-11-23 · R1-Auswertung: Nachlauf zusammenführen (Merge)

在 `R1_Auswertung\00_Skripte` 里运行。补跑结果先改名为 `nachlauf_<原文件名>`，放进缺失文件所在的模型文件夹（不要放子文件夹）。

**1. 预演（不写入，只显示分配）：**

```
python merge_nachlauf.py --dry-run "<模型文件夹>" --referenz "<完整的 115 或 70 文件>"
```

例：

```
python merge_nachlauf.py --dry-run "..\01_Prompt_P1-P4\115BG\Gemini_Flash" --referenz "<完整的 115 文件>"
```

检查：每行 “ergänzt: … ← nachlauf_…” 的 P 编号/输入形式对得上；没有 “ABBRUCH”、“NICHT gefüllt”、“bitte prüfen”。

**2. 正式合并（去掉 --dry-run）：**

```
python merge_nachlauf.py "<模型文件夹>" --referenz "<完整的 115 或 70 文件>"
```

原文件和 nachlauf_ 文件会移到 `_backup_vor_merge`（第二次合并：`_backup_vor_merge_2` …），里面有 `merge_protokoll.xlsx`。

**3. 合并后复查（只检查，不生成补跑表）：**

```
python find_incomplete_runs.py `
  --root "..\01_Prompt_P1-P4\115BG" --root "..\02_Input_P3\115BG" --root "..\03_Wiederholung_10runs\115BG" `
  --reference "<完整的 115 文件>"
```

70BG 同理（把 115BG 换成 70BG，参考文件换成完整的 70 文件）。目标：`Alle Dateien vollständig.`

注意：合并前在 Excel 里关闭这些文件。

## 2026-11-23 · R1-Auswertung: alle Merges 115BG (6 Zielordner)

在 `R1_Auswertung\00_Skripte` 里运行。一个文件夹一条命令，文件夹里的多个配置（P1–P4、pdf/image/text）会自动分开配对。

先设参考文件：

```
$ref = "..\02_Input_P3\115BG\Gemini_Pro\prompt_development_P3_gemini-2.5-pro_text_only_2026-09-23_12-31-24.xlsx"
```

**预演：**

```
python merge_nachlauf.py --dry-run "..\01_Prompt_P1-P4\115BG\Claude_Opus"  --referenz $ref
python merge_nachlauf.py --dry-run "..\01_Prompt_P1-P4\115BG\Claude_Haiku" --referenz $ref
python merge_nachlauf.py --dry-run "..\01_Prompt_P1-P4\115BG\Gemini_Flash" --referenz $ref
python merge_nachlauf.py --dry-run "..\01_Prompt_P1-P4\115BG\Gemini_Pro"   --referenz $ref
python merge_nachlauf.py --dry-run "..\02_Input_P3\115BG\Gemini_Flash"     --referenz $ref
python merge_nachlauf.py --dry-run "..\02_Input_P3\115BG\Gemini_Pro"       --referenz $ref
```

**正式合并：**

```
python merge_nachlauf.py "..\01_Prompt_P1-P4\115BG\Claude_Opus"  --referenz $ref
python merge_nachlauf.py "..\01_Prompt_P1-P4\115BG\Claude_Haiku" --referenz $ref
python merge_nachlauf.py "..\01_Prompt_P1-P4\115BG\Gemini_Flash" --referenz $ref
python merge_nachlauf.py "..\01_Prompt_P1-P4\115BG\Gemini_Pro"   --referenz $ref
python merge_nachlauf.py "..\02_Input_P3\115BG\Gemini_Flash"     --referenz $ref
python merge_nachlauf.py "..\02_Input_P3\115BG\Gemini_Pro"       --referenz $ref
```

**复查：**

```
python find_incomplete_runs.py --root "..\01_Prompt_P1-P4\115BG" --root "..\02_Input_P3\115BG" --root "..\03_Wiederholung_10runs\115BG" --reference $ref
```

注意（P3 = pdf 是同一次运行）：
- Gemini Pro DN9616：补跑一次，结果复制到 `01\115BG\Gemini_Pro\` 和 `02\115BG\Gemini_Pro\` 各一份。
- Flash P3 / Haiku P3：不补跑，用 `02\115BG\<模型>\` 里已完整的 `…_pdf_only_…` 文件替换 `01\115BG\<模型>\` 里的 P3 文件（旧文件移走，不要两个 P3 同时在文件夹里）。
- `$ref` 只在当前 PowerShell 窗口有效，新开窗口要重新设置。

## 2026-11-23 · R1-Auswertung: 70BG prüfen

在 `R1_Auswertung\00_Skripte` 里运行。

```
$ref70 = "..\02_Input_P3\70BG\Gemini_Pro\pdf_only_70BG_P3_gemini-2.5-pro_caching_2026-10-19_20-24-45.xlsx"
Test-Path $ref70
python find_incomplete_runs.py --root "..\01_Prompt_P1-P4\70BG" --root "..\02_Input_P3\70BG" --root "..\03_Wiederholung_10runs\70BG" --reference $ref70
```

`Test-Path` 应为 True；输出里 “Referenz” 应为 70 BG；目标：`Alle Dateien vollständig.`

有缺失时生成补跑表：

```
python find_incomplete_runs.py --root "..\01_Prompt_P1-P4\70BG" --root "..\02_Input_P3\70BG" --root "..\03_Wiederholung_10runs\70BG" --reference $ref70 `
  --input-dataset "<classification_experiment_dataset_v2.xlsx>" --pro-modell --rerun-out "..\04_Nachlauf\70BG"
```

合并：同 115BG（`merge_nachlauf.py "<模型文件夹>" --referenz $ref70`，先 `--dry-run`）。

## 2026-11-23 · R1-Auswertung: Kennzahlen berechnen

```
python evaluate_r1.py --dir "..\03_Wiederholung_10runs" --gt R1.md --out "..\05_Ergebnisse_R1"
python validate_r1.py --zehn "..\03_Wiederholung_10runs" --gt R1.md --werte "..\05_Ergebnisse_R1\Wiederhollaeufe_R1.xlsx"
python evaluate_r1_ergebnisse.py --gt R1.md --prompt "..\01_Prompt_P1-P4" --input "..\02_Input_P3" --zehn "..\03_Wiederholung_10runs" --out "..\05_Ergebnisse_R1"
```

检查：每个模型 “10 Läufe 115 BG, 10 Läufe 70 BG”；validate 最后一行 “OK – alle Werte unabhängig bestätigt.”；ergebnisse 没有 “Einzelläufe gefunden”。

## 2026-11-23 · R1-Auswertung: alle Merges 70BG (4 Zielordner)

在 `R1_Auswertung\00_Skripte` 里运行。补跑结果改名 `nachlauf_<原文件名>`，放进对应文件夹（Pro、GPT 各需 2 个补跑结果）。

```
$ref70 = "..\02_Input_P3\70BG\Gemini_Pro\pdf_only_70BG_P3_gemini-2.5-pro_caching_2026-10-19_20-24-45.xlsx"
Test-Path $ref70
```

**预演：**

```
python merge_nachlauf.py --dry-run "..\01_Prompt_P1-P4\70BG\Claude_Haiku"                         --referenz $ref70
python merge_nachlauf.py --dry-run "..\03_Wiederholung_10runs\70BG\claude_haiku_pdf_P3_10_runs"    --referenz $ref70
python merge_nachlauf.py --dry-run "..\03_Wiederholung_10runs\70BG\gemini-2.5-pro_pdf_P3_10_runs"  --referenz $ref70
python merge_nachlauf.py --dry-run "..\03_Wiederholung_10runs\70BG\gpt-5.5_image_P3_10_runs"       --referenz $ref70
```

**正式合并：**

```
python merge_nachlauf.py "..\01_Prompt_P1-P4\70BG\Claude_Haiku"                         --referenz $ref70
python merge_nachlauf.py "..\03_Wiederholung_10runs\70BG\claude_haiku_pdf_P3_10_runs"    --referenz $ref70
python merge_nachlauf.py "..\03_Wiederholung_10runs\70BG\gemini-2.5-pro_pdf_P3_10_runs"  --referenz $ref70
python merge_nachlauf.py "..\03_Wiederholung_10runs\70BG\gpt-5.5_image_P3_10_runs"       --referenz $ref70
```

**复查：**

```
python find_incomplete_runs.py --root "..\01_Prompt_P1-P4\70BG" --root "..\02_Input_P3\70BG" --root "..\03_Wiederholung_10runs\70BG" --reference $ref70
```

目标：`Alle Dateien vollständig.`（Pro 第 2 个补跑结果里的 MB8153 用不上，会被忽略，正常。）

## 2026-11-23 · R1-Auswertung: Diagramme Wiederholungsläufe

```
python plot_wiederholung_r1.py --dir "..\03_Wiederholung_10runs" --gt R1.md --out "..\05_Ergebnisse_R1\Diagramme"
```

Ausgabe: `Diagramme_Wiederholung_R1.xlsx` (alle Diagramme, Blätter 185 BG / 115 BG / Werte je Lauf) – zum Versenden; dazu die einzelnen PNGs und `Accuracy_je_Lauf_R1.xlsx`.

## 2026-11-23 · R1: Einzelnachweis je Baugruppe

```
python detail_bg_r1.py --dir "..\03_Wiederholung_10runs" --gt R1.md --out "..\05_Ergebnisse_R1\Detail_BG_R1.xlsx"
```

## 2026-11-23 · R1: Input-Vergleich (02_Input_P3) nach Teilmengen

```
python eval_input_regime_r1.py --input "..\02_Input_P3" --gt R1.md --nur pdf --out "..\05_Ergebnisse_R1\Input_P3_pdf_Teilmengen_R1.xlsx"
python eval_input_regime_r1.py --input "..\02_Input_P3" --gt R1.md --out "..\05_Ergebnisse_R1\Input_P3_Teilmengen_R1.xlsx"
```

Allowed und Strict Accuracy für alle / eindeutig / mehrdeutig / E1 / E2 / M (R1-Register), 115 und 185 BG, Einzelläufe.

## 2026-11-23 · R1: Prompt-Vergleich P3 (01_Prompt_P1-P4) nach Teilmengen

```
python eval_prompt_p3_regime_r1.py --prompt "..\01_Prompt_P1-P4" --gt R1.md --out "..\05_Ergebnisse_R1\Prompt_P3_Teilmengen_R1.xlsx"
```

Andere Prompts: `--p P1` (bzw. P2, P4), z. B.
```
python eval_prompt_p3_regime_r1.py --prompt "..\01_Prompt_P1-P4" --gt R1.md --p P1 --out "..\05_Ergebnisse_R1\Prompt_P1_Teilmengen_R1.xlsx"
```

Einzelnachweis für einen Prompt/ein Modell aus 01 (z. B. Haiku, P1):
```
python detail_bg_r1.py --dir "..\01_Prompt_P1-P4" --gt R1.md --p P1 --modell Haiku --out "..\05_Ergebnisse_R1\Detail_Haiku_P1.xlsx"
```

## 2026-11-24 · R2-Auswertung (gleiche Ergebnisse wie R1, nur mit R2 als Ground Truth)

在 `R1_Auswertung\00_Skripte` 里运行。先把 `thesis/R2.md` 放进 00_Skripte，并新建文件夹 `05_Ergebnisse_R2`。
GT 名称自动从文件名取（R2.md → R2），输出文件名和表头都会是 R2。

```
python evaluate_r1.py --dir "..\03_Wiederholung_10runs" --gt R2.md --out "..\05_Ergebnisse_R2"
python validate_r1.py --zehn "..\03_Wiederholung_10runs" --gt R2.md --werte "..\05_Ergebnisse_R2\Wiederhollaeufe_R2.xlsx"
python evaluate_r1_ergebnisse.py --gt R2.md --prompt "..\01_Prompt_P1-P4" --input "..\02_Input_P3" --zehn "..\03_Wiederholung_10runs" --out "..\05_Ergebnisse_R2"
python plot_wiederholung_r1.py --dir "..\03_Wiederholung_10runs" --gt R2.md --out "..\05_Ergebnisse_R2\Diagramme"
```

Ausgabe: `Wiederhollaeufe_R2.xlsx`, `Ergebnisse_unter_R2.xlsx`, `Diagramme\Diagramme_Wiederholung_R2.xlsx`.

## 2026-11-24 · Konfusionsmatrizen: Mittel oder Summe über alle Läufe

`evaluate_r1.py` hat die Option `--km`:
- `--km mittel` (Standard): Blätter `KM_…`, Zelle = mittlere Anzahl je Lauf (Dezimalzahlen)
- `--km summe`: Blätter `KMS_…`, Zelle = Gesamtanzahl über alle 10 Läufe (ganze Zahlen, n = BG × Läufe)
- `--km beide`: beide Varianten

```
python evaluate_r1.py --dir "..\03_Wiederholung_10runs" --gt R2.md --out "..\05_Ergebnisse_R2" --km summe
```

Accuracy und Precision/Recall/F1 sind in beiden Varianten gleich; nur die Zellwerte sind ×10.

### Konfusionsmatrizen auswählen (GT, 115/185 BG, Modell)

| Option | Werte | Bedeutung |
|---|---|---|
| `--gt` | `R1.md` / `R2.md` | Ground Truth (Ausgabe heißt dann `…_R1` bzw. `…_R2`) |
| `--km` | `mittel` (Standard) / `summe` / `beide` / `keine` | Mittel je Lauf (`KM_…`), Summe über 10 Läufe (`KMS_…`) |
| `--km-bg` | `beide` (Standard) / `115` / `185` | nur für 115 BG, nur für 185 BG oder beide |
| `--km-modell` | z. B. `Haiku` (mehrfach möglich) | nur diese Modelle; ohne Angabe alle |

Beispiele:
```
python evaluate_r1.py --dir "..\03_Wiederholung_10runs" --gt R2.md --out "..\05_Ergebnisse_R2" --km summe --km-bg 185
python evaluate_r1.py --dir "..\03_Wiederholung_10runs" --gt R1.md --out "..\05_Ergebnisse_R1" --km summe --km-bg 115 --km-modell Haiku --km-modell GPT
python evaluate_r1.py --dir "..\03_Wiederholung_10runs" --gt R2.md --out "..\05_Ergebnisse_R2" --km keine
```

### Konfusionsmatrizen für Einzelläufe (01_Prompt_P1-P4, 02_Input_P3)

Mit `--p` und/oder `--input` wertet `evaluate_r1.py` Einzelläufe aus (je Modell und Datensatz eine Datei, auch Opus).
Ausgabe: `Einzellauf_<P>_<Eingabe>_<GT>.xlsx` (Blatt „Einzellauf“, „Werte“, `KM_…` mit ganzen Zahlen). Die Wiederholungs-Ergebnisse werden nicht überschrieben.

- `--p P1|P2|P3|P4`: nur dieser Prompt (Dateien ohne P-Angabe gelten als P3)
- `--input pdf|image|text|bevorzugt`: nur diese Eingabe (bevorzugt = pdf, GPT-5.5 Bild, DeepSeek text; Dateien ohne Angabe = bevorzugte Eingabe)
- `--km-bg`, `--km-modell` wie oben

Prompt-Vergleich nur mit 01, Input-Vergleich nur mit 02 – sonst gibt es für P3 zwei passende Dateien (Warnung, die letzte nach Dateiname wird genommen):
```
python evaluate_r1.py --dir "..\01_Prompt_P1-P4" --p P1 --gt R2.md --out "..\05_Ergebnisse_R2\KM_Einzellauf"
python evaluate_r1.py --dir "..\01_Prompt_P1-P4" --p P3 --input bevorzugt --gt R2.md --out "..\05_Ergebnisse_R2\KM_Einzellauf"
python evaluate_r1.py --dir "..\02_Input_P3" --input image --gt R2.md --out "..\05_Ergebnisse_R2\KM_Einzellauf"
```

## 2026-11-24 · R2: Schnellstart (nach dem Austausch der Skripte)

```
python evaluate_r1.py --dir "..\03_Wiederholung_10runs" --gt R2.md --out "..\05_Ergebnisse_R2"
python validate_r1.py --zehn "..\03_Wiederholung_10runs" --gt R2.md --werte "..\05_Ergebnisse_R2\Wiederhollaeufe_R2.xlsx"
```

Erwartet am Ende: „OK – alle Werte unabhängig bestätigt“.

Danach Ergebnistabelle und Diagramme:
```
python evaluate_r1_ergebnisse.py --gt R2.md --prompt "..\01_Prompt_P1-P4" --input "..\02_Input_P3" --zehn "..\03_Wiederholung_10runs" --out "..\05_Ergebnisse_R2"
python plot_wiederholung_r1.py --dir "..\03_Wiederholung_10runs" --gt R2.md --out "..\05_Ergebnisse_R2\Diagramme"
```

Zum Versenden: `Wiederhollaeufe_R2.xlsx` (ohne KM_-Blätter), `Ergebnisse_unter_R2.xlsx`, `Diagramme\Diagramme_Wiederholung_R2.xlsx`.

## 2026-11-25 · Liste mehrdeutige Baugruppen (R2) aus LLM-Ergebnissen vorbefüllen

Vorlage `thesis/Mehrdeutige_Baugruppen_R2_Begruendung.xlsx` nach 00_Skripte kopieren, dann:
```
python fill_mehrdeutig_llm.py --dir "..\01_Prompt_P1-P4" --dir "..\02_Input_P3" --dir "..\03_Wiederholung_10runs" --vorlage Mehrdeutige_Baugruppen_R2_Begruendung.xlsx --out "..\05_Ergebnisse_R2\Mehrdeutige_Baugruppen_R2_LLM.xlsx"
```
Füllt „von LLM markiert“ (ja/nein + Kommentar mit Häufigkeit je Modell), Entwürfe für „Grund Label n“ (hellblau) und das Blatt „LLM-Reasoning“.

Vorlage neu erzeugen (z. B. nach Änderung der GT):
```
python make_vorlage_mehrdeutig.py --gt R2.md --out Mehrdeutige_Baugruppen_R2_Begruendung.xlsx
```
„von LLM markiert“ steht jetzt direkt in der Zelle als „ja (n/N)“ / „nein (0/N)“, dazu Spalte „andere Klassen“ (z. B. „GR × 2, RO × 1“); keine Kommentare mehr. Aufschlüsselung je Modell im Blatt „LLM-Häufigkeiten“.

## 2026-11-25 · CAD-Screenshots in die Liste der mehrdeutigen BG übernehmen

Stammdaten-Tabelle (SAP-Nummer, Teamcenter, Benennung, Abbildung) nach `R1_Auswertung\06_Stammdaten\` legen.
Als letzten Schritt (nach `fill_mehrdeutig_llm.py`):
```
python add_screenshots.py --quelle "..\06_Stammdaten\<Tabelle>.xlsx" --ziel "..\05_Ergebnisse_R2\Mehrdeutige_Baugruppen_R2_LLM.xlsx" --out "..\05_Ergebnisse_R2\Mehrdeutige_Baugruppen_R2_LLM_Bilder.xlsx"
```
Optional größere Bilder: `--zeilenhoehe 110` (Zeilenhöhe in pt). Bilder werden mit Seitenverhältnis in die Zelle „Screenshot“ eingepasst und zentriert; erkannt werden normal eingefügte Bilder und „in Zelle platzierte“ Bilder.

## 2026-11-25 · „von Mensch markiert“ aus der Workshop-Auswertung füllen

Blatt „Klassifikation_Übersicht_Gesamt“ als eigene Datei speichern (z. B. `06_Stammdaten\Klassifikation_Uebersicht_Gesamt.xlsx`;
falls die TN-Zellen Formeln auf andere Blätter enthalten: als Werte einfügen). Gezählt werden alle Spalten, deren Überschrift mit „TN“ beginnt.

Reihenfolge: 1. fill_mehrdeutig_llm.py → 2. fill_mehrdeutig_mensch.py → 3. add_screenshots.py
```
python fill_mehrdeutig_mensch.py --mensch "..\06_Stammdaten\Klassifikation_Uebersicht_Gesamt.xlsx" --ziel "..\05_Ergebnisse_R2\Mehrdeutige_Baugruppen_R2_LLM.xlsx" --out "..\05_Ergebnisse_R2\Mehrdeutige_Baugruppen_R2_LLM_Mensch.xlsx"
python add_screenshots.py --quelle "..\06_Stammdaten\<Tabelle mit Abbildung>.xlsx" --ziel "..\05_Ergebnisse_R2\Mehrdeutige_Baugruppen_R2_LLM_Mensch.xlsx" --out "..\05_Ergebnisse_R2\Mehrdeutige_Baugruppen_R2_final.xlsx"
```
Das Skript listet alle Klassennamen der Tabelle mit ihrer Vereinheitlichung auf (bitte kurz prüfen).

Ohne Aufteilen direkt aus der großen Workshop-Datei (Blätter werden automatisch gefunden; optional `--blatt`):
```
$ws = "<Pfad>\Ergebnis_WS1-4_gesamt_16TN_final.xlsx"
python fill_mehrdeutig_mensch.py --mensch $ws --blatt "Klassifikation_Übersicht_Gesamt" --ziel "..\05_Ergebnisse_R2\Mehrdeutige_Baugruppen_R2_LLM.xlsx" --out "..\05_Ergebnisse_R2\Mehrdeutige_Baugruppen_R2_LLM_Mensch.xlsx"
python add_screenshots.py --quelle $ws --blatt "R1_Ground_Truth_Abb" --ziel "..\05_Ergebnisse_R2\Mehrdeutige_Baugruppen_R2_LLM_Mensch.xlsx" --out "..\05_Ergebnisse_R2\Mehrdeutige_Baugruppen_R2_final.xlsx"
```

## 2026-11-25 · Ordner umbenannt
`05_Ergebnisse` → `05_Ergebnisse_R1` (Ergebnisse unter R1); `05_Ergebnisse_R2` bleibt. Alle Befehle oben sind angepasst.

## 2026-11-25 · ★ Liste mehrdeutige BG (R2) – kompletter Ablauf in Reihenfolge

Vorbereitung:
- `00_Skripte`: `make_vorlage_mehrdeutig.py`, `fill_mehrdeutig_llm.py`, `fill_mehrdeutig_mensch.py`, `add_screenshots.py` (aus `scripts/17_pdf_metrics/`), `R2.md`, leere Vorlage `Mehrdeutige_Baugruppen_R2_Begruendung.xlsx` (aus `thesis/`)
- `06_Stammdaten`: Kopie von `Ergebnis_WS1-4_gesamt_16TN_final.xlsx`
- Ausgabedateien vorher in Excel schließen.

In `00_Skripte`:
```
$ws = "..\06_Stammdaten\Ergebnis_WS1-4_gesamt_16TN_final.xlsx"

# 1) LLM-Spalten, Tabelle „Anzahl der LLM-Vorhersagen“ unter der Liste, Blätter LLM-Häufigkeiten / LLM-Reasoning
python fill_mehrdeutig_llm.py --dir "..\01_Prompt_P1-P4" --dir "..\02_Input_P3" --dir "..\03_Wiederholung_10runs" --vorlage Mehrdeutige_Baugruppen_R2_Begruendung.xlsx --out "..\05_Ergebnisse_R2\Mehrdeutige_Baugruppen_R2_LLM.xlsx"

# 2) Mensch-Spalten aus Blatt „Klassifikation_Übersicht_Gesamt“
python fill_mehrdeutig_mensch.py --mensch $ws --blatt "Klassifikation_Übersicht_Gesamt" --ziel "..\05_Ergebnisse_R2\Mehrdeutige_Baugruppen_R2_LLM.xlsx" --out "..\05_Ergebnisse_R2\Mehrdeutige_Baugruppen_R2_LLM_Mensch.xlsx"

# 3) Screenshots aus Blatt „R1_Ground_Truth_Abb“
python add_screenshots.py --quelle $ws --blatt "R1_Ground_Truth_Abb" --ziel "..\05_Ergebnisse_R2\Mehrdeutige_Baugruppen_R2_LLM_Mensch.xlsx" --out "..\05_Ergebnisse_R2\Mehrdeutige_Baugruppen_R2_final.xlsx"
```
Ergebnis: `05_Ergebnisse_R2\Mehrdeutige_Baugruppen_R2_final.xlsx` (danach nur noch „Grund Label n“ ausfüllen).
Prüfen im Terminal: Schritt 1 „unterschiedlich“-Warnungen; Schritt 2 Liste der Klassennamen; Schritt 3 „… in Zellen“ ≈ Anzahl BG.

## 2026-11-27 · Review-Template E2 + E1 mit abweichender LLM-Vorhersage (Format wie Jonas’ „BG-Label Template“)

Jonas’ Template (z. B. `Review_M_Regime_Template.xlsx`) nach 00_Skripte legen; nur dessen Formatierung wird übernommen.
```
$ws = "..\06_Stammdaten\Ergebnis_WS1-4_gesamt_16TN_final.xlsx"
python build_review_template.py --vorlage Review_M_Regime_Template.xlsx --gt R2.md --dir "..\01_Prompt_P1-P4" --dir "..\02_Input_P3" --dir "..\03_Wiederholung_10runs" --mensch $ws --out "..\05_Ergebnisse_R2\Review_E2_E1_Template.xlsx"
python add_screenshots.py --quelle $ws --blatt "R1_Ground_Truth_Abb" --ziel "..\05_Ergebnisse_R2\Review_E2_E1_Template.xlsx" --out "..\05_Ergebnisse_R2\Review_E2_E1_Template_Bilder.xlsx"
```
Eine Zeile je BG × Label (GT-Label + alle von Menschen/LLMs vergebenen Klassen), feste Klassenreihenfolge, Begründung = LLM-Auszug, Hilfsspalten S–AA ausgeblendet.

## 16.12.2026 – Differenzen inkl. LLM-Paare, p-Werte, Holm
```powershell
python diff_mensch_llm.py --dir "..\05_Ergebnisse_R3" --gt-name R3 --scope 185
```
Details: tools/Schritte_2026-12-16_Holm.md

## 18.12.2026 – Baugruppen mit wechselnder Vorhersage (5.5)
Voraussetzung: `05_Ergebnisse_R3\Detail_BG_R3.xlsx` (aus detail_bg_r1.py mit R3.md).
```powershell
python stabilitaet_bg.py --detail "..\05_Ergebnisse_R3\Detail_BG_R3.xlsx" --out "..\05_Ergebnisse_R3\Stabilitaet_BG_R3.xlsx"
```
Konsole: Tabelle je Modell (wechselnd / davon mehrdeutig / davon mit Kombinierte Einheit / teilweise korrekt / in allen Läufen falsch). Blatt „wechselnde BG“: Liste mit Vorhersagen.

## 18.12.2026 – Haiku: Einzellauf P3 (91.9 %) vs. 10 runs (89.1 %) prüfen
Zuerst Zeitstempel in den Dateinamen vergleichen (01_Prompt_P1-P4\…\Haiku: P3-Datei; 03_Wiederholung_10runs\…\Haiku). Dann je BG:
```powershell
python detail_bg_r1.py --dir "..\01_Prompt_P1-P4" --gt R3.md --p P3 --modell Haiku --out "..\05_Ergebnisse_R3\Detail_Haiku_P3_Einzel.xlsx"
python vergleich_einzel_10runs.py --einzel "..\05_Ergebnisse_R3\Detail_Haiku_P3_Einzel.xlsx" --zehn "..\05_Ergebnisse_R3\Detail_BG_R3.xlsx" --modell Haiku --out "..\05_Ergebnisse_R3\Vergleich_Haiku_Einzel_10runs.xlsx"
```
Konsole: Accuracy auf gemeinsamen BG; Liste der BG mit gegensätzlichem Ergebnis (Einzellauf richtig / 10 runs mehrheitlich falsch und umgekehrt).

## 18.12.2026 – Fehleranalyse 5.7 unter R3: fehlerhafte BG + Reasoning + alte Kategorien
Download nach 00_Skripte: `scripts/17_pdf_metrics/fehler_ursachen_r3.py` und `thesis/fehler_ursachen_alt.csv` (alte Kategorien der 58 BG aus error_cause_mapping.md).
```powershell
Invoke-WebRequest "https://raw.githubusercontent.com/XiaguGHW/RepoMA/main/scripts/17_pdf_metrics/fehler_ursachen_r3.py" -OutFile fehler_ursachen_r3.py
Invoke-WebRequest "https://raw.githubusercontent.com/XiaguGHW/RepoMA/main/thesis/fehler_ursachen_alt.csv" -OutFile fehler_ursachen_alt.csv
python fehler_ursachen_r3.py --gt R3.md --input "..\02_Input_P3" --zehn "..\03_Wiederholung_10runs" --alt fehler_ursachen_alt.csv --out "..\05_Ergebnisse_R3\Fehler_Ursachen_R3.xlsx"
```
Konsole: Anzahl fehlerhafter BG (Eingabevergleich / 10 runs / beide / gesamt), wie viele schon eine alte Kategorie haben, welche alten Fehler-BG unter R3 nicht mehr falsch sind.
Excel: `BG_Liste` (Spalte Ursache_neu nur für BG ohne alte Kategorie ausfüllen), `Reasoning` (ein Beispiel je BG × Quelle), `Kategorien`.

## 18.12.2026 – Kosten und Zeit 5.8 (185 BG, fünf Konfigurationen + Opus)
Download nach 00_Skripte: `scripts/15_cost_summary/summarize_costs.py` (neu: Gemini 2.5 Flash; Opus nur PDF-Datei).
Opus-Ordnernamen in 02_Input_P3 ggf. anpassen.
```powershell
Invoke-WebRequest "https://raw.githubusercontent.com/XiaguGHW/RepoMA/main/scripts/15_cost_summary/summarize_costs.py" -OutFile summarize_costs.py
python summarize_costs.py --dir "..\03_Wiederholung_10runs" --dir "..\02_Input_P3\115BG\Claude_Opus" --dir "..\02_Input_P3\70BG\Claude_Opus" --runs "..\03_Wiederholung_10runs\115BG" --out "..\05_Ergebnisse_R3\Kosten_5_8_R3.xlsx"
```
Excel-Blatt `Zusammenfassung` (Input-/Output-Token, Kosten je BG, Kosten 185 BG, Zeit) fotografieren; Preise im Blatt `Preise` prüfen (Flash 0,30 / 2,50 USD je 1 Mio. Token).

## 18.12.2026 – Review-Fragen: Herkunft der Labels (5.2) und Differenzen Prompt/Eingabe (5.3, 5.4)
Download nach 00_Skripte: `scripts/17_pdf_metrics/label_quellen.py` und `scripts/17_pdf_metrics/diff_prompt_input.py`
(brauchen die vorhandenen evaluate_r1.py, fill_mehrdeutig_llm.py, fill_mehrdeutig_mensch.py, bootstrap_common.py, diff_mensch_llm.py).
```powershell
Invoke-WebRequest "https://raw.githubusercontent.com/XiaguGHW/RepoMA/main/scripts/17_pdf_metrics/label_quellen.py" -OutFile label_quellen.py
Invoke-WebRequest "https://raw.githubusercontent.com/XiaguGHW/RepoMA/main/scripts/17_pdf_metrics/diff_prompt_input.py" -OutFile diff_prompt_input.py
$ws = "..\06_Stammdaten\Ergebnis_WS1-4_gesamt_16TN_final.xlsx"
python label_quellen.py --gt R3.md --mensch $ws --blatt "Klassifikation_Übersicht_Gesamt" --dir "..\01_Prompt_P1-P4" --dir "..\02_Input_P3" --dir "..\03_Wiederholung_10runs" --out "..\05_Ergebnisse_R3\Label_Quellen_R3.xlsx"
python diff_prompt_input.py --dir "..\05_Ergebnisse_R3" --gt-name R3 --scope 185
```
label_quellen: Konsole zeigt Kombinationen (Soll 382 / 213 / 169) und je Teilmenge die Tabelle Herkunft (beide / nur Mensch / nur LLM) × zulässig. Weicht die Summe von 382 ab, Hinweise in der Konsole beachten.
diff_prompt_input: braucht `05_Ergebnisse_R3\Bootstrap_Werte_Ergebnisse_R3.xlsx` (aus evaluate_r1_ergebnisse.py). Konsole: P2−P1, P3−P2, P4−P3 und Bild−pdf, text−pdf, text−Bild je Modell mit BCa, p, p_Holm.

## 18.12.2026 – 代理报错时（Proxy Authentication required）
在 VS Code 当前终端运行（只对这个终端窗口有效，新开终端要再运行一次），然后重新下载：
```powershell
[System.Net.WebRequest]::DefaultWebProxy.Credentials = [System.Net.CredentialCache]::DefaultNetworkCredentials
```
检查哪些文件是刚下载的（时间应为刚才）：
```powershell
Get-ChildItem *.py,*.csv,*.md | Sort-Object LastWriteTime | Select-Object Name,LastWriteTime -Last 12
```
检查 summarize_costs.py 是否新版（有输出 = 新版，含 Gemini Flash）：
```powershell
Select-String "gemini-flash" summarize_costs.py
```

## 18.12.2026 – fehler_ursachen_r3 和 summarize_costs 需要的 9 个文件（全部放 00_Skripte）
```powershell
cd C:\Users\wdu4fe\Downloads\R1_Auswertung\00_Skripte
$r = "https://raw.githubusercontent.com/XiaguGHW/RepoMA/main"
# 脚本本身
Invoke-WebRequest "$r/scripts/17_pdf_metrics/fehler_ursachen_r3.py" -OutFile fehler_ursachen_r3.py
Invoke-WebRequest "$r/scripts/15_cost_summary/summarize_costs.py" -OutFile summarize_costs.py
# fehler_ursachen_r3.py 需要的辅助文件（summarize_costs.py 不需要）
Invoke-WebRequest "$r/thesis/fehler_ursachen_alt.csv" -OutFile fehler_ursachen_alt.csv
Invoke-WebRequest "$r/thesis/R3.md" -OutFile R3.md
foreach ($f in "evaluate_r1","evaluate_r1_ergebnisse","evaluate_pdf_results","bootstrap_common") {
  Invoke-WebRequest "$r/scripts/17_pdf_metrics/$f.py" -OutFile "$f.py" }
Invoke-WebRequest "$r/scripts/13_confusion_human_llm/confusion_human_llm.py" -OutFile confusion_human_llm.py
```
label_quellen / diff_prompt_input 另外还需要：fill_mehrdeutig_llm.py、fill_mehrdeutig_mensch.py、diff_mensch_llm.py（都在 scripts/17_pdf_metrics/）。

## 18.12.2026 – 成本表请求数对不上时检查（Kosten_5_8_R3.xlsx）
每个配置、每个文件读到多少次请求（应为每个运行文件 115 或 70 行；Haiku 偏少、Pro/GPT 偏多、Opus 只有 71）：
```powershell
python -c "import pandas as pd; d=pd.read_excel(r'..\05_Ergebnisse_R3\Kosten_5_8_R3.xlsx','Je_Baugruppe'); print(d.groupby(['Konfiguration','Datei']).size().to_string())"
```
查看 115BG 里 Opus 文件夹的实际名字（成本命令里写的是 Claude_Opus）：
```powershell
dir ..\02_Input_P3\115BG
```
另外拍 Excel 的 `Hinweise` 表（哪些文件没有 Token 列）。
简短版（只打印汇总 + 行数不是 115/70 的文件）：
```powershell
python -c "import pandas as pd; d=pd.read_excel(r'..\05_Ergebnisse_R3\Kosten_5_8_R3.xlsx','Je_Baugruppe'); g=d.groupby(['Konfiguration','Datei']).size(); [print(k,'| Zeilen je Datei -> Anzahl Dateien:',s.value_counts().to_dict()) for k,s in g.groupby(level=0)]; print('ungewoehnlich:'); print(g[~g.isin([115,70])].to_string())"
```

## 18.12.2026 – summarize_costs.py 新版（只算 R3 的 185 个 BG，跳过测试文件）
140 行的文件里有不属于 185 BG 的行，9 月的 8 行文件是开发测试 → 新参数 `--gt R3.md` 只保留 R3 里的 BG，少于 20 行的文件（nachlauf 除外）跳过。
另需 `evaluate_validation_regimes.py`（00_Skripte 里应已有；没有就下载 scripts/12_validation_regimes/evaluate_validation_regimes.py）。
```powershell
Invoke-WebRequest "https://raw.githubusercontent.com/XiaguGHW/RepoMA/main/scripts/15_cost_summary/summarize_costs.py" -OutFile summarize_costs.py
dir ..\02_Input_P3\115BG
python summarize_costs.py --gt R3.md --dir "..\03_Wiederholung_10runs" --dir "..\02_Input_P3\115BG\Claude_Opus" --dir "..\02_Input_P3\70BG\Claude_Opus" --runs "..\03_Wiederholung_10runs\115BG" --out "..\05_Ergebnisse_R3\Kosten_5_8_R3.xlsx"
```
Opus 文件夹名按 dir 的结果改。终端第一张表：Dateien / n / BG 应为 每个模型 20 个文件（+nachlauf）、n ≈ 1850、BG = 185（Opus 185）。下面列出被跳过的文件。

## 18.12.2026 – 成本诊断（140 行文件是否每个 BG 两行；Haiku 9 月文件为何只有 8 行 token）
```powershell
Invoke-WebRequest "https://raw.githubusercontent.com/XiaguGHW/RepoMA/main/scripts/15_cost_summary/diag_kosten.py" -OutFile diag_kosten.py
python diag_kosten.py --dir "..\03_Wiederholung_10runs"
```
只打印两段（每段约 10 行），拍下来即可。

## 18.12.2026 – raw 链接有缓存时：用带版本号（commit）的链接下载
刚推送的新版本几分钟内可能还下载到旧版。把链接里的 `main` 换成 commit 号即可。例：diag_kosten.py 新版（含 "Dateien mit doppelten BG"）：
```powershell
Invoke-WebRequest "https://raw.githubusercontent.com/XiaguGHW/RepoMA/688a114d6fc61052806df71bfb2c83bf81425261/scripts/15_cost_summary/diag_kosten.py" -OutFile diag_kosten.py
Select-String "doppelten" diag_kosten.py
python diag_kosten.py --dir "..\03_Wiederholung_10runs"
```
第二行有输出 = 新版。

## 18.12.2026 – 列出 Haiku/Opus 单次运行文件夹里每个文件的行数和可读 token 数
```powershell
Invoke-WebRequest "https://raw.githubusercontent.com/XiaguGHW/RepoMA/32a36aa7cc914990b35af8bba0740d5715a2cc29/scripts/15_cost_summary/diag_kosten.py" -OutFile diag_kosten.py
python diag_kosten.py --list --dir "..\02_Input_P3\115BG\Claude_Haiku"
python diag_kosten.py --list --dir "..\02_Input_P3\115BG\Claude_Opus"
python diag_kosten.py --list --dir "..\02_Input_P3\70BG"
```

## 18.12.2026 – summarize_costs.py：Claude 只有 70BG 有 token → 新增 115/70 分列和 --nur70
9 月的 115BG 运行（Haiku、Opus）几乎没有 token 数据；70BG 运行所有模型都有。修正：排除 14 个 Vorversuch-BG；同一文件中同一 BG 只算一次。
```powershell
Invoke-WebRequest "https://raw.githubusercontent.com/XiaguGHW/RepoMA/1c71f847b88d6a2f2dc4b0404362b01455eb5201/scripts/15_cost_summary/summarize_costs.py" -OutFile summarize_costs.py
# A) 全部 185 BG，终端显示 115 BG / 70 BG 分列（看两组成本是否接近）
python summarize_costs.py --gt R3.md --dir "..\03_Wiederholung_10runs" --dir "..\02_Input_P3\70BG\Claude_Opus" --out "..\05_Ergebnisse_R3\Kosten_5_8_R3.xlsx"
# B) 只算 70 BG（所有模型同一批 BG，可直接比较）
python summarize_costs.py --gt R3.md --nur70 --dir "..\03_Wiederholung_10runs" --dir "..\02_Input_P3\70BG\Claude_Opus" --out "..\05_Ergebnisse_R3\Kosten_5_8_R3_70BG.xlsx"
```
拍两次终端最上面的表。

## 18.12.2026 – summarize_costs.py 修正：排除 _backup_vor_merge（旧副本导致每个文件被算两次）
```powershell
Invoke-WebRequest "https://raw.githubusercontent.com/XiaguGHW/RepoMA/9c3c3aca96d8daacc6f919cc1d9ba86573442040/scripts/15_cost_summary/summarize_costs.py" -OutFile summarize_costs.py
python summarize_costs.py --gt R3.md --dir "..\03_Wiederholung_10runs" --dir "..\02_Input_P3\70BG\Claude_Opus" --out "..\05_Ergebnisse_R3\Kosten_5_8_R3.xlsx"
python summarize_costs.py --gt R3.md --nur70 --dir "..\03_Wiederholung_10runs" --dir "..\02_Input_P3\70BG\Claude_Opus" --out "..\05_Ergebnisse_R3\Kosten_5_8_R3_70BG.xlsx"
```
预期：--nur70 时每个模型 n ≈ 700（Opus 70）。

## 19.12 Abb. 5.3 (Konfusionsmatrizen, früher 5.1/5.2) im einheitlichen Stil (16 cm, Blau-Palette) neu erzeugen
cd scripts\13_confusion_human_llm
python plot_km_r3.py --md ..\..\thesis\Konfusionsmatrizen_R3_185.md --hoch --breite-cm 16 --out fig_5_3_konfusion_r3_16cm.png

## 19.12 Abb. 4.4 v2 (einheitlicher Stil) mit CAD-Bildern lokal erzeugen
# 两个脚本放在同一个文件夹，三张 CAD 截图（顺序：E1 机器人, E2 Befestigungsteil, M Hubeinheit）也放进去。图片只在本地使用，不上传
Invoke-WebRequest "https://raw.githubusercontent.com/XiaguGHW/RepoMA/main/thesis/figures/figstyle.py" -OutFile figstyle.py
Invoke-WebRequest "https://raw.githubusercontent.com/XiaguGHW/RepoMA/main/thesis/figures/make_fig_4_4_v2.py" -OutFile make_fig_4_4_v2.py
python make_fig_4_4_v2.py --bilder roboter.png befestigung.png hubeinheit.png
# 输出 fig_4_4_regime_examples_v2.png / .svg / .pdf（Word 插入宽度 16 cm）
