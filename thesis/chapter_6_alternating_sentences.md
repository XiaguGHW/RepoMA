# 6 Discussion and Conclusion | 讨论与结论

> 状态：标题和分工草稿（25.12.2026），待用户确认；正文未写。约 8–10 页。Word 里现在的标题 “Evaluierung der Ergebnisse” 要换掉。
> 写法：先结论，后条件；不重复第 5 章的细节数字，也不引入新结果。

This chapter explains what the results of Chapters 4 and 5 mean. It first answers the three research questions (Section 6.1) and compares the findings with related work (Section 6.2). It then discusses the limitations (Section 6.3), considers the implications for practice (Section 6.4) and introduces the Bosch Assembly Assistant, a software prototype based on the classification approach (Section 6.5). The chapter ends with a conclusion and an outlook (Section 6.6).

本章解读第 4 章和第 5 章的结果。先回答三个研究问题（6.1 节），并与现有研究比较（6.2 节）。接着讨论研究局限（6.3 节），提出对实践的启示（6.4 节），并介绍基于该分类方法开发的软件原型 Bosch Assembly Assistant（6.5 节）。最后是结论和展望（6.6 节）。

## 6.1 Answers to the Research Questions | 回答研究问题（约 2 页）

### 6.1.1 Rule-Based Classification and Human Consistency (RQ1) | 规则分类与人工一致性

The first research question concerned how assemblies can be classified consistently by their main function using a set of rules, and how consistently human annotators apply these rules. The results show that consistent classification is possible when the class is determined from verifiable features of the assembly rather than from its designation or an overall impression. The codebook therefore prescribes a fixed sequence: the main function is determined, the rotary and translational actuators are counted, and the class is read from a decision table, supplemented by a test for gantries. Applying these rules yielded a single class for 171 of the 199 assemblies (85.9 %) in the first reference (Section 4.5.1) and for 158 of the 185 evaluated assemblies (85.4 %) in the final reference (Section 5.2).

第一个研究问题是：如何用一套规则按主功能一致地分类 BG，以及人工标注者应用这些规则时有多一致。结果表明，只要类别是从 BG 可核实的特征得出，而不是凭名称或整体印象，这样的分类是可行的。因此 Codebook 规定了固定步骤：确定主功能，统计旋转和平移执行器，再从决策表中读出类别，并用一个判断来识别 Gantry。按这些规则，第一版参考中 199 个 BG 有 171 个（85.9 %，第 4.5.1 节）、最终参考中参与评估的 185 个 BG 有 158 个（85.4 %，第 5.2 节）可以归入唯一类别。

The human annotators generally applied the rules consistently, although they made some errors. For the unambiguous assemblies, Krippendorff's α was 0.808 (Section 4.5.2) and thus just above the threshold for reliable agreement, and 88.5 % of the human judgments were correct according to the final reference. The two reviewers reached agreement in as many as 97.6 % of cases during the final review. This value is not directly comparable with the agreement among the annotators: the annotators chose one of seven classes, whereas the reviewers only judged whether a label already assigned by a participant or an LLM was admissible (Section 5.2). Nevertheless, this level of agreement suggests that the rules allow little room for interpretation when a specific label is checked against the documentation.

人工标注者应用规则是一致的，但并非没有错误。在单义 BG 上，Krippendorff’s α 为 0.808（第 4.5.2 节），刚好高于可靠一致性的阈值；按最终参考，88.5 % 的人工判断是正确的。在最终复核中，两名复核者的一致率甚至达到 97.6 %。这个数值不能与标注者之间的一致性直接比较：标注者要从七个类别中选一个，而复核者只需判断参与者或 LLM 已经给出的标签是否允许（第 5.2 节）。但它表明，一旦把某个具体标签与资料核对，规则留下的解释空间就很小。

Disagreement between the annotators had two different causes. In regime E2, the rules identify a single class even though some participants assigned a different one. This is a matter of applying the rules rather than of the rules themselves, and the review accordingly attributed most human errors to a wrong application (Section 5.7). This type of disagreement was most common for Combined unit. For 21 of its 25 unambiguous assemblies in the final reference, the participants disagreed, although the review confirmed only one admissible class (regime E2). The annotators agreed unanimously on just four of these assemblies (regime E1). By contrast, all 23 unambiguous robots were classified unanimously. One likely explanation is that assigning the Combined unit label requires correctly identifying every actuator and ruling out a gantry.

标注者之间的分歧有两种不同的原因。在 E2 中，规则只得出一个类别，但部分参与者选了别的类别。这是应用规则的问题，而不是规则本身的问题；复核也相应地把大多数人工错误归因于规则用错（5.7 节）。受影响最大的是 Combined unit。在最终参考的 25 个单义 BG 中，有 21 个参与者意见不一致，而复核确认只有一个类别成立（歧义区间 E2）。只有 4 个 BG 获得了所有标注者一致的分类（歧义区间 E1）。相比之下，23 个单义机器人全部分类一致。一个可能的原因是，Combined unit 要求正确识别所有执行器，还要排除 Gantry。

Participants also disagreed in regime M, where the review confirmed that more than one class was admissible. This applies to 27 of the 185 assemblies in the final reference. For 17 of these assemblies, Combined unit is an admissible class, most commonly alongside Linear unit or Robot (five assemblies each). A robot arm with a vertical stroke at its end, for example, can be regarded as a Robot or as a Combined unit. Such disagreements do not signal errors and would persist even with annotator training, since resolving them would require more precise rules for the class boundaries.

在歧义区间 M 中，参与者的意见同样不一致，但复核确认有不止一个类别成立。最终参考的 185 个 BG 中有 27 个属于这种情况。其中 17 个的允许类别包含 Combined unit，最常见的是与 Linear unit 或 Robot 同时成立（各 5 个）。例如末端带垂直行程的机械臂，既可以看作 Robot，也可以看作 Combined unit。这种分歧不代表错误，培训标注者也消除不了，需要的是更精确的类别边界规则。

In answer to RQ1, a codebook with countable criteria allows most assemblies to be classified consistently. For the roughly 15 % of assemblies that remain ambiguous, recording several allowed classes is more appropriate than assigning a single label.

对 RQ1 的回答是，用可计数判据组成的 Codebook 能让大多数 BG 得到一致的分类。约 15 % 的 BG 仍有歧义，对它们来说，记录多个允许的类别比强行给出单一标签更合适。

### 6.1.2 LLMs Compared with Human Annotators (RQ2) | LLM 与人工比较

To address RQ2, the study compared LLM and human classifications, including those for assemblies whose documentation supports multiple classes. On all assemblies, none of the five configurations was significantly less accurate than the human annotators, and the two Gemini models were significantly more accurate, by 6.4 and 7.8 percentage points. Without task-specific training, LLMs can therefore match or exceed the accuracy of an individual annotator on this task. How far they exceed it depends on the configuration: the differences between the models were in part larger than those between the models and the human annotators.

为回答 RQ2，把 LLM 的分类与人工标注者的分类作了比较，也包括资料支持多个类别的 BG。在全部 BG 上，五个配置没有一个显著低于人工，两个 Gemini 模型则显著更高，高出 6.4 和 7.8 个百分点。因此在这项任务上，LLM 不经过专门训练就能至少达到单个标注者的准确率。能超出多少取决于配置：模型之间的差异有些比模型与人工之间的差异还大。

Two aspects must be considered when interpreting this comparison. First, the accuracy reported for the human annotators reflects the judgments they made individually. Joint decisions by several annotators, which might be more accurate, were not examined. Second, the two groups worked under different conditions, with participants searching for information themselves without time pressure and LLMs receiving the compiled documentation. The results therefore show how LLMs perform compared with individual annotators under the conditions of the workshop, not with the best possible human classification.

解读这一比较时要考虑两点。第一，人工准确率基于参与者各自单独的判断。多名标注者共同作出的决定可能更准确，但本文没有研究。第二，条件不同：参与者没有时间压力，但需要自己查找信息，而 LLM 得到的是整理好的资料。因此结果表明的是 LLM 与研讨会条件下单个标注者的比较，而不是与人工所能达到的最好分类的比较。

The differences between models were larger for ambiguous assemblies. Gemini 2.5 Pro was significantly more accurate than the human annotators, whereas Claude Haiku 4.5 was significantly less accurate. A model can therefore be highly accurate on unambiguous assemblies without reliably identifying which classes are allowed in ambiguous cases. However, as only 27 ambiguous assemblies were evaluated, it cannot be concluded with certainty that the Gemini models handle ambiguity better than the other models (Section 5.6).

在多义 BG 上，各模型的结果差别更大。Gemini 2.5 Pro 的准确率显著高于人工标注者，而 Claude Haiku 4.5 显著更低。因此单义 BG 上的高准确率并不保证模型在有歧义时也能识别哪些类别是允许的。不过，由于只评估了 27 个多义 BG，仍不能确定 Gemini 模型一定比其他模型更会处理歧义（第 5.6 节）。

Humans and LLMs had similar difficulties. Humans and LLMs most often made mistakes when classifying Combined unit or distinguishing it from neighbouring classes, and for both groups, errors arose from actuator counting and the gantry test. This suggests that Combined unit is difficult to classify for humans and LLMs alike. A suitable model can nevertheless overcome much of this difficulty, as Gemini 2.5 Pro correctly classified 94 % of unambiguous Combined units, compared with 63 % for the human annotators (Figure 5.3). The errors also differ in how they can be detected. When several participants classified the same assembly, disagreements exposed errors made by individual annotators. Claude Haiku 4.5, DeepSeek-V4-Flash and GPT-5.5, by contrast, repeated most of their errors in all ten runs, so that a stable prediction of these models is not evidence of a correct one.

人和 LLM 的困难相似。两者最常见的错误都出现在判定 Combined unit 或将其与相邻类别区分时，执行器计数和 Gantry 判断都是两者出错的原因。这表明，Combined unit 对人和 LLM 来说都难以分类。不过，合适的模型可以在很大程度上克服这一困难：Gemini 2.5 Pro 对单义 Combined unit 的分类有 94 % 是正确的，而人工标注者为 63 %（图 5.3）。此外，错误被发现的方式也不同。多名参与者分类同一个 BG 时，个人的错误会以分歧的形式显现出来。而 Claude Haiku 4.5、DeepSeek-V4-Flash 和 GPT-5.5 的大多数错误在十次运行中都重复出现，因此这些模型的预测稳定，并不能证明预测正确。

Overall, the results for RQ2 show that suitably configured LLMs can classify assemblies at least as accurately as individual human annotators, with the best configurations performing significantly more accurately. For ambiguous assemblies, this depends on the model.

总的来说，RQ2 的答案是：配置合适时，LLM 对 BG 的分类至少与单个人工标注者一样准确，最好的配置显著更准确。对多义 BG，这取决于所用的模型。

### 6.1.3 Influence of Prompt Design and Input Representation (RQ3) | Prompt 与输入方式的影响

RQ3 addressed the influence of prompt design and input representation on classification accuracy. The key change to the prompt was to include the codebook rules in P3, at least for the models that received PDFs. Class definitions alone (P2) did not lead to a consistent improvement, and neither did the more detailed rules and worked examples in P4. This suggests that the main benefit for the models comes from having explicit steps for determining the class from the actuators. The improvement can only be attributed to the rules as a whole, because P3 added the counting rules, the decision table, the gantry test and the borderline cases at the same time. Accuracy improved only for the four models that used PDF input, while it barely changed for GPT-5.5 with images and fell slightly for DeepSeek-V4-Flash with text. Whether this difference is due to the model or to the input representation cannot be determined from the experiment.

RQ3 研究的是 prompt 设计和输入方式对分类准确率的影响。在 prompt 方面，决定性的一步是 P3 加入 Codebook 规则，至少对 PDF 输入的模型如此。只有类别定义（P2）没有带来一致的改善，P4 中更详细的规则和带答案的例子也没有。因此模型主要受益的似乎是一套从执行器推导到类别的明确步骤。这一提高只能归因于整套规则，因为 P3 同时加入了计数规则、决策表、Gantry 判断和边界案例。此外，准确率的提高只出现在四个 PDF 输入的模型上：图片输入的 GPT-5.5 几乎没变，文本输入的 DeepSeek-V4-Flash 略有下降。这种差别是模型还是输入方式造成的，从这个实验中无法判断。

Accuracy also clearly depended on the input representation. The two Claude and the two Gemini models were each run once with PDF, image and text input based on the same documents. For all four models, image input yielded the lowest accuracy, falling 7.6 to 10.8 percentage points below PDF input. With text input, the accuracy of three models differed from that with PDF input by less than 2 percentage points; only Claude Opus 4.8 was 4.9 percentage points less accurate (Section 5.4). The extracted text thus contains most of the information needed for classification, which is plausible given that the bill of materials and the labels in the drawings identify the actuators. With image input, the relevant pages were more easily lost among supplier documents, and technical drawings were misread (Section 5.4). The way the documents are provided is therefore more than a technical detail and needs to be evaluated as part of the configuration.

输入方式对准确率也有明显影响。两个 Claude 模型和两个 Gemini 模型分别用 PDF、图片和文本输入各运行了一次，三种输入都基于相同的文档。对这四个模型中的每一个，图片输入的准确率都最低，比 PDF 输入低 7.6 到 10.8 个百分点。用文本输入时，三个模型的准确率与 PDF 输入相差不到 2 个百分点；只有 Claude Opus 4.8 低了 4.9 个百分点（第 5.4 节）。因此从文档中提取的文本包含了分类所需的大部分信息；这是合理的，因为物料清单和图纸中的文字标明了执行器。使用图片输入时，相关页面更容易淹没在供应商资料中，技术图纸也会被误读（5.4 节）。因此，资料以什么方式提供不只是技术细节，而是需要评估的配置的一部分。

The experiment without documentation puts these results into perspective. Using only the designation, the models achieved a mean accuracy of 86.4 %, close to the human annotators’ 89.3 %. For 154 of the 185 assemblies, the designation already indicated an allowed class, and the documentation hardly changed the accuracy. Overall accuracy is therefore insufficient to tell whether a model actually used the documentation. Evidence of this comes from the other 31 assemblies: with the documentation, accuracy rose from 40.6 % to 85.5 % for unspecific designations and from 0 % to 56.3 % for misleading ones. These are the cases in which classification provides information beyond what a search by name can retrieve.

没有资料的实验让这些结果更容易看清。仅提供名称时，模型的平均准确率为 86.4 %，接近人工标注者的 89.3 %。185 个 BG 中有 154 个的名称已经指向允许的类别，资料几乎没有改变准确率。因此只看总体准确率，看不出模型是否用了资料。证据来自另外 31 个 BG：有资料后，名称不具体的从 40.6 % 升到 85.5 %，有误导的从 0 % 升到 56.3 %。也正是在这些情况下，分类才能提供按名称搜索得不到的信息。

The answer to RQ3 is that accuracy benefits most from explicit classification rules in the prompt and from using PDF or text input in place of images. The effect of the rules differed between the configurations, so that prompt, input and model should be evaluated together.

因此 RQ3 可以这样回答：对准确率帮助最大的，是 prompt 中明确的分类规则，以及以 PDF 或文本而不是图片提供资料。规则的作用在不同配置之间有差别，因此 prompt、输入方式和模型应当一起评估。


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

This section compares the results of this thesis with the studies reviewed in Section 2.7. A direct comparison of accuracies is not possible because those studies used different data, classes and tasks. The comparison therefore focuses on the main findings.

本节将本文的结果与第 2.7 节回顾的研究进行比较。由于这些研究使用的数据、类别和任务不同，它们的准确率不能与本文的准确率直接比较。因此，这里重点比较主要发现。

The first finding is about how names contribute to classification. Meltzer et al. (2024) showed that LLMs can use the semantic information in part and assembly names, but also that relying on text alone has limits. The experiment without documentation confirms both observations for industrial assemblies, since designations were often sufficient, but every assembly with a misleading designation was classified incorrectly. While Elhambakhsh et al. (2025) and Grandi and Riquelme (2025) used names as the only input, this thesis also shows how much the technical documentation adds, and for which assemblies. In contrast to Elhambakhsh et al., this study required no fine-tuning; the classification rules were included in the prompt instead.

第一个发现涉及名称的作用。Meltzer et al. (2024) 表明，LLM 能利用零件和装配体名称中的语义信息，但只依赖文本也有局限。没有资料的实验在来自工业实践的 BG 上证实了这两点：名称往往已经足够，但每个名称有误导的 BG 都被分错。Elhambakhsh et al. (2025) 以及 Grandi and Riquelme (2025) 只用名称作为输入，本文则还表明技术文档能带来多少补充，以及对哪些 BG 有用。与 Elhambakhsh et al. (2025) 不同，本文不需要微调，而是把分类规则写在 prompt 中。

The second finding concerns images. Gao et al. (2027) achieved 92.6 % accuracy when classifying individual parts from rendered views, whereas images performed worst among the input representations tested in this thesis. The two results do not contradict each other. Gao et al. used images that depict the geometry of one part. This thesis, by contrast, examines assemblies, which consist of several components and are therefore documented in several sources. As a result, most of the images in this thesis are pages from drawings, bills of materials and supplier documents. The weakness observed here therefore probably lies less in visual input as such than in providing extensive documents as a large number of page images.

第二个发现涉及图片。Gao et al. (2027) 依据渲染视图对单个零件分类，准确率为 92.6 %，而图片输入在本文中是最弱的输入方式。这两个结果并不矛盾。Gao et al. (2027) 使用的图片显示单个零件的几何形状。而本文研究的是装配体，它们由多个部件组成，因此资料来自多个来源。因此，本文使用的图片大多是图纸、物料清单和供应商资料的页面。因此这里观察到的弱点可能不在于视觉输入本身，而在于把大量资料以许多页面图片的形式提供。

The third finding relates to the use of examples in prompts. In the study by Liu et al. (2026), corrected examples of previous errors improved the accuracy of part retrieval by up to 23.4 percentage points. The four worked examples in P4 did not consistently improve the results in this study. They were, however, short textual descriptions, and P4 also contained more detailed rules than P3. It remains unclear, therefore, whether complete examples accompanied by their documentation would work better.

第三个发现涉及 prompt 中的例子。在 Liu et al. (2026) 的研究中，加入纠正后的错误示例使零件检索的准确率最多提高了 23.4 个百分点。在本文中，P4 的四个带答案的例子没有带来一致的改善。不过它们只是简短的文字描述，而且 P4 的规则也比 P3 更详细。因此，带有完整资料的例子是否更有效，仍不清楚。

Finally, the results support the view that several labels can be valid for one item, as has been shown for image datasets (Beyer et al., 2020; Shankar et al., 2020) and discussed for human annotation in general (Plank, 2022). More than one class was admissible for about 15 % of the assemblies. If only a single label had been used for the evaluation, some justified classifications by both humans and LLMs would have been counted as errors. Taken together, these contributions address the gap identified in Section 2.7 by combining documentation available in industrial practice, comparing LLMs and several human annotators under the same rules, and recording the full set of admissible classes for ambiguous assemblies.

最后，结果支持这样的观点：一个对象可以有多个有效标签，这在图像数据集上已有证明（Beyer et al., 2020; Shankar et al., 2020），对人工标注也有一般性的讨论（Plank, 2022）。约 15 % 的 BG 有不止一个允许的类别。如果仅仅用单一标签来评估，那么人和 LLM 的一些有依据的分类都会被算作错误。总的来说，本文由此回应了第 2.7 节指出的研究空缺：结合了工业实践中可用的文档，在相同规则下把 LLM 与多名人工标注者比较，并为有歧义的 BG 记录所有允许的类别，而不是只给一个标签。

（以下为素材）

- 与 2.7 的研究对应：Elhambakhsh et al. (2025)、Meltzer et al. (2024)、Grandi & Riquelme (2025)、Gao et al. (2027)、Liu et al. (2026)。数据和任务不同，准确率不能直接比较，只比较结论方向。
- 本文补上的空白：企业真实资料、多种资料一起使用、与多名人工标注者比较、允许多个标签。

## 6.3 Limitations | 局限（约 1 页）

The dataset, the reference and the experiments all limit the conclusions that can be drawn from the results.

数据集、参考标签和实验都限制了可从结果中得出的结论。

The first limitation concerns the dataset. The 185 assemblies all belong to the field of handling technology and were obtained from a single company. The results can therefore not be transferred directly to other companies, whose assemblies, documents and naming conventions may differ. For most assemblies, the designation itself pointed to the class. Where designations are less informative, the accuracy might be lower. Documentation only partly makes up for less informative designations, as it increased mean accuracy from 40.6 % to 85.5 % for assemblies with an unspecific designation, compared with 97.4 % for those whose designation indicated an allowed class (Section 5.4). The dataset also contains only 27 ambiguous assemblies and between 21 and 28 assemblies per class, so that statements about these subsets are less certain than those about the whole dataset.

第一个局限涉及数据集。185 个 BG 全部来自一家公司和搬运技术领域。因此结果不能直接推广到其他公司，它们的 BG、文档和命名习惯可能不同。大多数 BG 的名称已经指向类别。在名称信息量较小的情况下，准确率可能会更低。资料只能部分弥补这一点：对名称不具体的 BG，资料使平均准确率从 40.6 % 提高到 85.5 %，而名称指向允许类别的 BG 为 97.4 %（第 5.4 节）。数据集中多义 BG 只有 27 个，每个类别有 21 到 28 个 BG，因此关于这些子集的结论不如关于整个数据集的结论可靠。

A second limitation arises from the reference and the classification scheme. The final reference is based on the judgment of a few reviewers, one of whom is the author. Reviewing the labels blindly and independently reduces the influence of individual views without eliminating it. In addition, the reference is only valid within the codebook: it states which classes are admissible according to these rules, not which function an assembly has in general. Changing the counting rules or class boundaries would change the classification of some assemblies.

第二个局限涉及参考标签和分类体系。最终参考基于少数复核者的判断，其中一人是作者本人。盲审和独立判断限制了个人看法的影响，但不能完全排除。此外，参考标签只在这套 Codebook 内有效：它说明按这些规则哪些类别是允许的，而不是一个 BG 普遍意义上具有什么功能。如果采用其他计数规则或类别边界，有些 BG 会归入不同的类别。

The third limitation concerns the experiments. The prompt variants and input representations were compared using a single run for each configuration. Differences of a few assemblies between them should therefore not be overinterpreted. Providers also process these input representations differently, so the file format alone cannot explain their effect (Section 5.4). In addition, all models were used with their default reasoning settings, so that some generated reasoning tokens and others did not (Appendix B). Reasoning could not be turned off for all models, because Gemini 2.5 Pro does not allow this (Google Cloud, 2026). Whether reasoning improves the accuracy was not examined. However, Claude Opus 4.8 achieved 97.3 % in one run without reasoning, close to the result of Gemini 2.5 Pro with reasoning. Reasoning therefore does not appear to be necessary for a high accuracy on this task. The analysis used the models’ justifications as one source for identifying the causes of LLM errors. Such justifications can be plausible without being based on the documents. In the experiment without documentation (Section 5.4), for example, one assembly was described only by its designation “robot”, with no drawings, bills of materials or images. Gemini 2.5 Pro nevertheless stated that the image of an articulated robot confirmed the classification. The model therefore cited evidence that it had fabricated, an example of hallucination (Huang et al., 2025). The author and the supervisor therefore compared the justifications with the documentation when assigning the causes, but these remain an interpretation.

第三个局限涉及实验。比较 prompt 变体和输入方式时，每种配置只运行了一次。因此，不应过度解读它们之间几个 BG 的差别。各提供方对输入方式的处理也不同，所以其影响不能只归因于文件格式（5.4 节）。此外，所有模型都使用默认的推理设置，因此有些模型生成了推理 token，有些没有（附录 B）。无法统一设为不推理，因为 Gemini 2.5 Pro 的推理不能关闭（Google Cloud, 2026）。推理是否能提高准确率，本文没有研究。但 Claude Opus 4.8 在没有推理的单次运行中达到 97.3 %，与开启推理的 Gemini 2.5 Pro 相近。因此，在这项任务上，推理似乎不是达到高准确率的必要条件。LLM 错误的原因部分是从模型的理由中得出的。这样的理由可能看起来合理，却并不依据资料。例如，在不提供资料的实验（第 5.4 节）中，对一个 BG 只给出了名称 “robot”，没有提供任何图纸、物料清单或图片。尽管如此，Gemini 2.5 Pro 仍说关节机器人的图片证实了这一分类。也就是说，模型编造了并不存在的依据，这种现象称为幻觉（hallucination）（Huang et al., 2025）。因此作者和导师在归类原因时把理由与资料作了对照，但所归的原因仍然是一种解释。

Finally, the results apply to the model versions and list prices in effect when the experiments were conducted. As LLMs are updated frequently, newer versions may differ in accuracy, cost and processing time. The numerical results describe the conditions at the time, while the same evaluation approach can be used for future models.

最后，所有结果都基于实验期间的模型版本和标价。LLM 更新频繁，新版本的准确率、成本和处理时间可能不同。因此这些数字描述的是当时的状态，而评估方法可以用于未来的模型。

（以下为素材）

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

The results allow several recommendations for the use of LLM-based classification at BMG.

由这些结果可以为 BMG 使用基于 LLM 的分类提出几点建议。

Among the configurations tested, Gemini 2.5 Flash with PDF input offered the best trade-off between accuracy and cost, with no significant difference in accuracy from Gemini 2.5 Pro at about one fifth of the cost. At the list prices used, classifying 10,000 assemblies would cost about USD 70 with Gemini 2.5 Flash and about USD 310 with Gemini 2.5 Pro. Model costs are therefore unlikely to limit the use of this approach. The effort for exporting and preparing the documents, which was not measured in this thesis, may be more important. Given how quickly models change, each new model should be tested before use on a reference dataset such as the one established in this study.

在所考察的配置中，PDF 输入的 Gemini 2.5 Flash 在准确率和成本之间最为平衡：它的准确率与 Gemini 2.5 Pro 没有显著差异，而成本约为其五分之一。按所用标价，分类 10,000 个 BG 用 Gemini 2.5 Flash 约需 70 美元，用 Gemini 2.5 Pro 约需 310 美元。因此模型成本不太可能是限制因素。导出和准备资料的工作量可能更重要，但本文没有测量。由于模型变化很快，新模型在使用前应当先在参考数据集（例如本文建立的数据集）上测试。

Classification should not be fully automated. Engineers could focus their checks on results most prone to error, including assemblies classified as Combined unit, Linear unit or Multi-axis system, those with unspecific or misleading designations, and those with incomplete or contradictory documentation. Neither a convincing justification nor the same result in repeated runs is a sufficient reason to skip this review. For ambiguous assemblies, storing several classes would allow engineers to find the assembly under any of those classes.

分类不应完全自动化。工程师不必检查所有结果，而可以集中在最容易出错的情况：被分为 Combined unit、Linear unit 或 Multi-axis system 的 BG，名称不具体或有误导的 BG，以及资料不完整或互相矛盾的 BG。理由看起来有说服力，或者重复运行结果相同，都不足以省去复核。为多义 BG 保存多个类别，可以让工程师通过其中任一类别找到该 BG。

Document preparation should also take place before classification. The main assembly drawing and the bill of materials should come first. Supplier catalogues and manuals may contain useful details about components such as actuators, although they are usually less important for determining an assembly’s main function. They should therefore be placed after the main documents and marked as secondary. Using PDF or text input is preferable to supplying the documents as images. Contradictory or missing documents cannot be compensated for by the model; such cases should be reported and corrected in Teamcenter or DFC.

资料也应当在分类之前准备好。主装配图和物料清单应当放在前面。供应商目录和手册可能包含有用的细节，例如关于某个执行器的信息，但对判断 BG 的主功能通常没那么重要。因此，它们应当放在主要资料之后，并标注为次要资料。PDF 或文本输入优于图片。资料矛盾或缺失时，模型无法弥补；这类情况应当报告，并在 Teamcenter 或 DFC 中更正。

Finally, the codebook and the prompt could be refined. Errors in actuator counts were the most frequent cause of misclassification, making the counting rules the most promising area for improvement. The codebook could list the parts that are not counted, such as guide rods, bearings and movements inside a gripper, and the model could be required to list each actuator with its source in the documents before it assigns a class. This would also simplify verification of the classification result. For the gantry test, pictures of guidance on both sides and of cantilever designs would help both engineers and models. This thesis did not test whether these measures would improve accuracy.

最后，Codebook 和 prompt 可以进一步完善。由于执行器数错是最常见的错误原因，计数规则的改进潜力最大。Codebook 可以列出不计入的零件，例如导杆、轴承和夹爪内部的运动；还可以要求模型在给出类别之前，先列出每个执行器及其在资料中的出处。这样结果也更容易检查。对于 Gantry 判断，双侧导向和悬臂结构的图片对工程师和模型都有帮助。这些措施是否能提高准确率，本文没有测试。

（以下为素材）

- 对 BMG 的建议：配置选择（如性价比高的 Gemini 2.5 Flash）；多义 BG 和 Combined unit 仍需人工复核。
- 针对主要错误原因的改进（按数量排序，来自 5.7）：
  - **执行器计数（42 BG）**：在 Codebook 和 Prompt 中列出不计入的零件（导杆、轴承、型材框架、操作面板摆动支架、夹爪内部运动）；要求模型先列出每个执行器及其出处（BOM 中的电机、气缸），再分类。
  - **信息过载（12）**：输入前整理资料，优先主装配图和 BOM，供应商目录和数据表单独标注或不发送；优先 PDF/文本输入。
  - **龙门判断（11）**：用示例区分双侧导向和单侧悬臂；提醒模型不依据零件名称（如 “Portalachse”）判断。
  - **资料不完整（6）**：属于 Teamcenter/DFC 数据质量问题，系统应提示人工检查。
  - 主功能误判（6）不单独写改进。
- 成本与时间：每个 BG 不到 1 美分到几美分，对比人工 31 / 42 秒。
- 职责分工：已写在 3.3 末尾（21.12.），含 [ICED] 引用。
- 理由看起来可信也要核对资料；名称不具体或误导的 BG 优先人工检查。

## 6.5 Bosch Assembly Assistant | 软件（约 2–3 页，含流程图和截图）

Another outcome of the thesis was a software prototype called the Bosch Assembly Assistant. It integrates the scripts developed for the experiments into one application and extends them with interactive functions. The experimental scripts return only a class and a short justification for each assembly, while the assistant also lets engineers ask about classification details, compare responses from several models and classify many assemblies at once without using the command line.

在本文的工作中还开发了一个软件原型，即 Bosch Assembly Assistant。它把为实验开发的脚本整合到一个应用中，并增加了交互功能。脚本对每个 BG 只返回一个类别和简短的理由，而助手还让工程师可以询问分类的细节、对比多个模型的回答，并且不用命令行就能批量分类许多 BG。

### 6.5.1 Workflow and Functions | 使用流程与功能

The assistant is a web application that runs locally on the user's computer. Only the content required for a request is sent to the selected model, through the company’s internal model gateway. The interface is available in German, English and Chinese. The workflow is illustrated in Figure 6.1. First, the user selects a rule file, which in this thesis is the codebook. The user reviews and locks the classes and rules that the assistant extracts from the file. The user then selects the folder of an assembly and the documents to be considered. The assistant reads and summarises the documents section by section, then combines those summaries into a summary for each document and an overview of the assembly. These form the basis for the classification and the model comparison. Users start batch classification in a separate step. As with a single assembly, the user first selects a rule file and locks its classes. The assistant provides an Excel template for entering the identification number, designation and document folder of each assembly to be classified.

该助手是一个在用户电脑本地运行的网页应用。公司内部的模型网关仅向所选模型发送该请求所需的内容。界面有德语、英语和中文。图 6.1 展示了使用流程。首先，用户选择一个规则文件，在本文中就是 Codebook。助手从中提取类别和规则，由用户核对并锁定。然后用户选择一个 BG 的文件夹和要考虑的文档。助手把文档分成若干部分来读取，为每一部分作摘要，再合并成每个文档的摘要和整个 BG 的概览。它们是分类和模型对比的基础。批量分类则单独启动。与单个 BG 的分类一样，用户先选择规则文件并锁定其中的类别。对于需要分类的 BG，助手提供一个 Excel 模板，用户在其中填写它们的编号、名称和资料文件夹。

![Figure 6.1](figures/fig_6_1_assistant_workflow.png)

*Figure 6.1: Workflow of the Bosch Assembly Assistant*

For single-assembly classification, the model is given the locked rules, the summaries and relevant document excerpts. It returns one class, one to three decisive reasons with their sources, the main uncertainty and a recommendation on what to check (Figure 6.2). The user can then ask follow-up questions about the assembly, and the model answers them using the rules and documents. Examples are why a certain actuator was not counted or which document mentions it.

对单个 BG 分类时，模型得到锁定的规则、摘要和文档中的相关摘录。它返回一个类别、一到三条带出处的决定性理由、主要的不确定点以及建议检查的内容（图 6.2）。之后，用户可以就这个 BG 继续向模型提问，模型依据规则和文档回答。例如某个执行器为什么没有计入，或者哪份文档提到了它。

（图 6.2 是用户的软件截图，只在 Word 中）

*Figure 6.2: Result of a classification in the Bosch Assembly Assistant (class names as in the German codebook)*

To compare models, the same question can be sent to two to four models, which receive the same rules and documents. The answers are displayed together to make differences easy to see. This can help to identify assemblies that require closer examination.

要对比模型，可以把同一个问题发送给两到四个模型，它们得到相同的规则和文档。它们的回答一起显示，差异因此一目了然。这有助于找出需要更仔细检查的 BG。

The assistant also supports classification of multiple assemblies in a single batch with PDF, image or text input. The results can then be evaluated against reference labels defined by the user, with one or more admissible classes per assembly. At any time, users can edit the reference labels in the assistant and save the changes as a new version of the reference. The assistant calculates the metrics used in this thesis, including confidence intervals and confusion matrices.

此外，可以用 PDF、图片或文本输入批量分类许多 BG。结果随后可以对照用户设定的参考标签进行评估，每个 BG 可以有一个或多个允许的类别。用户可以随时在助手中修改这些参考标签，并保存为新的参考版本。助手会计算本文使用的指标，包括置信区间和混淆矩阵。

### 6.5.2 Relation to the Experimental Results | 与实验结果的关系

Several features of the assistant address difficulties that were observed in the experiments. For single-assembly classification, the assistant sends only part of a long document to reduce the risk of information overload. For PDF files of more than 20 pages, the assistant selects pages, for example the first pages, pages with part numbers from the bill of materials and pages containing terms from the classification rules. Since a convincing justification may have no basis in the documents (Section 6.3), the assistant requires a source for each reason and checks that the cited passages were actually sent to the model. It cannot check, however, whether a passage supports the reason. The user must make that assessment.

助手的若干功能针对实验中观察到的困难。对单个 BG 分类时，助手仅发送长文档的部分内容，以降低信息过载的风险。对超过 20 页的 PDF 文件，助手会选取页面，例如开头几页、含有物料清单中零件号的页面，以及包含分类规则中术语的页面。由于看似合理的理由可能并不依据资料（6.3 节），每条理由都必须标明出处，程序会检查所引用的内容是否确实提供给了模型。但它无法检查该内容是否支持这条理由，这仍然是用户的任务。

The assistant also shows where the classification may be ambiguous. For a single assembly, the assistant can name an alternative class in addition to the selected one and point out what could change the decision. The results table for a batch can include other possible classes. The result is therefore presented as a proposal to be reviewed, in line with the recommendation for targeted human review (Section 6.4). The program also allows both the rules and the model to be changed. The codebook can be replaced by a revised version, and new models can be compared on the same reference using the batch function.

歧义也会显示出来。对单个 BG 分类时，除所选类别外，助手还可以给出一个备选类别，并指出哪些因素可能改变判断。批量分类时，结果表中可以列出其他可能的类别。因此结果是作为有待复核的建议呈现的，这与有针对性的人工复核的建议一致（6.4 节）。用户可以更换规则和模型。Codebook 可以换成修订版，新模型也可以用批量功能在同一参考上比较。

### 6.5.3 Current Status and Limitations | 现状与局限

The assistant is a working prototype. The accuracy of the interactive classification remains untested. The values from Chapter 5 cannot be transferred to it, because it works with summaries and selected excerpts instead of the complete documents and uses a different prompt. No user study has assessed the prototype’s usability. In addition, the documents have to be exported from Teamcenter or DFC beforehand, as there is no direct connection to these systems. Before the assistant is adopted in practice, its accuracy should be tested on the reference dataset and engineers should evaluate how well it supports their work.

该助手是一个可运行的原型。交互式分类的准确率没有评估过。第 5 章的数值不能直接套用，因为它使用的是摘要和选取的摘录，而不是完整文档，prompt 也不同。它的易用性也没有经过用户研究。此外，由于没有与 Teamcenter 或 DFC 直接连接，文档必须事先从这些系统导出。在实际使用之前，应当在参考数据集上测试它的准确率，并由工程师评估它是否对工作有帮助。

（以下为素材。图 6.1 流程图由我画，图 6.2 为用户提供的界面截图。）

- 目的：把分类方法做成工程师可以直接使用的工具；开头写明论文结果不来自该软件（实验用脚本运行）。
- 使用流程：选 BG → 读取资料 → 按 Codebook 分类 → 类别和理由 → 追问。一张流程图 + 一张界面截图。
- 设计与实验结果的联系：只写软件中已实现的内容，逐条对照第 5 章的发现。
- 批量分类与评估功能：一段。
- 局限：原型，没有系统评估或用户测试。
- 放附录：架构、功能列表、更多截图、使用步骤。开发中使用 AI 写入 AI 声明。

## 6.6 Conclusion and Outlook | 结论与展望

This thesis investigated whether LLMs can use technical documentation to classify handling assemblies by their main function and compared their classification accuracy with that of human annotators. For this purpose, a codebook with seven classes was developed, 199 assemblies from industrial practice were annotated in workshops and reviewed, and six LLMs were evaluated on 185 of them. Using the codebook, about 85 % of the assemblies could be assigned to one class, and the others were evaluated against multiple allowed labels. Over ten runs, the best configuration, Gemini 2.5 Pro with PDF input, reached a mean accuracy of 97.2 %, compared with 89.3 % for the human annotators. The largest contributions to accuracy came from explicit classification rules in the prompt and the use of PDF or text input.

本文研究了 LLM 能否依据技术资料按主功能对搬运 BG 进行分类，并比较了模型与人工标注者的分类准确率。为此建立了含七个类别的 Codebook，在研讨会中标注并复核了来自工业实践的 199 个 BG，并在其中 185 个上评估了六个 LLM。Codebook 使约 85 % 的 BG 可以归入唯一类别，其余 BG 用多个允许的标签评估。十次运行中，最好的配置，即 PDF 输入的 Gemini 2.5 Pro，平均准确率达到 97.2 %，人工标注者为 89.3 %。对准确率贡献最大的是 prompt 中明确的分类规则以及 PDF 或文本输入。

Overall, the results show that LLMs can classify assemblies by their function reliably enough to support engineers. This makes LLM-based classification a promising way to improve the retrieval of existing assemblies. It does not replace the judgment of engineers. It enables low-cost pre-classification of many assemblies, so engineers can focus on the difficult cases. How much the documentation contributes depends on the designation: it is most valuable where the designation is unspecific or misleading, and thus where a search by name fails.

总体而言，结果表明 LLM 按功能对 BG 分类足够可靠，可以辅助工程师。因此，基于 LLM 的分类有望让现有 BG 更容易找到。它不能取代工程师的判断。它的好处在于能以低成本对大量 BG 作预分类，让工程师集中处理困难的情况。资料的贡献有多大取决于名称：在名称不具体或有误导、因而按名称搜索会失败的地方，资料最有价值。

Several issues still need to be investigated. First, the approach should be tested with more assemblies, particularly ambiguous ones and those with unspecific designations, and with data from other companies and fields. Second, the classification could follow a two-step process in which the model extracts the actuators and their sources in a structured format, and the decision table is then used to determine the class. Errors in counting would thus become directly visible. This approach should be paired with more precise rules for Combined unit and a more precise gantry test.

仍有几个问题留给今后的研究。第一，应当用更多 BG 检验该方法，特别是多义的和名称不具体的 BG，以及来自其他公司和领域的数据。第二，可以把分类分成两步：模型先以结构化形式提取执行器及其出处，再由决策表得出类别。这样计数错误会直接显现出来。同时应当为 Combined unit 和 Gantry 判断制定更精确的规则。

Third, complete examples could be added to the prompt, consisting of the documents of an assembly, its correct class and a short justification. The 14 assemblies used to develop the prompts would make suitable examples because they are excluded from the evaluation. Because such examples increase the size of the request, they could initially be limited to classes that are easily confused, such as Combined unit, Linear unit and Multi-axis system.

第三，可以在 prompt 中加入完整的例子，包括一个 BG 的资料、正确类别和简短理由。用于 prompt 开发的 14 个 BG 适合作为例子，因为它们不在评估集中。由于这样的例子会增大请求，起初可以只限于容易混淆的类别，例如 Combined unit、Linear unit 和 Multi-axis system。

A final question is whether classification helps engineers reuse assemblies in practice. This would require linking the classes to the existing search and measuring whether engineers find suitable assemblies faster and reuse them more often. The thesis lays the groundwork for this through a codebook with clear rules, a reviewed reference dataset and evidence that LLMs can apply the rules reliably. Existing assemblies could thus be found not only by their number or designation, but also by their function.

最后，应当研究这种分类在实践中是否真的促进复用。这需要把类别接入现有搜索，并测量工程师是否更快找到合适的 BG、是否更常复用它们。本文为此提供了基础：一套规则明确的 codebook、一个经过复核的参考数据集，以及 LLM 能够可靠应用这些规则的证据。这样，已有的 BG 将不仅能按编号或名称，还能按功能找到。

（以下为素材）

- 全文总结：一段。
- 展望（接 6.2 的局限）：更多数据和企业；先抽取结构化信息再分类；细化 Combined unit 和龙门规则；接入复用流程；方法用于新模型。
- 展望：真正的 few-shot prompt（23.12. 定）：把已分类的完整 BG（文档 + 正确类别 + 简短理由）作为示例加入 prompt，可用 14 个开发用 BG，它们不在评估集中。P4 只有文字描述的边界情况，且相比 P3 没有稳定提高。限制：token 数和请求大小随示例数增加，因此先用文本或 PDF、每次 2–3 个易混淆类别（Combined unit、Multi-axis system、Linear unit）。
  - 可引用依据：Liu et al. (2026)，在 prompt 中加入已纠正的错误示例，准确率最多提高 23.4 个百分点（GPT-4o，零件检索任务，不能直接比较）。

## 待确认

- [x] 与现有研究的对比：单列 6.2（25.12. 建议，待用户确认）
- [ ] 标题结构确认后：图 1.1、1.4 节、5.9 末句同步
- [x] 名称基线：结果放 5.4，第 6 章只讨论
- [x] 人工出错原因：已写入 5.7
