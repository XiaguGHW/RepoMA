# 4 Classification Framework and Ground-Truth Establishment

> **来源：** 从 Word `MA_Duanni_Wang_v0.2_r26.docx` 生成，已含 r27 改动（18.12.2026，接受全部修订后的文本），每段后附中文。第 4 章以 Word 为准；改动说明见 `Erlaeuterung_Aenderungen.md`。
> 图片只保留图题（Figure 4.1 和 4.4 含 Bosch CAD 图，不放进公开 repo）。Word 中标黄的地方用 ==…== 标出。

The evaluation of the LLM-based classification requires a reliable reference. This chapter describes how a first reference was established for the investigated assemblies; the final reference against which the classifications are evaluated is established in Section 5.2. First, the codebook that defines the functional classes is presented, followed by the assembly dataset. The chapter then describes the design and evaluation of the workshop, during which human classifications and processing times were recorded. The chapter concludes with the implications of the results for the LLM experiments in Chapter 5.

评估基于 LLM 的分类需要一个可靠的参考。本章说明如何为所研究的 BG 建立第一版参考；评估分类结果所用的最终参考在 5.2 节确定。本章首先介绍定义功能类别的 Codebook，然后介绍 BG 数据集；接着介绍研讨会的设计和评估，研讨会中记录了人工分类结果和处理时间；最后说明这些结果对第 5 章 LLM 实验的意义。

## 4.1 Classification Scheme and Codebook

A codebook was developed to support consistent classification (Appendix A). It defines the classes, the criteria for assigning an assembly to a class and the procedure for borderline cases. The class definitions are based on existing taxonomies in the company and on distinctions between handling devices in the literature, such as grippers, linear, swivelling and rotary units, gantry units and industrial robots (Hesse & Malisa, 2024). The development of the codebook is also described in Fastabend et al. (2027). Workshop participants and the LLMs follow the same classification rules set out in the codebook.

为支持一致的分类，编写了一份 Codebook（附录 A）。它定义了各类别、把 BG 归入某一类别的判据，以及边界情况的处理方法。类别定义的依据是公司内部已有的分类，以及文献中对搬运设备的区分，例如夹爪、直线单元、摆动和旋转单元、门架单元以及工业机器人（Hesse & Malisa, 2024）。Codebook 的制定过程也见 Fastabend et al. (2027)。研讨会参与者和 LLM 遵循 Codebook 中相同的分类规则。

（文献：Hesse, S., & Malisa, V. (2024). *Grundlagen der Handhabungstechnik* (6. Aufl.). Hanser. DOI 10.3139/9783446480711。已核对目录（18.12.，出版社试读 PDF）：4.4 Einrichtungen zum Bewegen 下有 4.4.1 Lineareinheiten (S. 201)、4.4.2 Schwenkeinheiten (S. 213)、4.4.3 Dreheinheiten (S. 217)、4.4.6 Portaleinheiten (S. 249)；4.5 Einrichtungen zum Sichern 下有 4.5.2 Greifer (S. 340)；5.3 Industrieroboter (S. 439)。目录是功能与设备类型结合的结构，不能证明“按运动结构 / 轴数分类”，所以句子收窄为只列设备类别。）

### 4.1.1 Classes

Following the concept of main function introduced in Section 2.1, the classification scheme comprises seven classes defined by the dominant main function, that is, the purpose for which the assembly exists in the process: six classes for handling functions and one for assemblies that fall outside them (Figure 4.1, Table 4.1). The system boundary is the assembly as a whole. Actuators that only serve auxiliary functions, such as clamping or locking, do not affect the class. Apart from the gripper, the handling classes are mainly distinguished by the number of rotary (R) and translational (T) actuators that realize the motion sequence. N in Figure 4.1 denotes the number of assemblies initially assigned to each class in the dataset (Section 4.2).

按照 2.1 节引入的主功能概念，分类体系包含七个类别，按占主导的主功能定义，也就是该 BG 在工艺过程中存在的目的：六个类别对应搬运功能，一个类别用于不属于这些功能的 BG（图 4.1、表 4.1）。系统边界是整个 BG。只用于夹紧或锁止等辅助功能的执行器不影响类别。除夹爪外，各搬运类别主要按实现运动过程的旋转（R）和平移（T）执行器数量来区分。图 4.1 中的 N 表示数据集中初始归入各类别的 BG 数量（4.2 节）。

*[Figure 4.1: Illustrations of the seven classes]*（图 4.1：七个类别的示意图）

Table 4.1 lists the criterion and main function of each class. Three of the classes are explained in more detail here, as they cannot be identified from the actuator counts alone or are easily confused with other classes. The Combined unit class covers assemblies that perform a motion sequence specific to a handling task, combining translational and rotary movements or several translational movements, often with an integrated end effector, as in an assembly with a lifting axis, a swivel unit and a gripper. It thereby differs from the Multi-axis system (Gantry), which provides a freely addressable workspace, and from the Robot, which uses exclusively rotary joints. An assembly is assigned to Multi-axis system only if it passes the gantry test, which comprises three conditions: (a) its linear axes are orthogonal and span a Cartesian workspace; (b) at least two of them are horizontal (X and Y); and (c) the first horizontal axis (X) is guided on both sides. In such a portal or bridge structure, both ends of the Y-axis are guided along X.

表 4.1 列出各类别的判据和主功能。这里对其中三个类别作进一步说明，因为它们仅凭执行器数量无法确定，或容易与其他类别混淆。组合单元（Combined unit）这一类包括执行某一搬运任务特定运动过程的 BG：把平移和旋转运动组合起来，或组合多个平移运动，常带有集成的末端执行器，例如由升降轴、摆动单元和夹爪组成的 BG。它由此区别于提供可自由寻址工作空间的多轴系统（Gantry），也区别于只用旋转关节的机器人。只有通过 Gantry 检验的 BG 才归入多轴系统。该检验包含三个条件：(a) 直线轴相互正交并张成笛卡尔工作空间；(b) 其中至少两根是水平的（X 和 Y）；(c) 第一根水平轴（X）两侧都有导向。在这种门式或桥式结构中，Y 轴两端都沿 X 导向。

The class None of the classes covers assemblies whose main function is not a handling function, such as joining, testing, measuring, protective enclosures or frames, as well as handling assemblies whose kinematics are not meaningfully captured by the six handling classes. Machine frames, operator panels mounted on swivel arms and sensor units are typical examples from the dataset. This class must not be used merely because an assembly is difficult to classify or several classes seem possible.

“None of the classes”（不属于任何类别）这一类包括主功能不是搬运的 BG，例如连接、检测、测量、防护罩或机架，也包括运动学无法用六个搬运类别合理描述的搬运 BG。机架、装在摆臂上的操作面板和传感器单元是数据集中的典型例子。不能仅仅因为某个 BG 难以分类，或看起来有几个类别都可能，就使用这一类。

**Table 4.1: Classes of the codebook**（表 4.1：Codebook 的类别）

| Class | Criterion | Main function |
| --- | --- | --- |
| Gripper | R = 0, T = 0, gripping function | Gripping, holding, clamping, picking up or placing workpieces with direct contact |
| Linear unit | R = 0, T = 1 | Transporting, moving or positioning a part, tool or further assembly along exactly one direction |
| Rotary unit | R = 1, T = 0 | Rotating, swivelling, turning or aligning a part, tool or workpiece carrier about exactly one axis |
| Robot | R ≥ 2, T = 0 | Flexible handling, positioning or processing through freely programmable motion over at least two rotary joints |
| Multi-axis system (Gantry) | R = 0, T ≥ 2, gantry test passed | Positioning, transporting or handling parts, tools or grippers in a freely addressable Cartesian workspace |
| Combined unit | T ≥ 1, R + T ≥ 2, no gantry | Picking up, transferring, turning, aligning or handing over workpieces in a task-specific motion sequence |
| None of the classes | – | Main function outside handling technology or kinematics not covered by the other classes |

*Note: R = number of rotary actuators, T = number of translational actuators, counted according to the rules in Section 4.1.2. The complete definitions and characteristic features are given in Appendix A.*

（表注：R 为旋转执行器数，T 为平移执行器数，按 4.1.2 节的规则计数。完整定义和特征见附录 A。各行中文：夹爪——直接接触地夹取、保持、夹紧、拾取或放置工件；直线单元——沿唯一方向运输、移动或定位零件、工具或下级 BG；旋转单元——绕唯一轴旋转、摆动、翻转或对准零件、工具或工件载体；机器人——通过至少两个旋转关节的自由编程运动实现灵活搬运、定位或加工；多轴系统（Gantry）——在可自由寻址的笛卡尔工作空间中定位、运输或搬运零件、工具或夹爪；组合单元——以任务特定的运动过程拾取、转移、翻转、对准或交接工件；不属于任何类别——主功能不属于搬运技术，或运动学不被其他类别覆盖。）

### 4.1.2 Codebook Decision Logic

The codebook prescribes a fixed sequence of steps for classification. First, the motion sequence and the main function of the assembly are identified. Unless the classifier judges that the motion sequence, including the actuators involved and the arrangement of the axes, can be recognized unambiguously from the image, the designation and image must be supplemented by at least one additional source from Teamcenter or DFC (Section 3.2), such as the bill of materials, the 3D view or the drawing.

Codebook 规定了固定的分类步骤。第一步，确定 BG 的运动过程和主功能。除非分类者判断能从图片中明确看出运动过程（包括所涉及的执行器和轴的布置），否则必须在名称和图片之外，至少再参考 Teamcenter 或 DFC（3.2 节）中的一个来源，例如物料清单、3D 视图或图纸。

Second, the codebook requires the actuators to be counted. The count includes only actuators that perform the main function and provide an independent direction of motion. Actuators for auxiliary functions such as clamping or locking, actuators within end effectors such as those generating the gripping motion, and manual adjustment axes are excluded. When multiple actuators act in the same direction, they count as one, as in the case of two parallel cylinders that produce a single stroke.

第二步，Codebook 要求对执行器计数。只计入执行主功能、并提供独立运动方向的执行器。用于夹紧或锁止等辅助功能的执行器、末端执行器内部的执行器（例如产生夹持动作的执行器）以及手动调节轴不计入。多个执行器沿同一方向作用时只算一个，例如两个并联气缸产生同一个行程。

Third, the resulting actuator counts R and T are used to determine the class (Figure 4.2). If the main function is not covered by any of the class definitions, the assembly is assigned to None of the classes. For assemblies with a handling function, the class is identified using a decision table with R in the rows and T in the columns. Two cases require an additional check. An assembly with no counted actuators (R = 0, T = 0) is assigned to Gripper if it has a gripping function and to None of the classes otherwise. Assemblies with several translational axes and no rotation (R = 0, T ≥ 2) are classified as Multi-axis system only if they pass the gantry test (Section 4.1.1); otherwise, they are classified as Combined unit.

第三步，用得到的执行器数 R 和 T 确定类别（图 4.2）。如果主功能不在任何类别定义的范围内，就归入“不属于任何类别”。对有搬运功能的 BG，用一张行为 R、列为 T 的决策表确定类别。有两种情况需要额外检查：没有计入任何执行器的 BG（R = 0，T = 0），有夹持功能则为夹爪，否则为“不属于任何类别”；有多根平移轴而无旋转的 BG（R = 0，T ≥ 2），只有通过 Gantry 检验（4.1.1 节）时才归为多轴系统，否则归为组合单元。

*[Figure 4.2: Codebook classification decision flowchart]*（图 4.2：Codebook 分类决策流程图。文件 `thesis/figures/fig_4_2_decision_logic_v2.png`（make_fig_4_2.py，19.12. 统一风格，已换入 Word）。）

<img src="figures/fig_4_2_decision_logic_v2.png" alt="Figure 4.2" width="720">

Finally, the result is cross-checked against the class definitions and eight documented borderline cases. A gripper mounted on a lifting cylinder, for example, is assigned to Linear unit because the gripper is treated as an end effector and the lifting axis is the only axis counted. An articulated robot mounted on a linear travel axis, in contrast, is classified as Combined unit, since its kinematics are no longer exclusively rotary. The codebook requires one class per assembly, with an optional second choice if the assignment is ambiguous; where the documentation supports several classes, the reference allows several labels (Section 4.4). Appendix A contains the full codebook and all borderline cases.

最后，把结果与类别定义和八个已记录的边界案例相互核对。例如，装在升降气缸上的夹爪归为直线单元，因为夹爪被视为末端执行器，升降轴是唯一计入的轴。而安装在直线行走轴上的关节机器人则归为组合单元，因为它的运动学不再只有旋转。Codebook 要求每个 BG 给一个类别，归类有歧义时可选填第二选择；如果文档支持多个类别，参考标签就允许多个标签（4.4 节）。附录 A 包含完整的 Codebook 和所有边界案例。

## 4.2 Assembly Dataset

This study uses a dataset of 199 assemblies from the field of handling technology (Handhabungstechnik) at BMG. The assemblies were compiled and classified in labeling workshops in two batches of 129 and 70 assemblies, both subject to the same documentation requirements. The first batch combines an existing collection of assemblies with assemblies added by the author; the second batch was compiled by the author at a later stage, with a specified number of assemblies per class, to enlarge the dataset and improve the balance among the classes. The dataset serves as the common basis for the human classification in this chapter and the LLM experiments in Chapter 5, so that both can be compared directly.

本研究使用 BMG 搬运技术（Handhabungstechnik）领域 199 个 BG 的数据集。这些 BG 分两批（129 个和 70 个）汇编，并在标注研讨会中分类，两批的文档要求相同。第一批由已有的 BG 数据和作者补充的 BG 组成；第二批由作者后来按每个类别规定的数量汇编，用来扩大数据集并使各类别更均衡。该数据集是本章人工分类和第 5 章 LLM 实验的共同基础，因此两者可以直接比较。

The assemblies were selected from the Teamcenter and DFC databases and came from BMG projects carried out over roughly the past five years at sites in Germany, China and Turkey. The dataset comprises custom-engineered assemblies designed and manufactured in-house by BMG; complete workstations and purchased components are not considered.

这些 BG 选自 Teamcenter 和 DFC 数据库，来自 BMG 大约过去五年在德国、中国和土耳其各工厂开展的项目。数据集由 BMG 自行设计和制造的定制 BG 组成；完整工位和外购件不在其中。

Assemblies were eligible for selection only if at least CAD screenshots, a technical drawing and a bill of materials were available. For each assembly, there are at least five screenshots, one isometric view and four views taken from the corners, as well as the German and English designations. Technical drawings and bills of materials that were not available in DFC were generated manually by the author from the engineering data in Teamcenter. In addition, data sheets of the actuators that determine the main function, such as drives, are available for the majority of assemblies. As a result, the amount of supplementary documentation varies from one assembly to another. This variation reflects the conditions under which assemblies are documented in engineering practice and was retained in the dataset.

BG 至少要有 CAD 截图、技术图纸和物料清单才能入选。每个 BG 至少有五张截图（一张等轴测视图和四张从四角拍摄的视图），以及德文和英文名称。DFC 中没有的技术图纸和物料清单，由作者从 Teamcenter 的工程数据手动生成。此外，大多数 BG 还有决定主功能的执行器（例如驱动）的数据表。因此，各 BG 的补充文档多少不一。这种差异反映了工程实践中 BG 文档的实际情况，因此保留在数据集中。

Prior to the workshops, each of the 199 assemblies was assigned an initial class label according to the classes of the codebook (Section 4.1.1), based on its designation and documentation in Teamcenter and a manual preliminary review. For the existing collection, these labels were provided with the data; for all assemblies added later, they were assigned by the author. In the second batch, they match the class indicated by the designation in most cases. These initial labels are provisional because assembly designations do not always indicate the functional class. Their revision is described in Sections 4.4 and 4.5.

研讨会之前，199 个 BG 都按 Codebook 的类别（4.1.1 节）给了一个初始类别标签，依据是名称、Teamcenter 中的文档和人工初步审查。已有数据的标签随数据提供；之后补充的所有 BG 由作者给出标签。第二批中，标签大多数与名称所示的类别一致。这些初始标签是临时性的，因为 BG 名称并不总能说明功能类别。标签的修订见 4.4 和 4.5 节。

Table 4.2 shows the distribution of these initial labels across the seven classes. With between 22 and 31 assemblies per class, the dataset is approximately balanced.

表 4.2 给出这些初始标签在七个类别中的分布。每类 22 到 31 个 BG，数据集大致均衡。

**Table 4.2: Distribution of assemblies by functional class**（表 4.2：各功能类别的 BG 分布）

| Class | Batch 1 | Batch 2 | Total |
| --- | ---: | ---: | ---: |
| Gripper | 20 | 10 | 30 |
| Linear unit | 21 | 10 | 31 |
| Rotary unit | 18 | 10 | 28 |
| Robot | 20 | 10 | 30 |
| Multi-axis system (Gantry) | 17 | 5 | 22 |
| Combined unit | 24 | 5 | 29 |
| None of the classes | 9 | 20 | 29 |
| Total | 129 | 70 | 199 |

## 4.3 Workshop Design and Implementation

The labeling workshop aimed both to validate the classification scheme using real assemblies and to record the classifications made by participants and the time they took for each assembly. The recorded classifications were one basis for revising the initial labels assigned before the workshop; in addition, the labels were reviewed against the codebook (Section 4.4).

标注研讨会有两个目的：用真实 BG 验证分类体系，并记录参与者的分类结果以及他们在每个 BG 上所用的时间。记录下的分类结果是修订研讨会前初始标签的依据之一；此外，还对照 Codebook 对标签进行了审查（4.4 节）。

Classifications were recorded in an Excel template with one row per assembly (Figure 4.3). For each assembly, participants were required to record a class and rate their confidence on a four-level scale from certain to uncertain. If a second class was plausible, it was entered as a second choice. When participants based a decision on documentation beyond the information in the template, they noted the decisive source, such as the bill of materials, the 3D view or the drawing. A short note was required for uncertain classifications, for the class None of the classes and whenever a second choice was given. The confidence rating therefore indicates how certain participants were about their classification, while the second choice records ambiguity between classes. From the second session onwards, a timestamp was recorded automatically when a class was entered, from which the processing time per assembly was derived.

分类结果记录在 Excel 模板中，每个 BG 一行（图 4.3）。参与者必须为每个 BG 填写一个类别，并用从“确定”到“不确定”的四级量表评价自己的把握。如果第二个类别也说得通，就填作第二选择。参与者依据模板以外的文档做出判断时，要注明起决定作用的来源，例如物料清单、3D 视图或图纸。分类不确定、选择“不属于任何类别”或填写了第二选择时，都需要写一句简短说明。因此，把握评分反映参与者对自己分类的确定程度，第二选择则记录类别之间的歧义。从第二场研讨会开始，填入类别时会自动记录时间戳，由此得出每个 BG 的处理时间。

*[Figure 4.3: Simplified structure of the classification template used in the labeling workshop]*（图 4.3：标注研讨会所用分类模板的简化结构。文件 `thesis/figures/fig_4_3_workshop_template.png`，未改。）

<img src="figures/fig_4_3_workshop_template.png" alt="Figure 4.3" width="720">

The workshop took place over four sessions and involved 16 participants: six engineers and ten students. All sessions followed the same procedure. To establish a common basis for classification, participants began by spending approximately ten minutes reading the codebook. Open questions about the classification scheme were then answered and examples were discussed. They then classified the assemblies individually, using Teamcenter and DFC for further research where required. The codebook gave approximately two minutes per assembly as a guideline, but only the length of the session was fixed; participants did not have to complete a certain number of assemblies, which was intended to avoid errors caused by time pressure. Participants each classified a subset of the assemblies, with five to ten participants independently classifying each assembly. Some of the engineers classified only a set of 32 assemblies on which the students had disagreed. The assemblies were presented to each participant in an individually randomised order, so that effects of sequence and fatigue did not always fall on the same assemblies.

研讨会分四场进行，共 16 名参与者，其中 6 名工程师、10 名学生。每场流程相同。为建立共同的分类基础，参与者先用大约十分钟阅读 Codebook，然后解答关于分类体系的疑问并讨论示例。之后参与者独立分类，需要时在 Teamcenter 和 DFC 中进一步查找资料。Codebook 给出每个 BG 约两分钟的参考时间，但固定的只有研讨会的时长；参与者不必完成规定数量的 BG，以避免因赶时间而出错。每名参与者分类其中一部分 BG，每个 BG 由五到十名参与者独立分类。部分工程师只分类了学生有分歧的 32 个 BG。每名参与者拿到的 BG 顺序都单独随机打乱，使顺序和疲劳的影响不会总是落在同一批 BG 上。

## 4.4 Evaluation Procedure

The evaluation of the workshop results involved three steps, beginning with a review of the classifications against the codebook, followed by the assignment of each assembly to an ambiguity regime and the measurement of agreement among participants.

研讨会结果的评估分三步：先对照 Codebook 复核分类结果，再把每个 BG 归入一个歧义区间（regime），最后衡量参与者之间的一致性。

For each assembly, the participants' classifications were compared with the initial label and reviewed by two persons against the codebook and the original documentation, such as the bill of materials, the 3D view and the drawing. The reviewers based their decisions on the documentation and the codebook rules, regardless of which class received the most votes. Where the review showed that the initial label did not comply with the codebook, the label was corrected.

对每个 BG，把参与者的分类结果与初始标签比较，并由两人对照 Codebook 和原始文档（例如物料清单、3D 视图和图纸）复核。复核者依据文档和 Codebook 规则做决定，而不看哪个类别得票最多。复核发现初始标签不符合 Codebook 时，就修正该标签。

The review was used to assign each assembly to one of three ambiguity regimes according to how clearly a single class could be determined. In regime E1, all participants chose the same class, and the review confirmed that this class complies with the codebook. In regime E2, some participants selected a different class, but the review confirmed that applying the codebook rules yielded a single class and that the documentation did not support the alternative classifications. In regime M, participants disagreed, and the review showed that the documentation and the codebook support more than one class. Participants disagreed in both E2 and M, but the codebook resolved the disagreement only in E2. In Chapter 5, regimes E1 and E2 are combined as unambiguous assemblies and regime M is referred to as ambiguous.

根据复核，按能否明确确定唯一类别，把每个 BG 归入三个歧义区间之一。E1：所有参与者选了同一类别，复核确认该类别符合 Codebook。E2：部分参与者选了别的类别，但复核确认套用 Codebook 规则只得到一个类别，文档也不支持其他分类。M：参与者意见不一，复核表明文档和 Codebook 支持不止一个类别。E2 和 M 中参与者都有分歧，但只有在 E2 中 Codebook 能消除分歧。

Figure 4.4 illustrates the three regimes with one example each. All participants assigned the articulated robot to the same class, and the review confirmed that classification; the assembly therefore belongs to regime E1. For the mounting part, one participant chose Gripper, but the assembly has no gripping function, so the codebook leads only to None of the classes; the assembly therefore belongs to regime E2. A secondary rotary component in the lifting unit contributes indirectly to the lifting motion, which allows the assembly to be interpreted as either a Linear unit or a Combined unit. Both classes were therefore allowed, and the assembly belongs to regime M.

图 4.4 用三个例子分别说明三个区间。所有参与者都把关节机器人归入同一类别，复核也确认了这一分类，因此该 BG 归入 E1。对于安装件，有一名参与者选了夹爪，但该 BG 没有夹持功能，按 Codebook 只能归为“不属于任何类别”，因此该 BG 归入 E2。升降单元中一个次要的旋转部件间接参与升降运动，使该 BG 既可以理解为直线单元，也可以理解为组合单元，因此两个类别都被允许，该 BG 归入 M。

*[Figure 4.4: Examples of the three ambiguity regimes. Numbers in parentheses indicate the share of participants who chose each class (illustrative excerpt)]*（图 4.4：三个歧义区间的示例；括号内数字为选择各类别的参与者比例（示意性摘录））（文件 `thesis/figures/fig_4_4_regime_examples_v2.png`，make_fig_4_4_v2.py；CAD 图在公司电脑上用 --bilder 加入，Word 里仍是旧图，需手动替换。）

<img src="figures/fig_4_4_regime_examples_v2.png" alt="Figure 4.4" width="720">

The review thereby yielded a set of allowed labels for each assembly. Each assembly in regime E1 or E2 has exactly one allowed class. For assemblies in regime M, it contains all classes that were found in the review to be consistent with the documentation and the codebook.

复核由此为每个 BG 得出一个允许标签集。E1 或 E2 中的每个 BG 恰好有一个允许类别；M 中的 BG，允许标签集包含复核认定符合文档和 Codebook 的所有类别。

Krippendorff's α was used to measure agreement among participants (Section 2.5). The coefficient suits the workshop design for three reasons: it accommodates any number of annotators, it does not require each assembly to be classified by the same annotators, and it can be applied to nominal data, that is, categories without an inherent order, such as functional classes. These properties match the workshop data, as each assembly was classified by five to ten participants and the group of participants varied across assemblies.

参与者之间的一致性用 Krippendorff's α 衡量（2.5 节）。这个系数适合研讨会的设计，原因有三：它允许任意数量的标注者；不要求每个 BG 由同一组标注者分类；并且可用于名义数据，即没有内在顺序的类别，例如功能类别。这些性质与研讨会的数据相符，因为每个 BG 由五到十名参与者分类，而且不同 BG 的参与者组合不同。

α was calculated for the assemblies in regimes E1 and E2 across the entire dataset, without distinguishing between the two batches. The review confirmed that disagreement in regime M reflects ambiguity, so an agreement coefficient for this regime alone would not be meaningful. Because the regimes were themselves assigned partly on the basis of participant agreement, restricting the calculation to E1 and E2 tends to raise α. The calculation was performed in Excel using Krippendorff's method for nominal data. The processing time of an assembly was determined as the interval between its timestamp and that of the previously classified assembly. Because the timestamp was set only when the class was entered, no time could be determined for the first assembly of each participant. Excessively long intervals caused by breaks were excluded. The mean and median time per assembly were calculated separately for engineers and students.

α 在整个数据集上对 E1 和 E2 的 BG 计算，不区分两批。复核确认 M 中的分歧反映的是歧义，因此只对这一区间计算一致性系数没有意义。由于区间本身部分是根据参与者的一致程度划分的，只在 E1 和 E2 上计算会使 α 偏高。计算在 Excel 中按 Krippendorff 针对名义数据的方法进行。一个 BG 的处理时间是它的时间戳与前一个已分类 BG 的时间戳之间的间隔。由于时间戳在填入类别时才生成，每名参与者的第一个 BG 无法确定用时。因休息造成的过长间隔已剔除。每个 BG 用时的平均值和中位数按工程师和学生分别计算。

## 4.5 Results

The workshop results are organized into three parts covering the outcome of the review and the resulting distribution of ambiguity regimes, agreement among participants, and the time required for classification. All results refer to the first reference; the final reference is described in Section 5.2.

研讨会结果分为三部分：复核的结果及由此得到的歧义区间分布、参与者之间的一致性，以及分类所需时间。所有结果都基于第一版参考；最终参考见 5.2 节。

### 4.5.1 First Reference and Regime Distribution

The review described in Section 4.4 assigned 122 of the 199 assemblies (61.3 %) to regime E1, 49 (24.6 %) to E2 and 28 (14.1 %) to M. The review therefore yielded an unambiguous classification for 85.9 % of the assemblies. In the course of the review, two labels were corrected because they did not comply with the codebook: in both cases, an assembly initially labelled as Combined unit was reassigned, once to Linear unit and once to Multi-axis system. Both assemblies fell into regime M, and Combined unit remained an additional allowed label for each. For the other assemblies in regime M, the initial label was likewise retained as the primary label and supplemented by the further classes that the review found to be consistent with the documentation and the codebook. The distribution in the final reference used in Chapter 5 is reported in Section 5.2.

经 4.4 节所述的复核，199 个 BG 中 122 个（61.3 %）归入 E1，49 个（24.6 %）归入 E2，28 个（14.1 %）归入 M。因此 85.9 % 的 BG 可以明确分类。复核中有两个标签因不符合 Codebook 而被修正：两个 BG 的初始标签都是组合单元，复核后一个改为直线单元，另一个改为多轴系统。这两个 BG 都归入 M，并各自保留组合单元作为额外的允许标签。M 中的其他 BG 同样保留初始标签作为主标签，并补充复核认定符合文档和 Codebook 的其他类别。第 5 章所用最终参考中的分布见 5.2 节。

The highest counts in regime M were recorded for Gripper (7 assemblies), Robot and Rotary unit (6 each), while no assembly classified as None of the classes fell into regime M. Combined unit was among the allowed labels for 17 of the 28 assemblies in regime M. Robot and Combined unit formed the most common pair of allowed labels (6 assemblies), followed by Multi-axis system and Combined unit (4 assemblies). In the robot cases, this ambiguity arose because the robot arms have a vertical stroke at their end, which adds a linear motion to the rotary joints.

M 中数量最多的是夹爪（7 个）、机器人和旋转单元（各 6 个），而被归为“不属于任何类别”的 BG 没有一个落入 M。28 个 M 类 BG 中，有 17 个的允许标签包含组合单元。最常见的允许标签组合是机器人与组合单元（6 个），其次是多轴系统与组合单元（4 个）。机器人的情况之所以有歧义，是因为这些机械臂的末端有垂直行程，在旋转关节之外增加了一个直线运动。

### 4.5.2 Inter-Annotator Agreement

Krippendorff's α was 0.808 when calculated for the assemblies in regimes E1 and E2. This value exceeds the threshold of 0.800 and thus indicates reliable agreement (Section 2.5). The level of agreement for assemblies with an unambiguous classification indicates that the codebook supports consistent classification and that the first reference provides a suitable basis for the LLM experiments in Chapter 5.

对 E1 和 E2 的 BG 计算，Krippendorff's α 为 0.808。该值超过 0.800 的阈值，表明一致性可靠（2.5 节）。可明确分类的 BG 上的一致程度表明，Codebook 支持一致的分类，第一版参考可以作为第 5 章 LLM 实验的合适基础。

### 4.5.3 Annotation Time

Valid annotation times were available for 851 classifications, 169 by engineers and 682 by students. The engineers required a mean of 31 s per assembly and the students 42 s. The median was lower in both groups, at 18 s for the engineers and 21 s for the students: most classifications took only a short time, while a small number took considerably longer (Figure E.1). These times include the research in Teamcenter and DFC that participants carried out where required. The assemblies were not distributed equally between the two groups: some of the engineers classified only assemblies on which the students had disagreed (Section 4.3). As such assemblies are presumably more difficult to classify, this distribution is unlikely to explain the shorter times of the engineers. A possible reason is their greater professional experience with handling assemblies.

共有 851 次分类有有效的用时记录，其中工程师 169 次，学生 682 次。工程师每个 BG 平均用时 31 秒，学生 42 秒。两组的中位数都更低，工程师为 18 秒，学生为 21 秒：大多数分类用时很短，只有少数明显更长（图 E.1）。这些时间包括参与者在需要时在 Teamcenter 和 DFC 中查资料的时间。BG 在两组之间的分配并不相同：部分工程师只分类了学生有分歧的 BG（第 4.3 节）。这类 BG 大概更难分类，因此这种分配不太可能是工程师用时更短的原因。一个可能的原因是他们在搬运类 BG 方面的职业经验更丰富。

## 4.6 Implications for the LLM Evaluation

The evaluation of LLM-based classification in Chapter 5 is guided by the workshop results. They provide the first reference, the basis for distinguishing between unambiguous and ambiguous assemblies and a human baseline for the time required and for the classification performance. The human accuracy is reported together with the LLM results in Section 5.6, as it is calculated against the final reference.

第 5 章对基于 LLM 的分类的评估以研讨会结果为依据。研讨会结果提供了第一版参考、区分单义和多义 BG 的依据，以及人工在用时和分类表现上的基准。人工准确率与 LLM 结果一起在 5.6 节报告，因为它是按最终参考计算的。

Since the regimes differ in how unambiguously an assembly can be classified, the LLM results are reported for all assemblies and separately for the unambiguous assemblies (regimes E1 and E2), which have exactly one allowed class, and the ambiguous assemblies (regime M), for which the documentation and the codebook support several classes.

由于各区间中 BG 能被明确分类的程度不同，LLM 的结果既报告全部 BG 的，也分别报告单义 BG（E1 和 E2，恰好一个允许类别）和多义 BG（M，文档和 Codebook 支持多个类别）的。

Chapter 5 builds on these results. It evaluates the LLM-based classification against the final reference, compares it with the human annotators and compares its cost and processing time with those of the human classification.

第 5 章在这些结果的基础上展开：用最终参考评估基于 LLM 的分类，与人工标注者比较，并将其成本和处理时间与人工分类比较。

---

## 第 4 章待办（18.12.2026）

- 评论 63（E1/E2/M 的原因）：放到第 6 章讨论。
- 评论 67：附录加 regime 分布图表；评论 71：附录加用时箱线图（需要数据）。
- Teamcenter/DFC 那段：写第 3 章时移到 3.2，4.1.2 的 (Section 4.2) 改为 (Section 3.2)；[citation] 本地用 Zotero 补。
- 评论 114（0804EN7325 的轴）：属于第 5 章 5.7。
