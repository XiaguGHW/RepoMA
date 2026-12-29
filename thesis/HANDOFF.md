# 论文写作交接文档

> 用途：新对话开始时先读这份文档，再读 `thesis/chapter_4.md`。第 4 章正文已写完，下一步写第 5 章。
> 更新日期：2026-11-10（含 4.3 草稿）

---

## 1 论文基本信息

- **题目**：LLM-based functional classification of engineering assemblies（Bosch Baugruppe 功能分类），硕士论文，英文撰写
- **研究所**：IKTD（Institut für Konstruktionstechnik und Technisches Design），与 BMG（Bosch Manufacturing Solutions）合作项目
- **导师（Betreuer）**：Jonas，互称 du
- **篇幅**：研究所一般规定 80 页，Jonas 认为少一些没关系；方法部分不用写太多，实验可以多一些。目标正文约 60–62 页（第 5 章从 24 页压缩到 16–18 页）
- **参考论文**：Anja 的硕士论文（同一导师、同一复用项目，研究 Handhabungsbaugruppen 的参数提取，用 Gemini 2.5 Pro）。她的写法是研究所认可的风格，可以引用她的论文作为前序工作（具体怎么引用问 Jonas）
- **研究流程（中期报告的五步）**：Testbasis & Codebook → Labeling-Workshop → Workshop-Auswertung → LLM-Experimente → Ergebnisbewertung

## 2 最终目录（正文约 60–62 页）

| 章 | 标题 | 页数 |
|---|---|---|
| 1 | Introduction（Motivation, Problem Statement, Objectives and Research Questions, Structure） | 4 |
| 2 | State of Research（2.1 Functional Classification of Assemblies / 2.2 Technical Documentation / 2.3 LLMs and Multimodal Models / 2.4 Prompt Design / 2.5 Human Annotation and Reference Labels / 2.6 Related Work and Research Gap） | 13 |
| 3 | Methodology（3.1 Research Design，可简要对应 DRM / 3.2 Comparison Strategy / 3.3 Validity and Reproducibility） | 3 |
| 4 | Labeling Workshop and Ground Truth | 10 |
| 5 | Experimental Evaluation（5.1 Setup and Configurations / 5.2 Ground Truth Revision and Evaluation Metrics / 5.3 Prompt Design / 5.4 Input Representation / 5.5 Final Configurations and Stability / 5.6 Performance Across Ambiguity Regimes/ 5.7 Error Analysis / 5.8 Average Cost per Assembly / 5.9 Summary） | 16–18 |
| 6 | Discussion and Conclusion（19.12. 定：Answers to RQ1–RQ3 / Limitations / Implications and application（BMG，Bosch Assembly Assistant 简短，待确认）/ Conclusion and outlook）；原第 6–8 章合并，不再单独写 Prototype 章和第 7、8 章 | 待定 |

- 第 5 章页数分配：5.1 约 1 / 5.2 约 2 / 5.3 约 1.5 / 5.4 约 1.5 / 5.5 约 2.5 / 5.6 约 1.5 / 5.7 约 2.5 / 5.8 约 1 / 5.9 约 0.5；按类别的 P/R、完整 CI、全部配对检验、Prompt 原文放附录。5.5 只用 115 个 × 10 次；5.6 合并 185 个，E1、E2、M 分开报告（按装配体计算），与 115 个的比较只用一句话交代
- 不写 BMG 现状调查（Jonas 说 Anja 写得太多了，这次不用）
- Workshop 单独一章（第 4 章），实验评价单独一章（第 5 章），这是 Jonas 的要求
- 研究所要求的论文结构是 DRM（RC / DS I / PS / DS II），但不按 DRM 重排目录，只在 3.1 用一两句话说明对应关系

## 3 第 4 章结构与进度

| 小节 | 内容 | 页数 | 状态 |
|---|---|---|---|
| 章节导语 | 目的 + 内容顺序，Anja 风格（一段 3–6 句，用 first / subsequently / concludes，不列小节编号），提到 GT 迭代形成、最终复核在第 5 章 | – | ✅ 已写 |
| 4.1 Assembly Dataset | ①概述 ②领域范围 ③选样标准 ④数据来源 ⑤类别分布（表 4.1）⑥初始标签 | 1.5 | ✅ 已写 |
| 4.2 Classification Scheme and Codebook | 4.2.1 Classes（图 4.1 七类示意图、表 4.2）/ 4.2.2 Decision Logic（图 4.2 流程图） | 2 | ✅ 已写 |
| 4.3 Workshop Design and Implementation | 设计：目标、Excel 模板（五个字段）、用时记录；实施：四次 Workshop、16 名参与者、流程 | 1.5 | ✅ 已写 |
| 4.4 Evaluation Procedure | 两人复核流程、E1/E2/M 判定规则、Krippendorff's α 的选用理由和计算范围 | 1.5 | ✅ 已写（待办见 chapter_4.md 末尾） |
| 4.5 Results | 4.5.1 GT Review and Regime Distribution / 4.5.2 Inter-Annotator Agreement / 4.5.3 Annotation Time | 2.5 | ✅ 已写（4.5.1 ③ 的 [reason] 待补） |
| 4.6 Implications for the LLM Evaluation | 按 Regime 分别评价、Allowed-Label-Set Accuracy、人工用时作基准、过渡到第 5 章 | 1 | ✅ 已写 |

正文写在 `thesis/chapter_4.md`，图在 `thesis/figures/`。

## 4 已确认的事实

### 数据集
- 共 199 个装配体：主数据集 129 个（主要实验）+ 补充数据集 70 个（补充实验）
- 领域：BMG 的 Handhabungstechnik；BMG 自行设计制造的非标主装配体和子装配体，不含整个工位和外购件
- 来源：Teamcenter 和 DFC，近约五年的项目，来自德国、中国、土耳其等多国 BMG 项目
- 选样要求：必须有 CAD 数据、技术图纸、结构化 BOM；大多数还有决定主功能的执行器（Aktor）的数据表（不是传感器）
- 补充数据集是为了让整体类别分布更均衡（Jonas 的指令：从主装配体清单中随机选取，按名称识别类别，标签按 Codebook 而非名称确定）。正文只写一句，不展开
- 每个装配体的资料：德文和英文名称、至少 5 张 CAD 截图（1 张等轴测视图 + 4 张从四角拍摄的视图）、技术图纸、BOM、数据表
- DFC = Documentation Tool for Customers：把 SAP 和 Autodesk Vault 中的 BOM、项目结构与技术文档关联起来（有官方文件可引用）。DFC 缺少文档时，从 Teamcenter 生成图纸、导出 BOM
- 人和 LLM 获得的信息相同（名称 + 资料），LLM 的资料只是转换成不同文件格式，并尽量保证各格式信息量一致

### 类别分布（表 4.1，最终分布之后可能还会微调）

| 类别 | 主数据集 | 补充数据集 | 合计 |
|---|---|---|---|
| Gripper | 20 | 10 | 30 |
| Linear Unit | 21 | 10 | 31 |
| Rotary Unit | 18 | 10 | 28 |
| Robot | 20 | 10 | 30 |
| Multi-Axis System (Gantry) | 17 | 5 | 22 |
| Combined Unit | 24 | 5 | 29 |
| None of the Available Classes | 9 | 20 | 29 |
| 合计 | 129 | 70 | 199 |

### Codebook（`workshop/Codebook_Baugruppenklassifikation_V2.md`）
- 七个类别；类别名称最终改回 **Kombinierte Einheit → Combined Unit**（V2 文件中叫 Umsetzeinheit，论文不用这个名称）
- 按主导主功能（dominierende Hauptfunktion）分类；统计旋转执行器 R 和平移执行器 T，按决策表确定类别；Case A（R=0, T=0：判断有无夹持功能）、Case B（R=0, T≥2：龙门测试三项）；八个边界案例
- 四次 Workshop 都用同一版本，**论文不提版本更迭和修订次数**（是否写“与导师共同制定”之后问 Jonas）
- Codebook 规定的五个记录字段：① Baugruppenklasse（必填）② Konfidenz：sicher / eher sicher / eher unsicher / unsicher（必填）③ Zweitwahl（有歧义时）④ Ausschlaggebende Quelle（未仅凭 Excel 列表判断时）⑤ Notiz（不确定、选第 7 类或填了第二选择时）
- 时间预算：每个装配体约 2 分钟
- 最低信息要求：仅凭名称和图片不够，至少查阅一种 Teamcenter / DFC 资料
- 第 7 类不能作为困难或歧义情况的退路
- 第 7 类的典型例子：机架、旋转支臂上的操作面板、传感器单元

### Workshop
- 共四次 Workshop，16 名参与者：4 名工程师、12 名学生（与中期报告一致）
  - 前三次：11 人（4 名工程师、7 名学生），每人标注 129 个中的一部分，合起来覆盖全部 129 个
  - 第四次：另外 5 名学生（不在前三次的 7 人中），每人标注全部 70 个
- 论文整体描述 16 人，不单独强调第四次（流程、Codebook、模板都相同）
- 每个装配体由 5–10 人独立标注（已核实；正文只写这一句，不展开分组。25.12. 用户更正：只有部分工程师只标注了 32 个装配体，其他工程师标了更多；这 32 个是学生组有分歧的装配体。比较工程师和学生用时时注意这一点）
- 先用约 10 分钟阅读 Codebook，再分类；可以在 Teamcenter 和 DFC 中查资料
- 用时由 Excel 模板自动记录时间戳；没有剔除异常值，也没有计算中位数。4.3 只写“由时间戳得出处理时间”，不写计算细节；4.5.3 暂定只报告平均值，用户之后审阅数据再决定是否补充
- Excel 模板实际有备注（Notiz）列；PPT 里的模板图没有这一列，图 4.3 需补一列或在图题中注明是简化示意
- 正文用 “individually” 即可，不用强调参与者之间不讨论
- Workshop 目标：验证分类体系 + 记录人工分类结果和用时

### Ground Truth（三阶段迭代）
1. **初始标签**：根据 Teamcenter 中的名称和资料，经人工初步审核得出（一部分由导师提供、一部分由作者整理；论文只统一写一句，不区分来源）
2. **Workshop 后复核**：两人对照 Codebook 和原始资料复核，划分 E1/E2/M → 第 4 章的 α 和 Regime 分布基于这一版
3. **LLM 实验后复核**：发现有些 GT 是 LLM 对了而当时复核遗漏的，又修正了一些 → 写在 5.2，需透明说明：触发条件、复核规则（依据资料而不是 LLM 答案）、修改数量、统一用于所有配置；建议做修正前后的敏感性分析；Limitations 里说明可能偏向 LLM

### Regime（歧义分类）
- **E1（eindeutig）**：全体一致，复核后确认 GT 符合 Codebook
- **E2（eindeutig）**：有少数不同意见，复核后仍判定为明确，GT 符合 Codebook
- **M（mehrdeutig）**：有不同意见，复核后允许多个标签
- 英文用词要统一，建议用 “ambiguity regime” 或 “agreement category”，并在第一次出现时定义；要说清 E2 和 M 的区别
- M 类的多个允许标签：对意见不一致的装配体，人工对照资料和 Codebook 分析得出

### 结果数据
- Krippendorff's α 基于全部 199 个装配体（中期报告 PPT 标注为 129 个是错的）：E1+E2 = 0.808（22.12. 用户确认的最终值，旧值 0.806）；E1+E2+M = 0.751；M 单独 = 0.463（不一定写进论文）
- 平均用时（基于 199 个，含第四次研讨会）：工程师 31 秒/个，学生 42 秒/个
  - ⚠️ 24.12.：用户回忆第一次研讨会没有记录时间，从第二次才开始（待 Jonas 确认）。若属实，“基于 199 个”不对，要改 4.3（时间戳）、4.4 最后一句、4.5.3，并核对 5.8 的人工用时；ICED 论文第 67 段也写了 31 / 42 秒，未说明范围。
- 典型歧义案例：**Hubeinheit**（不是 Codebook 里的例子，是复核时遇到的）——名称暗示 Linear Unit，但有一个次要旋转部件间接实现升降，所以是 M，允许 Linear Unit 和 Combined Unit → 放在 4.5.1

## 5 写作规则与风格决定

- **语言**：英文；不用 I/we/man，用被动语态或 “this thesis / this study”；避免填充词和最高级（also, very, extremely, clearly …）
- **交付格式**：每段英文后附中文对照（用户要求）
- **章节导语**：Anja 风格，一段，先说目的，再用顺序词概述内容，不列小节编号
- **段落开头**：不用加粗的引导词，用清楚的主题句开头
- **缩写**：第一次正式讨论时写“全称（缩写）”，不写 hereinafter；BMG、LLM 等在第 1 章已定义，第 4 章直接用缩写；DFC 在 4.1 定义；顺带提到的术语只写全称
- **三级标题**：只在内容超过约 2 页、有并列部分时使用（第 4 章只有 4.2 和 4.5 分三级）
- **结构**：方法与结果分开写（4.4 评价方法 / 4.5 结果），不完全照搬演讲顺序
- **类别名称与顺序全文统一**：Gripper, Linear Unit, Rotary Unit, Robot, Multi-Axis System (Gantry), Combined Unit, None of the Available Classes（表 4.1、表 4.2 都按这个顺序；正文第一次写 “Multi-Axis System (Gantry)”，之后可简称 Gantry）
- **Krippendorff's α 分三处写**：第 2 章（2.5）介绍概念和阈值（≥ 0.800 可靠，0.667–0.800 只能得出初步结论）；4.4 写选用理由和设置（多名标注者、每个装配体标注者不同、名义尺度、计算范围）；4.5 报告结果和解释。建议同时报告全部 199 个的原始 α 作为对照，因为只对 E1+E2 计算会偏高
- **Limitations**：集中写在 Discussion 的局限小节，按数据集 / Workshop 与 GT / 实验 / 原型组织；结果章节中只用一句话提醒前提
- **图表位置**：放在第一次引用的段落之后

## 6 图表

| 编号 | 内容 | 文件 / 状态 |
|---|---|---|
| 表 4.1 | 类别分布（主 / 补充 / 合计） | chapter_4.md |
| 图 4.1 | 七类示意图（用户自己的 PPT 图）。**需要改**：N 值仍是 129 个时的数字（改成 199 个的数字或删掉 N）；“Multi-Achs-System” 改成英文 “Multi-Axis System”；类别顺序与表 4.1、4.2 统一 | 用户自制 |
| 表 4.2 | 类别、判据（R/T）、主功能；表注说明 R、T 的含义并指向 4.2.2 和附录 A | chapter_4.md |
| 图 4.2 | 分类决策流程图（竖版，R 和 T 都按降序，类别统一为浅蓝底深蓝粗体） | `thesis/figures/fig_4_2_decision_flowchart.*`（.dot 是 Graphviz 源文件） |

## 7 待确认 / 待补充

- 附录编号：A 为 Codebook 全文，B 为实验设置，C 为 Prompt 原文，D 为补充结果，E 为修订前 GT 的敏感性分析。
- [ ] DFC 官方文件的引用格式；Teamcenter 与 Autodesk Vault 的关系（BMG 是否两者都在用）
- [ ] 4.1 中“操作类装配体是 BMG 非标设备的核心组成部分”这一理由，向 Jonas 确认
- [ ] 4.2 是否写“Codebook 由作者与导师共同制定”，问 Jonas
- [x] 表 4.1 保留复核前的原始分布，不修改；4.5.1 不报告复核后的类别分布范围。类别 × regime 的表只在第 5 章放一次（最终版 GT）
- [x] 每个装配体由 5–10 人标注（已核实）
- [x] α 和 Regime 分布已基于 199 个（α 见第 5 节“结果数据”，Regime 分布见 `thesis/classification_data_and_revision_statistics.md`）
- [x] 用时 31 秒 / 42 秒已基于 199 个
- [ ] 4.4：α 是在 Excel 中用公式手动搭建计算的（名义尺度，按 Krippendorff 的方法）。用 Python（如 `krippendorff` 包）独立复核一次，确认两边结果一致；正文写 “calculated in Excel following Krippendorff's procedure for nominal data”，复核后可补 “verified with …”
- [ ] 讨论点（4.6 不写，放第 6 章 Discussion）：组合单元 27 个中有 20 个是 E2（个别参与者选了其他类别，但复核后按 Codebook 仍归为组合单元）。4.5.1 只报告数字；另一个可讨论的点：M 有 27 个在主数据集，补充数据集只有 1 个
- [x] 4.4 ⑦ / 4.5.3：部分工程师只标注了 32 个装配体（学生组有分歧的那些），其他工程师标了更多（25.12. 更正）。当时的决定：正文不说明；按 regime 比较用时也不写
- [x] 第 5 章实验设计（已确认）：
  - 预实验：14 个主数据集装配体（每类 2 个；按最终版 GT 为 7 E1 / 3 E2 / 4 M，中期报告 PPT 中的 7 / 4 / 3 基于旧版 GT；第三阶段修订未涉及这 14 个），比较输出格式 L1–L4（L1 只输出主标签；L2 + 备选标签和歧义判断；L3 + “无法判断”选项；L4 合并龙门与组合单元），选定 L1。这 14 个之后不参与评价 → 第 5 章评价基于 185 个（主数据集 115 + 补充数据集 70），5.1 必须说明与第 4 章 199 个的差别
  - Prompt 比较：P1 基础（类名）/ P2 + 类别定义 / P3 + 决策逻辑 / P4 + 例子和例外，在 115 个上比较，模型为 Claude Haiku 4.5、Claude Opus 4.8、Gemini 2.5 Flash、Gemini 2.5 Pro → 选定 P3
  - 输入形式比较（P3）：PDF（全部 PDF 文件）/ 图片（CAD 截图、DFC 结构、PDF 转成的页面）/ 文本（从 PDF 和图片中提取的原始文本），同样 4 个模型；图片中的文本用开源 OCR 工具 Tesseract 提取
  - 稳定性：P3，在 115 个上各 10 次：Claude Haiku 4.5 PDF、Gemini 2.5 Pro PDF、GPT-5.5 图片、DeepSeek V4 Flash 文本。Gemini 2.5 Flash PDF 也跑了，但不写：选择原则是每个厂商一个模型 + 一个开源模型，Google 选了在前面比较中更好的 2.5 Pro。GPT-5.5 试过 PDF 输入，但无法确认 PDF 内容实际如何被处理
  - 模型接入（Bosch 内部模型目录）：GPT-5.5 和 DeepSeek-V4-Flash 通过 Azure OpenAI 端点调用；Claude 和 Gemini 通过 Vertex AI 调用。GPT-5.5 用图片输入的理由：Azure OpenAI 上 PDF 输入在服务器端被转成提取文本 + 页面图片，处理过程不透明（且部分端点会忽略 PDF），所以在本地把 PDF 页面转成图片；DeepSeek-V4-Flash 是导师要求纳入的开源（open-weight，MIT 许可）模型，只支持文本输入和输出，所以用文本输入。实验用的版本是 2026-04-23 的（文件名 deepseek-v4-flash-2026-04-23，即 4 月发布的版本，不是 7 月的 0731 正式版）
  - 补充数据集验证：上述 4 种配置在 70 个上各运行一次；合并结果为 `185BG_Ergebnisse/PPT_Ready_185BG_4_Models.xlsx`
  - 指标与统计（见 `docs/evaluation_metrics_update/Update_Evaluationsmetriken.html` 和 `Notizen_Literatur_und_Mail.md`）：主指标 Allowed Accuracy；Allowed Precision / Recall（按 7 类 Macro 平均，自定义扩展，依据 Sokolova & Lapalme 2009）；F1 只算 Strict（Macro-F1 定义按 Opitz & Burst 2019 说明）；所有值给 95% Bootstrap 置信区间（115 个装配体有放回抽样 2000 次，每次带上该装配体的全部 10 次运行；Efron & Tibshirani 1993，Miller 2024）；模型差异用配对 Bootstrap（Koehn 2004，Berg-Kirkpatrick et al. 2012）+ 每个指标单独做 Holm 校正（Holm 1979，Bender & Lange 2001）
  - 注意：原分析是 5 个模型、10 对比较；不写 Gemini 2.5 Flash 后只剩 4 个模型、6 对，Holm 校正要按 6 对重新算。指标名称已定：第一次出现（4.6 ③）写全称 “Allowed-Label-Set Accuracy (hereafter Allowed Accuracy)”，之后统一用简称 “Allowed Accuracy”；Precision / Recall 同样写 “Allowed Precision / Allowed Recall”
  - 章节顺序：Prompt → 输入形式 → 总体表现与稳定性 → E1/E2/M → 错误分析 → 70 个验证 → 成本 → 小结
  - 中期报告 PPT 中的准确率基于旧 GT，论文中要用最终版 GT 重新计算的结果（可能是 `Evaluation_Allowed_Strict.xlsx`）
- [x] 最终配置里 Anthropic 选 Haiku 而不是 Opus：Opus 成本太高，不适合重复运行（Opus 在 Prompt 和输入比较中的结果照常报告）
- [ ] 第 5 章：实验是否在 Bosch Assembly Assistant 中运行（影响第 6 章的位置和写法）
- [x] 第三阶段 GT 修正的数量（见 `thesis/classification_data_and_revision_statistics.md`）：B → C 有 2 个主标签改类别（Excel 行 8、43），7 个 regime 变为 M（5 个 E1 → M，2 个 E2 → M，均在主数据集），另有几行 M 的其他允许类别有变化（如行 113、125、129）
- [x] Excel 行 112（0804EN7325）：原表在 B 和 C 中都标为 M，但没有其他允许类别（原表就是空白）。决定：按 E2 处理，GT 为 Kombinierte Einheit。调整后 B 阶段为 E1 122 / E2 49 / M 28，C 阶段为 E1 117 / E2 47 / M 35
- [x] Excel 行 43（0804GE7738）在 B 阶段也是 M 且没有其他允许类别。决定：B 阶段保持 M，因为 C 阶段确认它有歧义（C：Rotationseinheit + Kombinierte Einheit）
- [ ] 德文名称栏显示为数字的行（24、44、57、58、60）：确认研讨会模板和 LLM 输入里这一栏是否也是数字；如果是，第 5 章说明输入信息不完整
- [ ] 研究问题（RQ）还没定，可以根据实验拟 2–3 个
- [ ] Jonas 的 2-Pager 用了用户的实验结果，论文中如何引用，问 Jonas（2-Pager 只用了 Haiku 和 Gemini 2.5 Pro 两个模型，不写 Gemini 2.5 Flash 不影响它）
- [ ] 写 5.5 前重算配对 Bootstrap 的 Holm 校正：只比较 4 个模型（6 对），每个指标单独校正；各模型自己的 95% 置信区间不受影响，不用重算

## 8 4.3 草稿（已与用户讨论确认）

**4.3 Workshop Design and Implementation**

The labeling workshop pursued two objectives: to validate the classification scheme on real assemblies and to record human classifications together with the time required for each assembly. The recorded classifications form the basis of the ground truth, while the processing times serve as a reference for assessing the efficiency of the LLM-based classification in Chapter 5.

标注 Workshop 有两个目标：用真实装配体验证分类体系，以及记录人工分类结果和每个装配体所需的时间。记录的分类结果是参考标签的基础，用时则作为第 5 章评价 LLM 分类效率的参照。

Classifications were recorded in an Excel template with one row per assembly (Figure 4.3). For each assembly, participants had to enter the class and their confidence on a four-level scale ranging from *certain* to *uncertain*. If a second class was also plausible, it was entered as a second choice; if the decision was based on documents beyond the information provided in the template, the decisive source, such as the 3D view, the drawing or the bill of materials, was noted. A short note was required for uncertain classifications, for the class *None of the Available Classes* and whenever a second choice was given. The confidence thus captures uncertainty, whereas the second choice captures ambiguity between classes. A timestamp was recorded automatically for each entry, from which the processing time per assembly was derived.

分类结果记录在 Excel 模板中，每个装配体一行（图 4.3）。参与者必须为每个装配体填写类别和置信度，置信度分为从“确定”到“不确定”四个等级。如果另一个类别也合理，就填入“第二选择”；如果判断依据超出了模板中提供的信息，就注明起决定作用的资料来源，例如 3D 视图、图纸或物料清单。对于不确定的分类、归入“不属于任何可用类别”的装配体，以及填写了第二选择的情况，还需写一条简短备注。因此，置信度记录的是不确定性，第二选择记录的是类别之间的歧义。每条记录都会自动生成时间戳，由此得出每个装配体的处理时间。

The workshop was conducted in four sessions with a total of 16 participants, comprising six engineers and ten students. All sessions followed the same procedure. Participants first read the codebook for approximately ten minutes to establish a common basis for the classification. They then classified the assemblies individually, using Teamcenter and DFC for further research where required, with a time budget of approximately two minutes per assembly. Each participant classified a subset of the assemblies, so that each assembly was classified independently by five to ten participants.

Workshop 分四次进行，共 16 名参与者，其中 4 名工程师、12 名学生。各次 Workshop 采用相同的流程。参与者先用约 10 分钟阅读 Codebook，为分类建立统一基础；随后独立对装配体分类，必要时可在 Teamcenter 和 DFC 中查阅资料，每个装配体的时间预算约为 2 分钟。每名参与者分类一部分装配体，每个装配体由 5 至 10 名参与者独立分类。

*Figure 4.3: Simplified structure of the classification template used in the labeling workshop*（用 PPT 中的模板示意图，去掉 BMG 页眉页脚；补上 Note 列或保留“Simplified”）

## 收尾待办（最后整理附录和参考文献时做）

- [ ] Fastabend et al. (2027)（ICED 2027，已提交）：标题已知（*Accuracy, Ambiguity and Agreement in Functional Human- and LLM-Based Mechanical Assembly Classification*，23.12.）；向 Jonas 确认作者名单，补全 `references_ch4_ch5.md` 末尾的条目并录入 Zotero。正文引用（3.3 末尾、4.1）已写好。
- [ ] Word 中的纯文本引用换成 Zotero 引用。
- [ ] 附录 A–E 整理。
- [ ] AI 使用声明：定稿时问 Jonas 哪些用途要写，再改。现有版本只写了语言润色/翻译、图、代码；还需考虑：起草和修改正文段落、辅助结果分析（如 77 个错误 BG 的原因归类）、是否用过 ChatGPT。
- [ ] 附录：M 类允许标签组合的分布表 → 已做好，`thesis/Anhang_Verteilung_M.md`，整理附录时放入。
- [ ] 附录：标注用时箱线图（工程师 / 学生，第 22 页 4.5.3，已回复 Jonas 会补）。需要公司电脑上的研讨会 Excel（每条分类的用时）；**12 月底 Bosch 账号到期前**运行脚本出图。脚本已写（25.12.）：`scripts/19_annotation_time/`，命令见 `tools/commands.md`。
- [ ] 第 6 章：讨论 BG 落入 E1/E2/M 的原因，以及哪些有数据支持（已回复 Jonas）。
- [x] Claude 的 temperature：用户 23.12. 确认，实验实际用的 connector 已改过，温度确实为 0。仓库里的 `scripts/llm_connector_with_prompt_caching.py` 是旧版（temperature 0 时不发送参数），不代表实验所用版本。

## 第 1–3 章待办（23.12. 从 chapter_1-3.md 移来，已完成的已删）

- [ ] 3.2 ①（只在本地 Word 里）：DFC 那句按内部来源改写，并在 Zotero 添加该内部来源的引用。
- [ ] Zotero：加入第 1–3 章新用到的文献（Fastabend 2026a/b/c、Brière-Côté、Karhunen、Mustonen & Harkonen、Løkkegaard、Hesse & Malisa、Pahl、Krippendorff、Efron 1987、Cohen 1960、Fleiss 1971、Meltzer、Elhambakhsh、Grandi & Riquelme、Gao、Liu、Shahwan 等），再在 Word 里插入引用。
- [x] 第 3 章章引言（23.12. 已写）。
- [ ] Gao et al.（KDH-CAD，*Computer-Aided Design* 202, 104158）：正文暂写 2026（23.12.）；在期刊页面确认该卷年份是 2026 还是 2027，再统一正文和参考文献。

## 扩充候选（24.12.2026，待用户选择）

r41 正文第 1–5 章共 40 页（5.9 和第 6 章未写）。按价值排序：
1. 4.5 结果：按类别的一致性、标注用时箱线图（M 类组合表放附录，用最终参考）（+1.5–2 页，用时数据在公司电脑）
2. 5.7：人工分错的原因、例子配图（+1–1.5 页；对照表第 22、23 条）
3. 只看名称的基线（+0.5–1 页；对照表第 15 条）
4. 2.7：相关研究对比表，再补几篇（+1–1.5 页）
5. 2.1 / 2.2：复用与分类方法、功能信息在文档中的位置（+0.5–1 页）
不扩充：2.6、3.1–3.2、5.2、5.8。

## 名称基线：试跑发现（25.12.2026）

- 试跑：Gemini 2.5 Pro，P3，只给名称，5 个 BG，分类都在允许标签内，把握都是 100 %。
- 理由是编造的：0804BR4641（名称 “robot / Roboter”）写 “Die visuelle Darstellung eines Gelenkarmroboters bestätigt diese Zuordnung eindeutig”，但没有发送图片（promptTokensDetails 只有 TEXT，2,054 token）。0804FC1588（“gantry / Portal”）写出具体轴数和两侧导向。
- 用途：第 6 章讨论（理由和把握程度不能证明依据来自资料）；5.7 用理由判断错误原因时须与资料对照，并在局限中说明。等 185 个 BG 正式结果后再写。

## 标注用时（25.12.2026，公司电脑上已出图 `Boxplot_Annotationszeit.png`）

- n：工程师 169，学生 682，共 851 条；平均 31.4 / 42.4 s（与正文一致）。中位数约 17 / 21 s（从图上估读，待终端精确值）。
- 待写：4.5.3 加中位数和四分位数、引用附录图；4.3 写明时间只有部分研讨会有（待 Jonas 确认是否从第二次开始）。

- 25.12.：4.3（32 个 BG 的句子）、4.4（mean and median）、4.5.3 已改入 chapter_4.md，尚未进 Word。4.5.3 中位数已按最终图填入（18 / 21 s）。 附录 E（不是 C，C 是随机基线）图用直方图，图注：Distribution of the annotation time per assembly for engineers and students. Each bar shows the share of the classifications in the respective group that fall within an interval of 10 s.
- 25.12.：用户说明 851 是**有效**用时记录数；无效值的剔除标准未知，待问（若知道，在 4.4 补半句）。851 少于总判断数，可能因剔除无效值，不能单独证明第一次研讨会没有计时。
- 25.12.：每人的第一个 BG 无用时（时间戳在填类别时生成），已写入 4.4。其他剔除标准（过长、缺失）仍待用户确认。
- 25.12.：用户确认第一场研讨会没有计时、休息造成的超长用时已剔除；已写入 4.3 / 4.4。“约 1250 次判断”是推算值（185 BG 有 1,146 次，按 199 BG 折算约 1,230），不得写入论文。剔除的时间界限未知。
- 25.12.：附录 D 的 prompt P1–P4 用户已确认文件，自己加入附录，不用再问。用时部分（4.3 / 4.4 / 4.5.3）完成，直方图由用户放入附录 E。
- 25.12.：人工 Macro-Recall 89.1 已在 Excel 核对，表 5.4 不改。
- 25.12.：raw_text_manifest.xlsx 中搜不到 SKIPPED_BY_OPTION_IMAGE_FOLDER → 没有使用 --skip-image-folders，附录 B.3 文本描述已确认。
- 25.12.：用户说明 Opus 4.8 与 GPT-5.5 一样只能用默认温度（5.1、附录 B.2 已改，尚未进 Word）；最大输出 token 为 8,000 或 10,000（附录 B.2 已改）。
- 25.12.：表 B.1 三个模型名称已由用户确认。附录 B 待确认只剩：图片每 15 张一组、推理设置、价格、是否写 Model Farm。
- 25.12.：图片输入逻辑按公司脚本确认：按文档/页码排序，一次请求全部发送（不再 15 张一组），仅在被拒绝后按 10 页 → 逐页减到 4 页 → 丢弃最大文档缩减；附录 B.3/B.4 与 5.1（as far as possible）已改。
- 25.12.：推理设置没改过；图片结果全部用新版脚本（整包发送）跑。附录 B.2/B.3 已确认。
- 25.12.：附录 B.5 价格已对照公开标价；补 Gemini 2.5 Flash 一行和缓存输入一列；表 5.6 注补“缓存输入按较低价格计”（否则按表中 token 重算 GPT 得 0.098 而不是 0.089）；5.8 recalculated → estimated。
- 25.12.：附录 B 完成（写 internal model gateway，不写 Model Farm）。尚未进 Word。
- 25.12.：运行概览表从 chapter_5_R3.md 移到 appendix_B.md，编号改为 B.2，加“仅名称”一列（原来与模型表同为 B.1）；价格表改为 B.3；表 B.1 去掉过时的“Used in”列。
- 25.12. **Word 新基础：用户的 v0.4（含 56 处 Zotero 引用）→ v0.5。** 以后不再用 baue.sh 重新生成，只用 `tools/word_patch/` 的方式在用户最新的 Word 上改段落，并核对 Zotero 字段前后一致。v0.5 已含 25.12. 之前全部改动和附录 B、C、E；黄色待补：附录 D prompt、图 E.1 直方图、表 E.5 未校正 p 值（公司电脑 Differenzen_Mensch_LLM_R3.xlsx）。
- 仍是纯文字、不是 Zotero 字段的引用：2.6 的 (Beyer et al., 2020; Shankar et al., 2020)；第五章全部；附录 B.3 的 Smith, 2007。
- 25.12.：图表目录和图表标题的缩进太大（模板 3 cm）、页码掉到下一行 → 收到用户下一版 Word 后运行 tools/word_patch/fix_verzeichnis.py（只改样式）。
- 25.12.：未校正 p 值已收到并核对；收到用户下一版 Word 后运行 tools/word_patch/fill_pwerte.py（填 E.5、E.6）和 fix_verzeichnis.py。
- 25.12. **Word v0.6 = 用户的 v0.5（68 处 Zotero 引用，第 1–5 章和附录 B 全部完成）+ fill_pwerte、fix_verzeichnis、format_prompts、fix_ausrichtung。** 之后以用户最新的 Word 为基础。
- 25.12. 晚：2.4、5.1、5.3 的 prompt 描述已按附录 D 的真实 prompt 改正（P4 = 改写版，规则更详细 + 4 个例子；细节不写）。Word v0.7 = v0.6 + 这三处。
- 封面 Abgabetag 仍为 01.12.2026，要用户核对。
- 25.12. 晚：5.6 新增“Gemini 与歧义”一段（批注 17 完成）；**尚未进 Word（v0.7 之后）**。
- 25.12. 晚：图片结果已查：用户确认评估用的文件（02_Input_P3）里没有 batch，是新脚本的结果，5.4 / 附录 B 不改。剩余小核对：信息过载的 12 个 BG 的原因最初取自 10 月分批运行的 Reasoning（9 个只在图片输入出错，KE7723 图片+文本，KK0664 PDF，JW4969 最终配置），要在新图片结果里抽查 3 个 Reasoning（0804CC2134、0804GD6171、0804FC1588）。
- 25.12. 晚：批注 20、21 完成；5.7 信息过载句改为“9 von 12 nur bei Bildeingabe”（尚未进 Word v0.7）。剩：1（问 Jonas）、22（人工错误原因）、23（图片）、5.9。
- 25.12. 晚：批注 22 完成（5.7 人工错误原因）。依据：公司电脑 Fehlerauswertung 两张表的代码（照片可见约 95 处，约三分之二为 3a/3b 规则用错；对照较早的参考标签，且未拍全 → 正文只写 most，不写数字）。参与者姓名不进仓库。
- 25.12. 晚更正：Fehlerauswertung 覆盖两批（第 2–131 行 = 第一批，WS4 表 = 第二批），不是只有一部分。照片可见约 158 处错误，其中 94 处（约 60 %）为 3a/3b；去掉代码 1（参考标签错）后约三分之二。正文已删 “For part of the dataset”。
- 25.12. 晚：批注 1 完成（沿用现有格式）；0804GE7738 新图片结果的理由已由用户确认；5.9 初稿写入 chapter_5_R3.md（待用户确认，尚未进 Word）；批注 23 的两张图（0804GE7738、0804LR0554）由用户放进 Word 后发来。
- 25.12. 晚 **Word v0.8** = 用户上传的 v0.7（文件名仍叫 v0.4）+ patch_v08.py：5.6 Gemini/歧义、5.7 信息过载与人工错误原因、图 5.5（例子，本地 /tmp/cad）、成本图改 5.6、5.9。第五章 25 条批注全部完成。以后以用户最新 Word 为基础。
- 待用户确认：5.7 “Grippers and robots were recognised almost without errors by both” 不准确（人工 Gripper 只有 86.9 %；机器人 GPT 91.7 %、DeepSeek 93.9 %）；AI 声明被用户改成 “assisting with modifying and debugging”，与实际（部分评估脚本、正文草稿由 AI 生成）不符，已提醒。
- 25.12. 晚 **Word v0.9**（最新）= v0.8 + 5.7 夹爪/机器人一句 + AI 声明如实改写（用户同意；最终措辞按 IKTD 规定 / 问 Jonas）。
- 25.12. 晚 **Word v1.0**（最新）= v0.9 + `tools/word_patch/patch_v10.py`：第六章全部、1.4、图 1.1 / 6.1、目录和图目录。6.2 的 7 处引用是从 2.x 复制的 Zotero 字段（新 citationID）。待补：图 6.2 截图（黄色占位）、AI 声明（用户与 Jonas 确认）、软件的 AI 使用说明。用户决定：摘要目前不放（草稿在 abstract.md）；封面由 IKTD 固定；3.2 DFC 引用已完成。
- 26.12.：5.1 补 “(details in Appendix B)”，用户已在自己的 Word 里手动加；用户在 v1.0 之后还加了引用 → 下次改 Word 必须用用户最新文件。
- 26.12.：图 5.2 重画（顺序同表 5.4，人工在最上，去掉灰带），图注缩短 + Note；用户在自己的 Word 里替换。
- 26.12.：表 E.6 改成 “More accurate / Less accurate” 三块（`Table_E6_new.docx` 发给用户自行粘贴）。
- 26.12.：4.2 补充分两批的原因（第一批 = 已有数据 + 作者补充；第二批 = 作者后来补充），初始标签来源相应改；5.1 加 (Section 4.2)。用户在自己的 Word 里手动改 4 处。
- 27.12.：图 5.1 重画简化（旧图节号 4.3 错，应为 4.2）；用户在自己的 Word 里换图。
- 27.12.：图 5.1 最终版 = 人工左 / LLM 右 / 盲审居中；标题改 “Establishment of the final reference”；5.2 第一段图引用移到盲审那句。用户在 Word 里手动改。
- 27.12.：v1.0 之后的 Word 修改汇总在 `Word_offene_Aenderungen.md`；用户会发来当前 Word，由我改，之后她加引用。

- 27.12. 夜 **Word v1.1**（最新）= 用户 27.12. 的 Word + `tools/word_patch/patch_v11.py`，53 项全部完成；Zotero 76→78 字段，批注 45。图 6.2 仍无截图。
- 27.12. 23:45：新一轮待改清单从头开始（`Word_offene_Aenderungen.md`，v1.1 之后）；旧清单改名 `Word_Aenderungen_v1.1_erledigt.md`。
- 28.12.：9 个偶发 BG 全部归类（42/12/11/6/6），5.7 正文和图 5.4 已改；待改清单 1–13。
- 28.12.：**Word v1.2**（最新）= v1.1 + `tools/word_patch/patch_v12.py`（26 条全部完成；Zotero 78、批注 45 不变）。新清单从头开始。

- 28.12. Word v1.3：用户 22:18 的 Word + 清单 1–24（`tools/word_patch/patch_v13.py`）；79 个 Zotero 字段、45 条批注不变；与 md 对照无内容差异。下次以用户最新 Word 为准。
- 28.12. 23:10 Word v1.4：用户插入图 6.2 的 v1.3 + 遮住零件号、图注补充、Jonas 28.12. 的 20 条批注（共 65 条）。截图不进 repo。下一步：第 1、2 章按 `Kommentare_Jonas_28.12.md` 改 md（等用户说开始）；图等 Folienmaster。
- 28.12. 图按 ICED 样式全部重画（`iced_style.py`、`make_schemes_iced.py`、`make_charts_iced.py`、`make_cad_iced.py`），用户看过后放进 Word v1.5。
- 29.12. Word v1.5：用户 14:10 的 Word（封面已改、IKTD Harvard 样式）+ 13 张新图、图表标题只有编号加粗、表头 BFBFBF、文末 Erklärung、et al. 斜体、2.5 α、5.7 橙色、3 条回复（`patch_v15.py`）。**封面 Abgabetag 01.01.2027。** 未做：批注 3、5、7–12、14、16、19（等用户确认草稿）；6.3 Huang 仍为黄色；图 E.1、6.2 等用户。
