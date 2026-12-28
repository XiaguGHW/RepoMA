# Word：待改清单（v1.1 之后）

流程：用户发来当前 Word → 逐条检查是否已手动改过 → 只补没改的 → 发回。
基准永远是用户最新的 Word；改前后比对 Zotero 字段和批注；新文字以 md 为准。
v1.1 及以前的条目：`Word_Aenderungen_v1.1_erledigt.md`（全部完成）。

| # | 位置 | 修改 | 状态 |
|---|---|---|---|
| 1 | 5.1 “A separate request …” 段 | “the text extracted by OCR from all its documents” → 删 “by OCR”（PDF 自带文字直接读取，与 5.4、B.3 一致） | 待改 |
| 2 | 5.7 “For all five configurations, Combined unit …” 段，最后一句 | “By contrast, some classes were hardly ever confused: the LLMs recognised grippers almost without errors, and the human annotators classified all robots correctly.” | 待改 |
| 3 | 5.7 “To find out why the LLMs …” 段 | 开头改为 “To find out why the LLMs made these errors, the justifications that the prompt required for each classification (Section 5.1) were examined. All models provided such a justification, regardless of whether they generate internal reasoning tokens.”；同段 “the justifications from the erroneous runs were compared”、“visible in the justification” | 待改 |
| 4 | 5.4 “Of the 214 incorrect …” 段 | “The justifications of these classifications suggest two likely causes …” | 待改 |
| 5 | 5.7 “The primary causes …” 段（信息过载） | “in their justifications, the models mainly described …” | 待改 |
| 6 | 6.3 “The causes of the LLM errors …” 段 | “the justifications given by the models”、“Such justifications can be plausible”、“compared the justifications with the documentation” | 待改 |
| 7 | 5.7 “To find out why the LLMs …” 段，“The analysis counts assemblies …” 句 | “The errors were counted per assembly rather than per run, because repeated runs of the same configuration often produced the same error. Each assembly was therefore counted only once, even if it was misclassified in several runs.” | 待改 |
| 8 | 5.7 “The primary causes …” 段，“For example, the lifting unit in Figure 5.5a …” 句 | “For example, the lifting unit in Figure 5.5a has two servo motors: one lifts and lowers the unit via a ball screw, while the other rotates the round plate at its upper end via a toothed belt. With one translational and one rotational actuator, it is a Combined unit. However, in 36 of the 50 repeated runs, the models classified this assembly as Linear unit and described the second servo motor as an auxiliary function.” | 待改 |
| 9 | 5.7 “The primary causes …” 段 | 在 “Information overload (12 assemblies) occurred when …” 前分段，文字不变 | 待改 |
| 10 | 5.7 “To find out why the LLMs …” 段，最后一句 | 删除 “Nine assemblies were misclassified in only one or two runs … Section 5.5.” | 待改 |
| 11 | 5.7 “The primary causes …” 段，数字 | “42 of the 77 assemblies”、“too many actuators (32 assemblies)”、“For ten assemblies, the models overlooked …” | 待改 |
| 12 | 5.7 “The gantry test was misapplied …” 段 | “in eleven assemblies”；“In the remaining six assemblies, the models misjudged the main function or did not apply their judgement: one base frame, for example, was described as passive and without actuators but was still classified as Combined unit. In two other assemblies, both with a sensor on a linear axis, the main function itself was misjudged. In the first, the axis only adjusts the position of the sensor. The assembly therefore has no handling function and belongs to None of the classes, but the models classified it as Linear unit. In the second, the slide does move parts, so the assembly is a Linear unit. However, its designation “Sensor” led Claude Haiku 4.5 in all ten runs to classify it as None of the classes.”（后接原句 “In both cases, …”） | 待改 |
| 13 | 图 5.4 | 换成 `figures/fig_5_4_error_causes.png`（42 / 12 / 11 / 6 / 6，无斜线柱；宽 16 cm，高 4.4 cm，图注不变） | 待改 |
| 14 | 5.7 “The gantry test was misapplied …” 段 | 在 “In the remaining six assemblies …” 前分段，文字不变 | 待改 |
| 15 | 5.7 “Most errors therefore arose …” 段，开头 | “Most errors therefore arose before the class was determined with the decision table (Section 4.1.2), namely when counting the actuators and identifying which documents describe the assembly.” | 待改 |
| 16 | 5.7 “Most errors therefore arose …” 段，最后一句 “This points to …” | “Two measures might therefore reduce the number of errors. The rules for counting the actuators could be explained in more detail, and supplier documents could be separated from the main drawing before the documents are sent to the model.” | 待改 |
| 17 | 5.8 开头 | 新增引入段：“Besides accuracy, the cost and the processing time determine whether LLM-based classification is suitable for practical use, especially with a large number of assemblies. This section therefore first compares the configurations by their cost per assembly and relates it to their accuracy. It then reports the processing time.” | 待改 |
| 18 | 5.8 “The cost of the LLM-based …” 段 | “For the two Claude models, token counts were only recorded completely for the runs on the 70 assemblies of the second batch, because the script did not initially read the token counts returned by the Claude interface correctly. This was corrected before the second batch was run and did not affect the classification results. For the other four configurations, token counts are available for both batches.”；删除整句 “For the other four configurations, the cost per assembly on the 115 assemblies … was the same.”；“Classifying all 185 assemblies once would therefore cost” → “Extrapolated from these means, classifying all 185 assemblies once would cost” | 待改 |

由用户完成：图 6.2 截图（v1.1 里为空）；AI 声明（与 Jonas 确认后）；Zotero Refresh、Ctrl+A / F9。
提交前问 Jonas：ICED 最终版里 382 / 213 / 169 是否有变。
