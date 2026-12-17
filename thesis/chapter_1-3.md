# 第 1–3 章：提纲、研究问题与草稿（17.12.2026）

本文件汇总第 1–3 章的全部预备内容：每节写什么、已有草稿、可用文献、相关 Jonas 评论、从第 4/5 章移来的内容。
格式同 chapter_4.md / chapter_5.md：英文正文后附中文。[待写] = 还没有正文。
Word 里这三章目前只有标题和占位文字。第 4/5 章的待改项见 `Gliederung_Kapitel5_R3.md`。

Jonas 评论 25：„Would also be valuable, to have chapter 1–3“（已回复：之后补上）。

---

# 1 Introduction

[待写：章引言，2–3 句]

## 1.1 Motivation and Industrial Context | 动机与工业背景

### ① 复用的价值与现状
[待写] 专用机械制造中复用已有 BG 可节省时间和成本，但很少系统地进行；项目之间的知识传递零散、不完整。
文献：Brière-Côté et al. (2010)、Karhunen et al. (2024)、Mustonen & Harkonen (2024)、Løkkegaard et al. (2023)；约 75 % 的新零件模型基于已有设计改型（Hou et al., 2023）；CAD 检索综述 Lupinetti et al. (2019)、Ning et al. (2024)。

### ② 按主功能分类的作用
[待写] 按主功能分类是让 BG 可检索、可复用的重要一步（Fastabend et al., 2026a）。人工分类耗时，规模大时不现实。

### ③ LLM 的机会与研究项目
[待写] LLM 无需训练数据、可按文字规则分类。介绍本文所属的研究项目（4.2 中 „the research project outlined in Section 1.1“ 引用这里）。

## 1.2 Problem Statement | 问题陈述

### ① 功能的主观性与歧义
[待写] 功能带有主观性，难以给出唯一的正确答案；有些 BG 按文档可以合理地归入不止一个类别。
（为 RQ2 铺垫；这里不用“单义/多义”术语，第 4 章再定义。）

### ② 文档的多样性
[待写] 文档类型多样（CAD 视图、图纸、BOM、数据表），完整程度不一。

### ③ 研究空缺
[待写] 缺少可靠的参考标签，也缺少人与 LLM 在同一规则下的直接比较（详见 2.7）。

## 1.3 Objectives and Research Questions | 研究目标与研究问题

### ① 研究目标

The objective of this thesis is to evaluate whether LLMs can classify industrial assemblies by their main function on the basis of their technical documentation as reliably as human engineers.

本文的目标是评估 LLM 能否像人类工程师一样可靠地，依据技术文档按主功能对工业 BG 进行分类。

### ② 研究问题

- **RQ1:** How can assemblies be classified by main function in a consistent, rule-based way, and how consistently do humans apply these rules?
- **RQ2:** How accurately do LLMs classify assemblies compared with human annotators, including assemblies whose documentation supports more than one class?
- **RQ3:** How do prompt design and input representation affect the classification accuracy?
- **RQ4（待定）:** What effort, in terms of time and cost, does LLM-based classification require compared with manual classification?

- RQ1：怎样按主功能对 BG 做一致的、基于规则的分类？人在应用这些规则时一致性如何？（第 4 章：Codebook、工作坊、α）
- RQ2：与人工相比，LLM 的分类准确率如何？包括文档支持多个类别的 BG。（5.6，差值区间）
- RQ3：prompt 设计和输入方式如何影响分类准确率？（5.3、5.4）
- RQ4（待定）：与人工分类相比，LLM 分类在时间和成本上需要多少投入？（标注时间、5.8）

已定：
- RQ1 不加 „even though functions can be interpreted differently“（这一点已在 1.2 ①）。
- RQ4 是否保留：写第 1 章时决定（讨论部分若认真分析时间/成本则保留）。
- 2.7 研究空缺引出这些 RQ；3.3 对应 RQ 与方法；最后一章逐条回答 RQ1–RQ4。

## 1.4 Structure of the Thesis | 论文结构
[待写，最后写] 每章一句：第 2 章现状与基础，第 3 章方法，第 4 章分类框架与参考标签，第 5 章 LLM 实验，第 6 章讨论/总结。

---

# 2 State of the Art

[待写：章引言，2–3 句]

## 2.1 Functional Classification and Reuse | 功能分类与复用

### ① 主功能的概念
[待写] 主功能（Hauptfunktion）：BG 在工艺中存在的目的。4.1.1 引用本节（Jonas 评论 42：„Currently open“，已回复：之后补上）。
文献：主功能 / 功能建模的经典文献（待查）。

### ② 搬运技术的功能划分
[待写] 搬运技术的功能和装置分类，作为 Codebook 七个类别的依据。文献：Hesse & Malisa (2024)。

### ③ 分类与设计复用
[待写] 分类对复用和检索的作用；AI 辅助的 CAD 复用。文献：Fastabend et al. (2026b)。

## 2.2 Technical Documentation | 技术文档

### ① BG 文档的组成
[待写] 3D/CAD 视图、技术图纸、BOM、数据表及其信息内容。具体系统（Teamcenter、DFC）放 3.2。

## 2.3 LLMs and Multimodal Models | 大语言模型与多模态模型

### ① 基本原理
[待写] LLM 与多模态模型的工作方式。

### ② 文档输入方式
[待写] PDF、图片、文本输入的处理方式（Anthropic, 2026；Google, 2026）；OCR（Smith, 2007）。

### ③ 输出的非确定性
[待写] 温度参数；相同请求输出不同（Atil et al., 2024）。

## 2.4 Prompt Design | Prompt 设计

### ① 基本策略
[待写] Zero-shot、将规则写入 prompt、示例与例外。

### ② 措辞敏感性
[待写] 措辞或格式的细微变化会影响结果（Sclar et al., 2024）。为 5.3 的 P1–P4 提供背景。

## 2.5 Human Annotation and Reference Label | 人工标注与参考标签

### ① 参考标签的问题
[待写] 参考标签本身的错误和歧义（Beyer et al., 2020；Shankar et al., 2020）；允许标签集的思路。

### ② 标注者一致性：Krippendorff's α
[待写] α 的适用性（任意人数、不同标注者组合、名义数据）；阈值 0.800 可靠、0.667 初步结论。4.4、4.5.2 引用本节。需补 Krippendorff 原始文献。

## 2.6 Evaluation Metrics and Statistical Inference | 评价指标与统计推断（新增）

插在 2.5 之后；原 2.6 Related Work 顺延为 2.7，全文引用需检查。对应 Jonas 评论 82（„kommt in St.d.T“）和 85（Holm 的目的）。

### ① 评价指标
[待写] Accuracy、Macro-Precision、Macro-Recall、Macro-F1 的定义和公式（从 5.2 移来；5.2 只保留怎么用）。文献：Sokolova & Lapalme (2009)；Opitz & Burst (2019)。

### ② Bootstrap 置信区间与 BCa

The bootstrap estimates the uncertainty of a statistic by repeatedly drawing samples of the same size with replacement from the observed data and recalculating the statistic for each resample (Efron & Tibshirani, 1993). The percentile interval uses the 2.5th and 97.5th percentiles of the resampled values. When the sampling distribution is skewed or bounded, for example for accuracies close to 100 %, this interval can be shifted. The bias-corrected and accelerated (BCa) interval corrects for this with two quantities: a bias correction z₀, derived from the share of resampled values below the point estimate, and an acceleration a, which captures the skewness and is estimated by the jackknife, that is, by recalculating the statistic with one observation left out at a time (Efron, 1987).

Bootstrap 通过从观测数据中有放回地反复抽取同样大小的样本，并对每个样本重新计算统计量，来估计统计量的不确定性（Efron & Tibshirani, 1993）。百分位区间取重抽样值的第 2.5 和第 97.5 百分位。当抽样分布偏斜或有界时（例如准确率接近 100 %），这个区间会偏移。BCa（偏差校正和加速）区间用两个量来修正：偏差校正 z₀，由重抽样值中低于点估计的比例得出；加速度 a，反映偏斜程度，用 jackknife 估计，即每次去掉一个观测值重新计算统计量（Efron, 1987）。

### ③ 差异的显著性

Two configurations can be compared by calculating the difference of their values in each resample, with both evaluated on the same resampled items (Koehn, 2004; Berg-Kirkpatrick et al., 2012). If the 95 % interval of these differences excludes zero, the difference is significant at the 5 % level. Overlapping intervals of the individual values do not imply that the difference is not significant, so the interval of the difference is required.

比较两个配置时，可在每次重抽样中计算两者数值之差，两者在同一批重抽样的样本上评估（Koehn, 2004；Berg-Kirkpatrick et al., 2012）。如果这些差值的 95 % 区间不包含 0，则差异在 5 % 水平上显著。两个单独区间重叠并不意味着差异不显著，因此需要差值的区间。

### ④ 多重比较

When many comparisons are made, the probability that at least one of them appears significant by chance increases. The Holm procedure adjusts the p-values of a family of comparisons so that this probability remains at the chosen level, while being less conservative than the Bonferroni correction (Holm, 1979; Bender & Lange, 2001).

进行多次比较时，至少有一个比较因偶然而显得显著的概率会增大。Holm 方法调整一组比较的 p 值，使这一概率保持在设定水平，同时比 Bonferroni 校正不那么保守（Holm, 1979；Bender & Lange, 2001）。

## 2.7 Related Work and Research Gap | 相关研究与研究空缺（原 2.6）

### ① LLM 在机械设计与 CAD 分类中的应用
[待写] Meltzer et al. (2024)；Elhambakhsh et al. (2025)；Grandi & Riquelme (2025)；Gao et al. (2027)；Liu et al. (2026)；Shahwan et al. (2015)。

### ② 研究空缺
[待写] 缺少：按主功能对工业 BG 分类、基于真实文档、人与 LLM 在同一规则下比较、并显式处理歧义 → 引出 1.3 的研究问题。

---

# 3 Methodology

[待写：章引言，2–3 句]

## 3.1 Industrial Partner | 工业合作伙伴

### ① BMG 与专用机械制造
[待写] Bosch Manufacturing Solutions（BMG）：专用机械制造，搬运技术是其设备的核心组成部分；多个国家的站点。

## 3.2 Situation Analysis | 现状分析

### ① 文档系统（从 4.2 移来，Jonas 评论 35，已回复：第 3 章写好后移到 3.2）

The technical information was retrieved from two systems. Teamcenter is the product lifecycle management system used to store engineering data, including CAD models and drawings. The Documentation Tool for Customers (DFC) links bills of materials and project structures from SAP and Autodesk Vault with the associated technical documentation [citation]. The system supports retrieval of drawings, 3D models and technical documents for machines, workstations and components using their identification numbers.

技术信息来自两个系统。Teamcenter 是用于存储 CAD 模型和图纸等工程数据的产品生命周期管理系统。客户文档工具（DFC）将 SAP 和 Autodesk Vault 中的物料清单、项目结构与相应的技术文档关联起来 [citation]。该系统支持通过编号检索机器、工位和组件的图纸、三维模型及技术文档。

移过来后要做：
- 改写成现状描述，而不是“本研究从中取数据”。
- 4.2 只保留数据来源一句（DFC 中没有的文档从 Teamcenter 生成；每个 BG 的材料清单）。
- 4.1.2 的 „Teamcenter or DFC (Section 4.2)“ 改为 (Section 3.2)。
- [citation]：DFC 为内部系统，引用内部文档或删除。

### ② 现有的检索方式

To support the search for existing assemblies, companies use material number logics, characteristic-based classification systems and semantic naming conventions in their PDM systems (Eigner, 2021; VDI, 2016). These allow existing assemblies to be found, but restrict users to the information and syntax already formalised in the data repository (Fastabend et al., 2026a).

为了支持查找已有的 BG，企业在 PDM 系统中使用物料编号规则、基于特征的分类系统和语义化命名规范（Eigner, 2021；VDI, 2016）。这些手段使已有 BG 可以被找到，但用户只能按数据库中已经形式化的信息和语法来表达需求（Fastabend et al., 2026a）。

（待确认：BMG 实际用 Teamcenter / DFC 怎样搜索——按编号、名称还是项目结构。）

### ③ 工程师希望怎样搜索

In a survey of 92 engineers, 81 % preferred prompt-based or free-text input for assembly search queries (Fastabend et al., 2026b). A follow-up survey at BMG, in which 48 design engineers formulated 169 search prompts, showed that 83 % consider a qualitative description of the assembly function relevant for the search. None of the prompts, however, described the function explicitly; in 84 % of them it was conveyed only implicitly through the assembly designation, and the designations varied considerably between engineers (Fastabend et al., 2026a). Designations alone, however, do not reliably indicate the functional class of an assembly (Section 4.2).

一项针对 92 名工程师的调查显示，81 % 的人更希望用提示词或自由文本来输入 BG 搜索请求（Fastabend et al., 2026b）。随后在 BMG 进行的调查中，48 名设计工程师写出了 169 条搜索提示词：83 % 认为对 BG 功能的定性描述对搜索很重要；但没有一条提示词明确描述功能，84 % 只通过 BG 名称间接表达功能，而且不同工程师使用的名称差异很大（Fastabend et al., 2026a）。但仅凭名称并不能可靠地判断 BG 的功能类别（见 4.2）。

### ④ 对功能分类的需求

Among the measures to improve assembly search, a function-based ontological structure of the assemblies was rated as particularly useful by 64.6 % of the engineers, as the basis for a targeted and semantically consistent search for specific assembly types. At the same time, the engineers pointed out that incorrect or incomplete classifications of existing assemblies cannot be compensated for by a prompt-based search (Fastabend et al., 2026a). A reliable function-based classification of the in-house assemblies is therefore a prerequisite for their reuse, which motivates the classification scheme and the experiments in Chapters 4 and 5.

在改进 BG 搜索的措施中，64.6 % 的工程师认为按核心功能建立 BG 的本体结构特别有用，它是针对特定 BG 类型进行有针对性、语义一致搜索的基础。同时，工程师也指出，已有 BG 分类错误或不完整，是无法靠提示词搜索弥补的（Fastabend et al., 2026a）。因此，对自研 BG 进行可靠的功能分类是复用的前提，这也是第 4、5 章分类方案和实验的出发点。

（待确认：BMG 是否已有对自研 BG 的功能分类；若已有部分分类，④ 需改写。）

文献（3.2）：
- Fastabend, J., Agovic, I., Roth, D., Neumann, R., Hammer, C., & Kreimeyer, M. (2026a). How would engineers use LLMs for assembly search if they could? Proceedings of the Design Society, 6 (DESIGN 2026), 2293–2302. https://doi.org/10.1017/pds.2026.10587
- Fastabend, J., Zheng, M., Roth, D., Neumann, R., Hammer, C., & Kreimeyer, M. (2026b). Empirical Analysis of Requirements for a CAD Assembly Search System. CIRP Design Conference, Tokyo.（92 名工程师、81 %；原文还没看到，引用前最好核对）
- Eigner, M. (2021). System Lifecycle Management. Springer.
- VDI 2219 (2016). Informationsverarbeitung in der Produktentwicklung.
注意：ICED 稿里 „Fastabend et al., 2026a/b“ 指的是另外两篇，论文里编号要统一。

## 3.3 Research Approach | 研究方法

### ① 研究流程
[待写] 流程图（类似 ICED 的方法图，可用 Graphviz 生成）：Codebook → 工作坊人工分类 → LLM 实验 → 依据 Codebook 和文档 review 形成参考标签 → 评估。

### ② 研究问题与方法的对应
[待写] RQ1 → 第 4 章（Codebook、工作坊、α）；RQ2 → 5.6；RQ3 → 5.3、5.4；RQ4 → 标注时间与 5.8 成本。

---

# 待处理汇总
- 文献：主功能的经典文献（2.1）；Krippendorff 原始文献；Efron (1987)；ICED 中的 Brière-Côté、Karhunen、Mustonen & Harkonen、Løkkegaard、Fastabend 2026a/b、Hesse & Malisa、Meltzer、Elhambakhsh、Grandi & Riquelme、Gao、Liu、Shahwan 加入参考文献。
- 1.1 ③：研究项目的名称和范围（问 Jonas 或查项目资料）。
- RQ4 是否保留。
- 2.6 ①：公式从 5.2 移来；原 2.6 → 2.7，检查全文引用。
- 3.2：Teamcenter/DFC 移过来后的三处配套修改。
- 3.3：流程图。
- 1.4：全文结构定稿后写。
