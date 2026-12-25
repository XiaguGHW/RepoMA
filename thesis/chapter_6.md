# 6 Discussion and Conclusion | 讨论与结论

> 状态：标题和分工草稿（25.12.2026），待用户确认；正文未写。约 8–10 页。Word 里现在的标题 “Evaluierung der Ergebnisse” 要换掉。
> 写法：先结论，后条件；不重复第 5 章的细节数字，也不引入新结果。

This chapter interprets the results of Chapters 4 and 5. It first answers the three research questions (Section 6.1) and compares the findings with related work (Section 6.2). After discussing the limitations (Section 6.3), it derives implications for practice (Section 6.4) and presents the Bosch Assembly Assistant, a software prototype that makes the classification approach available to engineers (Section 6.5). The chapter ends with a conclusion and an outlook (Section 6.6).

本章解读第 4 章和第 5 章的结果。先回答三个研究问题（6.1 节），并与现有研究比较（6.2 节）。讨论局限（6.3 节）之后，提出对实践的启示（6.4 节），并介绍 Bosch Assembly Assistant，这是一个让工程师能够使用该分类方法的软件原型（6.5 节）。最后是结论和展望（6.6 节）。

## 6.1 Answers to the Research Questions | 回答研究问题（约 2 页）

### 6.1.1 Rule-Based Classification and Human Consistency (RQ1) | 规则分类与人工一致性

RQ1 asked how assemblies can be classified consistently by their main function using a set of rules, and how consistently human annotators apply these rules. The results show that such a classification is possible if the class is derived from verifiable features of the assembly rather than from its designation or an overall impression. The codebook therefore prescribes a fixed sequence: the main function is determined, the rotary and translational actuators are counted, and the class is read from a decision table, supplemented by a test for gantries. With these rules, 85.9 % of the assemblies could be assigned to a single class in the first reference and 85.4 % in the final reference.

RQ1 问的是：如何用一套规则按主功能一致地分类 BG，以及人工标注者应用这些规则时有多一致。结果表明，只要类别是从 BG 可核实的特征得出，而不是凭名称或整体印象，这样的分类是可行的。因此 Codebook 规定了固定步骤：确定主功能，统计旋转和平移执行器，再从决策表中读出类别，并用一个判断来识别 Gantry。按这些规则，第一版参考中 85.9 %、最终参考中 85.4 % 的 BG 可以归入唯一类别。

The human annotators applied the rules consistently, but not without errors. For the assemblies with a single class, Krippendorff's α was 0.808 and thus just above the threshold for reliable agreement, and 88.5 % of the judgments were correct according to the final reference. In the final review, the two reviewers agreed even in 97.6 % of the cases. The two values are not directly comparable, because the reviewers checked given labels instead of choosing a class themselves. They do suggest, however, that the rules leave little room for interpretation once a specific label is checked against the documentation.

人工标注者应用规则是一致的，但并非没有错误。在只有一个类别的 BG 上，Krippendorff’s α 为 0.808，刚好高于可靠一致性的阈值；按最终参考，88.5 % 的判断是正确的。在最终复核中，两名复核者的一致率甚至达到 97.6 %。这两个数值不能直接比较，因为复核者是核对给定的标签，而不是自己选择类别。但它们表明，一旦把某个具体标签与资料核对，规则留下的解释空间就很小。

Disagreement between the annotators had two different causes. In regime E2, the rules lead to one class, but some participants chose another. This is a matter of applying the rules rather than of the rules themselves, and the review accordingly attributed most human errors to a wrong application (Section 5.7). Combined unit was affected most: 21 of its 25 unambiguous assemblies fall into regime E2, whereas all 23 unambiguous robots fall into regime E1. A likely reason is that this class requires all actuators to be identified correctly and a gantry to be ruled out. In regime M, by contrast, the documentation and the rules support more than one class. Combined unit is among the allowed labels of 17 of these 27 assemblies. A robot arm with a vertical stroke at its end, for example, can be regarded as a Robot or as a Combined unit. Such disagreement does not indicate an error, and training the annotators would not remove it; this would require more precise rules for the class boundaries.

标注者之间的分歧有两种不同的原因。在 E2 中，规则只得出一个类别，但部分参与者选了别的类别。这是应用规则的问题，而不是规则本身的问题；复核也相应地把大多数人工错误归因于规则用错（5.7 节）。受影响最大的是 Combined unit：25 个单义 BG 中有 21 个属于 E2，而 23 个单义机器人全部属于 E1。一个可能的原因是，这个类别要求正确识别所有执行器，还要排除 Gantry。而在 M 中，资料和规则支持不止一个类别。这 27 个 BG 中有 17 个的允许标签包含 Combined unit。例如末端带垂直行程的机械臂，既可以看作 Robot，也可以看作 Combined unit。这种分歧不代表错误，培训标注者也消除不了，需要的是更精确的类别边界规则。

RQ1 can therefore be answered as follows: a codebook with countable criteria allows most assemblies to be classified consistently. About 15 % of the assemblies remain ambiguous, and for these it is more appropriate to record several allowed classes than to force a single label.

因此 RQ1 可以这样回答：用可计数判据组成的 Codebook 能让大多数 BG 得到一致的分类。约 15 % 的 BG 仍有歧义，对它们来说，记录多个允许的类别比强行给出单一标签更合适。

### 6.1.2 LLMs Compared with Human Annotators (RQ2) | LLM 与人工比较
### 6.1.3 Influence of Prompt Design and Input Representation (RQ3) | Prompt 与输入方式的影响

> 撰写本节正文时，RQ1 和 RQ3 采用第 1.3 节定稿措辞。
>
> **RQ1:** How can assemblies be classified consistently by their main function using a set of rules, and how consistently do human annotators apply these rules?
>
> **RQ3:** How do prompt design and input representation influence classification accuracy?

- **RQ1 分类体系和人的一致性**：用 Codebook 可以得到可靠的人工分类。单义 BG 上 α = 0.808；复核后 85.9 % 的 BG 有唯一类别；剩余模糊集中在 Combined unit。最终盲审 α = 0.952。
- **RQ2 LLM 与人工**：两个 Gemini 显著高于人工（+6.4 / +7.8 个百分点）；另外三个配置在全部 BG 上与人工无显著差异，但在多义 BG 上低于人工。
- **RQ3 影响因素**：
  - Prompt 中的决策逻辑（P3）影响最大，PDF 输入的模型提高 4–8 个百分点；
  - 图片输入明显更差，PDF 与文本相近；
  - 重复运行间波动很小，部分模型的错误是系统性的。

- **BG 为什么落入 E1 / E2 / M**（Jonas 批注，第 21 页 4.4 节；已回复“第 6 章讨论”）：
  - E2：有人选了别的类，但按 Codebook 只有一个类成立 → 规则用错或漏看，而不是体系有歧义；
  - M：类别边界本身（多数含 Combined unit；例：机械臂末端垂直行程 → Robot / Combined unit）；
  - 检查每个原因有没有数据支持（R3 的 27 个 M 的标签组合；复核备注），没有支持的写成推测。

25.12. 补充素材：
- RQ1：人工错误大多是用错规则（5.7），支持“E2 多为规则应用问题”。
- RQ2：Gemini 与歧义的假设（5.6）；人和 LLM 的共同难点是 Combined unit。
- RQ3：只给名称平均 86.4 %（5.4 ④）；资料主要在名称不具体或误导时有用。

## 6.2 Comparison with Related Work | 与现有研究比较（约 0.5–1 页）

- 与 2.7 的研究对应：Elhambakhsh et al. (2025)、Meltzer et al. (2024)、Grandi & Riquelme (2025)、Gao et al. (2026)、Liu et al. (2026)。数据和任务不同，准确率不能直接比较，只比较结论方向。
- 本文补上的空白：企业真实资料、多种资料一起使用、与多名人工标注者比较、允许多个标签。

## 6.3 Limitations | 局限（约 1 页）

- 只有一家企业、185 个 BG；多义 BG 只有 27 个，置信区间宽。
- 参考标签：
  - 复核者人数少，且作者本人是两名复核者之一，参考在一定程度上取决于研究者自己的判断。
  - （“只复核了被提出过的标签”不作为局限：未被提出的类别明显不符合；复核者若认为另一类别可能成立，会补进允许标签集。）
  - （非盲检查不单独作为局限：其影响已由独立盲审排除，见 5.2。）
- 所有结果基于实验期间所用的模型版本和当时的标价。模型更新很快，新版本的准确率、成本和处理时间可能不同；评估方法本身可用于新模型。
  - EN 草稿：*All results refer to the model versions and list prices at the time of the experiments. As LLMs are updated frequently, newer versions may differ in accuracy, cost and processing time; the figures therefore describe the state at that time, whereas the evaluation approach can be applied to future models.*
- 分类体系本身的边界：执行器计数规则、龙门判断。
- 不写：GPT 图片输入可能低估（第 5 章已说明）；Claude token 只覆盖 70 BG（并入上面的“当时的标价”一条）。
- 数据集：154 / 185 个 BG 的名称已指向允许的类别（5.4 ④），名称信息量大；结果不能直接推广到名称更不规范的数据。
- 模型的理由不能证明答案依据了资料：只给名称时也会编造依据（见 HANDOFF：0804BR4641、0804FC1588）。错误原因归类部分依赖理由文本。

## 6.4 Implications for Practice | 对实践的启示（约 1–1.5 页）

- 对 BMG 的建议：配置选择（如性价比高的 Gemini 2.5 Flash）；多义 BG 和 Combined unit 仍需人工复核。
- 针对主要错误原因的改进（按数量排序，来自 5.7）：
  - **执行器计数（36 BG）**：在 Codebook 和 Prompt 中列出不计入的零件（导杆、轴承、型材框架、操作面板摆动支架、夹爪内部运动）；要求模型先列出每个执行器及其出处（BOM 中的电机、气缸），再分类。
  - **信息过载（12）**：输入前整理资料，优先主装配图和 BOM，供应商目录和数据表单独标注或不发送；优先 PDF/文本输入。
  - **龙门判断（10）**：用示例区分双侧导向和单侧悬臂；提醒模型不依据零件名称（如 “Portalachse”）判断。
  - **资料不完整（6）**：属于 Teamcenter/DFC 数据质量问题，系统应提示人工检查。
  - 主功能误判（4）和偶发错误（9）不单独写改进。
- 成本与时间：每个 BG 不到 1 美分到几美分，对比人工 31 / 42 秒。
- 职责分工：已写在 3.3 末尾（21.12.），含 [ICED] 引用。
- 理由看起来可信也要核对资料；名称不具体或误导的 BG 优先人工检查。

## 6.5 Bosch Assembly Assistant | 软件（约 2–3 页，含流程图和截图）

### 6.5.1 Purpose and Workflow | 目的与使用流程
### 6.5.2 Design Decisions Based on the Results | 根据实验结果做的设计
### 6.5.3 Current Status and Limitations | 现状与局限

- 目的：把分类方法做成工程师可以直接使用的工具；开头写明论文结果不来自该软件（实验用脚本运行）。
- 使用流程：选 BG → 读取资料 → 按 Codebook 分类 → 类别和理由 → 追问。一张流程图 + 一张界面截图。
- 设计与实验结果的联系：只写软件中已实现的内容，逐条对照第 5 章的发现。
- 批量分类与评估功能：一段。
- 局限：原型，没有系统评估或用户测试。
- 放附录：架构、功能列表、更多截图、使用步骤。开发中使用 AI 写入 AI 声明。

## 6.6 Conclusion and Outlook | 结论与展望（约 1 页）

- 全文总结：一段。
- 展望（接 6.2 的局限）：更多数据和企业；先抽取结构化信息再分类；细化 Combined unit 和龙门规则；接入复用流程；方法用于新模型。
- 展望：真正的 few-shot prompt（23.12. 定）：把已分类的完整 BG（文档 + 正确类别 + 简短理由）作为示例加入 prompt，可用 14 个开发用 BG，它们不在评估集中。P4 只有文字描述的边界情况，且相比 P3 没有稳定提高。限制：token 数和请求大小随示例数增加，因此先用文本或 PDF、每次 2–3 个易混淆类别（Combined unit、Multi-axis system、Linear unit）。
  - 可引用依据：Liu et al. (2026)，在 prompt 中加入已纠正的错误示例，准确率最多提高 23.4 个百分点（GPT-4o，零件检索任务，不能直接比较）。

## 待确认

- [x] 与现有研究的对比：单列 6.2（25.12. 建议，待用户确认）
- [ ] 标题结构确认后：图 1.1、1.4 节、5.9 末句同步
- [x] 名称基线：结果放 5.4，第 6 章只讨论
- [x] 人工出错原因：已写入 5.7
