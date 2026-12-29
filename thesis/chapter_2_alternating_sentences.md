# 2 State of the Art

This chapter introduces the background for the thesis. It first covers functional classification and the technical documentation of assemblies, then the LLMs and the design of prompts. The remaining sections cover human annotation, the metrics and statistical methods used in the evaluation, and the related work from which the research gap is identified.

本章概述本文所需的理论背景。首先介绍功能分类和 BG 的技术文档，然后介绍 LLM 和 prompt 设计。后续各节介绍人工标注、评估所用的指标和统计方法，并通过梳理相关研究明确研究空缺。

## 2.1 Functional Classification of Assemblies | 装配体的功能分类

### ① 主功能的概念

Pahl et al. (2021, p. 14) describe a technical system by its function, that is, the intended relationship between its inputs and outputs. According to the authors, the overall function can often be divided into several subfunctions. Main functions are those subfunctions that directly serve the overall function, whereas auxiliary functions contribute to it only indirectly, in the sense of supporting functions. Whether a function is treated as main or auxiliary depends on where the system boundary is drawn (Pahl et al., 2021, p. 16). The two cannot always be sharply separated. The term function is also used with different meanings: it can refer to the intended behavior of a system, to the desired effects of this behavior or to the purpose for which the system is used (Pahl et al., 2021, p. 16). In this thesis, the main function of an assembly denotes the purpose for which it exists in the process, such as moving a part along one direction or turning it about one axis.

Pahl et al.（2021，S. 14）用功能来描述技术系统，也就是输入与输出之间预期的关系。按照作者的说法，总功能往往可以划分为若干分功能。主功能是直接服务于总功能的分功能，辅助功能则以支持性功能的形式，只间接地为总功能做出贡献。一项功能属于主功能还是辅助功能，取决于系统边界如何划定（Pahl et al., 2021, S. 16）。两者并不总能清楚地区分。“功能”一词本身也有不同的含义：它可以指系统预期的行为、这种行为产生的期望效果，或使用该系统的目的（Pahl et al., 2021, S. 16）。本文中，BG 的主功能指它在工艺过程中存在的目的，例如沿一个方向移动零件或绕一根轴转动零件。

（文献：Pahl, G., Beitz, W., Gericke, K., Bender, B., Feldhusen, J., & Grote, K.-H. (2021). Grundlagen technischer Systeme. In B. Bender & K. Gericke (Hrsg.), *Pahl/Beitz Konstruktionslehre: Methoden und Anwendung erfolgreicher Produktentwicklung* (9. Aufl.). Springer Vieweg. 印刷版 ISBN 978-3-662-57302-0，电子版 978-3-662-57303-7。正文第 1 句 Pahl et al. (2021, S. 14)，段中 (Pahl et al., 2021, S. 16)。29.12. 用户拍了第 9 版 S. 14 原页，已核对：功能定义和“总功能在许多情况下可直接分成分功能”都在 S. 14。Zotero：条目类型 Book Section，六位章节作者按原顺序，Editor 填 Bender、Gericke，页码范围按章节页面填。已核对（18.12.，基于带页码的在线正文转录；Springer 官方章节页确认第 2 章为 S. 9–25；**定稿前在 SpringerLink PDF 上目视确认 S. 16**）：2.3 Funktionszusammenhang，S. 16：„Hauptfunktionen sind solche Teilfunktionen, die unmittelbar der Gesamtfunktion dienen.“ „Nebenfunktionen tragen im Sinne von Hilfsfunktionen nur mittelbar zur Gesamtfunktion bei.“ 同页：划分取决于观察层级和系统边界。回应 Jonas 评论 42。）

### ② 功能的标准化描述（29.12. 新增，Jonas 28.12. 批注 7）

A typical function description combines a noun and a verb, as in “increase pressure” (Pahl et al., 2021, p. 15). Several authors have proposed sets of generally applicable functions, such as converting, connecting, guiding and storing, but no single form of representing functions has become generally accepted (Pahl et al., 2021, pp. 16–17). The functional basis developed by Stone and Wood (2000) is an example of a standardized vocabulary. It expresses a product function as a verb–object pair: the verb names an operation and the object a flow of material, energy or signals. Hirtz et al. (2002) combined this vocabulary with one that the National Institute of Standards and Technology (NIST) had developed independently. Standardized terms are intended to make functional models repeatable (Hirtz et al., 2002) and to support the archiving and exchange of design information (Stone & Wood, 2000). In the absence of standardized terms, the same function may be recorded under different names, making it more difficult to find similar solutions.

功能通常用一个名词和一个动词来描述，例如“提高压力”（Pahl et al., 2021, S. 15）。多位作者提出了普遍适用的功能集合，例如转换、连接、引导和存储，但目前还没有一种功能表示形式得到普遍采用（Pahl et al., 2021, S. 16–17）。Stone 和 Wood（2000）提出的 functional basis 就是一套标准化词汇。它用「动词＋对象」来表示产品功能，其中动词表示操作，对象表示物料流、能量流或信号流。Hirtz 等人（2002）将这套词汇与美国国家标准与技术研究院（NIST）独立开发的另一套词汇合并。采用标准化术语旨在使功能模型能够重复构建（Hirtz et al., 2002），并支持设计信息的存档与交流（Stone & Wood, 2000）。缺少统一术语时，同一功能可能以不同名称记录，从而增加查找相似方案的难度。

### ③ 搬运功能（29.12. 新增，Jonas 28.12. 批注 7）

For handling technology, Dang and Berger (2015) summarize the five groups of handling functions defined in the guideline VDI 2860: storing, changing quantities, moving, securing and checking. Rotating, sliding, swivelling and positioning all fall within the group of moving functions. Handling devices can be grouped in a similar way: Hesse and Malisa (2024) treat linear, swivel, rotary and gantry units as devices for moving, and grippers as devices for securing. These vocabularies describe functions at the elementary level, and a complete assembly often combines several such functions. A lifting and swivelling unit with a gripper, for example, moves and secures a part. To assign such an assembly to a single class, it is therefore necessary to determine its main function.

在搬运技术领域，Dang 和 Berger（2015）归纳了 VDI 2860 指南定义的五组搬运功能，分别是存放、改变数量、移动、固定和检查。转动、平移、摆动和定位都属于移动功能。搬运设备也可以按类似方式分组。Hesse 和 Malisa（2024）将直线单元、摆动单元、旋转单元和门架单元归为移动设备，将夹爪归为固定设备。这些术语描述的是基本功能，而一个完整的装配体往往会结合多种基本功能。例如，带夹爪的升降摆动单元既能移动零件，也能固定零件。因此，要将这类装配体归入一个类别，就需要确定它的主功能。

### ④ 自动功能分类的已有方法

Previous studies have explored how to identify functions automatically in CAD models, for example to speed up the search for existing designs with a specific function (Han et al., 2019). Rule-based methods infer the functional designation of components, such as screws or nuts, from their geometric interfaces in CAD assembly models (Shahwan et al., 2015). Ontology-based methods associate CAD models with formally defined functions, as illustrated by Han et al. (2019), who divide an assembly model into functional regions and relate the structure of those regions to functions. Machine learning approaches learn the classification from labeled examples (Fastabend et al., 2026c). For example, Ferrero et al. (2022) model product assemblies as graphs and apply a graph neural network to predict the function of each component. The micro-averaged F1 score was 0.62 for the broadest function level and 0.42 for the most specific one. The authors note that data on product functions are often sparse and depend on how individuals interpret these functions. These approaches require work up front, either to formalize the rules or the ontology, or to compile and curate enough training data. After the necessary fundamentals have been introduced, Section 2.7 discusses LLM-based approaches that may avoid this preparatory work.

已有研究探索了如何自动识别 CAD 模型中的功能，例如借此更快地找到具有特定功能的已有设计（Han et al., 2019）。基于规则的方法根据螺钉、螺母等零件在 CAD 装配模型中的几何接口，推断这些零件的功能名称（Shahwan et al., 2015）。基于本体的方法将 CAD 模型与形式化定义的功能关联起来。例如，Han 等人（2019）将装配模型划分为若干功能区域，并将各区域的结构与功能对应起来。机器学习方法利用带标签的样本学习如何分类（Fastabend et al., 2026c）。例如，Ferrero 等人（2022）将产品装配体表示为图，并用图神经网络预测各零件的功能。微平均 F1 分数在最宽泛的功能层级为 0.62，在最具体的功能层级为 0.42。作者指出，产品功能数据往往较为稀缺，并且取决于个人对这些功能的理解。这些方法都需要前期投入，包括将规则或本体形式化，或者收集并整理足够的训练数据。在介绍必要的基础知识后，第 2.7 节将讨论可能省去这些前期工作的基于 LLM 的方法。

（29.12. 新文献：Stone & Wood 2000、Hirtz et al. 2002、Han et al. 2019 见 `zotero_neue_literatur.ris`；Ferrero et al. 2022、Dang & Berger 2015 见 `zotero_neue_literatur_2.ris`；核对情况见 `Kommentare_Jonas_28.12.md` 第 7 条。）

（文献同 ICED 引言：Fastabend et al. (2026a) DESIGN2026, DOI 10.1017/pds.2026.10587；Fastabend, J., Roth, D., & Kreimeyer, M. (2026c). Systematic review of AI assisted reuse of CAD data in mechanical engineering. Procedia CIRP 142, 49–54, DOI 10.1016/j.procir.2026.05.222（**注意：** ICED 里这篇是 2026b；本文的 2026b 是 3.2 用的 CIRP 调查论文 Empirical analysis …, 37–42, DOI …220。Word 里用 Zotero 引用时 a/b/c 由 Zotero 自动区分，作者不同时也可能直接列出更多作者）；Shahwan, A., Foucault, G., Léon, J.-C., & Fine, L. (2015). Functional restructuring of CAD models for FEA purposes. *Engineering Computations*, 32(1), 155–176, DOI 10.1108/EC-03-2013-0088。**分工：** 复用的价值和现状（Brière-Côté、Karhunen、Mustonen、Løkkegaard）放 1.1；LLM 方法（Elhambakhsh 等）放 2.7；这里只写“分类方法”。Shahwan 2015 已核对（18.12.，读了全文）：用几何接触面 + 力学 / 运动学推理 + 本体（ontology）中的规则，给 DMU 中的零件自动赋予功能名称（如 cap screw），目的是加快 FEA 前处理；对象是标准件级别的零件，不是 BG。适合作“基于规则、需要形式化规则库”的例子。另外文中 4.3 节指出 BOM 中的零件名称由用户自定义、不统一、不可靠——可在 1.2 ②（名称不一定反映功能）引用。）

## 2.2 Technical Documentation | 技术文档

### ① 技术文档的一般定义（29.12. 新增，Jonas 28.12. 批注 10）

Technical product documentation comprises all technical documents created during the life cycle of a product. Documents for production typically include technical drawings, bills of materials, and work and assembly plans, which can be derived from the 3D model. In product development, CAD data are the main carriers of information. They represent the three-dimensional shape of a product as well as its material and technological characteristics. (Vajna et al., 2018, pp. 288, 525, 636)

技术产品文档包括在产品生命周期中产生的全部技术文件。用于生产的文件通常有技术图纸、物料清单以及工艺和装配计划，它们可以从三维模型中导出。在产品开发中，CAD 数据是主要的信息载体，它们表示产品的三维形状以及材料和工艺特征。（Vajna et al., 2018, S. 288, 525, 636）

### ② BG 文档的组成

Four types of documents are relevant to the functional classification of assemblies: (a) three-dimensional CAD models and their views, which show the geometry and spatial arrangement; (b) technical drawings, which specify dimensions and tolerances and can clarify assembly relationships; (c) bills of materials, which identify the constituent parts, their quantities and part numbers; and (d) manufacturer data sheets, which describe the functions and technical parameters of purchased components such as drives, cylinders and grippers. In industrial practice, product data management (PDM) systems help manage engineering documents and their links to product structures, with support for version, release and change management (Eigner & Stelzer, 2009).

对 BG 的功能分类来说，有四类文档比较重要：(a) 三维 CAD 模型及其视图，呈现几何形状和空间布置；(b) 技术图纸，规定尺寸和公差，并可用于明确装配关系；(c) 物料清单，列明组成零件、数量及编号；(d) 制造商数据表，描述驱动、气缸和夹爪等外购件的功能与技术参数。在工业应用中，产品数据管理（PDM）系统帮助管理工程文档及其与产品结构的关联，涵盖版本、发布和变更管理（Eigner & Stelzer, 2009）。

### ③ 文档中的功能信息

The four document types described above do not necessarily state an assembly's main function explicitly. Technical drawings and bills of materials record only product characteristics, such as geometry, spatial arrangement, tolerances, materials and part structure. Information about product properties, which include the function, can be represented only implicitly or in additional documents, and geometry by itself says nothing about such properties (Vajna et al., 2018, p. 58). This also applies to CAD models, which contain information on geometry, tolerances and material (Jeon et al., 2016). Data sheets describe individual purchased components rather than the assembly as a whole. Names are not a reliable indication either, because they are not always assigned according to a uniform standard: the names designers give to components may be inconsistent (Shahwan et al., 2015, sec. 4.3), and the same assembly may be given different designations (Fastabend et al., 2026a; Section 3.2). A functional classification may require combining views and drawings to understand the arrangement of moving components, bills of materials to identify actuators, and data sheets to establish motion types and parameters such as stroke or rotation angle. The evidence relevant to classification is therefore spread across documents and formats. This motivates the study of how input form affects classification by LLMs.

上述四种文档不一定会明确写出 BG 的主功能。技术图纸和物料清单只记录产品的特征，例如几何、空间布置、公差、材料和零件结构。功能等产品属性的信息，只能隐含地或在附加文件中表示，而几何本身并不说明这类属性（Vajna et al., 2018, S. 58）。这也适用于 CAD 模型，它们包含几何、公差和材料信息（Jeon et al., 2016）。数据表描述的是单个外购件，而不是整个 BG。名称也不能作为可靠依据，因为起名不一定遵循统一的标准：设计者给零件起的名称可能不一致（Shahwan et al., 2015, 第 4.3 节），同一个 BG 也可能有不同的名称（Fastabend et al., 2026a；3.2 节）。功能分类可能需要结合视图与图纸理解运动部件的布置，通过物料清单识别执行器，并利用数据表确认运动类型及行程、旋转角度等参数。分类所依据的相关证据由此分散在不同文档和格式中。基于这一点，本文考察输入形式对 LLM 分类的影响。

（文献，已核对 18.12.：
- Eigner, M., & Stelzer, R. (2009). *Product Lifecycle Management: Ein Leitfaden für Product Development und Life Cycle Management* (2. Aufl.). Springer. https://doi.org/10.1007/b93672 —— 第 3 章（S. 27–45）PDM/PLM，第 6 章（S. 125–214）产品结构、文档管理、发布与变更管理；需要时可加页码。
- Vajna et al. (2018), *CAx für Ingenieure*, 3. Aufl.：S. 58（正文 2.3.7 和脚注 11）、288、525、636 已由用户拍照，和原页核对（29.12.）。
- Jeon et al. (2016), DOI 10.1016/j.compind.2016.01.002：引言写明 CAD 模型包含几何、公差和材料信息（29.12. 已核对）；见 `zotero_neue_literatur.ris`。
- Shahwan et al. (2015) 4.3 节讨论的是零件名称；用到 BG 名称上是本研究的判断原则，正文已写成 “Accordingly, … in this study”。
- 分工：Teamcenter、DFC 和 Fastabend 2026a 的调查数字放 3.2。）

## 2.3 LLMs and Multimodal Models | 大语言模型与多模态模型

### ① 基本原理

LLMs are machine learning models, more precisely neural networks based on the transformer architecture (Vaswani et al., 2017) that are pre-trained on large text corpora to predict the next token, a unit of text such as a word or part of a word. Models of sufficient size can solve new tasks using instructions or a few examples in the input while keeping their parameters fixed (Brown et al., 2020). This makes it possible to use them as classifiers without task-specific training data, with the classification rules formulated as text. Multimodal models also process images, which are converted into tokens just as text is. The amount of input a model can process at once is therefore measured in tokens. Asking a model to generate intermediate reasoning steps before answering can improve its performance on tasks that require several steps (Kojima et al., 2022; Wei et al., 2022). Several current models generate such reasoning steps by default.

LLM 是机器学习模型，更准确地说，是基于 Transformer 架构的神经网络（Vaswani et al., 2017），在大规模文本语料上预训练，用来预测下一个 token。token 是文本的单位，例如一个词或词的一部分。当模型足够大时，它可以利用输入中的指令或少量示例完成新任务，模型参数无需改变（Brown et al., 2020）。因此可以不用任务专门的训练数据、只用文字写出分类规则，就把它们当作分类器使用。多模态模型也能处理图片，图片和文本一样会被转换为 token。因此，模型一次能处理的输入量以 token 计。要求模型先写出中间推理步骤，再给出答案，可能改善它在多步骤任务中的表现（Kojima et al., 2022；Wei et al., 2022）。目前有些模型默认就会生成这样的推理步骤。

（文献：Vaswani, A., et al. (2017). Attention is all you need. *Advances in Neural Information Processing Systems*, 30. ｜ Brown, T. B., et al. (2020). Language models are few-shot learners. *Advances in Neural Information Processing Systems*, 33, 1877–1901. ｜ Wei, J., et al. (2022). Chain-of-thought prompting elicits reasoning in large language models. *NeurIPS*, 35. ｜ Kojima, T., Gu, S. S., Reid, M., Matsuo, Y., & Iwasawa, Y. (2022). Large language models are zero-shot reasoners. *NeurIPS*, 35. 四篇都可在 Zotero 用 arXiv 号添加：1706.03762、2005.14165、2201.11903、2205.11916。最后一句“推理 token 计入输出”与 5.8 的 Gemini 2.5 Pro 推理 token 对应；如需引用，可用各提供方的文档。）

### ② 文档输入方式

A model can receive technical documents in three forms: as PDF files, page images or extracted text. The providers process PDF files differently. The Claude interface automatically converts each page into an image, extracts its machine-readable text and sends both to the model (Anthropic, 2026). Gemini processes PDF documents with native vision and can thus understand both the text and the image content of the documents (Google, 2026). Text input requires first extracting the text from images and scanned pages using optical character recognition (OCR), for example with the open-source engine Tesseract (Smith, 2007). Even when the same documents are provided, the forms can therefore differ in the information they retain: PDF files and images preserve drawings and layout, whereas extracted text conveys the wording of the documents, subject to extraction errors, but not their visual content. The same documents can also lead to very different token counts depending on the form and the provider.

模型可以接收 PDF 文件、页面图片或提取出的文本这三种形式的技术文档。各提供方处理 PDF 的方式不同。Claude 接口会自动将每一页转换为图片，提取该页的机器可读文本，再把两者一起交给模型（Anthropic, 2026）。Gemini 用原生视觉能力（native vision）处理 PDF 文档，因此能理解文档中的文字和图像内容（Google, 2026）。要使用文本输入，需先通过光学字符识别（OCR）提取图片和扫描页中的文字，例如使用开源引擎 Tesseract（Smith, 2007）。因此，即使提供同样的文档，这几种形式保留的信息也可能不同：PDF 和图片保留图纸和版面，而提取的文本传达文档的文字（可能有提取错误），但不包含视觉内容。同样的文档，因形式和提供方不同，token 数也可能差别很大。

（文献：Anthropic (2026). PDF support. Claude Docs；Google (2026). Document understanding. Gemini API Docs；Smith (2007) ICDAR —— 三条都已在 Word 参考文献里。核对（18.12.）：Claude 文档写明每页转图片、每页文字随图片一起提供；Gemini 文档写明每页相当于 258 个 token；2.3 不写 token（18.12.），只在 5.8 解释成本时写。为 5.4、5.8 提供背景。）

### ③ 输出的非确定性

LLMs generate their output by sampling from a probability distribution over the next token. Temperature controls the randomness of sampling, with lower values making the most probable token more likely to be selected. A temperature of 0 is therefore often used to obtain outputs that are as reproducible as possible. Even at a temperature of 0, the same request can produce different outputs (Atil et al., 2024). Results from a single run are therefore subject to run-to-run variation, which is why one configuration per model was run repeatedly in this thesis (Section 5.5).

LLM 通过从下一个 token 的概率分布中采样来生成输出。温度决定采样的随机程度，数值越低，概率最高的 token 就越容易被选中。因此，常把温度设为 0，以尽可能得到可复现的输出。即使将温度设为 0，同一个请求也可能产生不同的输出（Atil et al., 2024）。因此单次运行的结果会受到运行间波动的影响，这也是本文每个模型有一个配置重复运行的原因（5.5 节）。

（文献：Atil et al. (2024). Non-Determinism of „Deterministic“ LLM Settings. arXiv 2408.04667 —— 已在 Word 参考文献里。）

## 2.4 Prompt Design | Prompt 设计

### ① 基本策略

A prompt is the input that tells an LLM what task to perform. In zero-shot prompting, the prompt contains only instructions, whereas few-shot prompting adds solved examples of the task (Brown et al., 2020). A classification prompt usually lists the class names, defines them, gives rules for choosing a class and specifies an output format for automatic evaluation.

Prompt 是用来告诉 LLM 要执行什么任务的输入。zero-shot prompt 只包含指令，few-shot prompt 还附上已解答的任务示例（Brown et al., 2020）。分类任务的 prompt 通常列出类别名称及其定义，给出选择类别的规则，并规定便于自动评估的输出格式。

### ② 措辞敏感性

Sclar et al. (2024) showed that changes in the formatting of a prompt alone, such as separators or capitalization, can change the accuracy of LLMs considerably, and that the size of this effect differs between models. Evaluating what a model can achieve may therefore require more than one prompt, and the choice of prompt can affect comparisons between models. For this reason, several prompt variants were compared for each model in this thesis (Section 5.3).

Sclar et al. (2024) 表明，仅仅改变 prompt 的格式（例如分隔符或大小写）就可能使 LLM 的准确率明显变化，而且这种影响的大小因模型而异。因此，要判断模型能达到什么水平，可能需要使用多个 prompt，所选的 prompt 也可能影响模型之间的比较。所以本文对每个模型比较了多个 prompt 变体（5.3 节）。

（文献：Sclar et al. (2024) —— 已在 Word 参考文献里（arXiv 2310.11324，ICLR 2024）。论文摘要给出的最大差异是 LLaMA-2-13B 上最多 76 个准确率点；正文没写具体数字，想写的话请先在摘要里核对。）

## 2.5 Reference Labels and Inter-Annotator Agreement | 参考标签与标注者一致性

### ① 样本、标注和标签（29.12. 重写开头，Jonas 28.12. 批注 14）

In classification, an item is any object to be classified, such as a text, an image or an assembly. Annotation is the process of assigning a class to each item according to defined rules; the assigned class is called its label, and the people who assign the labels are called annotators (Artstein & Poesio, 2008, p. 557). To evaluate automated classification, the correct class of each item must be known. Reference labels, also called ground truth, are usually assigned by human annotators and serve as the standard for comparing results.

在分类任务中，样本（item）是指任何需要分类的对象，例如一段文本、一张图片或一个 BG。标注（annotation）是按既定规则给每个样本分配类别的过程。分配给样本的类别称为标签（label），分配标签的人称为标注者（annotator）（Artstein & Poesio, 2008, S. 557）。评估自动分类时，需要知道每个样本的正确类别。参考标签也称为 ground truth，通常由人工标注者给出，用作比较分类结果的基准。

### ② 多人标注与一致性

Items are often labeled by several annotators working independently, because the mistakes of a single annotator, or a different interpretation of the rules, would otherwise remain unnoticed. Agreement refers to the extent to which annotators give the same labels to the same items. If they agree consistently, this suggests that they understand the annotation guidelines in a similar way. This reliability is necessary to demonstrate the validity of a classification scheme (Artstein & Poesio, 2008, pp. 556, 574), but it does not prove that the labels are correct.

样本通常由多名标注者各自独立标注，否则单个标注者的错误或对规则的不同理解可能无法被发现。一致性指的是不同标注者给同一样本分配相同标签的程度。如果他们的标注结果持续一致，说明他们对标注指南的理解可能相近。这种可靠性是证明分类方案有效的必要条件（Artstein & Poesio, 2008, S. 556, 574），但并不能证明标签一定正确。

### ③ 参考标签也可能有误

Reference labels can therefore contain errors. Reviews of labels in widely used benchmark datasets found that some were incorrect or incomplete and that many items had more than one valid label (Beyer et al., 2020; Shankar et al., 2020). Disagreement among annotators therefore does not necessarily indicate an error; for some items, it reflects genuine ambiguity that a single reference label cannot represent (Plank, 2022). One way to address this is to establish the reference labels through an explicit review and record the set of allowed labels for each item, so that every label supported by the evidence counts as correct (Beyer et al., 2020; Shankar et al., 2020). Section 2.6 defines the corresponding metric.

因此，参考标签也可能有误。对常用基准数据集标签的复核发现，部分标签有误或不完整，而且许多样本有多个有效标签（Beyer et al., 2020；Shankar et al., 2020）。因此，标注者之间的分歧不一定意味着有人出错。对某些样本而言，这种分歧反映的是真实的歧义，单个参考标签无法表达这种歧义（Plank, 2022）。一种处理方法是通过明确的复核流程确定参考标签，并为每个样本记录允许标签集，使每个有证据支持的标签都计为正确（Beyer et al., 2020；Shankar et al., 2020）。第 2.6 节定义了相应的评价指标。

（新增文献 Plank, B. (2022). The “Problem” of Human Label Variation: On Ground Truth in Data, Modeling and Evaluation. *Proceedings of EMNLP 2022*, 10671–10682. DOI 10.18653/v1/2022.emnlp-main.731 —— 可选；它说明“标注分歧 ≠ 错误”，正好支撑 E2 / M 的区分。不想加就删掉这一句的引用。）

### ④ 标注者一致性：Krippendorff's α
How reliable human labels are also depends on how consistently the annotators apply the classification scheme. Since some agreement is expected even when labels are assigned at random, consistency is measured with chance-corrected coefficients. They indicate how far the observed agreement exceeds the agreement that would be expected by chance (Artstein & Poesio, 2008). One such coefficient is Krippendorff's α, defined as

  α = 1 − D_o / D_e                                                    (2.1)

where Dₒ denotes the observed disagreement and Dₑ the expected disagreement among annotators. α equals 1 for perfect agreement and 0 for agreement at chance level (Krippendorff, 2018). Other common coefficients have stricter data requirements, as Cohen's κ is defined for two annotators (Cohen, 1960) and Fleiss' κ assumes an equal number of ratings per item (Fleiss, 1971). Neither applies when more than two annotators take part and the number of ratings varies between items. Krippendorff's α can be used with any number of annotators, allows both the annotators and their number to vary by item, and works with nominal, ordinal and metric data (Artstein & Poesio, 2008; Krippendorff, 2018). It is therefore used in this thesis (Section 4.4). Krippendorff (2018) recommends relying on data with α ≥ 0.800 and considering values between 0.667 and 0.800 only for tentative conclusions. Both kinds of coefficient assume that each item has exactly one correct category. If an item can reasonably be assigned to several categories, different but equally valid choices are counted as disagreement. A low value can therefore result from ambiguous items and does not necessarily indicate careless annotation or unclear guidelines.

人工标签有多可靠，还取决于标注者应用分类方案时有多一致。由于随机分配标签时也可能出现一定程度的一致，衡量标注者一致性时采用对偶然一致进行校正的系数。这类系数表明，实际的一致程度比碰巧能达到的高出多少（Artstein & Poesio, 2008）。其中一种是式 (2.1) 定义的 Krippendorff's α，其中 Dₒ 表示标注者之间观察到的分歧，Dₑ 表示预期的分歧。完全一致时 α 为 1，一致程度只相当于偶然水平时为 0（Krippendorff, 2018）。其他常用系数对数据的要求更严格，其中 Cohen's κ 适用于两名标注者（Cohen, 1960），Fleiss' κ 则假定各样本的评分次数相同（Fleiss, 1971）。如果标注者多于两人，而且各样本的评分次数不同，这两种都不适用。Krippendorff's α 可用于任意数量的标注者。各样本的标注者及其人数均可不同，数据也可以是名义、有序或数值数据（Artstein & Poesio, 2008；Krippendorff, 2018）。因此，本文采用这个系数（4.4 节）。Krippendorff (2018) 建议只依赖 α ≥ 0.800 的数据，0.667 到 0.800 之间的值只用于得出初步结论。这两类系数都假设每个对象只有一个正确类别。如果一个对象可以合理地归入多个类别，不同但同样成立的选择也会被算作不一致。因此，数值低可能来自对象本身的歧义，不一定说明标注不仔细或规则不清楚。

（文献：Krippendorff, K. (2018). *Content Analysis: An Introduction to Its Methodology* (4th ed.). SAGE —— 年份以 Zotero 抓到的为准（2018 或 2019），正文统一。Artstein, R., & Poesio, M. (2008). Inter-coder agreement for computational linguistics. *Computational Linguistics*, 34(4), 555–596. DOI 10.1162/coli.07-034-R2。新增（23.12.）：Cohen, J. (1960). A coefficient of agreement for nominal scales. *Educational and Psychological Measurement*, 20(1), 37–46. DOI 10.1177/001316446002000104 ｜ Fleiss, J. L. (1971). Measuring nominal scale agreement among many raters. *Psychological Bulletin*, 76(5), 378–382. DOI 10.1037/h0031619（摘要已核对：每个样本由相同数量的评分者评分）。4.4 的“三个理由”和 4.5.2 的阈值都引用本节；4.4 那句“适用于任意人数……”与这里重复不要紧，那里是说明本研究为什么需要这些性质。）

## 2.6 Evaluation Metrics and Statistical Inference | 评价指标与统计推断（新增）

插在 2.5 之后；原 2.6 Related Work 顺延为 2.7，全文引用需检查。对应 Jonas 评论 82（„kommt in St.d.T“）和 85（Holm 的目的）。

### ① 评价指标
Metrics evaluate automated classification by comparing its predictions with the reference labels introduced in Section 2.5. The basic metric is accuracy, that is, the share of items that are classified correctly. To define accuracy when each item may have one or more allowed labels, let C denote the set of classes and N denote the number of items. Each item i has a predicted class ŷᵢ and a set of allowed labels Lᵢ ⊆ C. In standard single-label classification, the true label yᵢ is the only element of Lᵢ. When the data contain items for which several labels are valid, evaluation practice counts a prediction as correct if it is one of these labels (Beyer et al., 2020; Shankar et al., 2020). The resulting allowed-label-set accuracy is

  Accuracy = |{ i : ŷᵢ ∈ Lᵢ }| / N                                   (2.2)

and is equivalent to conventional accuracy when each item has exactly one allowed label.

Class-specific performance is described by precision and recall (Sokolova & Lapalme, 2009). For a given class, precision is the proportion of items predicted to be in that class that actually belong to it, while recall is the proportion of items in the class that are correctly assigned to it. For a class c and items with a single label yᵢ, they are defined as

  P_c = |{ i : ŷᵢ = c ∧ yᵢ = c }| / |{ i : ŷᵢ = c }|                (2.3a)
  R_c = |{ i : ŷᵢ = c ∧ yᵢ = c }| / |{ i : yᵢ = c }|                (2.3b)

If the model never predicts a class, precision for that class is undefined. The F1 value combines both as their harmonic mean and is therefore high only if both are high. Macro-averaged precision and recall give each class the same weight by taking the unweighted mean of the corresponding values across classes, regardless of class frequency. For the macro-averaged F1, two definitions are in use: the harmonic mean of macro precision and macro recall, and the mean of the class-wise F1 values. Because the harmonic mean of macro precision and macro recall can yield misleadingly high values when errors are distributed very unevenly (Opitz & Burst, 2019), this thesis calculates Macro-F1 as the mean of the class-wise F1 values:

  Macro-F1 = (1/|C|) Σ_c 2 P_c R_c / (P_c + R_c)                    (2.4)

评估指标通过将预测结果与 2.5 节介绍的参考标签进行比较，衡量自动分类的表现。最基本的指标是准确率，即分类正确的样本所占的比例。为定义每个样本可有一个或多个允许标签时的准确率，设 C 表示类别集合，N 表示样本数。每个样本 i 有预测类别 ŷᵢ 和允许标签集 Lᵢ ⊆ C。在常规单标签分类中，真实标签 yᵢ 是 Lᵢ 中唯一的元素。当数据中有些样本有多个有效标签时，评价惯例是：预测为其中任一标签即算正确（Beyer et al., 2020；Shankar et al., 2020）。由此得到式 (2.2) 的允许标签集准确率，当每个样本恰有一个允许标签时，它与常规准确率等同。

各类别的表现用 precision 和 recall 描述（Sokolova & Lapalme, 2009）。对某一类别，precision 是预测为该类的样本中实际属于该类的比例，recall 是实际属于该类的样本中被正确分到该类的比例。对单标签样本按式 (2.3a)、(2.3b) 计算。如果模型从未预测过某个类别，该类别的 precision 就没有定义。F1 是两者的调和平均，所以只有两者都高时，F1 才高。宏平均 precision 和 recall 分别对各类别的对应值取不加权平均，因此无论某类包含多少样本，每类的权重都相同。宏平均 F1 有两种定义：宏 precision 与宏 recall 的调和平均，以及各类别 F1 的平均；当错误分布很不均匀时，宏 precision 与宏 recall 的调和平均可能给出高得有误导性的数值（Opitz & Burst, 2019），因此本文采用各类别 F1 的平均，见式 (2.4)。

（说明：公式来自旧 5.2 的式 5.1–5.3，简化为通用写法；旧的 Allowed Precision / Recall 和 strict F1 不再使用。第 5 章只用单义 BG 上的宏指标，所以这里 P/R 按单标签定义即可。5.2 已写“classes that a configuration never predicts are excluded from the macro precision”，与这里的“无定义”对应。Word 里公式用公式编辑器排版。）

### ② 置信区间：方法选择、bootstrap 与 BCa（29.12. 前两段补写，Jonas 28.12. 批注 16）

All of these metrics are calculated on a limited number of items; if other items had been selected, the values could be different. A confidence interval expresses this uncertainty. This thesis uses the customary confidence level of 95 %: if the study were repeated many times with different items, about 95 % of the resulting intervals would contain the true value. Several statistical methods could be used for this purpose. The t-test and analysis of variance (ANOVA) assume normally distributed values (Demšar, 2006, pp. 6, 10). This assumption may not hold for accuracy, which can only lie between 0 and 100 %: the closer it is to one of these limits, the less symmetric its distribution becomes. Rank-based tests do not require a normal distribution. The Kruskal–Wallis test compares several independent samples (Kruskal & Wallis, 1952). It is therefore not suitable when the classifiers are evaluated on the same items, because their results are then not independent. The Wilcoxon signed-rank test can be used when two classifiers are evaluated on the same items. It calculates the difference between the two results for each item and ranks these differences (Demšar, 2006, pp. 7–8). However, neither the Kruskal–Wallis test nor the Wilcoxon signed-rank test directly provides an interval for a single accuracy.

An alternative is the bootstrap, which estimates the uncertainty of a value by repeatedly resampling the observed data (Efron & Tibshirani, 1993). It does not require a particular distribution and can provide intervals both for a single accuracy and for the difference between two accuracies. It is also used for a variety of tasks in natural language processing (Dror et al., 2018, p. 1388).

To obtain an interval, samples of the same size are repeatedly drawn with replacement from the observed data, and the statistic is calculated again for each sample (Efron & Tibshirani, 1993). The resampled values show how much the statistic varies. The simplest way to form a 95 % interval is to keep the middle 95 % of the values by leaving out the lowest and highest 2.5 %. The limits of this percentile interval are thus the 2.5th and 97.5th percentiles. However, this interval can be shifted if the distribution of these values is skewed or bounded, which can happen with accuracies close to 100 %. For this reason, this thesis uses the bias-corrected and accelerated (BCa) interval, which adjusts the limits with two quantities (Efron, 1987). The first quantity is the bias correction, which is based on the proportion of resampled values below the original estimate. The other is the acceleration, which captures the skewness of the distribution. The acceleration is estimated with the jackknife by leaving out one observation at a time and recalculating the statistic.

这些指标都是在有限数量的样本上计算的；如果选的是其他样本，数值可能会不同。置信区间用来表示这种不确定性。本文采用常用的 95 % 置信水平：如果用不同的样本多次重复这项研究，得到的区间中约有 95 % 会包含真实值。为此可以使用几种统计方法。t 检验和方差分析（ANOVA）假设数值服从正态分布（Demšar, 2006, S. 6, 10）。准确率不一定满足这个假设，因为它只能在 0 到 100 % 之间：越接近其中一个边界，分布就越不对称。基于秩的检验不要求正态分布。Kruskal-Wallis 检验比较多个互相独立的样本组（Kruskal & Wallis, 1952）。因此，如果各分类器在同一批样本上评估，它就不适用，因为这时的结果不是互相独立的。Wilcoxon 符号秩检验可以用于两个分类器在同一批样本上评估的情况。它计算每个样本上两个结果的差值，并对这些差值排序（Demšar, 2006, S. 7–8）。但 Kruskal-Wallis 检验和 Wilcoxon 符号秩检验都不直接给出单个准确率的区间。

另一种方法是 bootstrap，它通过对观测数据反复重抽样来估计一个数值的不确定性（Efron & Tibshirani, 1993）。它不要求特定的分布，既能给出单个准确率的区间，也能给出两个准确率之差的区间。它也用于自然语言处理中的多种任务（Dror et al., 2018, S. 1388）。

为了得到区间，从观测数据中有放回地反复抽取同样大小的样本，并对每次重抽样重新计算统计量（Efron & Tibshirani, 1993）。重抽样得到的数值反映了统计量的波动程度。构造 95 % 区间最简单的做法是保留中间的 95 %，分别舍去最低和最高的 2.5 %。因此，这种百分位区间的两个边界就是第 2.5 和第 97.5 百分位。不过，如果这些数值的分布偏斜或有界，例如准确率接近 100 % 时，该区间可能会偏移。因此，本文采用 BCa（偏差校正和加速）区间，它用两个量来调整区间边界（Efron, 1987）。第一个量是偏差校正量，根据重抽样值中低于原始估计值的比例得出。另一个是加速度，反映分布的偏斜程度。使用 jackknife 估计加速度时，每次剔除一个观测值并重新计算统计量。

### ③ 差异的显著性

The confidence intervals introduced above describe one value at a time. When two models, or a model and the human annotators, are compared, a difference in accuracy may be real, or it may only have arisen because these particular items were selected. A difference is statistically significant if the choice of items alone is unlikely to explain it. It is not sufficient to check whether the two individual confidence intervals overlap, as a difference can be significant even if they do. Instead, a 95 % interval for the difference is formed by calculating the difference in accuracy for each resample, using the same items for both accuracies (Koehn, 2004; Berg-Kirkpatrick et al., 2012). A difference of zero means that both are equally accurate. An interval that includes zero leaves open the possibility that there is no real difference, while an interval that excludes zero indicates a statistically significant difference. The risk of a wrong conclusion is limited in this way: if there were no real difference, a significant result would still occur by chance in only about 5 % of cases. This accepted risk is known as the significance level.

前述置信区间每次描述一个数值。比较两个模型，或者比较模型和人工标注者时，准确率的差异可能是真实的，也可能只是因为恰好选了这些样本。如果仅靠样本选择很难解释这个差异，就认为它具有统计显著性。只看两个单独的置信区间是否重叠是不够的，因为即使重叠，差异也可能显著。因此，每次重抽样都用同一批样本计算两个准确率及其差值，再用所得差值构造 95 % 区间（Koehn, 2004；Berg-Kirkpatrick et al., 2012）。差值为 0 表示两者的准确率相同。区间包含 0 时，两者有可能没有真实差异，区间排除 0 时，则认为差异具有统计显著性。这样可以限制得出错误结论的风险：如果实际上没有差异，只有约 5 % 的情况仍会碰巧得出显著的结果。显著性水平就是这种事先接受的风险。

### ④ 多重比较

The risk of 5 % applies to each individual comparison, so the overall risk grows with the number of comparisons. When none of the differences is real, a single comparison has a 95 % chance of reaching the correct conclusion. For ten independent comparisons, the probability that all of them are correct is only 0.95¹⁰ ≈ 60 %. There is therefore about a 40 % chance that at least one of the ten comparisons appears significant purely by chance. To correct for this, the strength of the evidence for a real difference has to be expressed as a number for each comparison. This number is called the p-value, with smaller values indicating stronger evidence. It is derived from the interval of the difference (Hall, 1992; Thulin, 2024, Sections 7.4.3 and 14.2). In a single comparison, a p-value below 0.05 gives the same conclusion as a 95 % interval that excludes zero. However, whether the interval contains zero only gives a yes-or-no answer, whereas the p-value also shows how clear the result is, which is needed for the correction. For a group of related comparisons, such as those between each model and the human annotators, the Holm procedure orders the p-values from smallest to largest and multiplies them by decreasing factors, starting with the total number of comparisons and subtracting one at each step (Holm, 1979). Only differences whose adjusted p-value is still below 0.05 are considered significant. For the entire group of comparisons, this keeps the probability of finding at least one difference by chance at or below 5 %. The simpler Bonferroni correction multiplies every p-value by the full number of comparisons and is therefore more likely to miss real differences (Bender & Lange, 2001).

5 % 的风险是针对每一次比较的，因此总的风险会随比较次数增加。如果实际上不存在任何差异，单次比较得出正确结论的概率为 95 %。做十次互相独立的比较时，十次全部正确的概率只有 0.95¹⁰ ≈ 60 %。因此，在这十次比较中，至少有一次仅因偶然因素而显得显著的概率约为 40 %。为了校正这一点，需要用一个数字表示每个比较中支持“确有差异”的证据有多强。这个数称为 p 值，数值越小，证据越强。它由差值的区间得出（Hall, 1992；Thulin, 2024, Sections 7.4.3 and 14.2）。在单次比较中，p 值低于 0.05 和 95 % 区间排除 0 会得出相同结论。但区间是否包含 0 只能回答“是”或“否”，而 p 值还能表明结果有多明确，校正正需要这一点。对于一组相关比较（例如将各模型分别与人工标注者比较），Holm 方法将 p 值从小到大排序，最小的 p 值乘以总比较次数，之后每个 p 值所用的系数依次减一（Holm, 1979）。只有调整后的 p 值仍小于 0.05 的差异才算显著。这样可以把整组比较中至少有一次因偶然而发现差异的风险控制在 5 % 以内。更简单的 Bonferroni 校正把每个 p 值都乘以全部比较次数，因此更容易漏掉真实的差异（Bender & Lange, 2001）。

## 2.7 Related Work and Research Gap | 相关研究与研究空缺（原 2.6）

### ① LLM 在机械设计与 CAD 分类中的应用

Section 2.1 described approaches to functional classification based on rules, ontologies and machine learning. Building on the fundamentals introduced since then, this section reviews studies that apply LLMs to mechanical parts and assemblies and derives the research gap addressed in this thesis. The literature search used combinations of terms such as large language model, vision-language model, CAD, assembly, functional classification and design reuse in scientific databases and publisher platforms including ScienceDirect, SpringerLink, Cambridge Core and arXiv. In addition, the reference lists of the studies found were checked for further relevant studies. This section and the research gap build on Fastabend et al. (2027), a paper from the same research collaboration, and extend it with work on LLMs for technical documentation.

Only a few studies have applied LLMs to the functional classification of mechanical components. The most closely related study reviewed here is by Elhambakhsh et al. (2025), who used data with part-function labels from a public repository of consumer products to fine-tune GPT-3.5 Turbo and then used the model to classify parts from a large public CAD dataset, taking each part's name and the name of its assembly as text input. Related studies examine the semantic knowledge that LLMs derive from such names. Meltzer et al. (2024) found that LLMs can use semantic information in the names designers give parts and assemblies in CAD files, for example to predict part–whole relationships, and also described the limits of relying on text alone. Grandi and Riquelme (2025) used the assembly and part names of a public CAD dataset for a text classification task and analysed the failure modes that arise when learning from such names.

Vision-based methods use rendered views and other CAD model data in place of names. Gao et al. (2027) used a vision–language model to classify individual mechanical parts, rather than assemblies, on the basis of images that show a CAD model from several views. Their method achieved 92.6 % accuracy using just 250 training samples. Liu et al. (2026) used vision–language models to find specific parts within CAD assemblies, without additional training. Adding corrected examples of previous errors to the prompt improved accuracy by up to 23.4 percentage points.

A further line of research examines how well multimodal models understand technical documentation. The DesignQA benchmark combines textual design requirements, CAD images and engineering drawings; the tested models had difficulty recognizing components in CAD images and analyzing drawings (Doris et al., 2025). However, this benchmark tests question answering and not the functional classification of assemblies.

2.1 节介绍了基于规则、本体和机器学习的功能分类方法。在前面各节所介绍的基础之上，本节回顾把 LLM 用于机械零件和装配体的研究，并得出本文所针对的研究空缺。本研究在 ScienceDirect、SpringerLink、Cambridge Core 和 arXiv 等科学数据库和出版平台上，使用 large language model、vision-language model、CAD、assembly、functional classification 和 design reuse 等词的组合进行检索。此外，还查看了所找到文献的参考文献列表，以寻找更多相关研究。本节和研究空缺以 Fastabend et al. (2027) 为基础，该论文来自同一个合作研究项目；本节还补充了关于 LLM 处理技术文档的研究。

把 LLM 用于机械零部件功能分类的研究还很少。在本文回顾的研究中，Elhambakhsh et al. (2025) 的工作最为相关。他们先用公开消费类产品数据库中带有功能标签的零件数据微调 GPT-3.5 Turbo，再对一个大型公开 CAD 数据集中的零件进行分类，输入文本包括零件名称和它所属的装配体名称。相关研究考察了 LLM 能从这类名称中得到哪些语义知识。Meltzer et al. (2024) 发现，设计者在 CAD 文件中为零件和装配体指定的名称包含语义信息，LLM 可据此预测零件与整体的关系等。他们同时指出了仅使用文本的局限。Grandi and Riquelme (2025) 用一个公开 CAD 数据集中的装配体和零件名称做文本分类，分析了从这些名称中学习时出现的失败模式。

基于视觉的方法使用 CAD 模型的渲染视图及其他数据来代替名称。Gao et al. (2027) 用视觉语言模型，依据从多个视角显示 CAD 模型的图片对单个机械零件（而不是装配体）分类。他们的方法仅用 250 个训练样本就达到了 92.6 % 的准确率。Liu et al. (2026) 用视觉语言模型在 CAD 装配体中查找特定零件，不需要额外训练。他们把以往出错的示例纠正后加入 prompt，使准确率最多提高 23.4 个百分点。

另一个研究方向考察多模态模型对技术文档的理解能力。DesignQA 基准结合了文字形式的设计要求、CAD 图片和工程图纸；被测模型在识别 CAD 图片中的零部件和分析图纸方面有困难（Doris et al., 2025）。不过，这个基准测试的是问答，而不是 BG 的功能分类。

（文献检索说明（18.12.）：平台按实际使用写了四个主要的；ResearchGate、DBLP、DIN Media、大学机构库（OuluREPO、DTU Orbit、SDU、ÉTS、HAL）、作者网站和 GitHub 只用于获取全文或核对书目，不写进正文。检索词大致如此（18.12. 确认），之后可再补充；29.12. 按 Jonas 批注 19 写明和 ICED 论文的关系，并补充 Doris et al. (2025)。
核对（18.12.，摘要层面）：
- Elhambakhsh, Grandi & Ko (2025) ASME IDETC-CIE, DOI 10.1115/DETC2025-169759（arXiv 2505.01627）：用微调做领域适配，对装配零件的功能分类；以 Oregon State Design Repository 为领域知识，再用于 ABC 数据集。已核对（18.12.）：5.2 Fine-Tuning（作者稿 S. 5），提示词为 “what is the function of a part {part name} in the system {assembly name}?”，输入是零件名称 + 所属装配体名称；提示词中的功能类别定义是分类规则。
- Meltzer, Lambourne & Grandi (2024) JCISE 24, DOI 10.1115/1.4062454：CAD 中用户给的名称；LLM 能利用这些有噪声的名称预测 part-part / part-whole 关系；也指出只用文本的局限。
- Grandi & Riquelme (2025) arXiv 2505.01559：ABC 数据集中的装配体名称和零件名称，文本分类任务，分析失败模式。
- Gao, Yang & Zou (2027，29.12. 已确认：期刊第 202 卷，2027，DOI 10.1016/j.cad.2026.104158) Computer-Aided Design 202, 104158（arXiv 2606.01702）：KDH-CAD，基础模型 + 教材 / 教程中的结构化领域知识 + 少量标注样本，不微调基础模型；零件分类 250 个样本 92.6 %。已核对（18.12.）：3.3 Specialized Design for Part Classification，每个零件渲染为多视图图片，由 VLM 视觉编码器提取特征（官方代码：每个模型 12 张视图）；教材 / 教程提供领域知识。基础模型冻结，但知识校准网络需要训练，所以不写“无需训练”。
- Liu, Zhang & Tan (2026) ICLR 2026：无需训练、用 VLM 在 CAD 装配体中按规格检索零件；Error Notebook（纠正过的推理示例）+ RAG。
- Shahwan et al. (2015) 已在 2.1 ③（规则方法），这里不再重复。）

### ② 研究空缺

To the best of the author's knowledge, no study has yet combined the information sources typically available in a company's PDM system, such as drawings, CAD views, bills of materials and data sheets, for the functional classification of assemblies. Existing studies often use public datasets for evaluation, and these datasets may not reflect the documentation used in engineering practice. Moreover, label ambiguity is often not considered, and the LLMs are rarely compared with several human annotators who apply the same classification rules. To address these gaps, several human annotators first classify assemblies from industrial practice on the basis of their documentation, and the LLMs then classify the same assemblies according to the same classification rules. The results are then compared, with ambiguity represented explicitly through sets of allowed labels.

据作者所知，还没有研究把企业 PDM 系统中通常可用的信息来源（例如图纸、CAD 视图、物料清单和数据表）结合起来用于 BG 的功能分类。已有研究常用公开数据集进行评估，但这些数据集未必能反映工程实践中使用的文档。此外，标签歧义往往没有被考虑，也很少把 LLM 与按相同分类规则工作的多名人工标注者进行比较。为回应这些研究空缺，多名人工标注者先依据文档对来自工业实践的 BG 分类，随后 LLM 按相同的分类规则对同一批 BG 分类。然后比较两者的结果，并用允许标签集明确表示歧义。

（依据：ICED 引言最后一段的三点空缺（PDM 多源资料、公开数据集、歧义 / 一致性 / 多人标注比较）。18.12. 已改为 ICED 的说法 “label ambiguity is often not considered”；“很少与多名人工标注者比较”同样按 ICED 写成 “rarely”。）
