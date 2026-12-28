# 第 1–5 章引用文献（Zotero 导入用）

> 第 1–3 章的文献和“在 Word 里插入引用”的步骤在本文件后半部分（23.12.2026）。

整理日期：2026-11-12。第 4 章正文没有文献引用（只引用了本文第 2.5 节等章节）；以下 16 条全部来自第 5 章。

Zotero 导入方式：
- 有 DOI 或 arXiv 编号的：Zotero 工具栏的魔术棒「Add Item by Identifier」，粘贴 DOI 或 arXiv 编号。
- 只有网址的：在浏览器里打开链接，用 Zotero Connector 保存。

| # | 正文引用 | 文献 | 导入用标识 / 链接 | 注意 |
|---|---|---|---|---|
| 1 | Anthropic, 2026 | Anthropic. *PDF support*. Claude Docs. | https://platform.claude.com/docs/en/build-with-claude/pdf-support | 网页；类型选 Web Page，填访问日期 |
| 2 | Atil et al., 2024 | Atil, B. et al. Non-Determinism of "Deterministic" LLM Settings. arXiv. | arXiv:2408.04667 · https://arxiv.org/abs/2408.04667 | 早期版本标题为 “LLM Stability: A detailed analysis with some surprises”；导入后确认年份为 2024（首次提交） |
| 3 | Bender & Lange, 2001 | Adjusting for multiple testing—when and how? *Journal of Clinical Epidemiology*, 54(4), 343–349. | DOI 10.1016/S0895-4356(00)00314-0 | |
| 4 | Berg-Kirkpatrick et al., 2012 | An Empirical Investigation of Statistical Significance in NLP. *EMNLP-CoNLL 2012*, 995–1005. | https://aclanthology.org/D12-1091/ | 无 DOI |
| 5 | Beyer et al., 2020 | Are we done with ImageNet? arXiv. | arXiv:2006.07159 · https://arxiv.org/abs/2006.07159 | 预印本 |
| 6 | Cawley & Talbot, 2010 | On Over-fitting in Model Selection and Subsequent Selection Bias in Performance Evaluation. *JMLR*, 11(70), 2079–2107. | https://jmlr.org/papers/v11/cawley10a.html | 无 DOI |
| 7 | Efron & Tibshirani, 1993 | *An Introduction to the Bootstrap*. Chapman & Hall. | DOI 10.1201/9780429246593 | 导入后年份可能显示 1994（CRC 电子版），正文写的是 1993，二者需统一 |
| 8 | Google, 2026 | Google. *Document understanding*. Gemini API Docs. | https://ai.google.dev/gemini-api/docs/document-processing | 网页；类型选 Web Page，填访问日期 |
| 9 | Holm, 1979 | A Simple Sequentially Rejective Multiple Test Procedure. *Scandinavian Journal of Statistics*, 6(2), 65–70. | https://www.jstor.org/stable/4615733 | |
| 10 | Koehn, 2004 | Statistical Significance Tests for Machine Translation Evaluation. *EMNLP 2004*, 388–395. | https://aclanthology.org/W04-3250/ | 无 DOI |
| 11 | Miller, 2024 | Adding Error Bars to Evals: A Statistical Approach to Language Model Evaluations. arXiv. | arXiv:2411.00640 · https://arxiv.org/abs/2411.00640 | 预印本 |
| 12 | Opitz & Burst, 2019 | Macro F1 and Macro F1. arXiv. | arXiv:1911.03347 · https://arxiv.org/abs/1911.03347 | 最新版 v3 为 2021 年，导入后年份可能显示 2021；正文写的是 2019 |
| 13 | Sclar et al., 2024 | Quantifying Language Models' Sensitivity to Spurious Features in Prompt Design … *ICLR 2024*. | arXiv:2310.11324 · https://arxiv.org/abs/2310.11324 | arXiv 导入为 2023 年预印本；需手动改为 ICLR 2024 会议论文 |
| 14 | Shankar et al., 2020 | Evaluating Machine Accuracy on ImageNet. *ICML 2020*, PMLR 119, 8634–8644. | https://proceedings.mlr.press/v119/shankar20c.html | |
| 15 | Smith, 2007 | An Overview of the Tesseract OCR Engine. *ICDAR 2007*, 629–633. | https://ieeexplore.ieee.org/document/4376991 | 不同数据库给出的 DOI 不一致，建议用 IEEE Xplore 页面导入 |
| 16 | Sokolova & Lapalme, 2009 | A systematic analysis of performance measures for classification tasks. *Information Processing & Management*, 45(4), 427–437. | DOI 10.1016/j.ipm.2009.03.002 | |

## Zotero 批量导入（魔术棒 “Eintrag über Identifier hinzufügen”）

第一步：以下 8 条一次粘贴（先按 Shift + Enter 展开多行输入框），回车导入。依次为 Bender & Lange、Efron & Tibshirani、Sokolova & Lapalme、Atil et al.、Beyer et al.、Miller、Opitz & Burst、Sclar et al.

```
10.1016/S0895-4356(00)00314-0
10.1201/9780429246593
10.1016/j.ipm.2009.03.002
arXiv:2408.04667
arXiv:2006.07159
arXiv:2411.00640
arXiv:1911.03347
arXiv:2310.11324
```

结果（2026-11-12）：3 条 DOI 导入成功（Bender & Lange、Efron & Tibshirani、Sokolova & Lapalme）；5 条 arXiv 编号未能导入（可能是公司网络屏蔽了 arXiv 接口）。改用 arXiv 的 DOI 再试：

```
10.48550/arXiv.2408.04667
10.48550/arXiv.2006.07159
10.48550/arXiv.2411.00640
10.48550/arXiv.1911.03347
10.48550/arXiv.2310.11324
```

依次为 Atil et al.、Beyer et al.、Miller、Opitz & Burst、Sclar et al.（2026-11-12：5 条均导入成功）。导入后检查文献类型（可能显示为 Preprint 或 Dataset）和年份。若仍失败：在浏览器中打开 arXiv 页面用 Zotero Connector 保存，或点绿色加号手动新建（Preprint；Sclar et al. 选 Konferenz-Paper）。

第二步：以下 2 条逐条尝试（Holm；Smith），找不到时改用第三步。

```
10.2307/4615733
```

```
10.1109/ICDAR.2007.4376991
```

结果（2026-11-12）：Smith 的 DOI 10.1109/ICDAR.2007.4376991 导入成功；Holm 的 10.2307/4615733 找不到，改为手动新建（Zeitschriftenartikel）：Holm, Sture (1979). A Simple Sequentially Rejective Multiple Test Procedure. Scandinavian Journal of Statistics, 6(2), 65–70. URL https://www.jstor.org/stable/4615733

第三步：其余 6 条没有可用的 DOI，用浏览器的 Zotero Connector 保存，或在 Zotero 中点绿色加号手动新建：Berg-Kirkpatrick et al.（Konferenz-Paper）、Koehn（Konferenz-Paper）、Cawley & Talbot（Zeitschriftenartikel）、Shankar et al.（Konferenz-Paper）、Google 和 Anthropic（Webseite，填访问日期）。链接见上表。

导入后检查：Efron & Tibshirani（年份 1993/1994）、Opitz & Burst（2019/2021）、Sclar et al.（改为 ICLR 2024 会议论文）、Atil et al.（年份 2024）、Smith（来源与 DOI）。

## 其余 6 条：从剪贴板导入 RIS（无需 Connector）

复制下面整个代码框的内容，在 Zotero 中选 Datei → Aus Zwischenablage importieren（快捷键 Strg + Umschalt + Alt + I）。导入后检查 Google 和 Anthropic 的作者是否为单栏的机构名，类型是否为 Webseite；访问日期按实际核对日期修改。

```
TY  - CPAPER
AU  - Berg-Kirkpatrick, Taylor
AU  - Burkett, David
AU  - Klein, Dan
TI  - An Empirical Investigation of Statistical Significance in NLP
T2  - Proceedings of the 2012 Joint Conference on Empirical Methods in Natural Language Processing and Computational Natural Language Learning
PY  - 2012
SP  - 995
EP  - 1005
CY  - Jeju Island, Korea
PB  - Association for Computational Linguistics
UR  - https://aclanthology.org/D12-1091/
ER  - 

TY  - CPAPER
AU  - Koehn, Philipp
TI  - Statistical Significance Tests for Machine Translation Evaluation
T2  - Proceedings of the 2004 Conference on Empirical Methods in Natural Language Processing
PY  - 2004
SP  - 388
EP  - 395
CY  - Barcelona, Spain
PB  - Association for Computational Linguistics
UR  - https://aclanthology.org/W04-3250/
ER  - 

TY  - JOUR
AU  - Cawley, Gavin C.
AU  - Talbot, Nicola L. C.
TI  - On Over-fitting in Model Selection and Subsequent Selection Bias in Performance Evaluation
JO  - Journal of Machine Learning Research
PY  - 2010
VL  - 11
IS  - 70
SP  - 2079
EP  - 2107
UR  - https://jmlr.org/papers/v11/cawley10a.html
ER  - 

TY  - CPAPER
AU  - Shankar, Vaishaal
AU  - Roelofs, Rebecca
AU  - Mania, Horia
AU  - Fang, Alex
AU  - Recht, Benjamin
AU  - Schmidt, Ludwig
TI  - Evaluating Machine Accuracy on ImageNet
T2  - Proceedings of the 37th International Conference on Machine Learning
T3  - Proceedings of Machine Learning Research
VL  - 119
PY  - 2020
SP  - 8634
EP  - 8644
PB  - PMLR
UR  - https://proceedings.mlr.press/v119/shankar20c.html
ER  - 

TY  - ELEC
AU  - Google
TI  - Document understanding
T2  - Gemini API Docs
PY  - 2026
UR  - https://ai.google.dev/gemini-api/docs/document-processing
Y2  - 2026/11/12
ER  - 

TY  - ELEC
AU  - Anthropic
TI  - PDF support
T2  - Claude Docs
PY  - 2026
UR  - https://platform.claude.com/docs/en/build-with-claude/pdf-support
Y2  - 2026/11/12
ER  - 
```

## 补充（21.12.2026）

| 正文引用 | 文献 | 注意 |
|---|---|---|
| Fastabend et al., 2027 | Fastabend, J., … (2027). *Accuracy, Ambiguity and Agreement in Functional Human- and LLM-Based Mechanical Assembly Classification*. Submitted to the International Conference on Engineering Design (ICED 2027). | 已投稿、未发表：Zotero 类型选 Conference Paper，Extra 填 “submitted”；作者名单向 Jonas 确认。引用位置：3.3 末尾、4.1 类别定义之后。 |

---

# 第 1–5 章：把纯文本引用换成 Zotero 引用（步骤，23.12.2026）

适用文件：`MA_Duanni_Wang_v0.3_r41.docx`（第 1–3 章为修改版）。Word 正文里的引用目前都是普通文字，只有 References 是 Zotero 字段。上面 16 条已在 Zotero；本节补齐其余条目。

> **注意：** 刷新时 Zotero 会按已插入的引用重新生成 References。没有用 Zotero 插入的文献会从表里消失。开始前先另存一份 Word。

## 1 批量导入（27 条）

1. 新建并选中一个分类（Sammlung），例如 `MA`。
2. 点魔术棒（Eintrag über Identifier hinzufügen），粘贴下面整段。
3. 按 Shift + Enter 提交。

arXiv 用 `10.48550/arXiv.…` 的写法，因为 12.11. 直接输入 `arXiv:` 编号时没有导入成功。

```
10.1016/j.compind.2009.07.005
10.35199/NORDDESIGN2024.56
10.1109/TEM.2022.3155791
10.1080/00207543.2022.2036850
10.1017/pds.2026.10587
10.1016/j.procir.2026.05.220
10.1016/j.procir.2026.05.222
10.1108/EC-03-2013-0088
10.3139/9783446480711
10.1007/b93672
10.1115/DETC2025-169759
10.1115/1.4062454
10.18653/v1/2022.emnlp-main.731
10.1177/001316446002000104
10.1037/h0031619
10.1162/coli.07-034-R2
10.1080/01621459.1987.10478410
10.48550/arXiv.1706.03762
10.48550/arXiv.2005.14165
10.48550/arXiv.2201.11903
10.48550/arXiv.2205.11916
10.48550/arXiv.2505.01559
10.48550/arXiv.2606.01702
10.48550/arXiv.2509.01350
9781506395661
9781461243847
9781032512440
```

依次为：Brière-Côté、Karhunen、Mustonen & Harkonen、Løkkegaard、Fastabend 2026a、2026b、2026c、Shahwan、Hesse & Malisa、Eigner & Stelzer、Elhambakhsh、Meltzer、Plank、Cohen、Fleiss、Artstein & Poesio、Efron 1987、Vaswani、Brown、Wei、Kojima、Grandi & Riquelme、Gao、Liu、Krippendorff、Hall、Thulin。

- 导入结果（23.12.）：10 条成功（Elhambakhsh、Vaswani、Wei、Fastabend 2026b、Liu、Gao、Brown、Kojima、Grandi & Riquelme、Eigner & Stelzer）；其余 17 条没有出现，改用第 3 节的 RIS 文件，不要再粘贴编号，否则会重复。

## 2 导入后检查

| 文献 | 改成 |
|---|---|
| Liu et al. | Konferenz-Paper，ICLR 2026，年份 2026（arXiv 版为 2025） |
| Gao et al. | Zeitschriftenartikel，*Computer-Aided Design*, 202, 104158，年份暂填 2026（2026/2027 待确认） |
| Krippendorff | 4. Aufl.，年份统一为 2018（图书馆目录有写 2019 的） |
| Mustonen & Harkonen | 年份 2024，71, 1271–1284（在线发表为 2022） |
| Løkkegaard et al. | 年份 2023，61(4), 1358–1372（在线发表为 2022） |
| Vaswani、Brown、Wei、Kojima | 年份 2017、2020、2022、2022；最好改为 Konferenz-Paper（NeurIPS） |
| Eigner & Stelzer | 2. Aufl.，2009 |
| 三篇 Fastabend 2026 | 作者名写法必须相同（RIS 里为 “Fastabend, Jonas”；已导入的 2026b 若写成别的形式，改成一致），否则 APA 会当成不同的人 |

## 3 从剪贴板导入 RIS（20 条）

打开 `zotero_import_rest.ris`，点 GitHub 的 “Copy raw file”，再在 Zotero 里选 Datei → Aus Zwischenablage importieren（Strg + Umschalt + Alt + I）。

- Bosch Manufacturing Solutions：作者须为单栏机构名；访问日期按实际日期修改。
- Fastabend et al. 2027：标题已补（23.12.）；其余作者仍是占位，向 Jonas 确认后补全；Extra 填 “submitted”。

这 3 条和第 1 节未导入的 17 条都在 `zotero_import_rest.ris` 里（共 20 条）。

第 5.8 节还引用两个价格页面，在浏览器打开当时使用的价格页，手动新建 Webseite（作者单栏，年份 2026，访问日期 18.12.2026）：

- [ ] Google Cloud (2026) 两页（Gemini；Claude 等合作模型）和 Microsoft (2026) 两页（Azure OpenAI；DeepSeek）：用 `zotero_import_preise.ris` 导入，5.8 同一处引用选这四条

## 4 在 Word 里插入

1. 打开 Zotero，在 Word 的 Zotero 选项卡点 Document Preferences，语言选 **English (US)**。文件里现在设的是 APA + 德语，会写成 “S. 16” 和 “Aufl.”。
2. 选中一处引用，连括号一起删掉。
3. 点 Add/Edit Citation，输入作者名，选中条目，回车。
4. 一个括号里有多篇：在同一个输入框里连续选完再回车。
5. 作者在句子里，如 “Shahwan et al. (2015, …)”：保留作者名，只替换括号；点开条目勾选 Omit Author。
6. 页码或章节：点开条目填写。Pahl 为 Page 16；Shahwan（2.2）为 Section 4.3。
7. 全部插完后点 Refresh，再对照第 5、6 节的表检查。

**Fastabend 2026a/b/c：** 三篇的合著者不同，APA 样式可能不写 a/b/c，而是多列一位作者，例如 “Fastabend, Agovic, et al., 2026”。这是样式的规则，不是错误。句子里手写的 “Fastabend et al.” 要和它统一。

| md 中 | DOI 末尾 | 第二作者 | 题目 |
|---|---|---|---|
| 2026a | 10587 | Agovic | How would engineers use LLMs for assembly search if they could? … |
| 2026b | 05.220 | Zheng | Empirical analysis of requirements for a CAD assembly search system |
| 2026c | 05.222 | Roth | Systematic review of AI assisted reuse of CAD data in mechanical engineering |

## 5 引用位置（核对用）

由脚本从 md 提取（第 1–3 章为修改版）。同一括号里的多篇分别计数。

| 正文引用 | 位置 |
|---|---|
| Anthropic, 2026 | 2.3、5.8 |
| Artstein & Poesio, 2008 | 2.5（2 处） |
| Atil et al., 2024 | 2.3、5.1 |
| Bender & Lange, 2001 | 2.6、5.2 |
| Berg-Kirkpatrick et al., 2012 | 2.6、5.2 |
| Beyer et al., 2020 | 2.5（2 处）、2.6 |
| Bosch Manufacturing Solutions, 2026 | 3.1 |
| Brière-Côté et al., 2010 | 1.1 |
| Brown et al., 2020 | 1.1、2.3、2.4 |
| Cohen, 1960 | 2.5 |
| Efron, 1987 | 2.6 |
| Efron & Tibshirani, 1993 | 2.6、5.2 |
| Eigner & Stelzer, 2009 | 2.2 |
| Elhambakhsh et al., 2025 | 2.7 |
| Fastabend et al., 2026a | 1.1、3.2（2 处） |
| Fastabend et al., 2026b | 1.1、3.2（4 处） |
| Fastabend et al., 2026c | 2.1 |
| Fastabend et al., 2027 | 3.3、4.1 |
| Fleiss, 1971 | 2.5 |
| Gao et al., 2026 | 2.7 |
| Google, 2026 | 2.3、5.8 |
| Google Cloud, 2026（两个价格页） | 5.8 |
| Google Cloud, 2026（*Thinking*） | 6.3 |
| Grandi & Riquelme, 2025 | 2.7 |
| Hall, 1992 | 2.6、5.2 |
| Hesse & Malisa, 2024 | 4.1 |
| Holm, 1979 | 2.6、5.2 |
| Karhunen et al., 2024 | 1.1 |
| Koehn, 2004 | 2.6、5.2 |
| Kojima et al., 2022 | 2.3 |
| Krippendorff, 2018 | 2.5（3 处） |
| Liu et al., 2026 | 2.7 |
| Løkkegaard et al., 2023 | 1.1 |
| Meltzer et al., 2024 | 2.7 |
| Microsoft, 2026 | 5.8 |
| Mustonen & Harkonen, 2024 | 1.1 |
| Opitz & Burst, 2019 | 2.6 |
| Pahl et al., 2021 | 1.2、2.1 |
| Plank, 2022 | 1.2、2.5 |
| Sclar et al., 2024 | 2.4、5.3 |
| Shahwan et al., 2015 | 1.2、2.1、2.2 |
| Shankar et al., 2020 | 2.5（2 处）、2.6 |
| Smith, 2007 | 2.3、5.4 |
| Sokolova & Lapalme, 2009 | 2.6 |
| Thulin, 2024 | 2.6、5.2 |
| Vaswani et al., 2017 | 2.3 |
| Wei et al., 2022 | 2.3 |

- Cawley & Talbot (2010) 和 Miller (2024) 仍在 References 里，但第 1–5 章正文已不再引用；刷新后会消失，这是对的。
- 3.2 节的黄色 `[citation]`（内部 DFC 资料）不在表中，要单独处理。

## 6 按章节的引用核对清单

按正文顺序排列，共 66 处，其中 11 处是“句中”引用（只替换括号，勾选 Omit Author）。第 1–3 章按修改版，与 r41 一致。一个括号算一处。

- “插入后应为”写“同左”时，结果应和原文完全一样。
- 几篇放在一个括号里时，APA 按字母排序，所以顺序可能和原文不同。
- Fastabend, Roth, & Kreimeyer (2026) 的确切写法以 Zotero 输出为准。

### 第 1 章

| ✓ | # | 节 | 前文（用来在 Word 里查找） | 原引用 | 类型 | 插入后应为 |
|---|---|---|---|---|---|---|
| ☐ | 1-1 | 1.1 | … can lower design costs and reduce lead times | (Brière-Côté et al., 2010) | 普通 | 同左 |
| ☐ | 1-2 | 1.1 | … and the structuring of product information | (Karhunen et al., 2024; Mustonen & Harkonen, 2024) | 普通 | 同左 |
| ☐ | 1-3 | 1.1 | … in an incomplete and unstructured way | (Løkkegaard et al., 2023) | 普通 | 同左 |
| ☐ | 1-4 | 1.1 | … represented in the existing systems | (Fastabend et al., 2026b)<br>搜 “Empirical Analysis” | 普通 | (Fastabend, Zheng, et al., 2026) |
| ☐ | 1-5 | 1.1 | … them in a way that supports search and reuse | (Fastabend et al., 2026a)<br>搜 “How would engineers” | 普通 | (Fastabend, Agovic, et al., 2026) |
| ☐ | 1-6 | 1.1 | … tasks without task-specific training data | (Brown et al., 2020) | 普通 | 同左 |
| ☐ | 1-7 | 1.2 | … the viewpoint and the chosen system boundary | (Pahl et al., 2021, p. 16) | 普通 | 同左 |
| ☐ | 1-8 | 1.2 | … cases does not necessarily indicate an error | (Plank, 2022) | 普通 | 同左 |
| ☐ | 1-9 | 1.2 | … which are not always consistent | (Shahwan et al., 2015) | 普通 | 同左 |

### 第 2 章

| ✓ | # | 节 | 前文（用来在 Word 里查找） | 原引用 | 类型 | 插入后应为 |
|---|---|---|---|---|---|---|
| ☐ | 2-1 | 2.1 | … on where the system boundary is drawn | (Pahl et al., 2021, p. 16) | 普通 | 同左 |
| ☐ | 2-2 | 2.1 | … geometric interfaces in CAD assembly models | (Shahwan et al., 2015) | 普通 | 同左 |
| ☐ | 2-3 | 2.1 | … the classification from labeled examples | (Fastabend et al., 2026c)<br>搜 “Systematic review” | 普通 | (Fastabend, Roth, & Kreimeyer, 2026) |
| ☐ | 2-4 | 2.2 | … for version, release and change management | (Eigner & Stelzer, 2009) | 普通 | 同左 |
| ☐ | 2-5 | 2.2 | … an assembly's main function explicitly. | Shahwan et al. (2015, Section 4.3) | 句中：Omit Author | 同左 |
| ☐ | 2-6 | 2.3 | … based on the transformer architecture | (Vaswani et al., 2017) | 普通 | 同左 |
| ☐ | 2-7 | 2.3 | … input while keeping their parameters fixed | (Brown et al., 2020) | 普通 | 同左 |
| ☐ | 2-8 | 2.3 | … on tasks that require several steps | (Kojima et al., 2022; Wei et al., 2022) | 普通 | 同左 |
| ☐ | 2-9 | 2.3 | … text and sends both to the model | (Anthropic, 2026) | 普通 | 同左 |
| ☐ | 2-10 | 2.3 | … text and the image content of the documents | (Google, 2026) | 普通 | 同左 |
| ☐ | 2-11 | 2.3 | … with the open-source engine Tesseract | (Smith, 2007) | 普通 | 同左 |
| ☐ | 2-12 | 2.3 | … same request can produce different outputs | (Atil et al., 2024) | 普通 | 同左 |
| ☐ | 2-13 | 2.4 | … prompting adds solved examples of the task | (Brown et al., 2020) | 普通 | 同左 |
| ☐ | 2-14 | 2.4 | （段落开头） | Sclar et al. (2024) | 句中：Omit Author | 同左 |
| ☐ | 2-15 | 2.5 | … many items had more than one valid label | (Beyer et al., 2020; Shankar et al., 2020) | 普通 | 同左 |
| ☐ | 2-16 | 2.5 | … a single reference label cannot represent | (Plank, 2022) | 普通 | 同左 |
| ☐ | 2-17 | 2.5 | … supported by the evidence counts as correct | (Beyer et al., 2020; Shankar et al., 2020) | 普通 | 同左 |
| ☐ | 2-18 | 2.5 | … agreement that would be expected by chance | (Artstein & Poesio, 2008) | 普通 | 同左 |
| ☐ | 2-19 | 2.5 | … and 0 for agreement at chance level | (Krippendorff, 2018) | 普通 | 同左 |
| ☐ | 2-20 | 2.5 | … as Cohen's κ is defined for two annotators | (Cohen, 1960) | 普通 | 同左 |
| ☐ | 2-21 | 2.5 | … assumes an equal number of ratings per item | (Fleiss, 1971) | 普通 | 同左 |
| ☐ | 2-22 | 2.5 | … works with nominal, ordinal and metric data | (Artstein & Poesio, 2008; Krippendorff, 2018) | 普通 | 同左 |
| ☐ | 2-23 | 2.5 | … & Poesio, 2008; Krippendorff, 2018). | Krippendorff (2018) | 句中：Omit Author | 同左 |
| ☐ | 2-24 | 2.6 | … as correct if it is one of these labels | (Beyer et al., 2020; Shankar et al., 2020) | 普通 | 同左 |
| ☐ | 2-25 | 2.6 | … is described by precision and recall | (Sokolova & Lapalme, 2009) | 普通 | 同左 |
| ☐ | 2-26 | 2.6 | … when errors are distributed very unevenly | (Opitz & Burst, 2019) | 普通 | 同左 |
| ☐ | 2-27 | 2.6 | … the statistic again for each sample | (Efron & Tibshirani, 1993) | 普通 | 同左 |
| ☐ | 2-28 | 2.6 | … which adjusts the limits with two quantities | (Efron, 1987) | 普通 | 同左 |
| ☐ | 2-29 | 2.6 | … using the same items for both accuracies | (Koehn, 2004; Berg-Kirkpatrick et al., 2012) | 普通 | (Berg-Kirkpatrick et al., 2012; Koehn, 2004) |
| ☐ | 2-30 | 2.6 | … derived from the interval of the difference | (Hall, 1992; Thulin, 2024, Sections 7.4.3 and 14.2) | 普通 | 同左 |
| ☐ | 2-31 | 2.6 | … comparisons and subtracting one at each step | (Holm, 1979) | 普通 | 同左 |
| ☐ | 2-32 | 2.6 | … more likely to miss real differences | (Bender & Lange, 2001) | 普通 | 同左 |
| ☐ | 2-33 | 2.7 | … closely related study reviewed here is by | Elhambakhsh et al. (2025) | 句中：Omit Author | 同左 |
| ☐ | 2-34 | 2.7 | … knowledge that LLMs derive from such names. | Meltzer et al. (2024) | 句中：Omit Author | 同左 |
| ☐ | 2-35 | 2.7 | … the limits of relying on text alone. | Grandi and Riquelme (2025) | 句中：Omit Author | 同左 |
| ☐ | 2-36 | 2.7 | … and other CAD model data in place of names. | Gao et al. (2026) | 句中：Omit Author | 同左 |
| ☐ | 2-37 | 2.7 | … % accuracy using just 250 training samples. | Liu et al. (2026) | 句中：Omit Author | 同左 |

### 第 3 章

| ✓ | # | 节 | 前文（用来在 Word 里查找） | 原引用 | 类型 | 插入后应为 |
|---|---|---|---|---|---|---|
| ☐ | 3-1 | 3.1 | … projects have been realised worldwide | (Bosch Manufacturing Solutions, 2026) | 普通 | 同左 |
| ☐ | 3-2 | 3.2 | … and that terminology varies across systems | (Fastabend et al., 2026b)<br>搜 “Empirical Analysis” | 普通 | (Fastabend, Zheng, et al., 2026) |
| ☐ | 3-3 | 3.2 | … According to | Fastabend et al. (2026b)<br>搜 “Empirical Analysis” | 句中：Omit Author | Fastabend, Zheng, et al. (2026)（作者名手动改） |
| ☐ | 3-4 | 3.2 | … In the same survey | (Fastabend et al., 2026b)<br>搜 “Empirical Analysis” | 普通 | (Fastabend, Zheng, et al., 2026) |
| ☐ | 3-5 | 3.2 | … “Lifting Unit”, “Lifter” and “Linear Unit” | (Fastabend et al., 2026a)<br>搜 “How would engineers” | 普通 | (Fastabend, Agovic, et al., 2026) |
| ☐ | 3-6 | 3.2 | … parametric and contextual criteria | (Fastabend et al., 2026b)<br>搜 “Empirical Analysis” | 普通 | (Fastabend, Zheng, et al., 2026) |
| ☐ | 3-7 | 3.2 | … classifications of existing assemblies | (Fastabend et al., 2026a)<br>搜 “How would engineers” | 普通 | (Fastabend, Agovic, et al., 2026) |
| ☐ | 3-8 | 3.3 | … Parts of the results are also reported in | Fastabend et al. (2027)<br>搜 “Accuracy, Ambiguity” | 句中：Omit Author | 同左 |

### 第 4 章

| ✓ | # | 节 | 前文（用来在 Word 里查找） | 原引用 | 类型 | 插入后应为 |
|---|---|---|---|---|---|---|
| ☐ | 4-1 | 4.1 | … units, gantry units and industrial robots | (Hesse & Malisa, 2024) | 普通 | 同左 |
| ☐ | 4-2 | 4.1 | … of the codebook is also described in | Fastabend et al. (2027)<br>搜 “Accuracy, Ambiguity” | 句中：Omit Author | 同左 |

### 第 5 章

| ✓ | # | 节 | 前文（用来在 Word 里查找） | 原引用 | 类型 | 插入后应为 |
|---|---|---|---|---|---|---|
| ☐ | 5-1 | 5.1 | … requests can produce different outputs | (Atil et al., 2024) | 普通 | 同左 |
| ☐ | 5-2 | 5.2 | … accuracies, including those of single runs | (Efron & Tibshirani, 1993) | 普通 | 同左 |
| ☐ | 5-3 | 5.2 | … BCa interval was formed for the differences | (Koehn, 2004; Berg-Kirkpatrick et al., 2012) | 普通 | (Berg-Kirkpatrick et al., 2012; Koehn, 2004) |
| ☐ | 5-4 | 5.2 | … interval no longer contains zero | (Hall, 1992, Section 3.12; Thulin, 2024, Sections 7.4.3 and 14.2) | 普通 | 同左 |
| ☐ | 5-5 | 5.2 | … were adjusted with the Holm procedure | (Holm, 1979) | 普通 | 同左 |
| ☐ | 5-6 | 5.2 | … all, unambiguous and ambiguous assemblies | (Bender & Lange, 2001) | 普通 | 同左 |
| ☐ | 5-7 | 5.3 | … can substantially affect LLM performance | (Sclar et al., 2024) | 普通 | 同左 |
| ☐ | 5-8 | 5.4 | … engine Tesseract to extract text from images | (Smith, 2007) | 普通 | 同左 |
| ☐ | 5-9 | 5.8 | … AI Foundry for GPT-5.5 and DeepSeek-V4-Flash | (Google Cloud, 2026; Microsoft, 2026) | 普通 | (Google Cloud, 2026a, 2026b; Microsoft, 2026a, 2026b) |
| ☐ | 5-10 | 5.8 | … from each page together with the page image | (Anthropic, 2026; Google, 2026) | 普通 | 同左 |

另外：3.2 节黄色的 `[citation]`（内部 DFC 资料）单独处理。

### 第 6 章（28.12.2026 新增）

| ✓ | # | 节 | 前文（用来在 Word 里查找） | 原引用 | 类型 | 插入后应为 |
|---|---|---|---|---|---|---|
| ☑ | 6-1 | 6.3 | … because reasoning cannot be switched off for Gemini 2.5 Pro | (Google Cloud, 2026)，黄色<br>搜 “Thinking” | 普通 | (Google Cloud, 2026c) |
| ☐ | 6-2 | 6.3 | … a phenomenon known as hallucination | (Huang et al., 2025)，黄色（下一版 Word）<br>搜 “Hallucination” | 普通 | 同左 |

## 7 新增：6.3 的 Google Cloud 引用（*Thinking*），具体步骤（28.12.2026）

这是一个新网页，和 5.8 引用的两个 Google Cloud 价格页不同。

### 7.1 在 Zotero 里新建条目

**方法 A：从剪贴板导入（推荐）**
1. 在 GitHub 打开 `thesis/zotero_import_thinking.ris`，点右上角的 “Copy raw file”。
2. 在 Zotero 里点 Datei → Aus Zwischenablage importieren（Strg + Umschalt + Alt + I）。
3. 点开新条目，和下表核对。

**方法 B：手动新建**
1. Zotero 工具栏点绿色加号（Neuer Eintrag）→ Webseite。
2. 按下表填写。

| 字段 | 内容 |
|---|---|
| Eintragsart | Webseite |
| Titel | Thinking |
| Autor | Google Cloud（**单栏**，不分姓和名；写法和两个价格页完全一样） |
| Titel der Website | Google Cloud Documentation |
| Datum | 2026 |
| URL | https://docs.cloud.google.com/vertex-ai/generative-ai/docs/thinking |
| Heruntergeladen am | 28.12.2026 |

作者栏如果分成两栏，点右边的小图标切换成单栏。

### 7.2 在 Word 里替换

1. 打开 `MA_Duanni_Wang_v1.2.docx`，Strg + F 搜 `switched off for Gemini`，找到 6.3 节 “Experiments.” 段里的黄色 “(Google Cloud, 2026)”。
2. 选中黄色部分，**连括号一起**删掉；保留前面的空格和后面的句号。
3. 光标停在原处，Zotero 选项卡 → Add/Edit Citation。
4. 输入 `Thinking`，选作者为 Google Cloud 的那一条，回车。不要选 “Cost of building and deploying AI models in Vertex AI” 或 “Partner models pricing”。
5. 如果新引用还是黄色，选中它，在 Start 选项卡把文本突出显示颜色设为 “Keine Farbe”。
6. Zotero 选项卡 → Refresh，参考文献表会自动加上这一条。

### 7.3 检查

- 6.3 显示 (Google Cloud, 2026c)；5.8 仍是 (Google Cloud, 2026a, 2026b; …)。a、b、c 由 Zotero 按标题字母顺序自动分配，不要手动改。
- 参考文献表里有三条 Google Cloud：Cost of building …（a）、Partner models pricing（b）、Thinking（c）。
- 如果 6.3 没有字母，说明作者写法和价格页不一致，回 Zotero 改成一样，再点 Refresh。

## 8 新增：6.3 的 hallucination 引用（Huang et al.），具体步骤（28.12.2026）

文献：Huang, L., Yu, W., Ma, W., Zhong, W., Feng, Z., Wang, H., Chen, Q., Peng, W., Feng, X., Qin, B., & Liu, T. *A Survey on Hallucination in Large Language Models: Principles, Taxonomy, Challenges, and Open Questions.* ACM Transactions on Information Systems. DOI 10.1145/3703155

### 8.1 导入 Zotero

1. Zotero 工具栏点魔术棒（Eintrag über Identifier hinzufügen）。
2. 粘贴 `10.1145/3703155`，回车。
3. 检查类型是 Zeitschriftenartikel，期刊是 ACM Transactions on Information Systems，共 11 位作者。
4. 检查年份：在线发表于 2024 年 11 月，正式刊期一般引为 2025 年。以出版社页面（https://doi.org/10.1145/3703155）上的刊期为准；如果是 2024，正文会自动显示 (Huang et al., 2024)，不影响使用。

不要用 arXiv 编号 2311.05232 导入，否则会变成 2023 年的预印本。

### 8.2 在 Word 里插入

1. 等下一版 Word 里出现黄色的 “(Huang et al., 2025)”；用 Strg + F 搜 `known as hallucination`。
2. 选中黄色部分，连括号一起删掉，保留前面的空格和后面的句号。
3. Zotero → Add/Edit Citation，输入 `Hallucination`，选 Huang 那一条，回车。
4. Zotero → Refresh。
