# 3 Methodology

This chapter describes the industrial setting and the methodological approach of the thesis. It introduces the industrial partner, analyses how assemblies are currently documented and searched for, and derives the research approach from this analysis.

本章介绍本文的工业背景和研究方法。首先介绍工业合作伙伴，然后分析目前 BG 如何记录和检索，并由此得出研究方法。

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
