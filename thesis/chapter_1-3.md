# 第 1–3 章：提纲、研究问题与草稿（17.12.2026）

本文件汇总第 1–3 章的全部预备内容：每节写什么、已有草稿、可用文献、相关 Jonas 评论、从第 4/5 章移来的内容。
格式同 chapter_4.md / chapter_5.md：英文正文后附中文。[待写] = 还没有正文。
Word 里这三章目前只有标题和占位文字。第 4/5 章的待改项见 `Gliederung_Kapitel5_R3.md`。

Jonas 评论 25：„Would also be valuable, to have chapter 1–3“（已回复：之后补上）。

---

# 1 Introduction

Industrial production systems rely on handling assemblies to grip, move and position workpieces. Existing assemblies are easier to find and reuse in new projects if they are classified by their main function. This thesis examines how reliably large language models (LLMs) can perform this classification based on technical documentation, compared with human annotators. This chapter presents the industrial context and motivation, defines the problem, formulates the objective and research questions, and outlines the structure of the thesis.

工业生产系统依靠搬运装配体完成工件的夹持、移动和定位。如果现有装配体按主功能分类，就更容易在新项目中找到并复用它们。本文研究大语言模型（LLM）依据技术文档完成这种分类的可靠程度，并与人工标注者比较。本章介绍工业背景与研究动机，说明待解决的问题，提出研究目标与研究问题，并概述论文结构。

## 1.1 Motivation and Industrial Context | 动机与工业背景

### ① 复用的价值与现状

In special-purpose machine building, each production system is developed for a specific product and process. Reusing components from earlier projects can reduce design costs and shorten lead times (Brière-Côté et al., 2010). However, design reuse in such engineer-to-order settings faces challenges related to methodological support and the structuring of product information (Karhunen et al., 2024; Mustonen & Harkonen, 2024). In addition, knowledge transfer and reuse between projects are often unstructured and incomplete (Løkkegaard et al., 2023), so that suitable assemblies from earlier projects can be difficult to find.

在专用机械制造中，每套生产系统都是为特定的产品和工艺开发的。复用以往项目中的组件可以降低设计成本、缩短交付周期（Brière-Côté et al., 2010）。然而，这类按订单设计（engineer-to-order）环境中的设计复用仍面临方法支持和产品信息结构化方面的挑战（Karhunen et al., 2024；Mustonen & Harkonen, 2024）。此外，项目之间的知识传递和复用往往缺乏结构、也不完整（Løkkegaard et al., 2023），因此可能很难找到以往项目中合适的 BG。

### ② 研究项目、BMG 现状与按主功能分类的作用

This thesis is part of a research collaboration on generative artificial intelligence (AI) for design reuse between the Institute for Engineering Design and Industrial Design (IKTD) of the University of Stuttgart and Bosch Manufacturing Solutions (BMG). At BMG, engineers currently search for assemblies mainly by identification numbers and designations, whereas the function of an assembly is insufficiently represented in the existing systems (Fastabend et al., 2026b). Classifying assemblies by their main function is regarded as an important step toward a representation that supports their search and reuse (Fastabend et al., 2026a). Classifying a large stock of existing assemblies manually, however, requires considerable effort, which motivates an automated classification.

本文是斯图加特大学设计技术与工业设计研究所（IKTD）与 Bosch Manufacturing Solutions（BMG）合作研究的一部分，该合作研究生成式人工智能（AI）在设计复用中的应用。在 BMG，工程师目前主要通过编号和名称搜索 BG，而现有系统对 BG 功能的体现不足（Fastabend et al., 2026b）。按主功能对 BG 分类，被视为建立便于检索和复用的表示方式的重要一步（Fastabend et al., 2026a）。但对大量现有 BG 进行人工分类需要相当大的投入，这促使人们考虑自动分类。

### ③ LLM 的机会与本文的做法

LLMs offer a new approach to this task. They can solve new tasks from instructions formulated as text, without task-specific training data (Brown et al., 2020). In this thesis, LLMs and human annotators therefore classify the same handling assemblies of BMG by main function according to the same rules, and their results are compared.

LLM 为这一任务提供了新的途径。它们只根据文字指令就能完成新任务，不需要针对任务的训练数据（Brown et al., 2020）。因此，本文让 LLM 和人工标注者按照同样的规则，对 BMG 的同一批搬运 BG 按主功能分类，并比较两者的结果。

（文献同 ICED 引言，Word 参考文献需新增：Brière-Côté, A., Rivest, L., & Desrochers, A. (2010). Adaptive generic product structure modelling for design reuse in engineer-to-order products. *Computers in Industry*, 61(1), 53–65. DOI 10.1016/j.compind.2009.07.005 ｜ Karhunen, V., Juuti, T., & Järvenpää, E. (2024). Supporting design reuse in engineer-to-order context: A systematic literature review. *Proceedings of NordDesign 2024*, 521–529. DOI 10.35199/NORDDESIGN2024.56 ｜ Mustonen, E., & Harkonen, J. (2024). Commercial and technical productization for design reuse in engineer-to-order business. *IEEE Transactions on Engineering Management*, 71, 1271–1284. DOI 10.1109/TEM.2022.3155791（2022 在线发表，卷页年份 2024）｜ Løkkegaard, M., Bertram, C. A., Mortensen, N. H., Hvam, L., & Haug, A. (2023). Identifying profitable reference architectures in an engineer-to-order context. *International Journal of Production Research*, 61(4), 1358–1372. DOI 10.1080/00207543.2022.2036850。四篇已核对（18.12.）：Brière-Côté 摘要倒数第 2 句（降低设计成本、缩短交付周期）✓；Karhunen 摘要及第 4、5 节（ETO 方法缺口）△ → 句子收窄；Mustonen & Harkonen 摘要、第 V、VI 节（产品化不足导致复用不足）△ → 句子收窄；Løkkegaard 摘要第 3 句（跨项目知识传递与复用 unstructured, incomplete）✓。书目信息均一致。提纲里原有的 Hou et al. (2023)、Lupinetti et al. (2019)、Ning et al. (2024) 不使用（Hou 见下）。
研究项目（18.12. 确认）：IKTD（斯图加特大学）与 BMG 的合作，不写正式项目名称；依据是 Fastabend et al. (2026a) 的作者单位（公开）。IKTD 英文全称已核对。4.2 中 „the research project outlined in Section 1.1“ 引用这里。Hou et al. (2023) 已核对引言（18.12.）：原文为 “at least 75% of new product designs reuse existing knowledge and models”，转引自 Ullman，并非 Hou 自己的调查；与“约 75 % 的新零件模型基于已有设计改型”在数量限定、对象和含义上都不同；另引 Gunn 的 20 % / 40 % / 40 % 是另一来源。决定：1.1 不用任何百分比，只保留定性论述（复用可节省时间和成本，Brière-Côté et al., 2010）。）

## 1.2 Problem Statement | 问题陈述

### ① 功能的主观性与歧义

The function of an assembly is not an objective property that can simply be read from its documentation. Which functions are regarded as main functions depends on the viewpoint and the chosen system boundary (Pahl et al., 2021, p. 16), and different engineers may describe the same assembly in different ways. For some assemblies, the documentation can reasonably support more than one class, so that a single correct answer does not exist. Disagreement in such cases does not necessarily indicate an error (Plank, 2022), and an evaluation of automated classification has to take this into account.

BG 的功能不是可以直接从文档中读出的客观属性。哪些功能被视为主功能，取决于观察角度和所选的系统边界（Pahl et al., 2021, S. 16），不同的工程师也可能以不同方式描述同一个 BG。对某些 BG，文档可以合理地支持不止一个类别，因此不存在唯一正确的答案。这种情况下的分歧不一定意味着有人出错（Plank, 2022），对自动分类的评估必须考虑到这一点。

### ② 文档的多样性

The documentation of an assembly consists of different types of documents, such as CAD views, technical drawings, bills of materials and data sheets, whose extent and completeness vary between assemblies. The designations are chosen by the designers and are not always consistent (Shahwan et al., 2015), so the function usually has to be inferred from several documents (Section 2.2). It is therefore not obvious how the documentation should be provided to an LLM and which information the models actually use.

BG 的文档由不同类型的文档组成，例如 CAD 视图、技术图纸、物料清单和数据表，各 BG 文档的多少和完整程度不同。名称由设计者自定，并不总是一致（Shahwan et al., 2015），因此功能通常要从多份文档中推断（2.2 节）。所以，应该以什么形式把文档提供给 LLM、模型实际用到了哪些信息，都不是显而易见的。

### ③ 研究空缺

It is therefore unclear whether LLMs can identify the main function of industrial assemblies from such documentation as reliably as human annotators. Existing studies mostly rely on part and assembly names or on public datasets, and label ambiguity and the comparison with several human annotators are often not considered (Section 2.7).

因此，LLM 能否依据这样的文档，像人工标注者一样可靠地识别工业 BG 的主功能，目前还不清楚。已有研究大多依赖零件和装配体名称或公开数据集，而且往往没有考虑标签歧义，也没有与多名人工标注者比较（2.7 节）。

## 1.3 Objectives and Research Questions | 研究目标与研究问题

### ① 研究目标

The objective of this thesis is to address this gap by systematically comparing how LLMs and human annotators classify assemblies from industrial practice. To this end, a rule-based classification scheme is established, and the consistency with which humans apply it is examined. The LLMs are then evaluated on the same assemblies, and the influence of the prompt and the input representation is analysed. This leads to three research questions:

本文的目标是针对这一空缺，系统地比较 LLM 和人工标注者对来自工业实践的 BG 的分类。为此，先建立一套基于规则的分类方案，并考察人应用它时的一致性；然后在同一批 BG 上评估 LLM，并分析 prompt 和输入方式的影响。由此得出三个研究问题：

### ② 研究问题

- **RQ1:** How can assemblies be classified by main function in a consistent, rule-based way, and how consistently do humans apply these rules?
- **RQ2:** How accurately do LLMs classify assemblies compared with human annotators, including assemblies whose documentation supports more than one class?
- **RQ3:** How do prompt design and input representation affect the classification accuracy?

- RQ1：怎样按主功能对 BG 做一致的、基于规则的分类？人在应用这些规则时一致性如何？（第 4 章：Codebook、工作坊、α）
- RQ2：与人工相比，LLM 的分类准确率如何？包括文档支持多个类别的 BG。（5.6，差值区间）
- RQ3：prompt 设计和输入方式如何影响分类准确率？（5.3、5.4）

In addition to these research questions, the cost and processing time of the LLM-based classification are reported to indicate its practical applicability (Section 5.8).

除这些研究问题外，还报告了基于 LLM 的分类的成本和处理时间，以说明其实际可用性（5.8 节）。

已定：
- RQ1 不加 „even though functions can be interpreted differently“（这一点已在 1.2 ①）。
- RQ4 已降级（18.12.）：不作为研究问题，成本和处理时间作为补充信息在 5.8 报告，第 6 章讨论中提及；表 3.1 删去 RQ4 一行。
- 2.7 研究空缺引出这些 RQ；3.3 对应 RQ 与方法；最后一章逐条回答 RQ1–RQ3。

## 1.4 Structure of the Thesis | 论文结构

Figure 1.1 shows the structure of the thesis, which is based on the objective and the research questions. Chapter 2 provides the theoretical background and identifies the research gap. Building on this, Chapter 3 analyses the situation at BMG and derives the research approach. Chapter 4 lays the foundation for the comparison: it develops the classification scheme, has it applied by human annotators in a workshop and establishes the reference labels (RQ1). On this basis, Chapter 5 evaluates the LLMs, compares them with the human annotators and examines the influence of the prompt and the input representation (RQ2 and RQ3). Finally, Chapter 6 brings the results together, answers the research questions, and discusses the limitations and the implications for practice.

*[Figure 1.1: Structure of the thesis]*（图 1.1：论文结构。文件 `thesis/figures/fig_1_1_structure.png`，19.12.；第 6 章合并为 Discussion and Conclusion。）

<img src="figures/fig_1_1_structure.png" alt="Figure 1.1" width="720">

图 1.1 给出论文的结构，该结构以研究目标和研究问题为基础。第 2 章介绍理论基础，并指出研究空缺。在此基础上，第 3 章分析 BMG 的现状，并得出研究方法。第 4 章为比较打下基础：建立分类方案，在研讨会中由人工标注者应用，并建立参考标签（RQ1）。在此基础上，第 5 章评估 LLM，与人工标注者比较，并考察 prompt 和输入方式的影响（RQ2 和 RQ3）。最后，第 6 章汇总结果，回答研究问题，并讨论局限和对实践的意义。

（Word 中第 6 章标题目前是占位的 „Evaluierung der Ergebnisse“；第 6 章写定后再调整这一句。）

---

# 2 State of the Art

This chapter provides the background for the thesis. It first covers functional classification and the technical documentation of assemblies, then the LLMs and the design of prompts. The remaining sections address human annotation, the metrics and statistical methods used for the evaluation, and related work, from which the research gap is derived.

本章介绍本文的理论背景。首先介绍功能分类和 BG 的技术文档，然后介绍 LLM 和 prompt 设计。其余各节讨论人工标注、评估所用的指标和统计方法，以及相关研究，并由此得出研究空缺。

## 2.1 Functional Classification of Assemblies | 装配体的功能分类

### ① 主功能的概念

In engineering design, a technical system can be described by its function, that is, the intended relationship between its inputs and outputs. The overall function of a system can be broken down into subfunctions. Main functions are those subfunctions that directly serve the overall function, whereas auxiliary functions contribute to it only indirectly, in the sense of supporting functions. Which functions count as main or auxiliary functions depends on the chosen system boundary (Pahl et al., 2021, p. 16). In this thesis, the main function of an assembly denotes the purpose for which it exists in the process, such as moving a part along one direction or turning it about one axis. Accordingly, assemblies are classified by their main function, while actuators that only serve auxiliary functions, such as clamping or locking, do not determine the class. The system boundary is the assembly as a whole.

在工程设计中，技术系统可以用它的功能来描述，也就是输入与输出之间预期的关系。系统的总功能可以分解为若干分功能。主功能是直接服务于总功能的分功能，辅助功能则以支持性功能的形式，只间接地为总功能做出贡献。哪些功能算主功能、哪些算辅助功能，取决于所选的系统边界（Pahl et al., 2021, S. 16）。本文中，BG 的主功能指它在工艺过程中存在的目的，例如沿一个方向移动零件或绕一根轴转动零件。相应地，BG 按主功能分类，而只服务于辅助功能的执行器（例如夹紧或锁止）不决定类别。系统边界是整个 BG。

（文献：Pahl, G., Beitz, W., Gericke, K., Bender, B., Feldhusen, J., & Grote, K.-H. (2021). Grundlagen technischer Systeme. In B. Bender & K. Gericke (Hrsg.), *Pahl/Beitz Konstruktionslehre: Methoden und Anwendung erfolgreicher Produktentwicklung* (9. Aufl.). Springer Vieweg. 印刷版 ISBN 978-3-662-57302-0，电子版 978-3-662-57303-7。正文 (Pahl et al., 2021, S. 16)。Zotero：条目类型 Book Section，六位章节作者按原顺序，Editor 填 Bender、Gericke，页码范围按章节页面填。已核对（18.12.，基于带页码的在线正文转录；Springer 官方章节页确认第 2 章为 S. 9–25；**定稿前在 SpringerLink PDF 上目视确认 S. 16**）：2.3 Funktionszusammenhang，S. 16：„Hauptfunktionen sind solche Teilfunktionen, die unmittelbar der Gesamtfunktion dienen.“ „Nebenfunktionen tragen im Sinne von Hilfsfunktionen nur mittelbar zur Gesamtfunktion bei.“ 同页：划分取决于观察层级和系统边界。回应 Jonas 评论 42。）

### ② 自动功能分类的已有方法

Classifying assemblies by their main function manually requires considerable effort (Section 1.1), so automated approaches have been investigated. Rule-based methods infer the functional designation of components, such as screws or nuts, from their geometric interfaces in CAD assembly models (Shahwan et al., 2015), while machine learning approaches learn the classification from labeled examples (Fastabend et al., 2026c). Both require effort in advance, either to formalize the rules or to compile and curate sufficient training data. LLM-based approaches, which may avoid both, are discussed in Section 2.7, after the necessary fundamentals have been introduced.

人工按主功能对 BG 分类很费力（1.1 节），因此已有研究探索了自动化方法。基于规则的方法根据零件在 CAD 装配模型中的几何接触面，推断零件（例如螺钉或螺母）的功能名称（Shahwan et al., 2015），机器学习方法则从带标签的样本中学习分类（Fastabend et al., 2026c）。两者都需要前期投入：要么把规则形式化，要么汇编和整理足够的训练数据。基于 LLM 的方法可能避免这两点，在介绍完必要的基础之后，于 2.7 节讨论。

（文献同 ICED 引言：Fastabend et al. (2026a) DESIGN2026, DOI 10.1017/pds.2026.10587；Fastabend, J., Roth, D., & Kreimeyer, M. (2026c). Systematic review of AI assisted reuse of CAD data in mechanical engineering. Procedia CIRP 142, 49–54, DOI 10.1016/j.procir.2026.05.222（**注意：** ICED 里这篇是 2026b；本文的 2026b 是 3.2 用的 CIRP 调查论文 Empirical analysis …, 37–42, DOI …220。Word 里用 Zotero 引用时 a/b/c 由 Zotero 自动区分，作者不同时也可能直接列出更多作者）；Shahwan, A., Foucault, G., Léon, J.-C., & Fine, L. (2015). Functional restructuring of CAD models for FEA purposes. *Engineering Computations*, 32(1), 155–176, DOI 10.1108/EC-03-2013-0088。**分工：** 复用的价值和现状（Brière-Côté、Karhunen、Mustonen、Løkkegaard）放 1.1；LLM 方法（Elhambakhsh 等）放 2.7；这里只写“分类方法”。Shahwan 2015 已核对（18.12.，读了全文）：用几何接触面 + 力学 / 运动学推理 + 本体（ontology）中的规则，给 DMU 中的零件自动赋予功能名称（如 cap screw），目的是加快 FEA 前处理；对象是标准件级别的零件，不是 BG。适合作“基于规则、需要形式化规则库”的例子。另外文中 4.3 节指出 BOM 中的零件名称由用户自定义、不统一、不可靠——可在 1.2 ②（名称不一定反映功能）引用。）

## 2.2 Technical Documentation | 技术文档

### ① BG 文档的组成

The technical documentation considered in this study comprises four complementary sources of assembly information: (a) three-dimensional CAD models and their views, which show the geometry and spatial arrangement; (b) technical drawings, which specify dimensions and tolerances and can clarify assembly relationships; (c) bills of materials, which identify the constituent parts, their quantities and part numbers; and (d) manufacturer data sheets, which describe the functions and technical parameters of purchased components such as drives, cylinders and grippers. In industrial practice, product data management (PDM) systems support the management of engineering documents and their relationships to product structures, including version, release and change management (Eigner & Stelzer, 2009).

本研究考虑的技术文档包括四类互为补充的 BG 信息来源：(a) 三维 CAD 模型及其视图，呈现几何形状和空间布置；(b) 技术图纸，规定尺寸和公差，并可用于明确装配关系；(c) 物料清单，列明组成零件、数量及编号；(d) 制造商数据表，描述驱动、气缸和夹爪等外购件的功能与技术参数。在工业实践中，产品数据管理（PDM）系统支持工程文档及其与产品结构之间关系的管理，包括版本、发布和变更管理（Eigner & Stelzer, 2009）。

### ② 文档中的功能信息

The main function of an assembly is not necessarily stated explicitly in any individual document. Shahwan et al. (2015, Section 4.3) note that user-defined component names may be inconsistent and are therefore unreliable for functional identification. Accordingly, assembly designations are treated in this study as clues rather than as sufficient evidence. A functional classification may require combining views and drawings to understand the arrangement of moving components, bills of materials to identify actuators, and data sheets to establish motion types and parameters such as stroke or rotation angle. The relevant evidence is thus distributed across documents and formats. For this reason, further documentation has to be consulted in this thesis whenever the designation and image do not clearly show how the assembly moves. It is also why the influence of the input form on the classification by LLMs is examined.

BG 的主功能未必在某一份文档中得到明确说明。Shahwan et al.（2015，第 4.3 节）指出，用户自行指定的零件名称可能不一致，因此不适合作为功能识别的可靠依据。据此，本研究将 BG 名称视为线索，而非充分证据。功能分类可能需要结合视图与图纸理解运动部件的布置，通过物料清单识别执行器，并利用数据表确认运动类型及行程、旋转角度等参数。因此，相关证据分散在不同文档与格式中。因此，在本文中，如果名称和图片不能清楚表明 BG 怎样运动，就必须查阅其他文档。这也是本文研究输入形式如何影响 LLM 分类的原因。

（文献，已核对 18.12.：
- Eigner, M., & Stelzer, R. (2009). *Product Lifecycle Management: Ein Leitfaden für Product Development und Life Cycle Management* (2. Aufl.). Springer. https://doi.org/10.1007/b93672 —— 第 3 章（S. 27–45）PDM/PLM，第 6 章（S. 125–214）产品结构、文档管理、发布与变更管理；需要时可加页码。
- Shahwan et al. (2015) 4.3 节讨论的是零件名称；用到 BG 名称上是本研究的判断原则，正文已写成 “Accordingly, … in this study”。
- 分工：Teamcenter、DFC 和 Fastabend 2026a 的调查数字放 3.2。）

## 2.3 LLMs and Multimodal Models | 大语言模型与多模态模型

### ① 基本原理

LLMs are neural networks based on the transformer architecture (Vaswani et al., 2017) that are pre-trained on large text corpora to predict the next token, a unit of text such as a word or part of a word. Sufficiently large models can solve new tasks from instructions or a few examples given in the input, without any change to their parameters (Brown et al., 2020). This makes it possible to use them as classifiers without task-specific training data, with the classification rules formulated as text. Multimodal models additionally process images, which are likewise converted into tokens. The amount of input a model can process at once is therefore measured in tokens. Prompting a model to generate intermediate reasoning steps before its answer can improve its performance on tasks that require several steps (Kojima et al., 2022; Wei et al., 2022). Several current models generate such reasoning steps by default.

LLM 是基于 Transformer 架构的神经网络（Vaswani et al., 2017），在大规模文本语料上预训练，用来预测下一个 token。token 是文本的单位，例如一个词或词的一部分。足够大的模型可以根据输入中给出的指令或少量示例完成新任务，而无需改变模型参数（Brown et al., 2020）。因此可以不用任务专门的训练数据、只用文字写出分类规则，就把它们当作分类器使用。多模态模型还能处理图片，图片同样被转换成 token。因此，模型一次能处理的输入量以 token 计。让模型在给出答案前先生成中间推理步骤，可能提高它在多步骤任务上的表现（Kojima et al., 2022；Wei et al., 2022）。目前有些模型默认就会生成这样的推理步骤。

（文献：Vaswani, A., et al. (2017). Attention is all you need. *Advances in Neural Information Processing Systems*, 30. ｜ Brown, T. B., et al. (2020). Language models are few-shot learners. *Advances in Neural Information Processing Systems*, 33, 1877–1901. ｜ Wei, J., et al. (2022). Chain-of-thought prompting elicits reasoning in large language models. *NeurIPS*, 35. ｜ Kojima, T., Gu, S. S., Reid, M., Matsuo, Y., & Iwasawa, Y. (2022). Large language models are zero-shot reasoners. *NeurIPS*, 35. 四篇都可在 Zotero 用 arXiv 号添加：1706.03762、2005.14165、2201.11903、2205.11916。最后一句“推理 token 计入输出”与 5.8 的 Gemini 2.5 Pro 推理 token 对应；如需引用，可用各提供方的文档。）

### ② 文档输入方式

Technical documents can be provided to a model in three forms: as PDF files, as images of the pages, or as extracted text. The providers process PDF files differently. For Claude, the interface automatically converts each page into an image, extracts the machine-readable text of the page and passes both to the model (Anthropic, 2026). Gemini processes PDF documents with native vision and can thus understand both the text and the image content of the documents (Google, 2026). For text input, the text contained in images and scanned pages has to be extracted beforehand by optical character recognition (OCR), for example with the open-source engine Tesseract (Smith, 2007). Even when the same documents are provided, the forms can therefore differ in the information they retain: PDF files and images preserve drawings and layout, whereas extracted text conveys the wording of the documents, subject to extraction errors, but not their visual content. To make the comparison fair, the same documents were provided in all three forms in this thesis wherever possible (Section 5.4). The same documents can also lead to very different token counts depending on the form and the provider.

技术文档可以用三种形式提供给模型：PDF 文件、页面图片或提取出的文本。各提供方处理 PDF 的方式不同。对 Claude，接口会自动把每一页转换成图片，提取该页机器可读的文字，并把两者一起交给模型（Anthropic, 2026）。Gemini 用原生视觉能力（native vision）处理 PDF 文档，因此能理解文档中的文字和图像内容（Google, 2026）。文本输入时，图片和扫描页中的文字要先用光学字符识别（OCR）提取，例如用开源引擎 Tesseract（Smith, 2007）。因此，即使提供同样的文档，这几种形式保留的信息也可能不同：PDF 和图片保留图纸和版面，而提取的文本传达文档的文字（可能有提取错误），但不包含视觉内容。为了公平比较，本文在三种形式中尽可能提供同样的文档（5.4 节）。同样的文档，因形式和提供方不同，token 数也可能差别很大。

（文献：Anthropic (2026). PDF support. Claude Docs；Google (2026). Document understanding. Gemini API Docs；Smith (2007) ICDAR —— 三条都已在 Word 参考文献里。核对（18.12.）：Claude 文档写明每页转图片、每页文字随图片一起提供；Gemini 文档写明每页相当于 258 个 token；2.3 不写 token（18.12.），只在 5.8 解释成本时写。为 5.4、5.8 提供背景。）

### ③ 输出的非确定性

LLMs generate their output by sampling from a probability distribution over the next token. The temperature parameter controls how random this sampling is: the lower the temperature, the more often the most probable token is chosen. A temperature of 0 is therefore often used to obtain outputs that are as reproducible as possible. Even with such settings, however, identical requests can lead to different outputs (Atil et al., 2024). Results from a single run are therefore subject to run-to-run variation, which is why one configuration per model was run repeatedly in this thesis (Section 5.5).

LLM 通过从下一个 token 的概率分布中采样来生成输出。温度参数控制这种采样的随机程度：温度越低，就越常选中概率最高的 token。因此，常把温度设为 0，以尽可能得到可复现的输出。不过即使这样设置，相同的请求也可能得到不同的输出（Atil et al., 2024）。因此单次运行的结果会受到运行间波动的影响，这也是本文每个模型有一个配置重复运行的原因（5.5 节）。

（文献：Atil et al. (2024). Non-Determinism of „Deterministic“ LLM Settings. arXiv 2408.04667 —— 已在 Word 参考文献里。）

## 2.4 Prompt Design | Prompt 设计

### ① 基本策略

The input that specifies the task to an LLM is called a prompt. In zero-shot prompting, the prompt contains only instructions, whereas few-shot prompting adds solved examples of the task (Brown et al., 2020). For classification tasks, the prompt typically contains the class names, their definitions and rules for choosing between them, together with a specification of the output format so that the answers can be evaluated automatically. The four prompt variants in this thesis differ in how much of the classification scheme they contain. The first three are zero-shot prompts, ranging from the class names alone to the full decision logic, whereas the fourth additionally contains examples in the form of borderline cases with their correct class (Section 5.3). These examples follow the idea of few-shot prompting but are short textual descriptions rather than complete assemblies with their documentation.

向 LLM 说明任务的输入称为 prompt。zero-shot prompt 只包含指令，few-shot prompt 还附上已解答的任务示例（Brown et al., 2020）。分类任务的 prompt 通常包括类别名称、类别定义以及如何在类别之间选择的规则，再加上输出格式的规定，以便自动评估回答。本文的四个 prompt 变体按包含多少分类方案的内容区分。前三个是 zero-shot prompt，从只有类别名称到完整的决策逻辑；第四个另外包含示例，即边界情况及其正确类别（5.3 节）。这些示例沿用了 few-shot 的思路，但只是简短的文字描述，而不是带有文档的完整 BG。

### ② 措辞敏感性

Sclar et al. (2024) showed that changes in the formatting of a prompt alone, such as separators or capitalization, can change the accuracy of LLMs considerably, and that the size of this effect differs between models. A single prompt may therefore not be sufficient to judge what a model can achieve, and comparisons between models can depend on the prompt used. For this reason, several prompt variants were compared for each model in this thesis (Section 5.3).

Sclar et al. (2024) 表明，仅仅改变 prompt 的格式（例如分隔符或大小写）就可能使 LLM 的准确率明显变化，而且这种影响的大小因模型而异。因此只用一个 prompt 可能不足以判断模型能达到什么水平，模型之间的比较也可能取决于所用的 prompt。所以本文对每个模型比较了多个 prompt 变体（5.3 节）。

（文献：Sclar et al. (2024) —— 已在 Word 参考文献里（arXiv 2310.11324，ICLR 2024）。论文摘要给出的最大差异是 LLaMA-2-13B 上最多 76 个准确率点；正文没写具体数字，想写的话请先在摘要里核对。）

## 2.5 Reference Labels and Inter-Annotator Agreement | 参考标签与标注者一致性

### ① 参考标签的问题
To evaluate an automated classification, the correct class of each item has to be known. The class assigned to an item is called its label. Labels that serve as the standard against which the results are compared are referred to as reference labels or ground truth; they are usually created by human annotators. However, such labels are not free of error. When the labels of widely used benchmark datasets were re-examined, part of them turned out to be incorrect or incomplete, and many items were found to have more than one valid label (Beyer et al., 2020; Shankar et al., 2020). Disagreement among annotators therefore does not necessarily indicate an error; for some items, it reflects genuine ambiguity that a single reference label cannot represent (Plank, 2022). One response is to establish the reference through an explicit review and to record a set of allowed labels for each item, so that every label supported by the evidence counts as correct (Beyer et al., 2020; Shankar et al., 2020). The corresponding metric is defined in Section 2.6.

评估自动分类，需要知道每个样本的正确类别。给一个样本分配的类别称为它的标签（label）。用来作为比较标准的标签，称为参考标签（reference label）或 ground truth，通常由人工标注者给出。然而，这些标签并非没有错误。重新检查常用基准数据集的标签时，发现其中一部分是错误或不完整的，而且许多样本不止一个有效标签（Beyer et al., 2020；Shankar et al., 2020）。因此，标注者之间的分歧不一定意味着有人出错；对有些样本，它反映的是单个参考标签无法表达的真实歧义（Plank, 2022）。一种应对方法是通过明确的复核建立参考，并为每个样本记录一个允许标签集，使所有有依据的标签都算正确（Beyer et al., 2020；Shankar et al., 2020）。相应的指标在 2.6 节定义。

（新增文献 Plank, B. (2022). The “Problem” of Human Label Variation: On Ground Truth in Data, Modeling and Evaluation. *Proceedings of EMNLP 2022*, 10671–10682. DOI 10.18653/v1/2022.emnlp-main.731 —— 可选；它说明“标注分歧 ≠ 错误”，正好支撑 E2 / M 的区分。不想加就删掉这一句的引用。）

### ② 标注者一致性：Krippendorff's α
How reliable human labels are also depends on how consistently the annotators apply the classification scheme. Since some agreement would occur even if labels were assigned at random, this consistency is measured with chance-corrected coefficients. They indicate how far the observed agreement exceeds the agreement that would be expected by chance (Artstein & Poesio, 2008). This thesis uses Krippendorff's α, which is defined as

  α = 1 − D_o / D_e                                                    (2.1)

where D_o is the observed and D_e the expected disagreement among the annotators. α equals 1 for perfect agreement and 0 for agreement at chance level (Krippendorff, 2018). Other coefficients are also widely used but place stricter requirements on the data: Cohen's κ is defined for two annotators (Cohen, 1960), and Fleiss' κ assumes the same number of ratings for every item (Fleiss, 1971). Neither applies when more than two annotators take part and the number of ratings varies between items, as in this thesis (Section 4.4). α, in contrast, accommodates any number of annotators, allows the items to be rated by different annotators and different numbers of annotators, and can be applied to nominal as well as ordinal or metric data (Artstein & Poesio, 2008; Krippendorff, 2018). Krippendorff (2018) recommends relying on data with α ≥ 0.800 and considering values between 0.667 and 0.800 only for tentative conclusions.

人工标签有多可靠，还取决于标注者应用分类方案时有多一致。由于即使随机分配标签，也会出现一定程度的一致，所以用经过机会校正的系数来衡量。这类系数表明，实际的一致程度比碰巧能达到的高出多少（Artstein & Poesio, 2008）。本文使用 Krippendorff's α，定义见式 (2.1)，其中 D_o 是标注者之间观察到的分歧，D_e 是预期的分歧。完全一致时 α 为 1，一致程度只相当于偶然水平时为 0（Krippendorff, 2018）。其他系数也很常用，但对数据的要求更严格：Cohen's κ 只适用于两名标注者（Cohen, 1960），Fleiss' κ 要求每个样本的评分次数相同（Fleiss, 1971）。如果标注者多于两人，而且各样本的评分次数不同，就像本文这样（4.4 节），这两种都不适用。相比之下，α 允许任意数量的标注者，允许不同样本由不同的标注者、不同数量的标注者评分，并且适用于名义数据以及有序或数值数据（Artstein & Poesio, 2008；Krippendorff, 2018）。Krippendorff (2018) 建议只依赖 α ≥ 0.800 的数据，0.667 到 0.800 之间的值只用于得出初步结论。

（文献：Krippendorff, K. (2018). *Content Analysis: An Introduction to Its Methodology* (4th ed.). SAGE —— 年份以 Zotero 抓到的为准（2018 或 2019），正文统一。Artstein, R., & Poesio, M. (2008). Inter-coder agreement for computational linguistics. *Computational Linguistics*, 34(4), 555–596. DOI 10.1162/coli.07-034-R2。新增（23.12.）：Cohen, J. (1960). A coefficient of agreement for nominal scales. *Educational and Psychological Measurement*, 20(1), 37–46. DOI 10.1177/001316446002000104 ｜ Fleiss, J. L. (1971). Measuring nominal scale agreement among many raters. *Psychological Bulletin*, 76(5), 378–382. DOI 10.1037/h0031619（摘要已核对：每个样本由相同数量的评分者评分）。4.4 的“三个理由”和 4.5.2 的阈值都引用本节；4.4 那句“适用于任意人数……”与这里重复不要紧，那里是说明本研究为什么需要这些性质。）

## 2.6 Evaluation Metrics and Statistical Inference | 评价指标与统计推断（新增）

插在 2.5 之后；原 2.6 Related Work 顺延为 2.7，全文引用需检查。对应 Jonas 评论 82（„kommt in St.d.T“）和 85（Holm 的目的）。

### ① 评价指标
The performance of an automated classification is described by metrics that compare its predictions with the reference labels introduced in Section 2.5. The basic metric is accuracy, that is, the share of items that are classified correctly. To define it for items with one or several allowed labels, let C be the set of classes and N the number of items. Each item i has a predicted class ŷᵢ and a set of allowed labels Lᵢ ⊆ C. In conventional single-label classification, Lᵢ contains only the true label yᵢ. When the data contain items for which several labels are valid, evaluation practice counts a prediction as correct if it is one of these labels (Beyer et al., 2020; Shankar et al., 2020). This allowed-label-set accuracy is

  Accuracy = |{ i : ŷᵢ ∈ Lᵢ }| / N                                   (2.2)

and reduces to conventional accuracy when every item has a single allowed label.

Class-specific performance is described by precision and recall (Sokolova & Lapalme, 2009). Precision is the share of items assigned to a class that actually belong to it; recall is the share of items belonging to a class that are assigned to it. For a class c and items with a single label yᵢ, they are defined as

  P_c = |{ i : ŷᵢ = c ∧ yᵢ = c }| / |{ i : ŷᵢ = c }|                (2.3a)
  R_c = |{ i : ŷᵢ = c ∧ yᵢ = c }| / |{ i : yᵢ = c }|                (2.3b)

Precision is undefined for a class that is never predicted. The F1 value combines both as their harmonic mean and is therefore high only if both are high. Macro-averaged precision and recall are the unweighted means over the classes, so that each class counts equally regardless of its frequency. For the macro-averaged F1, two definitions are in use: the harmonic mean of macro precision and macro recall, and the mean of the class-wise F1 values. This thesis uses the latter, as the former can yield misleadingly high values when the errors are distributed very unevenly (Opitz & Burst, 2019):

  Macro-F1 = (1/|C|) Σ_c 2 P_c R_c / (P_c + R_c)                    (2.4)

自动分类的表现用指标来描述，这些指标把预测结果与 2.5 节介绍的参考标签比较。最基本的指标是准确率，即分类正确的样本所占的比例。为了给有一个或多个允许标签的样本定义准确率，设 C 为类别集合，N 为样本数。每个样本 i 有预测类别 ŷᵢ 和允许标签集 Lᵢ ⊆ C。在常规单标签分类中，Lᵢ 只包含真实标签 yᵢ。当数据中有些样本有多个有效标签时，评价惯例是：预测为其中任一标签即算正确（Beyer et al., 2020；Shankar et al., 2020）。这种允许标签集准确率见式 (2.2)；当每个样本只有一个允许标签时，它就等于常规准确率。

各类别的表现用 precision 和 recall 描述（Sokolova & Lapalme, 2009）。Precision 是被分到某一类的样本中，真正属于该类的比例；recall 是属于某一类的样本中，被正确分到该类的比例。对单标签样本按式 (2.3a)、(2.3b) 计算。某类别从未被预测时，precision 无定义。F1 是两者的调和平均，所以只有两者都高时，F1 才高。宏平均 precision 和 recall 是各类别的不加权平均，因此每个类别不论样本多少都同等计入。宏平均 F1 有两种定义：宏 precision 与宏 recall 的调和平均，以及各类别 F1 的平均；本文采用后者，因为当错误分布很不均匀时，前者可能给出高得有误导性的数值（Opitz & Burst, 2019），见式 (2.4)。

（说明：公式来自旧 5.2 的式 5.1–5.3，简化为通用写法；旧的 Allowed Precision / Recall 和 strict F1 不再使用。第 5 章只用单义 BG 上的宏指标，所以这里 P/R 按单标签定义即可。5.2 已写“classes that a configuration never predicts are excluded from the macro precision”，与这里的“无定义”对应。Word 里公式用公式编辑器排版。）

### ② Bootstrap 置信区间与 BCa

All of these metrics are calculated on a limited number of items; if other items had been selected, the values could be different. This uncertainty is expressed by a confidence interval. This thesis uses the customary confidence level of 95 %: if the study were repeated many times with different items, about 95 % of the resulting intervals would contain the true value. Such intervals can be obtained with the bootstrap, which repeatedly draws samples of the same size with replacement from the observed data and recalculates the statistic for each resample (Efron & Tibshirani, 1993). The resampled values show how much the statistic varies. The simplest way to obtain a 95 % interval is to take the middle 95 % of these values, leaving out the lowest and the highest 2.5 %. The limits of this percentile interval are thus the 2.5th and 97.5th percentiles. However, when the distribution of these values is skewed or bounded, for example for accuracies close to 100 %, this interval can be shifted. For this reason, this thesis uses the bias-corrected and accelerated (BCa) interval, which adjusts the limits with two quantities (Efron, 1987). One is the bias correction, which is derived from the share of resampled values that lie below the original estimate. The other is the acceleration, which captures the skewness of the distribution. It is estimated by the jackknife, in which the statistic is recalculated with one observation left out at a time.

这些指标都是在有限数量的样本上计算的；如果选的是其他样本，数值可能会不同。这种不确定性用置信区间来表示。本文采用常用的 95 % 置信水平：如果用不同的样本多次重复这项研究，得到的区间中约有 95 % 会包含真实值。这样的区间可以用 bootstrap 得到：它从观测数据中有放回地反复抽取同样大小的样本，并对每个样本重新计算统计量（Efron & Tibshirani, 1993）。重抽样得到的数值反映了统计量的波动程度。得到 95 % 区间最简单的方法，是取这些数值中间的 95 %，去掉最低和最高的各 2.5 %。因此，这种百分位区间的两个边界就是第 2.5 和第 97.5 百分位。然而，当这些数值的分布偏斜或有界时（例如准确率接近 100 %），这个区间可能会偏移。因此，本文采用 BCa（偏差校正和加速）区间，它用两个量来调整区间边界（Efron, 1987）。一个是偏差校正，由重抽样值中低于原始估计值的比例得出；另一个是加速度，反映分布的偏斜程度，用 jackknife 估计，即每次去掉一个观测值，重新计算统计量。

### ③ 差异的显著性

The confidence intervals described so far refer to individual values. When two models, or a model and the human annotators, are compared, a difference in accuracy may be real, or it may only have arisen because these particular items were selected. A difference is called statistically significant if it is unlikely to have arisen from this selection alone. To test this, the difference between the two values is calculated in each resample, with both evaluated on the same items (Koehn, 2004; Berg-Kirkpatrick et al., 2012), and a 95 % interval is formed from these differences. A difference of zero means that both perform equally well. If the interval contains zero, this possibility cannot be ruled out; if it does not contain zero, the difference is considered significant at the 5 % level. This means that, if there were no real difference, a significant result would be expected in only about 5 % of cases. It is not sufficient to compare the two individual intervals, as a difference can be significant even if they overlap. In addition, a p-value indicates how strongly the data speak against the assumption that there is no difference: the smaller the p-value, the stronger the evidence. It can be derived from the interval as the smallest significance level at which the corresponding interval no longer contains zero (Hall, 1992; Thulin, 2024, Sections 7.4.3 and 14.2).

前面介绍的置信区间针对的是单个数值。比较两个模型，或者比较模型和人工标注者时，准确率的差异可能是真实的，也可能只是因为恰好选了这些样本。如果差异不太可能仅由样本的选择造成，就称它在统计上显著。为了检验这一点，在每次重抽样中计算两者的差值，两者都在同样的样本上评估（Koehn, 2004；Berg-Kirkpatrick et al., 2012），再由这些差值得出 95 % 区间。差值为 0 表示两者表现一样好。如果区间包含 0，就不能排除这种可能；如果不包含 0，就认为差异在 5 % 水平上显著。也就是说，如果实际上没有差异，只有约 5 % 的情况会得出显著的结果。只比较两个单独的区间是不够的，因为即使它们重叠，差异也可能显著。此外，p 值表示数据在多大程度上反对“没有差异”这一假设：p 值越小，证据越强。它可以由区间得出，即相应区间不再包含 0 的最小显著性水平（Hall, 1992；Thulin, 2024, Sections 7.4.3 and 14.2）。

### ④ 多重比较

When many comparisons are made, the probability that at least one of them appears significant by chance increases. The Holm procedure adjusts the p-values of a group of related comparisons (a family) so that this probability does not exceed the chosen level. It is less strict than the simpler Bonferroni correction, so that real differences are more likely to be detected (Holm, 1979; Bender & Lange, 2001).

进行多次比较时，至少有一个比较因偶然而显得显著的概率会增大。Holm 方法调整一组相关比较（family）的 p 值，使这一概率不超过设定水平。它没有更简单的 Bonferroni 校正那么严格，因此更容易发现真实的差异（Holm, 1979；Bender & Lange, 2001）。

## 2.7 Related Work and Research Gap | 相关研究与研究空缺（原 2.6）

### ① LLM 在机械设计与 CAD 分类中的应用

The related work was identified through searches in scientific databases and publisher platforms, including ScienceDirect, SpringerLink, Cambridge Core and arXiv, using combinations of terms such as large language model, vision-language model, CAD, assembly, functional classification and design reuse, and through the references of the identified studies. Only a few studies have applied LLMs to the functional classification of mechanical components. Among the studies reviewed, the most closely related is that of Elhambakhsh et al. (2025), who fine-tuned GPT-3.5 Turbo on function-labelled data from the Oregon State Design Repository and applied it to parts from the ABC dataset, using part names and their associated assembly names as textual input. Related studies examine the semantic knowledge that LLMs derive from such names. Meltzer et al. (2024) showed that the names designers assign to parts and assemblies in CAD files contain semantic information that LLMs can use, for example to predict part–whole relationships, while also pointing out the limitations of text data alone. Grandi and Riquelme (2025) used the assembly and part names of a public CAD dataset for a text classification task and analysed the failure modes that arise when learning from such names. Vision-based approaches work with rendered views and further data of CAD models instead of names. Gao et al. (2027) proposed KDH-CAD for mechanical part classification from multi-view CAD renderings, combining a frozen vision–language model with structured domain knowledge and a small amount of labelled CAD data. Liu et al. (2026) use vision-language models to retrieve parts within CAD assemblies without additional training, guiding the models with corrected examples of earlier errors.

相关研究通过在科学数据库和出版平台（包括 ScienceDirect、SpringerLink、Cambridge Core 和 arXiv）中检索确定，检索词组合包括 large language model、vision-language model、CAD、assembly、functional classification 和 design reuse，并追溯了已找到文献的参考文献。把 LLM 用于机械零部件功能分类的研究还很少。在本文回顾的研究中，最直接相关的是 Elhambakhsh et al. (2025)：他们用 Oregon State Design Repository 中带功能标签的数据微调 GPT-3.5 Turbo，并将其应用于 ABC 数据集中的零件，以零件名称及其所属装配体名称作为文本输入。相关研究考察了 LLM 能从这类名称中得到哪些语义知识。Meltzer et al. (2024) 表明，设计者在 CAD 文件中给零件和装配体起的名称包含 LLM 可以利用的语义信息，例如用来预测零件与整体的关系，同时也指出了只用文本数据的局限。Grandi and Riquelme (2025) 用一个公开 CAD 数据集中的装配体和零件名称做文本分类，分析了从这些名称中学习时出现的失败模式。基于视觉的方法则不用名称，而是使用 CAD 模型的渲染视图和其他数据。Gao et al. (2027) 提出 KDH-CAD，结合冻结的视觉语言模型、结构化领域知识和少量带标签的 CAD 数据，依据 CAD 多视图渲染图对机械零件分类。Liu et al. (2026) 用视觉语言模型在 CAD 装配体中检索零件，无需额外训练，而是用已纠正的历史错误示例来引导模型。

（文献检索说明（18.12.）：平台按实际使用写了四个主要的；ResearchGate、DBLP、DIN Media、大学机构库（OuluREPO、DTU Orbit、SDU、ÉTS、HAL）、作者网站和 GitHub 只用于获取全文或核对书目，不写进正文。检索词大致如此（18.12. 确认），之后可再补充；不加“研究合作的文献”一句。
核对（18.12.，摘要层面）：
- Elhambakhsh, Grandi & Ko (2025) ASME IDETC-CIE, DOI 10.1115/DETC2025-169759（arXiv 2505.01627）：用微调做领域适配，对装配零件的功能分类；以 Oregon State Design Repository 为领域知识，再用于 ABC 数据集。已核对（18.12.）：5.2 Fine-Tuning（作者稿 S. 5），提示词为 “what is the function of a part {part name} in the system {assembly name}?”，输入是零件名称 + 所属装配体名称；提示词中的功能类别定义是分类规则。
- Meltzer, Lambourne & Grandi (2024) JCISE 24, DOI 10.1115/1.4062454：CAD 中用户给的名称；LLM 能利用这些有噪声的名称预测 part-part / part-whole 关系；也指出只用文本的局限。
- Grandi & Riquelme (2025) arXiv 2505.01559：ABC 数据集中的装配体名称和零件名称，文本分类任务，分析失败模式。
- Gao, Yang & Zou (2027) Computer-Aided Design 202, 104158（arXiv 2606.01702）：KDH-CAD，基础模型 + 教材 / 教程中的结构化领域知识 + 少量标注样本，不微调基础模型；零件分类 250 个样本 92.6 %。已核对（18.12.）：3.3 Specialized Design for Part Classification，每个零件渲染为多视图图片，由 VLM 视觉编码器提取特征（官方代码：每个模型 12 张视图）；教材 / 教程提供领域知识。基础模型冻结，但知识校准网络需要训练，所以不写“无需训练”。
- Liu, Zhang & Tan (2026) ICLR 2026：无需训练、用 VLM 在 CAD 装配体中按规格检索零件；Error Notebook（纠正过的推理示例）+ RAG。
- Shahwan et al. (2015) 已在 2.1 ③（规则方法），这里不再重复。）

### ② 研究空缺

To the best of the author's knowledge, no study has yet combined the information sources typically available in a company's PDM system, such as drawings, CAD views, bills of materials and data sheets, for the functional classification of assemblies. Existing studies are often evaluated on publicly available datasets, which do not necessarily represent the documentation of engineering practice. Moreover, label ambiguity is often not considered, and the LLMs are rarely compared with several human annotators who apply the same classification rules. This thesis addresses these gaps by evaluating LLMs on assemblies and documentation from industrial practice, comparing them with a multi-annotated human classification under the same classification rules, and representing ambiguity explicitly through sets of allowed labels (Section 1.3).

据作者所知，还没有研究把企业 PDM 系统中通常可用的信息来源（例如图纸、CAD 视图、物料清单和数据表）结合起来用于 BG 的功能分类。已有研究往往在公开数据集上评估，而这些数据集不一定代表工程实践中的文档。此外，标签歧义往往没有被考虑，也很少把 LLM 与按相同分类规则工作的多名人工标注者进行比较。本文针对这些空缺：在来自工业实践的 BG 及其文档上评估 LLM，按同样的分类规则将其与多人标注的人工分类比较，并用允许标签集明确表示歧义（1.3 节）。

（依据：ICED 引言最后一段的三点空缺（PDM 多源资料、公开数据集、歧义 / 一致性 / 多人标注比较）。18.12. 已改为 ICED 的说法 “label ambiguity is often not considered”；“很少与多名人工标注者比较”同样按 ICED 写成 “rarely”。）

---

# 3 Methodology

[待写：章引言，2–3 句]

## 3.1 Industrial Partner | 工业合作伙伴

### ① BMG 与专用机械制造

This thesis was carried out at BMG, a global supplier of special-purpose machinery within the Bosch Group that develops and integrates assembly and testing systems for production (Bosch Manufacturing Solutions, 2026). According to the company, more than 5,000 manufacturing systems and 10,000 successful projects have been realised worldwide (Bosch Manufacturing Solutions, 2026). Since each system is designed for a specific product and production process, assemblies are developed for individual projects, which makes their later reuse both promising and difficult (Section 1.1). Handling assemblies, which move, turn, grip or position workpieces between the process steps, are a central part of these systems and form the subject of this thesis.

本研究在 BMG 完成。BMG 是博世集团内的全球性专用机械供应商，开发并集成用于生产的装配和检测系统（Bosch Manufacturing Solutions, 2026）。据公司介绍，在全球已实现 5,000 多套制造系统和 10,000 个成功项目（Bosch Manufacturing Solutions, 2026）。由于每套系统都是针对特定产品和生产工艺设计的，BG 是为单个项目开发的，这使它们日后的复用既有前景又有难度（1.1 节）。搬运 BG 在各工序之间移动、转动、夹持或定位工件，是这些系统的核心组成部分，也是本文的研究对象。

（文献：Bosch Manufacturing Solutions. (2026). *Who we are*. https://www.boschmanufacturingsolutions.com/company/ —— 官网写 “More than 5,000 manufacturing systems and 10,000 successful projects worldwide”；“global supplier in the area of special purpose machinery … individual & intelligent assembly and testing solutions” 见官网 Services 页。Zotero 条目类型 Web Page，访问日期写上。18.12.：数字按官网原文的两组数字分开写；不写供货对象、员工数和站点（没有可公开引用的来源，正文不需要）。研究项目（1.1）由谁主持、在哪里，写第 1 章时补。）

## 3.2 Situation Analysis | 现状分析

### ① 文档系统（由 4.2 改写，Jonas 评论 35）

Assembly data at BMG is distributed across several systems. Teamcenter serves as the product lifecycle management (PLM) system in which engineering data such as CAD models and drawings are stored. The Documentation Tool for Customers (DFC) links bills of materials and project structures from SAP and Autodesk Vault with the associated technical documentation, so that drawings, 3D models and documents of machines, workstations and components can be retrieved by their identification numbers [citation]. Both systems organise the data mainly by identification numbers and project structures rather than by the function of an assembly. Design engineers describe the resulting data landscape as fragmented, with inconsistent terminology across systems (Fastabend et al., 2026b).

BMG 的 BG 数据分布在多个系统中。Teamcenter 是产品生命周期管理系统，存储 CAD 模型和图纸等工程数据。DFC 把 SAP 和 Autodesk Vault 中的物料清单、项目结构与相应的技术文档关联起来，因此可以按编号检索机器、工位和组件的图纸、3D 模型和文档 [citation]。两个系统主要按编号和项目结构组织数据，而不是按 BG 的功能。设计工程师认为由此形成的数据环境是零散的，各系统之间术语也不统一（Fastabend et al., 2026b）。

和原文（4.2）相比改了什么：
- 主语从“本研究的技术信息来自两个系统”改成“BMG 的 BG 数据分布在多个系统中”，写的是现状，不是本研究的取数过程。
- 新增两句：两个系统按编号和项目结构组织、不按功能；数据环境零散、术语不统一（CIRP 论文访谈结果）。这样自然引出 ② 的检索问题。
- [citation]：DFC 为内部系统，可引用内部文档，或删除。

（22.12. 已过时：4.2 中这段已删除，内容并入 4.2 第三段；以下仅留档，build 仍读取。）
在 Word 里移动时，4.2 中这段改为只留数据来源：
> The documentation of the assemblies was collected from Teamcenter and DFC (Section 3.2). Where documents were not available in DFC, technical drawings and bills of materials were generated directly from the engineering data in Teamcenter. For each assembly, the available material comprises the German and English designations, at least five CAD screenshots (one isometric view and four views taken from the corners of the assembly), technical drawings, bills of materials and data sheets.

中文：BG 的文档从 Teamcenter 和 DFC 收集（见 3.2）。DFC 中没有的文档，直接根据 Teamcenter 中的工程数据生成技术图纸和物料清单。每个 BG 的可用资料包括德文和英文名称、至少五张 CAD 截图（一张等轴测视图和四张从各角度拍摄的视图）、技术图纸、物料清单和数据表。
同时 4.1.2 的 „Teamcenter or DFC (Section 4.2)“ 改为 (Section 3.2)。

### ② 现有的检索方式

Although PDM and PLM systems such as Teamcenter are widely used, their search functions mainly support traceability through formally defined relations, while contextual information such as the function of an assembly is insufficiently represented (Fastabend et al., 2026b). In a survey of 92 design engineers at BMG, the information most frequently used to search for assemblies was the assembly ID (87 %), followed by the project ID (61 %), the assembly name (35 %) and the PDM ID (34 %); functional descriptions were used by only 20 %. About half of the engineers rated entering search criteria in the existing systems as difficult or very difficult, and the most frequent problems were irrelevant (74 %) and inaccurate (55 %) search results (Fastabend et al., 2026b). Without structured metadata, engineers may have to rely on informal knowledge sharing or time-consuming searches across several systems.

尽管 Teamcenter 等 PDM/PLM 系统已广泛使用，但它们的搜索功能主要支持通过形式化关系进行追溯，而 BG 的功能等上下文信息表达不足（Fastabend et al., 2026b）。在对 BMG 92 名设计工程师的调查中，搜索 BG 时最常用的信息是 BG 编号（87 %），其次是项目号（61 %）、BG 名称（35 %）和 PDM 编号（34 %）；只有 20 % 使用功能描述。约一半的工程师认为在现有系统中输入搜索条件困难或非常困难，最常见的问题是搜索结果不相关（74 %）和不准确（55 %）（Fastabend et al., 2026b）。由于缺少结构化的元数据，工程师可能不得不依靠非正式的经验交流，或在多个系统中耗时地查找。

### ③ 工程师希望怎样搜索

Most engineers see a benefit of assembly reuse for almost all or many of their projects (78 %), and the main difficulty lies less in adapting an assembly than in identifying a suitable one (Fastabend et al., 2026b). For a future search system, text-based input is clearly preferred, with natural language prompts named most often (Fastabend et al., 2026b). When 48 engineers formulated 169 search prompts, 83 % considered a qualitative description of the assembly function relevant, yet none of the prompts described the function explicitly; in 84 % of them it was conveyed only implicitly through the assembly designation, and the designations varied considerably between engineers (Fastabend et al., 2026a). Designations alone, however, do not reliably indicate the functional class of an assembly (Section 4.2).

大多数工程师认为复用 BG 对几乎所有或很多项目都有益（78 %），主要困难不在于改型，而在于找到合适的 BG（Fastabend et al., 2026b）。对未来的搜索系统，工程师明显偏好文本输入，其中自然语言提示词被提到得最多（Fastabend et al., 2026b）。在 48 名工程师写出的 169 条搜索提示词中，83 % 的人认为对 BG 功能的定性描述很重要，但没有一条提示词明确描述功能；84 % 只通过 BG 名称间接表达，而且不同工程师使用的名称差异很大（Fastabend et al., 2026a）。但仅凭名称并不能可靠地判断 BG 的功能类别（见 4.2）。

### ④ 对功能分类的需求

The engineers suggested a pre-classification of assemblies and standardised functional descriptions to make the search more efficient and relevant, and required that the underlying data be structured according to functional, parametric and contextual criteria (Fastabend et al., 2026b). A function-based ontological structure of the assemblies was rated as particularly useful by 64.6 % of the engineers as the basis for a targeted and semantically consistent search, while incorrect or incomplete classifications of existing assemblies can hardly be compensated for by a prompt-based search (Fastabend et al., 2026a). A reliable function-based classification of the in-house assemblies is therefore an important prerequisite for their systematic reuse, which motivates the classification scheme and the experiments in Chapters 4 and 5.

工程师建议对 BG 进行预分类并提供标准化的功能描述，以提高搜索效率和相关性，并要求底层数据按功能、参数和上下文标准结构化（Fastabend et al., 2026b）。64.6 % 的工程师认为按核心功能建立 BG 的本体结构特别有用，可作为有针对性、语义一致的搜索的基础；同时，已有 BG 的分类错误或不完整，很难靠提示词搜索来弥补（Fastabend et al., 2026a）。因此，对自研 BG 进行可靠的功能分类是系统复用的重要前提，这也是第 4、5 章分类方案和实验的出发点。

（已确认 17.12.：BMG 目前没有对自研 BG 的功能分类，④ 可定稿。）

文献（3.2）：
- Fastabend, J., Agovic, I., Roth, D., Neumann, R., Hammer, C., & Kreimeyer, M. (2026a). How would engineers use LLMs for assembly search if they could? – An empirical study for fostering generative AI-driven design reuse in the future. Proceedings of the Design Society, 6, 2293–2302. https://doi.org/10.1017/pds.2026.10587
- Fastabend, J., Zheng, M., Roth, D., Neumann, R., Hammer, C., & Kreimeyer, M. (2026b). Empirical analysis of requirements for a CAD assembly search system. Procedia CIRP, 142, 37–42. https://doi.org/10.1016/j.procir.2026.05.220
- 注意：DESIGN 论文写“92 人中 81 % 偏好提示词或自由文本”，但 CIRP 原文里是：提示词 36 %，其他文本输入 87 %，没有 81 % 这个数。所以不引用 81 %，直接用 CIRP 原文的数字。
- ICED 稿里的 „Fastabend et al., 2026a/b“ 指另外两篇，全文统一编号时注意。

（3.2 调查数字核对（18.12.）：Fastabend, J., Zheng, M., Roth, D., Neumann, R., Hammer, C., & Kreimeyer, M. (2026b). Empirical analysis of requirements for a CAD assembly search system. *Procedia CIRP*, 142, 37–42。92 名参与者全部来自 BMG。Q1、Q3、Q5、Q6 由 92 人回答，Q2、Q4 由 87 人，Q7 由 91 人。3.2 用到的百分比——78 %（Q1：31 % + 47 %）、约一半（Q3：36 % + 14 %）、74 % / 55 %（Q5）、87 / 61 / 35 / 34 / 20 %（Q6）——分母都是 92，正确；“改型不是主要困难”来自 Q4（87 人）的作者解读；“偏好文本输入”来自 Q7（91 人），正文没写百分比。）

## 3.3 Research Approach | 研究方法

### ① 研究流程

Figure 3.1 shows the research approach. First, a codebook was developed that defines the functional classes and the rules for assigning an assembly to them (Section 4.1). A dataset of assemblies from BMG was compiled together with their technical documentation (Section 4.2). In a labeling workshop, human annotators classified the assemblies according to the codebook (Section 4.3). Their classifications were reviewed against the codebook and the documentation, which yielded a first reference and a division of the assemblies into ambiguity regimes (Section 4.4). The agreement among the annotators is reported for the assemblies with an unambiguous classification (Section 4.5). The LLMs then classified the same assemblies under the same codebook rules, with different models, prompt variants and input representations (Section 5.1). As the LLMs could assign labels that had not been considered before, every label assigned by a human annotator or an LLM was reviewed once more, without knowing its source, to form the final reference of allowed label sets (Section 5.2). Finally, the human and LLM classifications were evaluated against this reference (Sections 5.3–5.8).

The codebook was developed jointly by the author and the supervisor. The author compiled the dataset, contributed to organising the labeling workshop and evaluated it, carried out all LLM experiments and the evaluation in Chapter 5 and took part in the final review. Parts of the results are also reported in Fastabend et al. (2027).

（21.12. 新增：职责说明。Fastabend et al. (2027) = ICED 2027 投稿（已提交），参考文献条目待补标题和作者。）

图 3.1 给出研究流程。首先编写 Codebook，定义功能类别以及把 BG 归入各类别的规则（4.1 节）。汇编了 BMG 的 BG 数据集及其技术文档（4.2 节）。在标注研讨会中，人工标注者按 Codebook 对这些 BG 分类（4.3 节）。对照 Codebook 和文档复核他们的分类，得到第一版参考和 BG 的歧义区间划分（4.4 节）。标注者之间的一致性在分类明确的 BG 上报告（4.5 节）。随后 LLM 在相同的 Codebook 规则下，用不同的模型、prompt 变体和输入方式对同一批 BG 分类（5.1 节）。由于 LLM 可能给出之前没有考虑过的标签，人工标注者和 LLM 给出的每个标签都在不知道来源的情况下再次复核，形成由允许标签集构成的最终参考（5.2 节）。最后，按这一参考评估人工和 LLM 的分类（5.3–5.8 节）。

Codebook 由作者与导师共同制定。作者整理了数据集，参与组织并分析了标注研讨会，完成了第 5 章的全部 LLM 实验和评估，并参与了最终复核。部分结果也收录于 Fastabend et al. (2027)。

*[Figure 3.1: Research approach]*（图 3.1：研究流程。文件：`thesis/figures/fig_3_1_research_approach_v2.png`（脚本 make_fig_3_1.py，19.12. 统一风格）；旧版 .dot 不再使用。）

<img src="figures/fig_3_1_research_approach_v2.png" alt="Figure 3.1" width="720">

### ② 研究问题与方法的对应

Table 3.1 assigns the research questions to the chapters in which they are answered.

表 3.1 列出各研究问题在哪些章节中回答。

**Table 3.1: Research questions and corresponding sections**（表 3.1：研究问题与对应章节）

| Research question | Method | Sections |
| --- | --- | --- |
| RQ1: Rule-based classification and human consistency | Codebook, labeling workshop, review, Krippendorff's α | 4.1, 4.4, 4.5 |
| RQ2: LLM accuracy compared with human annotators, including ambiguous assemblies | Accuracy against allowed label sets, bootstrap intervals, difference tests with Holm correction | 5.2, 5.5, 5.6, 5.7 |
| RQ3: Effect of prompt design and input representation | Prompt variants P1–P4, PDF / image / text input | 5.3, 5.4 |

Cost and processing time are not the subject of a separate research question; they are reported as additional information on the practical applicability (Sections 4.5.3 and 5.8).

成本和处理时间不单独作为研究问题，而是作为实际可用性的补充信息报告（4.5.3、5.8 节）。

（RQ4 已于 18.12. 降级。表中 RQ 用简称，完整问题见 1.3。）

---

# 待处理汇总
- 3.2 ①（自己加，只在本地 Word 里）：DFC 那句按内部来源改写，并在 Zotero 里添加该内部来源的引用，替换 [citation]。
- Zotero（自己加）：把 3.2 和其他章节用到的文献加进 Zotero，再在 Word 里插入引用并刷新参考文献。有 DOI 的用“Add Item by Identifier”导入：Fastabend et al. 10.1017/pds.2026.10587 和 10.1016/j.procir.2026.05.220。
- 文献：主功能的经典文献（2.1）；Krippendorff 原始文献；Efron (1987)；ICED 中的 Brière-Côté、Karhunen、Mustonen & Harkonen、Løkkegaard、Fastabend 2026a/b、Hesse & Malisa、Meltzer、Elhambakhsh、Grandi & Riquelme、Gao、Liu、Shahwan 加入参考文献。
- 1.1 ③：研究项目的名称和范围（问 Jonas 或查项目资料）。
- ~~RQ4 是否保留~~：已降级（18.12.）。
- 2.6 ①：公式从 5.2 移来；原 2.6 → 2.7，检查全文引用。
- 3.2：Teamcenter/DFC 移过来后的三处配套修改。
- 3.3：流程图。
- 1.4：全文结构定稿后写。
