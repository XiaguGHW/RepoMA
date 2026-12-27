# Word：待改清单（v1.0 之后）

流程：用户发来当前 Word → 逐条检查是否已手动改过 → 只补没改的 → 发回 → 用户加 Zotero 引用。
基准永远是用户最新的 Word；改前后比对 Zotero 字段和批注；新文字以 md 为准。

| # | 位置 | 修改 | 状态 |
|---|---|---|---|
| 1 | 4.2 第一段 | 加一句 “The first batch combines an existing collection … balance among the classes.” | 待查 |
| 2 | 4.2 “Assemblies were eligible …” 段 | 删最后一句 “The second batch was compiled with a specified number …” | 待查 |
| 3 | 4.2 “Prior to the workshops …” 段 | 初始标签来源：“For the existing collection, … In the second batch, they match …” | 待查 |
| 4 | 5.1 第一段 | “from the first batch (Section 4.2), two per class” | 待查 |
| 5 | 5.1 “A separate request …” 段 | “… were logged (details in Appendix B).” | 用户已改，核对 |
| 6 | 5.2 第一段第一句 | 删 “, shown in Figure 5.1” | 待查 |
| 7 | 5.2 第一段盲审句 | 句末加 “(Figure 5.1)” | 待查 |
| 8 | 图 5.1 | 换 `figures/fig_5_1_reference_development.png`，宽 16 cm，高约 6.3 cm | 待查 |
| 9 | 图 5.1 图注 | “Establishment of the final reference (based on Fastabend et al., 2027)”，引用由用户用 Zotero 插入（黄色标出） | 待查 |
| 10 | 图 5.2 | 换 `figures/fig_5_2_accuracy_ci.png`，宽 16 cm，高约 6.9 cm | 待查 |
| 11 | 图 5.2 图注 | “Accuracy of the five configurations and of the human annotators with 95 % BCa intervals”；若有旧 Note 则删 | 待查 |
| 12 | 表 E.6 + Note | 换成 `Table_E6_new.docx`（More accurate / Less accurate） | 待查 |
| 13 | 5.2 第二段第一句 | “The final review, which is also reported in Fastabend et al. (2027), covered …”，引用由用户用 Zotero 插入（黄色标出） | 待查 |
| 14 | 5.2 第二段 “In total, 213 labels …” | “In total, 213 combinations were rated admissible and 169 inadmissible; each combination was counted only once, regardless of how often the label had been assigned.” | 待查 |
| 15 | 5.2 指标段（“For the unambiguous assemblies, which have a single allowed label, …”） | 分号后半句改成 “… in addition. If a configuration never predicts a class, the precision of this class is undefined (Section 2.6), and the class is excluded from the macro precision.” | 待查 |
| 16 | 5.2 指标段，人工部分（“The human annotators are evaluated with the same metric …” 到 “… randomly selected assembly.”） | 以 md 为准整段替换：“… averaged over the assemblies. Each assembly thus has the same weight … each of these judgments counts as one quarter.” | 待查 |
| 17 | 5.2 统计方法第一段开头（“With 185 assemblies, the results could change noticeably …”） | “The results are based on a selection of 185 handling assemblies; with a different selection, the accuracies would be somewhat different. To show this uncertainty, 95 % bootstrap confidence intervals are reported …”（该段的 Zotero 引用保留） | 待查 |
| 18 | 5.2 统计方法第一段（“In each of 2,000 resamples, …”） | 前面加过渡：“The bootstrap imitates such different selections by repeatedly drawing assemblies at random from the dataset. For this purpose, 2,000 resamples were formed. In each of them, 115 and 70 assemblies were drawn with replacement from the first and the second batch, respectively, and combined into a new set of 185 assemblies, for which the accuracy was calculated. The assemblies were drawn as a whole: whenever an assembly was drawn, all its LLM predictions and human judgments were included, because results for the same assembly are not independent of each other. All configurations and the human annotators were thus evaluated on the same resamples.”（替换原句） | 待查 |
| 18b | 同一段，“The intervals are BCa intervals (Section 2.6), with the acceleration …” 整句 | 换成 “From the 2,000 accuracies, BCa intervals were calculated, which correct for a skewed distribution (Section 2.6).” | 待查 |
| 18c | 同一段最后一句 “The macro-averaged metrics are reported as point estimates.” | 换成 “For the macro-averaged metrics, no intervals are reported, because precision or recall can be undefined in a resample if a class is never predicted or not drawn.” | 待查 |
| 19 | 附录 E.5 开头 | 加 “The bootstrap resamples were drawn separately from the two batches, whereas the jackknife used for the BCa correction treated all 185 assemblies as one group. This simplification is expected to have little effect.” | 待查 |
| 20 | 5.2 统计方法第二段（“Differences between two configurations …”） | 以 md 为准：“Before correction for multiple comparisons, a difference is considered significant if its 95 % interval does not contain zero. A p-value was also derived from the BCa interval of each difference (Hall, 1992, Section 3.12; Thulin, 2024, Sections 7.4.3 and 14.2); it shows how clear the result is and is below 0.05 when the 95 % interval excludes zero (Section 2.6). The p-values are two-sided, that is, they test for a difference in either direction, because it was not known in advance which of the two would be more accurate.”；段末加 “Only differences with an adjusted p-value below 0.05 are reported as significant after correction.”；Hall / Thulin 的 Zotero 字段移到新位置，不删 | 待查 |
| 21 | 5.3 第一段（“P1 contains only the class names …”） | 换成 “P1 to P3 are all based on the codebook and contain an increasing amount of its information: P1 gives only the class names, P2 adds the class definitions, and P3 also adds the actuator counting rules, the decision table with the gantry test and five borderline cases.” | 待查 |
| 22 | 5.3 结果段（“Table 5.2 shows the accuracy of the six models …”） | 删整句 “The macro-averaged F1 on the unambiguous assemblies changed in the same direction (…).”；GPT-5.5 “+0.6” → “+0.5” | 待查 |
| 23 | 表 5.2，Mean 行 P3 | 94.2 → 94.1 | 待查 |
| 24 | 5.3 末段（“The mean accuracy across the six models …”） | “3.4 to 3.8” → “3.3 to 3.8 percentage points” | 待查 |
| 25 | 5.4 名称实验段；附录 E.3 表 Mean 行 | 94.2 → 94.1（两处；差值 −7.7 不变） | 待查 |
| 26 | 5.3 结果段最后一句（“The effect of P4 also varied by model …”） | 换成 “P4 made little difference: compared with P3, the number of correctly classified assemblies changed by at most two per model, with increases for some models and decreases for others.” | 待查 |
| 27 | 5.4 第一段（“The PDF representation contains all PDF files …” 到 “… (Smith, 2007).”） | 换成 “The PDF representation contains all PDF files of an assembly, that is, drawings, bills of materials and supplier documents such as data sheets and catalogues. The CAD and DFC screenshots, which are available as image files, were converted into one PDF file for this purpose. For the image representation, the opposite applies: the pages of the PDF files were converted into images, while the screenshots were used directly. For the text representation, the text was extracted from the same files and combined into one text file per assembly. The text embedded in the PDF files was read directly; for PDF pages without such text and for the screenshots, the open-source OCR engine Tesseract was used (Smith, 2007). Details of the conversion are given in Appendix B.”；Smith 的 Zotero 字段保留 | 待查 |
| 28 | 附录 B.3，PDF / Image / Text 三条 | 以 `appendix_B.md` 为准：“… were combined into one further PDF file per assembly.”；“… original CAD and DFC screenshots. The PDF file with the screenshots was not used here.”；“The PDF file with the screenshots was skipped …” | 待查 |
| 29 | 5.4 第一段最后一句 | “DeepSeek-V4-Flash was run only with text input, because the version used does not accept images or PDF files.” | 待查 |
| 30 | “Appendix E” 换成具体图表号（7 处） | 4.5.3 → Figure E.1；5.2 → Table E.1；5.4 → Table E.2，并Table E.3 见第 34 处；5.5 → Table E.4；表 5.5 注 → Table E.5；5.6 → Table E.6；5.8 → Table E.7 | 待查 |
| 31 | 5.4 名称段：例子 | “One example is a linear unit with the designation "Sensor".”（删 BG 编号） | 待查 |
| 32 | 5.7，五处 BG 编号 | 全部删去，以 md 为准：“the lifting unit in Figure 5.5a”，“the rotary unit in Figure 5.5b”，“For one robot, for example”，“In the first, the axis …”，“In the second, the slide …, but its designation …” | 待查 |
| 33 | 图 5.5 | 换成无编号版本（只有 (a) Lifting unit、(b) Rotary unit），本地 `/tmp/cad/fig_5_5_examples_ohne_nr.png`；不进仓库 | 待查 |
| 34 | 5.4 名称段：分组说明和最后两句 | ① “How much the documentation helped depended on the designation. The assemblies were therefore divided into three groups according to whether their designation indicates an allowed class, is unspecific or is misleading (Table E.3).” ② “These figures should be interpreted with caution: the grouping was made only after the results were known, and there are only 23 assemblies with an unspecific and eight with a misleading designation. Nevertheless, they indicate that the documentation is needed above all in these two cases.” | 待查 |
| 35 | 5.5 第一句（“The configurations run ten times combine …”） | 换成 “The results in Sections 5.3 and 5.4 are based on single runs. However, LLMs can produce different outputs for the same request (Section 5.1), so a single result may be better or worse by chance. To obtain more reliable values and to determine how much the results vary, one configuration of each model was run ten times, except for Claude Opus 4.8 because of its high cost. Each of these configurations combines prompt P3 with the native input representation of the model.” | 待查 |
| 36 | 5.5 第一段（“Table 5.4 shows their results …”） | 换成 “Table 5.4 shows their results averaged over the ten runs and includes the human annotators for comparison. The value after ± is the standard deviation across the runs, which shows how much the accuracy varies when the same assemblies are classified again. The macro-averaged metrics cover only the unambiguous assemblies, as these have exactly one allowed label (Section 5.2).” | 待查 |
| 37 | 表 5.4 标题和注 | 标题 “Accuracy and macro-averaged metrics of the configurations with ten runs and of the human annotators (%)”；注 “Note: ± standard deviation across the ten runs. Macro-P, Macro-R, Macro-F1: macro-averaged precision, recall and F1.” | 待查 |
| 38 | 5.5 第一段（“On the unambiguous assemblies, … followed the same order.”） | 换成 “On the unambiguous assemblies, the ranking of the five configurations was the same, both for the accuracy and for the macro-averaged precision, recall and F1.” | 待查 |
| 39 | 5.5 第一段（“… between 82.2 and 88.9 %; with only 27 assemblies, …”） | “… between 82.2 and 88.9 %. However, these values are less certain than those for the unambiguous assemblies, because they are based on only 27 assemblies. This can be seen from the wide confidence intervals in Figure 5.2, for example 63.8 to 93.6 % for Claude Haiku 4.5.” | 待查 |
| 40 | 5.5 第一段 | 在 “Claude Opus 4.8, which was run only once …” 前分段 | 待查 |
| 41 | 5.5 第二段（“This applies in particular to GPT-5.5 …”） | 换成 “GPT-5.5 is an example of this: it was run ten times with image input and reached 92.6 %, the third-highest accuracy of the five configurations. In a single run with text input, however, its accuracy was 96.8 %, compared with 93.0 % in the single run with image input (Table 5.3). With text input, GPT-5.5 might therefore have achieved a higher accuracy in the repeated runs as well.” | 待查 |
| 42 | 5.5 波动段（“The variation between runs was small …”） | “For four configurations” → “For four of the five configurations”；“for Gemini 2.5 Flash it was” → “for the fifth, Gemini 2.5 Flash, it was”；“0.47 and 0.66” → “0.5 and 0.7 percentage points (Table 5.4)”；“1.52” → “1.5”；“their errors occurred” → “their other errors occurred” | 待查 |

提交前问 Jonas：ICED 最终版里 382 / 213 / 169 是否有变。

另外（不在这一轮，或由用户完成）：图 6.2 截图；AI 声明（用户与 Jonas 确认后改）；目录 / 图目录 F9。
