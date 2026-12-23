# 3 Methodology

This chapter sets out the industrial context and research approach of the thesis. It introduces the industrial partner, analyses how assemblies are currently documented and searched for, and derives the research approach from this analysis.

本章阐述本文的工业背景与研究方法。首先介绍工业合作伙伴，然后分析目前 BG 如何记录和检索，并由此得出研究方法。

## 3.1 Industrial Partner | 工业合作伙伴

### ① BMG 与专用机械制造

This thesis was carried out at BMG, a global supplier of special-purpose machinery within the Bosch Group that develops and integrates assembly and testing systems for production. The company reports that more than 5,000 manufacturing systems and 10,000 successful projects have been realised worldwide (Bosch Manufacturing Solutions, 2026). Since each system is designed for a specific product and production process, assemblies are developed for individual projects, which makes their later reuse both promising and difficult. Handling assemblies play a central role in these systems by moving, turning, gripping or positioning workpieces between process steps and are the focus of this thesis.

本研究在 BMG 完成。BMG 是博世集团内的全球性专用机械供应商，开发并集成用于生产的装配和检测系统。该公司报告称，已在全球建成 5,000 多套制造系统，并成功实施了 10,000 个项目（Bosch Manufacturing Solutions, 2026）。由于每套系统都是针对特定产品和生产工艺设计的，BG 是为单个项目开发的，这使它们日后的复用既有前景又有难度。搬运 BG 在各工序之间移动、转动、夹持或定位工件，在这些系统中发挥核心作用，也是本文的研究重点。

（文献：Bosch Manufacturing Solutions. (2026). *Who we are*. https://www.boschmanufacturingsolutions.com/company/ —— 官网写 “More than 5,000 manufacturing systems and 10,000 successful projects worldwide”；“global supplier in the area of special purpose machinery … individual & intelligent assembly and testing solutions” 见官网 Services 页。Zotero 条目类型 Web Page，访问日期写上。18.12.：数字按官网原文的两组数字分开写；不写供货对象、员工数和站点（没有可公开引用的来源，正文不需要）。研究项目（1.1）由谁主持、在哪里，写第 1 章时补。）

## 3.2 Situation Analysis | 现状分析

### ① 文档系统（由 4.2 改写，Jonas 评论 35）

BMG stores assembly data in several different systems. Teamcenter serves as the product lifecycle management (PLM) system in which engineering data such as CAD models and drawings are stored. The Documentation Tool for Customers (DFC) links bills of materials and project structures from SAP and Autodesk Vault to the corresponding technical documentation, enabling users to retrieve drawings, 3D models and documents for machines, workstations and components by identification number [citation]. Both systems organise the data mainly by identification numbers and project structures rather than by the function of an assembly. Design engineers report that the data are fragmented and that terminology varies across systems (Fastabend et al., 2026b).

BMG 将 BG 数据存储在多个系统中。Teamcenter 是产品生命周期管理系统，存储 CAD 模型和图纸等工程数据。Documentation Tool for Customers（DFC）将 SAP 和 Autodesk Vault 中的物料清单、项目结构与相应的技术文档关联，使用户能够按编号检索机器、工位和组件的图纸、3D 模型和文档 [citation]。两个系统主要按编号和项目结构组织数据，而不是按 BG 的功能。设计工程师指出，数据较为零散，各系统使用的术语也不统一（Fastabend et al., 2026b）。

和原文（4.2）相比改了什么：
- 主语从“本研究的技术信息来自两个系统”改成“BMG 的 BG 数据分布在多个系统中”，写的是现状，不是本研究的取数过程。
- 新增两句：两个系统按编号和项目结构组织、不按功能；数据环境零散、术语不统一（CIRP 论文访谈结果）。这样自然引出 ② 的检索问题。
- [citation]：DFC 为内部系统，可引用内部文档，或删除。

### ② 现有的检索方式

According to Fastabend et al. (2026b), PDM and PLM systems such as Teamcenter are widely used, but their search functions mainly support tracing data along predefined links, while contextual information such as the function of an assembly is insufficiently represented. In their survey of 92 design engineers at BMG, the assembly ID was the most widely used search criterion (87 %), followed by the project ID (61 %), the assembly name (35 %) and the PDM ID (34 %), while only 20 % reported using functional descriptions. About half of the engineers rated entering search criteria in the existing systems as difficult or very difficult, and the most frequent problems were irrelevant (74 %) and inaccurate (55 %) search results. In the absence of structured metadata, engineers may need to rely on informal exchanges of knowledge or lengthy searches across several systems.

Fastabend et al. (2026b) 指出，Teamcenter 等 PDM/PLM 系统已广泛使用，但它们的搜索功能主要支持沿着预先定义的关联追溯数据，而 BG 的功能等上下文信息表达不足。在他们对 BMG 92 名设计工程师开展的调查中，使用最广泛的检索条件是 BG 编号（87 %），其次是项目号（61 %）、BG 名称（35 %）和 PDM 编号（34 %），仅有 20 % 的工程师使用功能描述。约一半的工程师认为在现有系统中输入搜索条件困难或非常困难，最常见的问题是搜索结果不相关（74 %）和不准确（55 %）。缺少结构化元数据时，工程师可能需要依靠非正式的经验交流，或在多个系统中进行耗时的检索。

### ③ 工程师希望怎样搜索

In the same survey (Fastabend et al., 2026b), 78 % of engineers considered assembly reuse beneficial for almost all or many of their projects, and the main challenge was finding a suitable assembly, with adaptation posing less difficulty. For a future search system, the respondents clearly preferred text-based input, with natural language prompts named most often. In a separate study, 48 engineers produced a total of 169 prompts that they would use to find an assembly. Although 83 % of the engineers considered a qualitative description of the assembly function relevant, none of the prompts explicitly stated what the assembly is supposed to do; in 84 % of them, the function was conveyed only indirectly through the assembly designation, and different designations were used for the same assembly, for example “Lifting Unit”, “Lifter” and “Linear Unit” (Fastabend et al., 2026a). An assembly's designation alone, however, is insufficient for reliably determining its functional class (Section 4.2).

在同一项调查中（Fastabend et al., 2026b），78 % 的工程师认为复用 BG 对几乎所有或许多项目都有益，主要困难是找到合适的 BG，改型的难度相对较小。对未来的搜索系统，受访者明显偏好文本输入，其中自然语言提示词被提到得最多。在另一项研究中，48 名工程师一共写了 169 条他们会用来检索 BG 的提示词。虽然 83 % 的工程师认为对 BG 功能的定性描述很重要，但没有一条提示词明确写出 BG 要做什么；在 84 % 的提示词中，功能只是通过 BG 名称间接表达，而且对同一个 BG 使用了不同的名称，例如 “Lifting Unit”、“Lifter” 和 “Linear Unit”（Fastabend et al., 2026a）。不过，仅凭 BG 的名称难以可靠地确定其功能类别（见 4.2）。

### ④ 对功能分类的需求

The engineers suggested a pre-classification of assemblies and standardised functional descriptions to make the search more efficient and relevant, and required that the underlying data be structured according to functional, parametric and contextual criteria (Fastabend et al., 2026b). In the study with 48 engineers, 64.6 % of the participants considered a function-based ontology of the assemblies particularly useful as a basis for more targeted and semantically consistent searches. They also noted that a prompt-based search cannot compensate for incorrect or incomplete classifications of existing assemblies (Fastabend et al., 2026a). A reliable function-based classification of the in-house assemblies is therefore an important prerequisite for their systematic reuse, which motivates the classification scheme and the experiments in Chapters 4 and 5.

工程师建议对 BG 进行预分类并提供标准化的功能描述，以提高搜索效率和相关性，并要求底层数据按功能、参数和上下文标准结构化（Fastabend et al., 2026b）。在 48 名工程师参与的那项研究中，64.6 % 的参与者认为，按功能建立 BG 本体结构，作为提高检索针对性和保持语义一致性的基础，特别有用。他们还指出，提示词检索无法弥补现有 BG 分类的错误或不完整（Fastabend et al., 2026a）。因此，对自研 BG 进行可靠的功能分类是系统复用的重要前提，这也是第 4、5 章分类方案和实验的出发点。

（已确认 17.12.：BMG 目前没有对自研 BG 的功能分类，④ 可定稿。）

文献（3.2）：
- Fastabend, J., Agovic, I., Roth, D., Neumann, R., Hammer, C., & Kreimeyer, M. (2026a). How would engineers use LLMs for assembly search if they could? – An empirical study for fostering generative AI-driven design reuse in the future. Proceedings of the Design Society, 6, 2293–2302. https://doi.org/10.1017/pds.2026.10587
- Fastabend, J., Zheng, M., Roth, D., Neumann, R., Hammer, C., & Kreimeyer, M. (2026b). Empirical analysis of requirements for a CAD assembly search system. Procedia CIRP, 142, 37–42. https://doi.org/10.1016/j.procir.2026.05.220
- 注意：DESIGN 论文写“92 人中 81 % 偏好提示词或自由文本”，但 CIRP 原文里是：提示词 36 %，其他文本输入 87 %，没有 81 % 这个数。所以不引用 81 %，直接用 CIRP 原文的数字。
- ICED 稿里的 „Fastabend et al., 2026a/b“ 指另外两篇，全文统一编号时注意。

（3.2 调查数字核对（18.12.）：Fastabend, J., Zheng, M., Roth, D., Neumann, R., Hammer, C., & Kreimeyer, M. (2026b). Empirical analysis of requirements for a CAD assembly search system. *Procedia CIRP*, 142, 37–42。92 名参与者全部来自 BMG。Q1、Q3、Q5、Q6 由 92 人回答，Q2、Q4 由 87 人，Q7 由 91 人。3.2 用到的百分比——78 %（Q1：31 % + 47 %）、约一半（Q3：36 % + 14 %）、74 % / 55 %（Q5）、87 / 61 / 35 / 34 / 20 %（Q6）——分母都是 92，正确；“改型不是主要困难”来自 Q4（87 人）的作者解读；“偏好文本输入”来自 Q7（91 人），正文没写百分比。）

## 3.3 Research Approach | 研究方法

### ① 研究流程

The research approach is shown in Figure 3.1. First, a codebook was developed that defines the functional classes and the rules for assigning an assembly to them (Section 4.1). BMG assemblies and their technical documentation were collected to form the dataset (Section 4.2). In a labeling workshop, human annotators classified the assemblies according to the codebook (Section 4.3). A review of these classifications against the codebook and the documentation established a first reference and grouped the assemblies by ambiguity regime (Section 4.4). The agreement among the annotators is reported for the assemblies with an unambiguous classification (Section 4.5). Next, different LLMs classified the same assemblies using the same codebook rules, with variation in the prompts and input representations (Section 5.1). As the LLMs could assign labels that had not been considered before, all labels assigned by the human annotators or the LLMs were then judged independently by two reviewers, who did not know whether a label came from a human or an LLM. The allowed label sets resulting from this review served as the final reference (Section 5.2). Finally, the human and LLM classifications were evaluated against this reference (Sections 5.3–5.8).

The codebook was developed jointly by the author and the supervisor. The author compiled the dataset, helped organise and then evaluated the labeling workshop, conducted all the LLM experiments and the evaluation in Chapter 5, and participated in the final review. Parts of the results are also reported in Fastabend et al. (2027).

（21.12. 新增：职责说明。Fastabend et al. (2027) = ICED 2027 投稿（已提交），参考文献条目待补标题和作者。）

图 3.1 展示了研究方法。首先编写 Codebook，定义功能类别以及把 BG 归入各类别的规则（4.1 节）。本研究收集了 BMG 的 BG 及其技术文档，以构建数据集（4.2 节）。在标注研讨会中，人工标注者按 Codebook 对这些 BG 分类（4.3 节）。对照 Codebook 和技术文档复核分类结果后，确定了第一版参考，并将各 BG 归入相应的歧义区间（4.4 节）。标注者之间的一致性在分类明确的 BG 上报告（4.5 节）。随后，不同的 LLM 按同一套 Codebook 规则对同一批 BG 进行分类，并采用不同的提示词和输入方式（5.1 节）。由于 LLM 可能给出之前没有考虑过的标签，随后由两名复核者独立判断人工标注者或 LLM 给出的所有标签，他们不知道某个标签来自人还是 LLM。此次复核确定的允许标签集构成了最终评价基准（5.2 节）。最后，按这一参考评估人工和 LLM 的分类（5.3–5.8 节）。

Codebook 由作者与导师共同制定。作者汇编了数据集，协助组织标注研讨会，随后对研讨会进行了评估，完成了第 5 章的全部 LLM 实验和评估，并参与了最终复核。部分结果也收录于 Fastabend et al. (2027)。

*[Figure 3.1: Research approach]*（图 3.1：研究流程。文件：`thesis/figures/fig_3_1_research_approach_v2.png`（脚本 make_fig_3_1.py，19.12. 统一风格）；旧版 .dot 不再使用。）

<img src="figures/fig_3_1_research_approach_v2.png" alt="Figure 3.1" width="720">

### ② 研究问题与方法的对应

Table 3.1 lists the sections that answer each research question.

表 3.1 列出了回答各研究问题的对应小节。

**Table 3.1: Research questions and corresponding sections**（表 3.1：研究问题与对应章节）

| Research question | Method | Sections |
| --- | --- | --- |
| RQ1: Rule-based classification and human consistency | Codebook, labeling workshop, review, Krippendorff's α | 4.1, 4.4, 4.5 |
| RQ2: LLM accuracy compared with human annotators, including ambiguous assemblies | Accuracy against allowed label sets, bootstrap intervals, difference tests with Holm correction | 5.2, 5.5, 5.6, 5.7 |
| RQ3: Effect of prompt design and input representation | Prompt variants P1–P4, PDF / image / text input | 5.3, 5.4 |

In addition to the research questions, the time required and the cost are reported, as they are relevant for the practical application (Sections 4.5.3 and 5.8).

除研究问题外，本文还报告所需时间和成本，因为它们对实际应用很重要（4.5.3 和 5.8 节）。

（RQ4 已于 18.12. 降级。表中 RQ 用简称，完整问题见 1.3。）
