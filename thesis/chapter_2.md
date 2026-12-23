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

The confidence intervals described so far refer to individual values. When two models, or a model and the human annotators, are compared, a difference in accuracy may be real, or it may only have arisen because these particular items were selected. A difference is called statistically significant if it can hardly be explained by this selection alone. It is not sufficient to check whether the two individual confidence intervals overlap, as a difference can be significant even if they do. Instead, the difference between the two accuracies is calculated in each resample, with both based on the same items (Koehn, 2004; Berg-Kirkpatrick et al., 2012), and a 95 % interval is formed from these differences. A difference of zero means that both are equally accurate. If the interval contains zero, it therefore remains possible that there is no real difference between them; if it does not contain zero, the difference is considered significant. The risk of a wrong conclusion is limited in this way: if there were no real difference, a significant result would still occur by chance in only about 5 % of cases. This accepted risk is called the significance level.

前面介绍的置信区间针对的是单个数值。比较两个模型，或者比较模型和人工标注者时，准确率的差异可能是真实的，也可能只是因为恰好选了这些样本。如果差异很难仅用样本的选择来解释，就称它在统计上显著。只看两个单独的置信区间是否重叠是不够的，因为即使重叠，差异也可能显著。所以，要在每次重抽样中计算两个准确率的差值，两者都基于同样的样本（Koehn, 2004；Berg-Kirkpatrick et al., 2012），再由这些差值得出 95 % 区间。差值为 0 表示两者的准确率相同。因此，如果区间包含 0，两者之间就仍有可能没有真正的差异；如果不包含 0，就认为差异显著。这样可以限制得出错误结论的风险：如果实际上没有差异，只有约 5 % 的情况仍会碰巧得出显著的结果。这种可以接受的风险称为显著性水平。

### ④ 多重比较

The risk of 5 % applies to each individual comparison, so the overall risk grows with the number of comparisons. If there are no real differences, a single comparison leads to the correct conclusion with a probability of 95 %. For ten independent comparisons, the probability that all of them are correct is only 0.95¹⁰ ≈ 60 %. The probability that at least one of them appears significant by chance is thus about 40 %. To correct for this, the strength of the evidence for a real difference has to be expressed as a number for each comparison. This number is the p-value: the smaller it is, the stronger the evidence. It is derived from the interval of the difference (Hall, 1992; Thulin, 2024, Sections 7.4.3 and 14.2). For a single comparison, a p-value below 0.05 leads to the same conclusion as a 95 % interval that does not contain zero. However, whether the interval contains zero only gives a yes-or-no answer, whereas the p-value also shows how clear the result is, which is needed for the correction. The Holm procedure increases the p-values of a group of related comparisons, for example of all models with the human annotators, depending on how many comparisons are made: the smallest p-value is multiplied by the number of comparisons, the second smallest by this number minus one, and so on (Holm, 1979). Only differences whose adjusted p-value is still below 0.05 are considered significant. This limits the risk of finding at least one difference merely by chance to 5 % for the whole group. The simpler Bonferroni correction multiplies every p-value by the full number of comparisons and is therefore more likely to miss real differences (Bender & Lange, 2001).

5 % 的风险是针对每一次比较的，因此总的风险会随比较次数增加。如果实际上都没有差异，单次比较得出正确结论的概率是 95 %。做十次互相独立的比较时，十次全部正确的概率只有 0.95¹⁰ ≈ 60 %。因此，至少有一次碰巧显得显著的概率约为 40 %。为了校正这一点，需要用一个数字表示每个比较中支持“确有差异”的证据有多强。这个数字就是 p 值：它越小，证据越强。它由差值的区间得出（Hall, 1992；Thulin, 2024, Sections 7.4.3 and 14.2）。对单次比较来说，p 值小于 0.05 与 95 % 区间不包含 0 得出的结论相同。但区间是否包含 0 只能回答“是”或“否”，而 p 值还能表明结果有多明确，校正正需要这一点。Holm 方法根据比较的次数，把一组相关比较（例如所有模型与人工标注者的比较）的 p 值调大：最小的 p 值乘以比较次数，第二小的乘以比较次数减一，依此类推（Holm, 1979）。只有调整后的 p 值仍小于 0.05 的差异才算显著。这样，整组比较中至少有一个差异只是碰巧出现的风险就限制在 5 % 以内。更简单的 Bonferroni 校正把每个 p 值都乘以全部比较次数，因此更容易漏掉真实的差异（Bender & Lange, 2001）。

## 2.7 Related Work and Research Gap | 相关研究与研究空缺（原 2.6）

### ① LLM 在机械设计与 CAD 分类中的应用

Section 2.1 described rule-based and machine learning approaches to functional classification. Building on the fundamentals introduced since then, this section reviews studies that apply LLMs to mechanical parts and assemblies and derives the research gap addressed in this thesis. The related work was identified through searches in scientific databases and publisher platforms, including ScienceDirect, SpringerLink, Cambridge Core and arXiv, using combinations of terms such as large language model, vision-language model, CAD, assembly, functional classification and design reuse, and through the references of the identified studies.

Only a few studies have applied LLMs to the functional classification of mechanical components. Among the studies reviewed, the most closely related is that of Elhambakhsh et al. (2025), who fine-tuned GPT-3.5 Turbo on data from a public repository of consumer products in which the functions of the parts are labelled, and then used the model to classify parts from a large public CAD dataset, with part names and their associated assembly names as textual input. Related studies examine the semantic knowledge that LLMs derive from such names. Meltzer et al. (2024) showed that the names designers assign to parts and assemblies in CAD files contain semantic information that LLMs can use, for example to predict part–whole relationships, while also pointing out the limitations of text data alone. Grandi and Riquelme (2025) used the assembly and part names of a public CAD dataset for a text classification task and analysed the failure modes that arise when learning from such names.

Vision-based approaches work with rendered views and further data of CAD models instead of names. Gao et al. (2026) used a vision–language model to classify individual mechanical parts, rather than assemblies, on the basis of images that show a CAD model from several views. With only 250 training samples, their approach reached an accuracy of 92.6 %. Liu et al. (2026) used vision–language models to find specific parts within CAD assemblies, without additional training. By providing the models with corrected examples of earlier errors in the prompt, they increased the accuracy by up to 23.4 percentage points.

2.1 节介绍了基于规则和机器学习的功能分类方法。在前面各节所介绍的基础之上，本节回顾把 LLM 用于机械零件和装配体的研究，并得出本文所针对的研究空缺。相关研究通过在科学数据库和出版平台（包括 ScienceDirect、SpringerLink、Cambridge Core 和 arXiv）中检索确定，检索词组合包括 large language model、vision-language model、CAD、assembly、functional classification 和 design reuse，并追溯了已找到文献的参考文献。

把 LLM 用于机械零部件功能分类的研究还很少。在本文回顾的研究中，最直接相关的是 Elhambakhsh et al. (2025)：他们用一个公开的消费类产品数据库中带功能标签的零件数据微调 GPT-3.5 Turbo，再用这个模型对一个大型公开 CAD 数据集中的零件分类，以零件名称及其所属装配体名称作为文本输入。相关研究考察了 LLM 能从这类名称中得到哪些语义知识。Meltzer et al. (2024) 表明，设计者在 CAD 文件中给零件和装配体起的名称包含 LLM 可以利用的语义信息，例如用来预测零件与整体的关系，同时也指出了只用文本数据的局限。Grandi and Riquelme (2025) 用一个公开 CAD 数据集中的装配体和零件名称做文本分类，分析了从这些名称中学习时出现的失败模式。

基于视觉的方法则不用名称，而是使用 CAD 模型的渲染视图和其他数据。Gao et al. (2026) 用视觉语言模型，依据从多个视角显示 CAD 模型的图片对单个机械零件（而不是装配体）分类。只用 250 个训练样本，他们的方法就达到 92.6 % 的准确率。Liu et al. (2026) 用视觉语言模型在 CAD 装配体中查找特定零件，不需要额外训练。他们在 prompt 中向模型提供已纠正的历史错误示例，使准确率最多提高 23.4 个百分点。

（文献检索说明（18.12.）：平台按实际使用写了四个主要的；ResearchGate、DBLP、DIN Media、大学机构库（OuluREPO、DTU Orbit、SDU、ÉTS、HAL）、作者网站和 GitHub 只用于获取全文或核对书目，不写进正文。检索词大致如此（18.12. 确认），之后可再补充；不加“研究合作的文献”一句。
核对（18.12.，摘要层面）：
- Elhambakhsh, Grandi & Ko (2025) ASME IDETC-CIE, DOI 10.1115/DETC2025-169759（arXiv 2505.01627）：用微调做领域适配，对装配零件的功能分类；以 Oregon State Design Repository 为领域知识，再用于 ABC 数据集。已核对（18.12.）：5.2 Fine-Tuning（作者稿 S. 5），提示词为 “what is the function of a part {part name} in the system {assembly name}?”，输入是零件名称 + 所属装配体名称；提示词中的功能类别定义是分类规则。
- Meltzer, Lambourne & Grandi (2024) JCISE 24, DOI 10.1115/1.4062454：CAD 中用户给的名称；LLM 能利用这些有噪声的名称预测 part-part / part-whole 关系；也指出只用文本的局限。
- Grandi & Riquelme (2025) arXiv 2505.01559：ABC 数据集中的装配体名称和零件名称，文本分类任务，分析失败模式。
- Gao, Yang & Zou (2026，年份待确认：期刊第 202 卷可能是 2027) Computer-Aided Design 202, 104158（arXiv 2606.01702）：KDH-CAD，基础模型 + 教材 / 教程中的结构化领域知识 + 少量标注样本，不微调基础模型；零件分类 250 个样本 92.6 %。已核对（18.12.）：3.3 Specialized Design for Part Classification，每个零件渲染为多视图图片，由 VLM 视觉编码器提取特征（官方代码：每个模型 12 张视图）；教材 / 教程提供领域知识。基础模型冻结，但知识校准网络需要训练，所以不写“无需训练”。
- Liu, Zhang & Tan (2026) ICLR 2026：无需训练、用 VLM 在 CAD 装配体中按规格检索零件；Error Notebook（纠正过的推理示例）+ RAG。
- Shahwan et al. (2015) 已在 2.1 ③（规则方法），这里不再重复。）

### ② 研究空缺

To the best of the author's knowledge, no study has yet combined the information sources typically available in a company's PDM system, such as drawings, CAD views, bills of materials and data sheets, for the functional classification of assemblies. Existing studies are often evaluated on publicly available datasets, which do not necessarily represent the documentation of engineering practice. Moreover, label ambiguity is often not considered, and the LLMs are rarely compared with several human annotators who apply the same classification rules. This thesis addresses these gaps: assemblies from industrial practice are classified on the basis of their documentation, first by several human annotators and then by LLMs, according to the same classification rules. The results are then compared, with ambiguity represented explicitly through sets of allowed labels.

据作者所知，还没有研究把企业 PDM 系统中通常可用的信息来源（例如图纸、CAD 视图、物料清单和数据表）结合起来用于 BG 的功能分类。已有研究往往在公开数据集上评估，而这些数据集不一定代表工程实践中的文档。此外，标签歧义往往没有被考虑，也很少把 LLM 与按相同分类规则工作的多名人工标注者进行比较。本文针对这些空缺：来自工业实践的 BG 依据其文档，按同样的分类规则，先由多名人工标注者分类，再由 LLM 分类。然后比较两者的结果，并用允许标签集明确表示歧义。

（依据：ICED 引言最后一段的三点空缺（PDM 多源资料、公开数据集、歧义 / 一致性 / 多人标注比较）。18.12. 已改为 ICED 的说法 “label ambiguity is often not considered”；“很少与多名人工标注者比较”同样按 ICED 写成 “rarely”。）
