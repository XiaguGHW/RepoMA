# 1 Introduction

Industrial production systems rely on handling assemblies to grip, move and position workpieces. Existing assemblies are easier to find and reuse in new projects if they are classified by their main function. This thesis examines how reliably large language models (LLMs) can use technical documentation to classify assemblies by main function and compares their performance with that of human annotators. This chapter presents the industrial context and motivation, defines the problem, formulates the objective and research questions, and outlines the structure of the thesis.

工业生产系统依靠搬运装配体完成工件的夹持、移动和定位。如果现有装配体按主功能分类，就更容易在新项目中找到并复用它们。本文考察大语言模型（LLM）依据技术文档按主功能对装配体分类的可靠性，并将其表现与人工标注者的表现进行比较。本章介绍工业背景与研究动机，说明待解决的问题，提出研究目标与研究问题，并概述论文结构。

## 1.1 Motivation and Industrial Context | 动机与工业背景

### ① 复用的价值与现状

In special-purpose machine building, each production system is developed for a specific product and process. Reusing components from earlier projects can lower design costs and reduce lead times (Brière-Côté et al., 2010). However, design reuse in such engineer-to-order settings faces challenges related to methodological support and the structuring of product information (Karhunen et al., 2024; Mustonen & Harkonen, 2024). Knowledge is also often shared and reused between projects in an incomplete and unstructured way (Løkkegaard et al., 2023), which can make suitable assemblies from earlier projects hard to find. The motivation in this paragraph follows Fastabend et al. (2027), a paper from the same research collaboration.

在专用机械制造中，每套生产系统都是为特定的产品和工艺开发的。通过复用以往项目的组件，可以降低设计成本并缩短交付周期（Brière-Côté et al., 2010）。然而，这类按订单设计（engineer-to-order）环境中的设计复用仍面临方法支持和产品信息结构化方面的挑战（Karhunen et al., 2024；Mustonen & Harkonen, 2024）。此外，项目之间的知识传递和复用往往缺乏组织，内容也不完整（Løkkegaard et al., 2023），这使得以往项目中合适的 BG 有时难以找到。本段的动机依据 Fastabend et al.（2027），该论文来自同一个合作研究项目。

### ② 研究项目、BMG 现状与按主功能分类的作用

This thesis is part of a research collaboration on the use of generative artificial intelligence (AI) for design reuse, carried out jointly by the Institute for Engineering Design and Industrial Design (IKTD) at the University of Stuttgart and Bosch Manufacturing Solutions (BMG). At BMG, engineers currently search for assemblies mainly by identification numbers and designations, whereas the function of an assembly is insufficiently represented in the existing systems (Fastabend et al., 2026b). Classifying assemblies by main function is considered an important step toward representing them in a way that supports search and reuse (Fastabend et al., 2026a). Classifying a large stock of existing assemblies manually, however, requires considerable effort, which motivates an automated classification.

本文是斯图加特大学设计技术与工业设计研究所（IKTD）与 Bosch Manufacturing Solutions（BMG）合作研究的一部分，双方共同研究生成式人工智能（AI）在设计复用中的应用。在 BMG，工程师目前主要通过编号和名称搜索 BG，而现有系统对 BG 功能的体现不足（Fastabend et al., 2026b）。要以便于检索和复用的方式描述 BG，按主功能分类被认为是重要的一步（Fastabend et al., 2026a）。但对大量现有 BG 进行人工分类需要相当大的投入，这促使人们考虑自动分类。

### ③ LLM 的机会与本文的做法

LLMs offer a new approach to this task. They can follow written instructions to solve new tasks without task-specific training data (Brown et al., 2020). In this thesis, LLMs and human annotators therefore classify the same handling assemblies of BMG by main function according to the same rules, and their results are compared.

LLM 为这一任务提供了新的途径。它们可以遵循文字指令完成新任务，无需针对该任务的训练数据（Brown et al., 2020）。因此，本文让 LLM 和人工标注者按照同样的规则，对 BMG 的同一批搬运 BG 按主功能分类，并比较两者的结果。

（文献同 ICED 引言，Word 参考文献需新增：Brière-Côté, A., Rivest, L., & Desrochers, A. (2010). Adaptive generic product structure modelling for design reuse in engineer-to-order products. *Computers in Industry*, 61(1), 53–65. DOI 10.1016/j.compind.2009.07.005 ｜ Karhunen, V., Juuti, T., & Järvenpää, E. (2024). Supporting design reuse in engineer-to-order context: A systematic literature review. *Proceedings of NordDesign 2024*, 521–529. DOI 10.35199/NORDDESIGN2024.56 ｜ Mustonen, E., & Harkonen, J. (2024). Commercial and technical productization for design reuse in engineer-to-order business. *IEEE Transactions on Engineering Management*, 71, 1271–1284. DOI 10.1109/TEM.2022.3155791（2022 在线发表，卷页年份 2024）｜ Løkkegaard, M., Bertram, C. A., Mortensen, N. H., Hvam, L., & Haug, A. (2023). Identifying profitable reference architectures in an engineer-to-order context. *International Journal of Production Research*, 61(4), 1358–1372. DOI 10.1080/00207543.2022.2036850。四篇已核对（18.12.）：Brière-Côté 摘要倒数第 2 句（降低设计成本、缩短交付周期）✓；Karhunen 摘要及第 4、5 节（ETO 方法缺口）△ → 句子收窄；Mustonen & Harkonen 摘要、第 V、VI 节（产品化不足导致复用不足）△ → 句子收窄；Løkkegaard 摘要第 3 句（跨项目知识传递与复用 unstructured, incomplete）✓。书目信息均一致。提纲里原有的 Hou et al. (2023)、Lupinetti et al. (2019)、Ning et al. (2024) 不使用（Hou 见下）。
研究项目（18.12. 确认）：IKTD（斯图加特大学）与 BMG 的合作，不写正式项目名称；依据是 Fastabend et al. (2026a) 的作者单位（公开）。IKTD 英文全称已核对。4.2 中 „the research project outlined in Section 1.1“ 引用这里。Hou et al. (2023) 已核对引言（18.12.）：原文为 “at least 75% of new product designs reuse existing knowledge and models”，转引自 Ullman，并非 Hou 自己的调查；与“约 75 % 的新零件模型基于已有设计改型”在数量限定、对象和含义上都不同；另引 Gunn 的 20 % / 40 % / 40 % 是另一来源。决定：1.1 不用任何百分比，只保留定性论述（复用可节省时间和成本，Brière-Côté et al., 2010）。）

## 1.2 Problem Statement | 问题陈述

### ① 功能的主观性与歧义

An assembly's function is not an objective property that its documentation directly reveals. Which functions are regarded as main functions depends on the viewpoint and the chosen system boundary (Pahl et al., 2021, p. 16). Different engineers may therefore describe the same assembly in different ways. For some assemblies, the documentation can reasonably support several classes, so there is no single correct answer. Disagreement in such cases does not necessarily indicate an error (Plank, 2022), and an evaluation of automated classification has to take this into account.

BG 的功能并非能够直接从文档中读出的客观属性。哪些功能被视为主功能，取决于观察角度和所选的系统边界（Pahl et al., 2021, S. 16）。因此，不同的工程师可能以不同方式描述同一个 BG。对于某些 BG，文档可以为不止一个类别提供合理依据，因此没有唯一正确的答案。这种情况下的分歧不一定意味着有人出错（Plank, 2022），对自动分类的评估必须考虑到这一点。

### ② 文档的多样性

The documentation of an assembly consists of different types of documents, such as computer-aided design (CAD) views, technical drawings, bills of materials and data sheets, whose extent and completeness vary between assemblies. Designers choose the designations, which are not always consistent (Shahwan et al., 2015), so the function usually has to be inferred from several documents (Section 2.2). It is therefore not obvious how the documentation should be provided to an LLM and which information the models actually use.

BG 的文档由不同类型的文档组成，例如 CAD 视图、技术图纸、物料清单和数据表，各 BG 文档的多少和完整程度不同。设计者自行选择名称，命名并不总是一致（Shahwan et al., 2015），因此通常需要从多份文档中推断功能（2.2 节）。所以，应该以什么形式把文档提供给 LLM、模型实际用到了哪些信息，都不是显而易见的。

### ③ 研究空缺

It therefore remains unclear whether LLMs can use such documentation to identify the main function of industrial assemblies as reliably as human annotators. Existing studies mostly rely on part and assembly names or on public datasets, and label ambiguity and the comparison with several human annotators are often not considered (Section 2.7).

因此，LLM 依据这类文档识别工业 BG 的主功能时，能否达到人工标注者的可靠程度，仍不清楚。已有研究大多依赖零件和装配体名称或公开数据集，而且往往没有考虑标签歧义，也没有与多名人工标注者比较（2.7 节）。

## 1.3 Objectives and Research Questions | 研究目标与研究问题

### ① 研究目标

The objective of this thesis is to address this gap by systematically comparing how LLMs and human annotators classify assemblies from industrial practice. To this end, the thesis establishes a rule-based classification scheme and examines how consistently human annotators apply it. The LLMs are then evaluated on the same assemblies, and the influence of the prompt and the input representation is analysed. This approach leads to three research questions:

本文的目标是针对这一空缺，系统地比较 LLM 和人工标注者对来自工业实践的 BG 的分类。为此，本文先建立一套基于规则的分类方案，并考察人工标注者应用该方案时的一致性；然后在同一批 BG 上评估 LLM，并分析 prompt 和输入方式的影响。这一研究思路引出三个研究问题：

### ② 研究问题

- **RQ1:** How can assemblies be classified consistently by their main function using a set of rules, and how consistently do human annotators apply these rules?
- **RQ2:** How accurately do LLMs classify assemblies compared with human annotators, including assemblies whose documentation supports more than one class?
- **RQ3:** How do prompt design and input representation influence classification accuracy?

- RQ1：如何依据一套规则按主功能对 BG 进行一致的分类？人工标注者应用这些规则时的一致性如何？（第 4 章：Codebook、工作坊、α）
- RQ2：与人工相比，LLM 的分类准确率如何？包括文档支持多个类别的 BG。（5.6，差值区间）
- RQ3：prompt 设计和输入方式对分类准确率有什么影响？（5.3、5.4）

In addition to these research questions, the cost and processing time of the LLM-based classification are reported to indicate its practical applicability (Section 5.8).

除这些研究问题外，还报告了基于 LLM 的分类的成本和处理时间，以说明其实际可用性（5.8 节）。

已定：
- RQ1 不加 „even though functions can be interpreted differently“（这一点已在 1.2 ①）。
- RQ4 已降级（18.12.）：不作为研究问题，成本和处理时间作为补充信息在 5.8 报告，第 6 章讨论中提及；表 3.1 删去 RQ4 一行。
- 2.7 研究空缺引出这些 RQ；3.3 对应 RQ 与方法；最后一章逐条回答 RQ1–RQ3。

## 1.4 Structure of the Thesis | 论文结构

Figure 1.1 outlines how the thesis is organised around its objective and research questions. Chapter 2 provides the theoretical background and identifies the research gap. On that basis, Chapter 3 examines the situation at BMG and derives the research approach. Chapter 4 lays the foundation for the comparison: it develops the classification scheme, has it applied by human annotators in a workshop and establishes the reference labels (RQ1). Using this foundation, Chapter 5 evaluates the LLMs, compares their performance with that of human annotators and investigates how the prompt and input representation affect the results (RQ2 and RQ3). Finally, Chapter 6 answers the research questions, compares the findings with related work, and discusses the limitations and the implications for practice. It also presents the Bosch Assembly Assistant, a software prototype that builds on the classification approach, and closes with a conclusion and an outlook.

*[Figure 1.1: Structure of the thesis]*（图 1.1：论文结构。文件 `thesis/figures/fig_1_1_structure.png`，19.12.；第 6 章合并为 Discussion and Conclusion。）

<img src="figures/fig_1_1_structure.png" alt="Figure 1.1" width="720">

图 1.1 展示了论文如何围绕研究目标和研究问题组织各章。第 2 章介绍理论基础，并指出研究空缺。第 3 章在此基础上分析 BMG 的现状，并据此提出研究方法。第 4 章为比较打下基础：建立分类方案，在研讨会中由人工标注者应用，并建立参考标签（RQ1）。在此基础上，第 5 章评估 LLM，将其表现与人工标注者的表现进行比较，并考察 prompt 和输入方式如何影响结果（RQ2 和 RQ3）。最后，第 6 章回答研究问题，把结果与现有研究比较，并讨论局限和对实践的意义。该章还介绍基于该分类方法的软件原型 Bosch Assembly Assistant，并以结论和展望收尾。

（25.12.：已按第 6 章定稿结构调整；Word 中第 6 章标题仍需替换为 „Discussion and Conclusion“。）
