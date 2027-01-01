# 5 Experimental Evaluation（新版草稿，R3 / 185 BG / BCa）

状态：第 5 章重写的工作稿（替代旧的 chapter_5.md）；结构见 `Gliederung_Kapitel5_R3.md`。
格式：英文正文后附中文。章首和 5.1 已于 17.12.2026 定稿（待你通读）；5.2–5.6、5.8 为草稿（5.8 成本数字 18.12. 已填）；5.7 待数据。
定稿后整体搬进 Word（第 5 章重写幅度大，不逐句做修订标记，改为在评论里说明）。

The LLM-based classification is evaluated in this chapter against the final reference, which was established after the experiments based on the first reference from Chapter 4 (Section 5.2). After the experimental design, the reference labels, metrics and statistical methods are described. The chapter then compares the prompt variants and the input representations, examines the variability across repeated runs, compares the LLMs with the human annotators and with each other, and analyses the errors. It concludes by comparing the cost and processing time with those of the human classification.

本章以最终参考为基准评估基于 LLM 的分类；最终参考在实验之后、以第 4 章的第一版参考为基础确定（5.2 节）。先介绍实验设计，再说明参考标签、指标和统计方法。随后比较各 prompt 变体和输入方式，考察重复运行之间的波动，将 LLM 与人工标注者以及 LLM 之间相互比较，并分析错误。最后将成本和处理时间与人工分类进行比较。

---

## 5.1 Experimental Design | 实验设计

### ① 数据集与排除的 14 个 BG

The experiments are based on the 199 assemblies of the dataset. Fourteen assemblies from the first batch (Section 4.2), two per class, were used to develop the prompts: they served for a preliminary experiment on the output format and for refining the wording of the prompt variants P1–P4 (Section 5.3). Because the prompts were adapted to them, they were excluded from the evaluation, which therefore covers 185 assemblies. All results refer to the final reference described in Section 5.2.

实验基于数据集中的 199 个 BG。第一批（4.2 节）中每类取 2 个、共 14 个 BG 用于开发 prompt：既做了输出格式的预实验，也用来调整 prompt 变体 P1–P4（5.3 节）的措辞。由于 prompt 是针对它们调整的，这 14 个 BG 不参与评估，因此评估共涉及 185 个 BG。所有结果均以 5.2 节所述的最终参考为准。

### ② 输出格式

In the preliminary experiment, Gemini 2.5 Pro classified the 14 assemblies in four output formats, which required either only the primary class or additional information such as alternative classes and an assessment of ambiguity. On these 14 assemblies, the format requiring only the primary class achieved results at least as good as those of the other formats. It corresponds to the codebook rule of assigning one class to each assembly and allows predictions to be evaluated directly against the allowed label sets, so all experiments adopted this format. Alternative classes could optionally be given in case of ambiguity; they were rarely used and, like the confidence value requested in the prompts, are not considered in the evaluation. In addition to the predicted class, each response contained a justification of the decision, which typically named the documents and information it was based on.

预实验中，Gemini 2.5 Pro 按四种输出格式对这 14 个 BG 分类：有的只要求主类别，有的还要求备选类别和歧义判断等附加信息。在这 14 个 BG 上，只要求主类别的格式效果至少不比其他格式差。它符合 Codebook“每个 BG 给一个类别”的规则，也能直接与允许标签集比较，因此所有实验都采用这种格式。有歧义时可以选填备选类别，但很少使用；它和 prompt 中要求给出的置信度一样，不纳入评估。除预测类别外，每个回答还包含判断理由，其中通常写明所依据的资料和信息。

### ③ 模型、配置与运行次数

Six models from four providers were used: Claude Haiku 4.5 and Claude Opus 4.8 (Anthropic), Gemini 2.5 Flash and Gemini 2.5 Pro (Google), GPT-5.5 (OpenAI) and DeepSeek-V4-Flash (DeepSeek) (access and model versions in Appendix B). Each model classified all 185 assemblies once with each of the four prompt variants, using its native input representation (PDF for the Gemini and Claude models, images for GPT-5.5 and text for DeepSeek-V4-Flash), and once with prompt P3 in each input representation it supports (overview in Table B.2). To assess the variability of the outputs, one configuration per model was run ten times: prompt P3, which contains the same codebook rules as given to the human annotators, with the native input representation of the model (for GPT-5.5, images, as its PDF files had to be converted into page images beforehand; Section 5.4). Claude Opus 4.8 was run only once per configuration because of its cost. The comparisons were first carried out on the 115 assemblies of the first batch and later extended to all 185 assemblies; all reported values refer to the 185 assemblies.

共使用了四家公司的六个模型：Claude Haiku 4.5 和 Claude Opus 4.8（Anthropic）、Gemini 2.5 Flash 和 Gemini 2.5 Pro（Google）、GPT-5.5（OpenAI）以及 DeepSeek-V4-Flash（DeepSeek）（访问方式和模型版本见附录 B）。每个模型都用其原生输入方式（Gemini 和 Claude 用 PDF、GPT-5.5 用图片、DeepSeek-V4-Flash 用文本），以四个 prompt 变体各对全部 185 个 BG 分类一次；并用 prompt P3 在它支持的每种输入方式下各运行一次（概览见表 B.2）。为评估输出的波动，每个模型选一个配置运行十次：prompt P3（包含与人工标注者相同的 Codebook 规则）加该模型的原生输入方式（GPT-5.5 为图片，因为它的 PDF 文件必须事先转成页面图片，见 5.4 节）。Claude Opus 4.8 因成本较高，每个配置只运行一次。这些比较最初在第一批的 115 个 BG 上进行，后来扩展到全部 185 个；文中所有数值均基于 185 个 BG。

### ④ 技术设置

A separate request was submitted for each assembly, with no information carried over from earlier requests. The temperature was set to 0 for all models that support this parameter; Claude Opus 4.8 and GPT-5.5 only allow their default temperature. As the codebook rules define a correct class for each assembly, the aim is to obtain the most probable output and to limit variation between outputs, while a temperature of 0 also supports reproducibility. Even so, identical requests can produce different outputs (Atil et al., 2024). Requests that returned an empty output were identified after each run and repeated individually, so that a valid output containing one of the seven class names was available for every assembly. All documents of an assembly were sent in a single request. For assemblies with extensive documentation, the request size limits of the platforms required the documents to be shortened; the same procedure was used for the PDF and the image representation, so that both were based on the same pages as far as possible: multi-page documents were truncated, which mainly affected long supplier catalogues and manuals, and the pages actually sent were logged (details in Appendix B). Images were limited to 2,048 pixels on the longer side. For each assembly, the text extracted from all its documents was combined into a single plain-text (.txt) file. The resulting file was small enough to be submitted in full in every case. The token usage of each request was recorded for the cost analysis.

每个 BG 单独提交一个请求，不带入之前请求的任何信息。所有支持该参数的模型温度都设为 0；Claude Opus 4.8 和 GPT-5.5 只允许默认温度。由于 Codebook 规则为每个 BG 规定了正确类别，目标是得到最可能的输出、减少输出之间的差异，温度 0 也有助于结果复现。尽管如此，相同的请求仍可能得到不同的输出（Atil et al., 2024）。每次运行后找出返回空输出的请求并单独重发，因此每个 BG 都有一个包含七个类名之一的有效输出。一个 BG 的所有文档在一个请求中发送。文档较多的 BG 受平台请求大小限制，需要截短文档；PDF 和图片输入采用相同的做法，使两者尽可能基于相同的页面：截短多页文档（主要涉及较长的供应商目录和手册），实际发送的页面均有记录（详见附录 B）。图片的长边限制在 2,048 像素以内。对于每个装配体，将从其所有文档中提取出的文本合并为一个纯文本（.txt）文件。生成的文件大小均在请求限制以内，因此每个文件都能完整提交。每个请求的 token 用量都记录下来，用于成本分析。

### 与 Word 旧版（r25）相比的修改

章首
- 删去“先报告 prompt 和输入方式的选择（selection）”“最终配置的稳定性”“各歧义 regime 下的表现”，改为平行比较的顺序：prompt 与输入方式比较 → 重复运行的波动 → 与人工及 LLM 之间的比较 → 错误分析 → 成本与时间。
- 参考标签改为“第 4 章建立、实验后最终确定”。

5.1
- 标题 Setup and Configurations → Experimental Design。
- ①：14 个 BG 的用途改为“开发 prompt：输出格式预实验 + 调整 P1–P4 措辞”（原文只说预实验）；删去 primary set / supplementary set 的定义（第 5 章不再按两批分开报告）；保留“结果以 5.2 的最终参考标签为准”。
- ②：输出格式段基本保留；“exactly one class”改为“one class”；把“回答还包含所用资料和理由”移到这一段。
- ③：删去“各阶段依次进行、在主集上选择、主集结果可能偏乐观、用补充集检验”整段（Cawley & Talbot, 2010 的引用随之不再使用，可从参考文献删去）；改为说明每个模型做了哪些配置、哪个配置跑十次及原因、Opus 只跑一次；补一句“比较最初在 115 个上做，后扩展到 185 个”。
- 表 5.1：旧表“实验阶段”（115 / 70 / 阶段顺序）删除；新的配置概览表放附录（17.12. 定，符合 Jonas 评论 77），正文写“overview in Appendix B”。第 5 章后面的表号依次前移。
- ④：截短说明合并为一句，PDF 与图片同一做法，并说明原因（内容相同、只差格式）；新增“文本都能完整发送”；新增“相同请求仍可能输出不同（Atil et al., 2024）”（原在旧 5.1 第二段）；“图片输入的截短”不再放在 5.4。
- Jonas 评论：98（14 个 BG 的用途）、99（现在 185 个 BG 都是十次运行）、77（旧表移除）可据此回复。

---

## 5.2 Reference Labels, Metrics and Statistical Analysis | 参考标签、指标与统计方法

### ① 实验后的参考标签复核

The reference labels used in this chapter result from several revisions. After the workshop, the initial labels were reviewed against the codebook, which yielded a first reference and the ambiguity regimes (Section 4.4). After the LLM experiments, the author checked the assemblies whose LLM predictions fell outside the allowed labels, because some of these predictions pointed to classifications that had not been considered in the workshop, and extended or corrected some of their labels; as this check was not blind to the source of the labels, it could have benefited the LLMs and led to an overestimation of their performance. The final reference was therefore established in a separate blind review of all labels assigned by humans or LLMs, in which the earlier labels only determined the primary label (Figure 5.1). Establishing the reference only after the classification also avoids using the workshop results directly as the reference, in which case the human judgments would serve both as the benchmark and as the object of evaluation. All results in this chapter refer to this final reference.

*[Figure 5.1: Establishment of the final reference (based on Fastabend et al., 2027)]*（图 5.1：最终参考的建立。27.12. 重画：人工在左、LLM 在右，盲审和最终参考在中间；早期版本只在正文中说明。文件 `thesis/figures/fig_5_1_reference_development.png`。）

<img src="figures/fig_5_1_reference_development.png" alt="Figure 5.1" width="720">

The final review, which is also reported in Fastabend et al. (2027), covered every combination of an assembly and a label assigned to it by a participant or an LLM configuration, and this review alone decided whether a label was admissible. Two reviewers judged each combination independently as admissible or inadmissible, based on whether the label can be justified by applying the codebook rules to the documentation of the assembly. They did not know whether a label had been assigned by humans, by LLMs or by both. If both reviewers agreed, their judgment applied; otherwise, a third reviewer decided. Of the 382 combinations of assembly and label, the two reviewers agreed in 97.6 %, corresponding to a Krippendorff's α of 0.952 (95 % interval [0.917; 0.983]); the nine disagreeing cases were resolved by the third reviewer. In total, 213 combinations were rated admissible and 169 inadmissible; each combination was counted only once, regardless of how often the label had been assigned. The admissible labels form the allowed label set of an assembly. The previous primary label was retained if it remained admissible; otherwise, the first admissible label became the primary label. As a prediction counts as correct if it is contained in the allowed label set, the choice of the primary label does not affect the accuracy. Assemblies with only one admissible label are unambiguous, assemblies with several admissible labels are ambiguous.

本章使用的参考标签经过了几次修订。Workshop 之后，初始标签按 Codebook 复核，得到第一版参考和歧义区间（4.4 节）。LLM 实验之后，作者检查了 LLM 预测落在允许标签以外的 BG，因为其中一些预测指出了 workshop 中没有考虑到的分类，并扩充或更正了其中部分标签；由于这次检查时知道标签的来源（非盲审），可能对 LLM 有利，从而高估其表现。因此最终参考由一次独立的盲审确定：复核人工和 LLM 给出的所有标签，旧标签只用来决定主标签（图 5.1）。在分类完成之后才建立参考，也避免了直接把研讨会结果当作参考；否则人工判断既是评判标准，又是被评价的对象。本章所有结果都基于这一最终参考。

最终复核（Fastabend et al. (2027) 中也有报告）涵盖每个“BG-标签”组合，即某个 BG 与参与者或 LLM 配置给它的某个标签；标签是否允许，只由这次复核决定。两名复核者独立判断每个组合是“允许”还是“不允许”，标准是：把 Codebook 规则套用到该 BG 的文档上，这个标签能否成立。复核者不知道某个标签是人工、LLM 还是两者都给出的。两人一致即采用；不一致时由第三名复核者决定。在 382 个“BG-标签”组合中，两名复核者在 97.6 % 的情况下一致，对应 Krippendorff's α 为 0.952（95 % 区间 [0.917; 0.983]）；9 个不一致的情况由第三名复核者裁定。共有 213 个组合被判为允许，169 个为不允许；每个组合只算一次，不管该标签被给过多少次。允许的标签构成该 BG 的允许标签集。原主标签若仍被允许则保留，否则取第一个允许的标签作为主标签。由于预测只要在允许标签集中就算正确，主标签的选择不影响准确率。只有一个允许标签的 BG 为单义，有多个允许标签的为多义。

### ② 最终分布

According to the final reference, 105 of the 185 assemblies fall into regime E1, 53 into E2 and 27 into M. In the following, regimes E1 and E2 are combined as unambiguous assemblies (158), since each has exactly one allowed label, and regime M forms the ambiguous assemblies (27). Table 5.1 shows their distribution across the classes. Combined unit is among the allowed labels of 17 of the 27 ambiguous assemblies; the most frequent combinations are Combined unit with Linear unit and Combined unit with Robot (five assemblies each), followed by Gripper with None of the classes (four assemblies); all combinations are listed in Table E.1.

按最终参考标签，185 个 BG 中 105 个属于 E1，53 个属于 E2，27 个属于 M。下文把 E1 和 E2 合称为单义 BG（158 个），因为它们都只有一个允许标签；M 即多义 BG（27 个）。表 5.1 给出它们在各类别中的分布。27 个多义 BG 中，有 17 个的允许标签包含 Combined unit；最常见的组合是 Combined unit 与 Linear unit、Combined unit 与 Robot（各 5 个），其次是 Gripper 与 None of the classes（4 个）；所有组合列在表 E.1。

Table 5.1: Evaluated assemblies by class and ambiguity (final reference, primary label)

| Class | E1 | E2 | Unambiguous | Ambiguous (M) | Total |
| --- | ---: | ---: | ---: | ---: | ---: |
| Gripper | 13 | 11 | 24 | 4 | 28 |
| Linear unit | 17 | 7 | 24 | 3 | 27 |
| Rotary unit | 13 | 6 | 19 | 7 | 26 |
| Robot | 23 | 0 | 23 | 5 | 28 |
| Multi-axis system (Gantry) | 12 | 4 | 16 | 5 | 21 |
| Combined unit | 4 | 21 | 25 | 3 | 28 |
| None of the classes | 23 | 4 | 27 | 0 | 27 |
| Total | 105 | 53 | 158 | 27 | 185 |

表 5.1：按类别和歧义情况划分的评估 BG（最终参考标签，按主标签计）

### ③ 指标

The main metric is the allowed-label-set accuracy, hereafter accuracy (Section 2.6): a prediction counts as correct if it is contained in the allowed label set of the assembly. It is reported for all assemblies and separately for the unambiguous and the ambiguous assemblies. For the configurations with ten runs, the accuracy is calculated per run and averaged over the runs; the standard deviation across the runs describes their variability. For the unambiguous assemblies, which have a single allowed label, macro-averaged precision, recall and F1 are reported in addition. If a configuration never predicts a class, the precision of this class is undefined (Section 2.6), and the class is excluded from the macro precision. The human annotators are evaluated with the same metric: for each assembly, the share of admissible judgments is calculated, and these shares are averaged over the assemblies. Each assembly thus has the same weight, regardless of how many participants classified it. The resulting accuracy indicates how likely it is that a randomly selected judgment of a randomly selected assembly is correct. For the macro-averaged metrics, the judgments are weighted accordingly: if an assembly was classified by five participants, for example, each of these judgments counts as one fifth. As a reference point, a classifier that chooses one of the seven classes at random reaches an expected accuracy of 16.4 % on all assemblies, 14.3 % on the unambiguous and 29.1 % on the ambiguous assemblies (Appendix C). As most ambiguous assemblies have two allowed labels, the chance level on this subset is about twice as high, so accuracies on unambiguous and ambiguous assemblies are not directly comparable.

主要指标是允许标签集准确率，下文简称准确率（2.6 节）：预测类别在该 BG 的允许标签集中即算正确。分别报告全部 BG、单义 BG 和多义 BG 上的值。对运行十次的配置，每次运行单独计算准确率再取平均；运行之间的标准差反映波动。对只有一个允许标签的单义 BG，另外报告宏平均的 precision、recall 和 F1。如果某个配置从未给出某个类别，该类别的 precision 无定义（2.6 节），因此不计入宏 precision。人工标注者用同一指标评估：对每个 BG 计算允许判断所占比例，再对所有 BG 取平均。因此每个 BG 的权重相同，不管有多少人对它分类。得到的准确率表示：随机选一个 BG，再随机选对它的一个判断，这个判断正确的可能性有多大。宏平均指标也相应加权：例如一个 BG 由五个人分类，每个判断就算五分之一。作为参照，从七个类别中随机选一个的分类器，期望准确率在全部 BG 上为 16.4 %，在单义 BG 上为 14.3 %，在多义 BG 上为 29.1 %（附录 C）。由于大多数多义 BG 有两个允许标签，这一子集上的随机水平约高出一倍，因此单义和多义 BG 上的准确率不能直接比较。

（回应 Jonas 评论 103：随机分类的基线；计算见附录 C。）

### ④ 统计方法

The results are based on a selection of 185 handling assemblies; with a different selection, the accuracies would be somewhat different. To show this uncertainty, 95 % bootstrap confidence intervals are reported for all accuracies, including those of single runs (Efron & Tibshirani, 1993). The bootstrap imitates such different selections by repeatedly drawing assemblies at random from the dataset. For this purpose, 2,000 resamples were formed. In each of them, 115 and 70 assemblies were drawn with replacement from the first and the second batch, respectively, and combined into a new set of 185 assemblies, for which the accuracy was calculated. The assemblies were drawn as a whole: whenever an assembly was drawn, all its LLM predictions and human judgments were included, because results for the same assembly are not independent of each other. All configurations and the human annotators were thus evaluated on the same resamples. From the 2,000 accuracies, BCa intervals were calculated, which correct for a skewed distribution (Section 2.6). For the macro-averaged metrics, no intervals are reported, because precision or recall can be undefined in a resample if a class is never predicted or not drawn.

结果基于选出的 185 个搬运 BG；换一批 BG，准确率会有些不同。为了体现这种不确定性，对所有准确率（包括单次运行的）报告 95 % bootstrap 置信区间（Efron & Tibshirani, 1993）。Bootstrap 从数据集中反复随机抽取 BG，以此模拟“换一批 BG”的情况。为此进行了 2,000 次重抽样。每次从第一批和第二批中分别有放回地抽取 115 个和 70 个 BG，合成一组新的 185 个 BG，并计算其准确率。BG 是作为整体抽取的：只要抽中一个 BG，它的所有 LLM 预测和人工判断都会计入，因为同一个 BG 的结果并不相互独立。因此所有配置和人工标注者都在同一组重抽样上评估。根据这 2,000 个准确率计算 BCa 区间，它会修正偏斜的分布（2.6 节）。宏平均指标不报告区间，因为如果某次重抽样中某个类别从未被预测或没有被抽到，precision 或 recall 就可能无定义。

Differences between two configurations, or between a configuration and the human annotators, were calculated in each resample on the same assemblies, and a BCa interval was formed for the differences (Koehn, 2004; Berg-Kirkpatrick et al., 2012). Before correction for multiple comparisons, a difference is considered significant if its 95 % interval does not contain zero. A p-value was also derived from the BCa interval of each difference (Hall, 1992, Section 3.12; Thulin, 2024, Sections 7.4.3 and 14.2); it shows how clear the result is and is below 0.05 when the 95 % interval excludes zero (Section 2.6). The p-values are two-sided, that is, they test for a difference in either direction, because it was not known in advance which of the two would be more accurate. To account for multiple comparisons, the p-values were adjusted with the Holm procedure (Holm, 1979) separately for each group of comparisons, that is, for the five comparisons with the human annotators and for the ten pairwise comparisons between the LLM configurations, each within all, unambiguous and ambiguous assemblies (Bender & Lange, 2001). Only differences with an adjusted p-value below 0.05 are reported as significant after correction.

两个配置之间、或某个配置与人工标注者之间的差异，在每次重抽样中于同一批 BG 上计算，并对差值构造 BCa 区间（Koehn, 2004；Berg-Kirkpatrick et al., 2012）。在多重比较校正之前，差值的 95 % 区间不包含 0 即视为显著。此外，由每个差值的 BCa 区间得出一个 p 值（Hall, 1992, Section 3.12；Thulin, 2024, Sections 7.4.3 and 14.2）；它表明结果有多明确，当 95 % 区间不包含 0 时，p 值小于 0.05（2.6 节）。p 值是双侧的，也就是检验两个方向上的差异，因为事先并不知道哪一方更准确。为处理多重比较，p 值按比较组分别用 Holm 方法校正（Holm, 1979）：与人工标注者的五次比较、LLM 配置两两之间的十次比较，各自在全部、单义和多义 BG 中分组校正（Bender & Lange, 2001）。只有校正后 p 值小于 0.05 的差异，才报告为校正后显著。

### 与 Word 旧版（r25）相比的修改

- 标题：Ground Truth Revision and Evaluation Metrics → Reference Labels, Metrics and Statistical Analysis。
- ① 复核：旧文是作者一人复核“有配置预测出允许集之外类别的 BG”，并列出具体改动（两个主标签改动、7 个 BG 移入 M、3 个 M 改了允许集、199 个 BG 上 E1 117 / E2 47 / M 35）。新文改为 R3 的复核：所有“BG-标签”组合、两人独立盲审、第三人裁定，附一致性（382 组合、97.6 %、α 0.952、9 个分歧、213 / 169）；作者初步核对（R2）一句带过；补充主标签和单义 / 多义的确定规则。旧文中逐条列出的改动删去。
- ② 分布：数字换成 R3、185 个 BG：E1 105 / E2 53 / M 27；E1 和 E2 合称单义（158），M 为多义（27）。表格从“主集 / 补充集 × E1/E2/M”改为“类别 × E1 / E2 / 单义 / 多义”，表号由 5.2 变为 5.1。新增多义 BG 中 Combined unit 和常见组合的说明。
- ③ 指标：删去式 5.1–5.3（Allowed Accuracy、Allowed Precision/Recall、Strict Macro-F1）及“只报 strict F1”的说明，公式移到 2.6（评论 82）。不再区分 Allowed / Strict：准确率分全部 / 单义 / 多义；宏指标只在单义 BG 上算。新增人工按 BG 平均的准确率（评论 100）、十次运行的平均与标准差、随机基线 16.4 %（评论 103）。
- ④ 统计：百分位区间 → BCa；新增按两批分层抽样、所有配置和人工共用同一组抽样（评论 95）、jackknife 的简化；宏指标不做 bootstrap（评论 83 的除零问题由此不存在）。差异检验：旧文为四个指标各 6 对比较的 paired bootstrap p 值 + Holm；新文为 BCa 差值区间 + 由 BCa 反推的 p 值 + Holm，按“比较类型 × 全部/单义/多义”分组（评论 85、96）。Miller (2024) 不再引用（若想保留，可放在 bootstrap 那句）。
- 已回应 / 可回复的 Jonas 评论：82、83、85、95、100、103；94（strict F1）、102（185 只报 Accuracy）随新指标消失。

## 5.3 Prompt Variants | Prompt 变体比较

### ① 四个变体

Because prompt design can substantially affect LLM performance (Sclar et al., 2024), the amount of codebook information in the prompt was varied to examine what the models need to classify the assemblies. Four prompt variants were defined (Appendix D). P1 to P3 are all based on the codebook and contain an increasing amount of its information: P1 gives only the class names, P2 adds the class definitions, and P3 also adds the actuator counting rules, the decision table with the gantry test and five borderline cases. Apart from this, P1 to P3 are identical, including the output format. P4 is a reworded version of P3 with more detailed rules and four worked examples. These examples follow the idea of few-shot prompting (Section 2.4), but are short textual descriptions rather than complete assemblies with their documentation. Each model was run once per variant with its native input representation.

由于 prompt 设计会明显影响 LLM 的表现（Sclar et al., 2024），本研究改变 prompt 中 Codebook 信息的多少，考察模型分类这些 BG 需要哪些信息。共定义了四个 prompt 变体（附录 D）。P1 到 P3 都以 Codebook 为基础，包含的信息逐步增多：P1 只有类别名称，P2 加入类别定义，P3 再加入执行器计数规则、带 Gantry 判断的决策表和五个边界案例。除此之外，P1 到 P3 完全相同，包括输出格式。P4 是 P3 的改写版，规则更详细，并加了四个带答案的例子。这些例子借鉴了 few-shot prompting 的思路（2.4 节），但只是简短的文字描述，而不是带完整文档的 BG。每个模型用其原生输入方式，每个变体运行一次。

### ② 结果

Table 5.2 shows the accuracy of the six models. For the four models with PDF input, the largest change occurred when P3 added the decision logic: compared with P2, accuracy increased by 4.3 to 8.1 percentage points, corresponding to 8 to 15 assemblies. For GPT-5.5 with image input and DeepSeek-V4-Flash with text input, P3 did not lead to such an increase (+0.5 and −2.2 percentage points). Adding the class definitions in P2 did not yield a consistent improvement over P1: accuracy increased for Claude Haiku 4.5 and DeepSeek-V4-Flash, remained almost unchanged for the two Gemini models and GPT-5.5, and decreased for Claude Opus 4.8. P4 made little difference: compared with P3, the number of correctly classified assemblies changed by at most two per model, with increases for some models and decreases for others.

表 5.2 给出六个模型的准确率。对四个用 PDF 输入的模型，变化最大的是 P3 加入决策逻辑时：与 P2 相比，准确率提高 4.3 到 8.1 个百分点，相当于多分对 8 到 15 个 BG。对用图片输入的 GPT-5.5 和用文本输入的 DeepSeek-V4-Flash，P3 没有带来这样的提升（+0.5 和 −2.2 个百分点）。P2 加入类别定义相对 P1 没有一致的改善：Claude Haiku 4.5 和 DeepSeek-V4-Flash 提高，两个 Gemini 模型和 GPT-5.5 基本不变，Claude Opus 4.8 下降。P4 带来的差别很小：与 P3 相比，每个模型正确分类的 BG 数最多变化两个，有的增加，有的减少。

**Table 5.2: Accuracy (%) by prompt variant (native input, single run, 185 assemblies, 95 % BCa intervals in brackets)**

| Model | Input | P1 | P2 | P3 | P4 |
| --- | --- | --- | --- | --- | --- |
| Claude Haiku 4.5 | PDF | 80.0 [73.5; 85.4] | 83.8 [77.8; 88.6] | 91.9 [87.4; 95.1] | 92.4 [88.1; 95.7] |
| Claude Opus 4.8 | PDF | 94.6 [90.8; 97.3] | 92.4 [88.1; 95.7] | 97.3 [94.1; 98.9] | 96.2 [92.4; 98.4] |
| Gemini 2.5 Flash | PDF | 90.8 [85.9; 94.1] | 90.8 [85.9; 94.6] | 95.1 [91.4; 97.8] | 95.1 [91.4; 97.4] |
| Gemini 2.5 Pro | PDF | 91.9 [87.3; 95.1] | 91.4 [86.5; 95.1] | 96.8 [93.5; 98.9] | 97.8 [94.6; 99.5] |
| GPT-5.5 | Image | 93.0 [89.2; 96.2] | 92.4 [88.1; 95.7] | 93.0 [88.6; 96.2] | 91.9 [87.6; 95.1] |
| DeepSeek-V4-Flash | Text | 91.9 [87.6; 95.1] | 93.0 [88.6; 96.2] | 90.8 [85.9; 94.1] | 90.3 [85.4; 94.1] |
| Mean | | 90.4 | 90.6 | 94.1 | 94.0 |

### ③ 结论与 P3 的使用

The mean accuracy across the six models was almost the same for P3 and P4 and 3.3 to 3.8 percentage points higher than for P1 and P2. Differences of one or two assemblies are within the range by which repeated runs of the same configuration vary (Section 5.5). As P4 did not improve the results consistently, P3 was used for the input comparison and the repeated runs. The results suggest that, at least with PDF input, the decision logic of the codebook contributes more to the models' ability to apply the classification rules than the class definitions or worked examples.

六个模型的平均准确率在 P3 和 P4 上几乎相同，比 P1 和 P2 高 3.3 到 3.8 个百分点。一两个 BG 的差别在同一配置重复运行的波动范围之内（5.5 节）。由于 P4 没有带来一致的改善，输入方式比较和重复运行都使用 P3。结果表明，至少在 PDF 输入下，Codebook 的决策逻辑比类别定义或个别示例更能帮助模型应用分类规则。

### 与 Word 旧版（r25）相比的修改

- 标题 Prompt Design → Prompt Variants（本节是比较，不是设计过程；和 5.4 标题对应）。
- ①：基本保留；“to identify what the models need” → “to examine …”；新增最后一句“每个模型用原生输入、每个变体一次”。
- ②：四个模型、PDF、115 BG → 六个模型、原生输入、185 BG。数字全部更新：P3 相对 P2 原为 +3.7–8.8，现在四个 PDF 模型 +4.3–8.1（8–15 个 BG）。**新发现：** GPT-5.5（图片）和 DeepSeek（文本）在 P3 上没有提升（+0.6 / −2.2）。新增宏 F1（单义）一句，对应 5.2 的指标定义。P2 相对 P1 的描述按新数字改（DeepSeek 提高、GPT 不变）。
- 表 5.3 → 表 5.2；加输入方式一列和 BCa 区间；平均值 89.0/89.0/94.5/94.3 → 90.4/90.6/94.2/94.0。
- ③：“P4 未被采用，后续实验都用 P3”改为“输入方式比较和重复运行用 P3”（新结构不是逐步选择）；新增“一两个 BG 的差别在重复运行波动范围内”（Pro SD 0.66、Flash SD 1.52 个百分点，一个 BG = 0.54 个百分点）；结论加限定“至少在 PDF 输入下”。
- 注意：这里的 prompt 差异只有单次运行、没有做差值区间检验，所以正文只描述，不说“显著”。

---

## 5.4 Input Representations | 输入方式比较

### ① 三种输入方式

The input representation specifies the form in which an assembly's documentation is provided to the model. Three representations were compared, each based on the same documents in a different file format. The PDF representation contains all PDF files of an assembly, that is, drawings, bills of materials and supplier documents such as data sheets and catalogues. The CAD and DFC screenshots, which are available as image files, were converted into one PDF file for this purpose. For the image representation, the opposite applies: the pages of the PDF files were converted into images, while the screenshots were used directly. For the text representation, the text was extracted from the same files and combined into one text file per assembly. The text embedded in the PDF files was read directly; for PDF pages without such text and for the screenshots, the open-source OCR engine Tesseract was used (Smith, 2007). Details of the conversion are given in Appendix B. Prompt P3 was used with one run per model and supported representation; the results with the native representation are those in the P3 column of Table 5.2. GPT-5.5 was accessed via Azure OpenAI, which processes submitted PDF files on the server side in a way that cannot be configured by the user; the PDF pages were therefore converted into images beforehand, so that GPT-5.5 was run with image and text input. DeepSeek-V4-Flash was run only with text input, because the version used does not accept images or PDF files.

输入方式指 BG 的文档以什么形式提供给模型。比较了三种方式，基于同样的文档，只是文件格式不同。PDF 方式包含一个 BG 的全部 PDF 文件，即图纸、物料清单以及数据表和产品目录等供应商资料。CAD 和 DFC 截图本来是图片文件，为此转换成一个 PDF 文件。图片方式则相反：把 PDF 文件的页面转成图片，截图则直接使用。文本方式从同样的文件中提取文本，每个 BG 合成一个文本文件。PDF 文件中内嵌的文字直接读取；没有内嵌文字的 PDF 页面和截图则用开源 OCR 引擎 Tesseract 识别（Smith, 2007）。转换细节见附录 B。使用 prompt P3，每个模型在它支持的每种方式下运行一次；原生输入方式的结果就是表 5.2 中 P3 那一列。GPT-5.5 通过 Azure OpenAI 调用，提交的 PDF 会在服务器端以用户无法配置的方式处理，因此事先把 PDF 页面转成图片，GPT-5.5 只有图片和文本两种输入。DeepSeek-V4-Flash 只用文本输入，因为所用版本不接受图片或 PDF 文件。

### ② 结果

Table 5.3 shows that image input yielded the lowest accuracy for all four models run with all three representations, between 7.6 and 10.8 percentage points below PDF input, corresponding to 14 to 20 assemblies. For three of these models, text and PDF input differed by less than 2 percentage points, while for Claude Opus 4.8 text input was 4.9 percentage points (9 assemblies) lower. Averaged over the four models, PDF and text input reached 95.3 % and 94.5 %, image input 86.2 %. Among all models, GPT-5.5 achieved the highest accuracy with image input, and its accuracy rose further with text input.

表 5.3 显示，对三种方式都运行过的四个模型，图片输入的准确率都最低，比 PDF 输入低 7.6 到 10.8 个百分点，相当于 14 到 20 个 BG。其中三个模型的文本和 PDF 输入相差不到 2 个百分点，而 Claude Opus 4.8 的文本输入低 4.9 个百分点（9 个 BG）。四个模型平均下来，PDF 和文本输入分别为 95.3 % 和 94.5 %，图片输入为 86.2 %。在所有模型中，GPT-5.5 的图片输入准确率最高，改用文本输入后还会进一步提高。

**Table 5.3: Accuracy (%) by input representation (P3, single run, 185 assemblies, 95 % BCa intervals in brackets)**

| Model | PDF | Image | Text |
| --- | --- | --- | --- |
| Claude Haiku 4.5 | 91.9 [87.4; 95.1] | 84.3 [78.9; 88.6] | 91.4 [86.5; 94.6] |
| Claude Opus 4.8 | 97.3 [94.1; 98.9] | 88.6 [83.5; 92.4] | 92.4 [87.6; 95.7] |
| Gemini 2.5 Flash | 95.1 [91.4; 97.8] | 84.3 [78.9; 89.2] | 96.8 [93.5; 98.9] |
| Gemini 2.5 Pro | 96.8 [93.5; 98.9] | 87.6 [82.2; 91.5] | 97.3 [94.6; 98.9] |
| GPT-5.5 | – | 93.0 [88.6; 96.2] | 96.8 [93.0; 98.4] |
| DeepSeek-V4-Flash | – | – | 90.8 [85.9; 94.1] |
| Mean (four models with all representations) | 95.3 | 86.2 | 94.5 |

Two aspects limit this comparison. First, the representations differ not only in their file format but also in how the providers process them: for the Claude models, the interface automatically extracts the machine-readable text of each PDF page and passes it to the model together with the page image (Section 2.3). With image input, the text is available only as pixels and has to be recognized by the model itself, which can be error-prone for small print in drawings and data sheets, particularly as the images were limited to 2,048 pixels on the longer side (Section 5.1). The lower accuracy with image input may therefore partly result from this difference rather than from the image format itself. Second, large PDF documents and image sets were shortened to meet the request limits, whereas the text was always sent in full (Section 5.1). The differences between the representations therefore reflect the combination of file format, processing by the provider and the amount of content sent, and cannot be attributed to the file format alone.

这一比较有两点局限。第一，几种方式不仅文件格式不同，各提供方的处理方式也不同：对 Claude 模型，接口会自动从每个 PDF 页面提取机器可读的文字，并与页面图片一起交给模型（2.3 节）。图片输入时，文字只以像素形式存在，必须由模型自己识别；图纸和数据表上的小字容易识别出错，尤其是图片的长边被限制在 2,048 像素（5.1 节）。因此，图片输入的准确率较低，可能部分源于这一差别，而不是图片格式本身。第二，大的 PDF 文档和图片组为满足请求大小限制被截短，而文本总是完整发送（5.1 节）。因此，各方式之间的差异反映的是文件格式、提供方的处理和发送内容多少的共同作用，不能只归因于文件格式。

（18.12. 新增，回应 Jonas 视角审阅第 4 点。Claude 的 PDF 处理由 Anthropic 端自动完成，脚本只截页、仍以 PDF 发送（已确认）。Gemini 文档未说明是否使用文字层，所以只写 Claude。可选：统计被截短的 BG 数量补进第二点。）

### ③ 图片输入的错误

Of the 214 incorrect classifications in the input comparison, 115 occurred with image input, 104 of them on the first 115 assemblies. The justifications of these classifications suggest two likely causes that were not observed with the other representations. First, each document page was supplied as a separate image, allowing extensive supplier documentation to dominate the input. For four robots whose documentation included the multi-page catalogue or manual of a mounted quick-change system, these pages shifted the focus of the models to the quick-change system. As a result, the models appeared to consider primarily this passive interface instead of the robot and assigned None of the classes or Rotary unit, while the same assemblies were classified correctly with PDF and text input. Second, technical drawings were misread: for two rotary units, a vertical belt drive and a vertically drawn servo motor were interpreted as lifting axes, which led to the class Combined unit. A further example is discussed in Section 5.7.

输入方式比较中共有 214 个错误分类，其中 115 个出现在图片输入下，其中 104 个在前 115 个 BG 上。这些分类的理由显示出两个可能的原因，在其他输入方式下没有观察到。第一，每页文档都作为一张单独的图片提供，篇幅大的供应商文档可能在输入中占主导。有四个机器人的文档包含所装快换系统的多页目录或手册，这些页面把模型的注意力引向了快换系统。结果模型似乎主要依据这个被动接口而不是机器人来判断，给出了 None of the classes 或 Rotary unit，而同样的 BG 在 PDF 和文本输入下都分对了。第二，技术图纸被误读：在两个旋转单元中，竖直的皮带传动和竖直画出的伺服电机被理解成升降轴，于是被判为 Combined unit。5.7 节还讨论了另一个例子。

### ④ 只给名称（25.12. 新增，回应 Jonas 旧第 23 页批注）

To examine how much the models gain from the documentation, each model also classified all assemblies once with P3 based only on their German and English designations, without any documentation. On average across the six models, accuracy was 86.4 % without and 94.1 % with the documentation (native input, Table 5.2; results per model in Table E.2). How much the documentation helped depended on the designation. The assemblies were therefore divided into three groups according to whether their designation indicates an allowed class, is unspecific or is misleading (Table E.3). For 154 assemblies, the designation already indicated an allowed class, for example "gripper" for a gripper. Here, accuracy was almost the same without (97.7 %) and with the documentation (97.4 %). For 23 assemblies, the designation was unspecific, such as "axis system" or "handling". Accuracy was only 40.6 % without the documentation but 85.5 % with it. For the remaining eight assemblies, the designation pointed to a class that was not allowed. Without the documentation, all six models misclassified each of them; with it, 56.3 % of the classifications were correct. One example is a linear unit with the designation "Sensor". These figures should be interpreted with caution: the grouping was made only after the results were known, and there are only 23 assemblies with an unspecific and eight with a misleading designation. Nevertheless, they indicate that the documentation is needed above all in these two cases.

为了考察资料给模型带来多少帮助，每个模型还用 P3 对所有 BG 各分类了一次，只给德文和英文名称，不给任何资料。六个模型平均，没有资料时准确率为 86.4 %，有资料时为 94.1 %（原生输入，表 5.2；各模型结果见表 E.2）。资料有多大帮助取决于名称。因此按名称把 BG 分成三组：名称指向允许的类别、名称不具体、名称有误导（表 E.3）。154 个 BG 的名称已经指向允许的类别，例如夹爪就叫 “gripper”；这时没有资料（97.7 %）和有资料（97.4 %）的准确率几乎一样。23 个 BG 的名称不具体，例如 “axis system” 或 “handling”；没有资料时准确率只有 40.6 %，有资料时为 85.5 %。其余 8 个 BG 的名称指向不允许的类别；没有资料时六个模型全部分错，有资料时 56.3 % 的分类正确。例如有一个直线单元，名称却是 “Sensor”。这些数字应谨慎解读：分组是在已知结果之后才做的，而且名称不具体的 BG 只有 23 个，名称误导的只有 8 个。尽管如此，它们表明，资料主要在这两种情况下才需要。

### 与 Word 旧版（r25）相比的修改

- 标题 Input Representation → Input Representations。
- ①：PDF 方式“包括转成 PDF 的 CAD 截图”保留（评论 8）；图片截短那句删去（已在 5.1 ④，PDF 和图片同一做法）；“四个模型”→“每个模型在支持的方式下各一次”；删去“PDF 配置与 prompt 比较分开运行，所以结果与表 5.3 略有不同”，改为“原生输入的结果就是表 5.2 的 P3 列”（185 BG 上两边数字完全相同；已确认是同一次运行）；新增 GPT 和 DeepSeek 用了哪些输入。
- ②：“图片比 PDF 低 9–14 个百分点”→ 7.6–10.8（14–20 个 BG）；“文本对三个模型略高”→“三个模型相差不到 2 个百分点、Opus 低 4.9”；平均 94.8/82.6/94.6 → 95.3/86.2/94.5（只算三种方式都有的四个模型）；新增 GPT-5.5 一句。
- 表 5.4 → 表 5.3；加 GPT、DeepSeek 两行和 BCa 区间。
- ③：129 个错误 / 80 个图片 → 214 / 115；“points to” 已是 “suggests … likely causes”（评论 37）；末尾加指向 5.7 的一句（0804GE7738）。
- 图片错误的分布（17.12. 确认）：GPT 图片输入在后 70 个 BG 上全对；按 115/185 两张表反推，115 个图片错误中 104 个在前 115 个 BG（Pro 21、Flash 26、Haiku 26、Opus 18、GPT 13），后 70 个只有 11 个（Pro 2、Flash 3、Haiku 3、Opus 3）。正文加了“104 个在前 115 个 BG 上”。快换系统和皮带传动这两个原因来自前 115 个 BG 上四个模型的推理；GPT 的 13 个图片错误没逐条看过，如有时间可抽查。
- GPT 没有 PDF 输入（17.12. 核对脚本）：`llm_connector_with_prompt_caching.py` 用 Azure OpenAI Chat Completions（api-version 2024-08-01-preview），只发 image_url；PDF 由脚本自己用 PyMuPDF 转成页面图片，不是 Azure 转的。正文 ① 已补一句。可在附录 B 也注明。
- P3 与原生输入是同一次运行（17.12. 在 Excel“Quellen”页确认：两行 Quelle 文件名相同）。
---

## 5.5 Repeated Runs | 重复运行

### ① 十次运行配置的结果

The results in Sections 5.3 and 5.4 are based on single runs. However, LLMs can produce different outputs for the same request (Section 5.1), so a single result may be better or worse by chance. To obtain more reliable values and to determine how much the results vary, one configuration of each model was run ten times, except for Claude Opus 4.8 because of its high cost. Each of these configurations combines prompt P3 with the native input representation of the model. Table 5.4 shows their results averaged over the ten runs. The value after ± is the standard deviation across the runs, which shows how much the accuracy varies when the same assemblies are classified again. The macro-averaged metrics cover only the unambiguous assemblies, as these have exactly one allowed label (Section 5.2). Figure 5.2 shows the accuracies with their 95 % BCa intervals. The table and the figure also contain the results of the human annotators, so that all values can be seen together; this section deals only with the LLM configurations, while the comparison with the human annotators follows in Section 5.6. Gemini 2.5 Pro reached the highest accuracy on all assemblies at 97.2 %, followed by Gemini 2.5 Flash at 95.7 %, GPT-5.5 at 92.6 %, DeepSeek-V4-Flash at 91.2 % and Claude Haiku 4.5 at 89.1 %. On the unambiguous assemblies, the ranking of the five configurations was the same, both for the accuracy and for the macro-averaged precision, recall and F1. On the ambiguous assemblies, the two Gemini models classified almost all assemblies correctly, whereas the other three configurations reached between 82.2 and 88.9 %. However, these values are less certain than those for the unambiguous assemblies, because they are based on only 27 assemblies. This can be seen from the wide confidence intervals in Figure 5.2, for example 63.8 to 93.6 % for Claude Haiku 4.5.

5.3 节和 5.4 节的结果都基于单次运行。然而，对同一请求，LLM 可能给出不同的输出（5.1 节），因此单次结果可能碰巧偏好或偏差。为了得到更可靠的数值，并了解结果的波动有多大，除成本昂贵的 Claude Opus 4.8 外，每个模型都有一个配置运行了十次。这些配置都由 prompt P3 和模型的原生输入方式组成。表 5.4 给出十次运行的平均结果。± 后面的数是运行之间的标准差，表示同一批 BG 重新分类时准确率会波动多少。宏平均指标只针对单义 BG，因为它们恰好只有一个允许的标签（5.2 节）。图 5.2 给出这些准确率及其 95 % BCa 区间。表和图中也包含人工标注者的结果，以便一起查看所有数值；本节只讨论 LLM 配置，与人工标注者的比较在 5.6 节进行。全部 BG 上 Gemini 2.5 Pro 准确率最高，为 97.2 %，其次是 Gemini 2.5 Flash 95.7 %、GPT-5.5 92.6 %、DeepSeek-V4-Flash 91.2 % 和 Claude Haiku 4.5 89.1 %。在单义 BG 上，无论看准确率还是宏平均 precision、recall 和 F1，五个配置的排名都相同。多义 BG 上两个 Gemini 模型几乎全部分对，其他三个配置在 82.2 % 到 88.9 % 之间。不过，这些数值不如单义 BG 的可靠，因为只基于 27 个 BG。从图 5.2 中很宽的置信区间可以看出这一点，例如 Claude Haiku 4.5 为 63.8 到 93.6 %。

Claude Opus 4.8, which was run only once, reached an accuracy of 97.3 % in this single run with the same prompt and input representation (Section 5.3), close to the ten-run mean of Gemini 2.5 Pro. Because each configuration combines a specific model with a specific input representation, differences between the configurations cannot be attributed to the model or the input alone. GPT-5.5 is an example of this: it was run ten times with image input and reached 92.6 %, the third-highest accuracy of the five configurations. In a single run with text input, however, its accuracy was 96.8 %, compared with 93.0 % in the single run with image input (Table 5.3). With text input, GPT-5.5 might therefore have achieved a higher accuracy in the repeated runs as well. Whether the differences are statistically significant is examined in Section 5.6, together with the comparison with the human annotators.

只运行一次的 Claude Opus 4.8 在相同 prompt 和输入方式下，这次单次运行的准确率为 97.3 %（5.3 节），与 Gemini 2.5 Pro 的十次平均值接近。由于每个配置都是某个模型和某种输入方式的组合，配置之间的差异不能只归因于模型或输入方式。GPT-5.5 就是一个例子：它用图片输入运行了十次，准确率为 92.6 %，在五个配置中排第三。但在单次运行中，它用文本输入的准确率是 96.8 %，用图片输入是 93.0 %（表 5.3）。因此，如果用文本输入，GPT-5.5 在重复运行中的准确率可能也会更高。差异是否显著在 5.6 节检验。

**Table 5.4: Accuracy and macro-averaged metrics of the configurations with ten runs and of the human annotators (%)**

| Configuration | All (n = 185) | Unambiguous (n = 158) | Ambiguous (n = 27) | Macro-P | Macro-R | Macro-F1 |
| --- | --- | --- | --- | --- | --- | --- |
| Human annotators | 89.3 | 88.5 | 94.0 | 88.6 | 89.1 | 88.5 |
| Claude Haiku 4.5 (PDF) | 89.1 ± 0.5 | 90.3 ± 0.4 | 82.2 ± 1.6 | 90.3 | 91.2 | 90.5 |
| Gemini 2.5 Flash (PDF) | 95.7 ± 1.5 | 95.3 ± 1.8 | 98.5 ± 1.9 | 95.1 | 95.6 | 95.1 |
| Gemini 2.5 Pro (PDF) | 97.2 ± 0.7 | 96.8 ± 0.7 | 99.3 ± 1.6 | 96.9 | 96.7 | 96.7 |
| GPT-5.5 (Image) | 92.6 ± 0.6 | 93.7 ± 0.5 | 86.7 ± 1.9 | 94.0 | 93.3 | 93.5 |
| DeepSeek-V4-Flash (Text) | 91.2 ± 0.5 | 91.6 ± 0.6 | 88.9 ± 0.0 | 91.6 | 91.3 | 91.1 |

Note: ± standard deviation across the ten runs. Macro-P, Macro-R, Macro-F1: macro-averaged precision, recall and F1.
（22.12. 表 5.4：加回 Macro-P / Macro-R，新增人工一行（回应 Jonas v0.1 第 21、23 页的批注）；“Varying / Always wrong”移到附录 E。人工的 P/R/F1 由 `Konfusionsmatrizen_R3_185.md` 的人工矩阵（两位小数）计算；Macro-R = 89.1，25.12. 已用 Excel 完整小数核对。）

*[Figure 5.2: Accuracy of the five configurations and of the human annotators with 95 % BCa intervals]*（图 5.2：五个配置和人工标注者的准确率及 95 % BCa 区间。顺序同表 5.4，26.12. 去掉灰带。文件 `thesis/figures/fig_5_2_accuracy_ci.png`。放在 5.6 ① 之后也可以。）

<img src="figures/fig_5_2_accuracy_ci.png" alt="Figure 5.2" width="720">

### ② 运行之间的波动

The variation between runs was small. For four of the five configurations, the standard deviation of the accuracy on all assemblies was between 0.5 and 0.7 percentage points (Table 5.4), corresponding to about one assembly; for the fifth, Gemini 2.5 Flash, it was 1.5 percentage points, or about three assemblies. Although GPT-5.5 was run with its default temperature, its variation was similar to that of the configurations run at a temperature of 0. In all cases, the standard deviation was considerably smaller than the width of the confidence intervals (4.0 to 8.7 percentage points), which reflects the uncertainty due to the selection of the assemblies.

运行之间的波动很小。五个配置中有四个在全部 BG 上准确率的标准差在 0.5 到 0.7 个百分点之间（表 5.4），约相当于一个 BG；第五个 Gemini 2.5 Flash 为 1.5 个百分点，约三个 BG。GPT-5.5 虽然用默认温度运行，其波动与温度为 0 的配置相近。所有情况下标准差都明显小于置信区间的宽度（4.0 到 8.7 个百分点），后者反映的是选取哪些 BG 带来的不确定性。

A stable accuracy does not mean that every assembly was classified identically in each run. Of the 185 assemblies, between 6 (Claude Haiku 4.5) and 36 (Gemini 2.5 Flash) were assigned to more than one class over the ten runs (Table E.4). For Gemini 2.5 Pro and GPT-5.5, about half of them were ambiguous, and for all configurations, most of them had Combined unit as the primary or an allowed label or as one of the predictions. Not every change led to an error, as the predictions for some ambiguous assemblies alternated between allowed labels. The configurations also differed in how their errors arose: Claude Haiku 4.5, DeepSeek-V4-Flash and GPT-5.5 misclassified 16, 13 and 10 assemblies in all ten runs, whereas the two Gemini models did so for only one assembly each, and their other errors occurred only in some of the runs. For the former three configurations, most errors therefore appear to be systematic and would probably not be corrected by repeating a run.

准确率稳定，并不意味着每个 BG 每次都被分到同一类。185 个 BG 中，有 6 个（Claude Haiku 4.5）到 36 个（Gemini 2.5 Flash）在十次运行中被分到不止一个类别（表 E.4）。Gemini 2.5 Pro 和 GPT-5.5 的这些 BG 约一半是多义的；所有配置中，大多数这类 BG 以 Combined unit 为主标签、允许标签或预测之一。预测变化不一定导致错误，因为有些多义 BG 的预测只是在允许标签之间切换。各配置出错的方式也不同：Claude Haiku 4.5、DeepSeek-V4-Flash 和 GPT-5.5 分别有 16、13 和 10 个 BG 在十次运行中全错，而两个 Gemini 模型各只有一个，它们的其他错误只出现在部分运行中。因此对前三个配置来说，大多数错误看来是系统性的，重复运行很可能也无法纠正。

### 与 Word 旧版（r25）相比的修改

- 标题 Final Configurations and Stability → Repeated Runs（不再“选出最终配置”）。
- 删去四个最终配置的选择理由（Haiku 代替 Opus、Pro 代替 Flash 等）；GPT 用图片的原因已移到 5.4 ①；“配置是模型 + 输入的组合，差异不能只归因于一方”这句保留。
- 四个配置、115 BG → 五个配置（新增 Gemini 2.5 Flash）、185 BG（评论 93、99 由此解决）；Opus 单次结果作为参照一句。
- 删去 strict 指标那段（Allowed − Strict 差距、Strict Macro-F1 排序）：新指标体系不再有 strict。
- 删去两两 bootstrap 检验那段（6.4 / 6.7 个百分点、p = 0.042 / 0.084）：移到 5.6，用新的 Holm 结果重写；评论 96 在 5.6 回答。
- 表 5.5 → 表 5.4：行列对调（配置为行）；指标改为全部 / 单义 / 多义准确率（均值 ± SD + BCa）和单义 BG 上的宏 P/R/F1；“预测有变化的 BG”一行待新数字。
- 稳定性段：数字更新；新增 GPT 默认温度一句。单次运行与十次平均的比较不写（18.12. 决定；若 Jonas 问 Haiku 91.9 对 89.1，见下方核对记录）。
- 删去“结果基于用于选择的主集，5.6 合并补充集”的过渡段，以及旧 5.6 的 E1/E2/M 表和补充集验证段（现在十次运行覆盖全部 185 个 BG）。
- stabilitaet_bg.py 结果（18.12.）：wechselnd / davon mehrdeutig / davon KE / teilweise korrekt / alle falsch — Pro 16/7/12/10/1，Flash 36/13/22/24/1，Haiku 6/2/5/5/16，GPT 11/6/8/6/10，DeepSeek 7/0/4/7/13。旧表“Assemblies with varying prediction / of which in regime M”改为两列 Varying / Always wrong；“全错”是新加的，说明 Haiku、DeepSeek、GPT 的错误多为系统性。
- Haiku 单次 91.9 % 对十次平均 89.1 %（18.12. 核对）：vergleich_einzel_10runs.py 显示 9 个 BG 结果相反（单次对、十次错 7 个：0804BN2123、0804JL5526、0804JR9924、0804JX6656、0804LK3617、0804MB2849、TC:AS00215660；反过来 2 个：0804GA4441、0804LH9239），这些 BG 在十次运行中几乎完全一致；输入 token 数相近，原因无法确定。正文不提（只作备查）。

---

## 5.6 Comparison with the Human Annotators and between the Models | 与人工标注者及模型之间的比较

### ① 人工标注者的准确率

The 1,146 judgments of the workshop participants on the 185 assemblies were evaluated against the same final reference as the LLMs. As the final reference was established without knowing whether a label had been assigned by humans or by LLMs (Section 5.2), both are evaluated against the same reference without favouring either source. As Table 5.4 and Figure 5.2 show, the human annotators reached an accuracy of 89.3 % [86.4; 91.7] on all assemblies, 88.5 % [85.3; 91.2] on the unambiguous and 94.0 % [84.5; 98.2] on the ambiguous assemblies. On the unambiguous assemblies, the macro-averaged F1 of the human classifications was 88.5 %, whereas the classifications of the five LLM configurations reached 90.5 to 96.7 % (Table 5.4). As in Section 5.5, the comparisons below cover the five configurations with ten runs; for each assembly, the share of correct runs of a configuration is compared with the share of admissible human judgments.

研讨会参与者对 185 个 BG 共给出 1,146 个判断，用与 LLM 相同的最终参考评估。由于确定最终参考时不知道某个标签来自人工还是 LLM（5.2 节），两者是按同一参考评估的，不偏向任何一方。如表 5.4 和图 5.2 所示，人工标注者在全部 BG 上的准确率为 89.3 % [86.4; 91.7]，单义 BG 上为 88.5 % [85.3; 91.2]，多义 BG 上为 94.0 % [84.5; 98.2]。单义 BG 上，人工分类结果的宏平均 F1 为 88.5 %，五个 LLM 配置的分类结果为 90.5 到 96.7 %（表 5.4）。与 5.5 节一样，下面的比较涵盖五个运行十次的配置；对每个 BG，用某配置正确运行的比例与人工允许判断的比例相比较。

### ② LLM 与人工的差异

Table 5.5 shows the differences between the configurations and the human annotators; a positive value means that the configuration was more accurate. A difference is called significant if it is unlikely to result only from the selection of the assemblies (Section 2.6). Differences that are significant after the Holm correction (Section 5.2) are marked with an asterisk (*) in the table. Gemini 2.5 Pro achieved a significantly higher accuracy than the human annotators on all assemblies (+7.8 percentage points) as well as on the unambiguous (+8.3) and the ambiguous assemblies (+5.2), and Gemini 2.5 Flash on all (+6.4) and the unambiguous assemblies (+6.7). Claude Haiku 4.5, GPT-5.5 and DeepSeek-V4-Flash did not differ significantly from the human annotators on all assemblies. On the unambiguous assemblies, GPT-5.5 was 5.1 percentage points above the human annotators; although the interval does not include zero, this difference was no longer significant after the correction. On the ambiguous assemblies, these three configurations were below the human annotators by 5.1 to 11.8 percentage points; only the difference for Claude Haiku 4.5 was significant after the correction. How large this difference actually is remains uncertain, however: as there are only 27 ambiguous assemblies, its interval ranges from 2.3 to 29.6 percentage points below the human annotators.

表 5.5 给出各配置与人工标注者的差异；正值表示该配置更准确。如果一个差异不太可能只是由选取的 BG 造成的，就称为显著（2.6 节）。Holm 校正（5.2 节）后仍然显著的差异，在表中用星号（*）标出。Gemini 2.5 Pro 在全部 BG（+7.8 个百分点）、单义 BG（+8.3）和多义 BG（+5.2）上的准确率都显著高于人工；Gemini 2.5 Flash 在全部 BG（+6.4）和单义 BG（+6.7）上显著更高。Claude Haiku 4.5、GPT-5.5 和 DeepSeek-V4-Flash 在全部 BG 上与人工没有显著差异。单义 BG 上 GPT-5.5 比人工高 5.1 个百分点；虽然区间不包含 0，但校正后不再显著。多义 BG 上这三个配置比人工低 5.1 到 11.8 个百分点，校正后只有 Claude Haiku 4.5 的差异显著。不过，这个差异实际有多大并不确定：由于多义 BG 只有 27 个，它的区间从比人工低 2.3 个百分点一直到低 29.6 个百分点。

**Table 5.5: Difference in accuracy between the configurations and the human annotators (percentage points, 185 assemblies)**

| Configuration | All | Unambiguous | Ambiguous |
| --- | --- | --- | --- |
| Human annotators (accuracy, %) | 89.3 [86.4; 91.7] | 88.5 [85.3; 91.2] | 94.0 [84.5; 98.2] |
| Claude Haiku 4.5 (PDF) − human | −0.2 [−4.9; +3.9] | +1.8 [−3.4; +6.1] | −11.8 [−29.6; −2.3] * |
| Gemini 2.5 Flash (PDF) − human | +6.4 [+3.8; +9.2] * | +6.7 [+3.7; +9.9] * | +4.5 [−0.2; +13.6] |
| Gemini 2.5 Pro (PDF) − human | +7.8 [+5.2; +10.9] * | +8.3 [+5.3; +12.1] * | +5.2 [+1.8; +13.9] * |
| GPT-5.5 (Image) − human | +3.3 [−0.7; +7.0] | +5.1 [+0.8; +9.3] | −7.4 [−20.7; +0.0] |
| DeepSeek-V4-Flash (Text) − human | +1.8 [−2.6; +5.6] | +3.0 [−1.9; +7.1] | −5.1 [−18.7; +0.8] |

Note: 95 % BCa intervals in brackets. * adjusted p < 0.05 (Holm correction within each column); p-values in Table E.5.

### ③ 模型之间的差异

In addition, the five configurations were compared with each other. This results in ten pairs, each compared on all, the unambiguous and the ambiguous assemblies, and thus in 30 comparisons. For reasons of space, they are listed in Table E.6; only the main results are described here. On all assemblies, the two Gemini models achieved a significantly higher accuracy than Claude Haiku 4.5 and DeepSeek-V4-Flash after the correction, by 4.5 to 8.1 percentage points. The difference between Gemini 2.5 Pro and Gemini 2.5 Flash (1.5 percentage points) was not significant, and neither were the differences among Claude Haiku 4.5, GPT-5.5 and DeepSeek-V4-Flash. Gemini 2.5 Pro was 4.5 percentage points above GPT-5.5; this difference was significant before but not after the correction. On the unambiguous and on the ambiguous assemblies, only the difference between Gemini 2.5 Pro and Claude Haiku 4.5 remained significant after the correction.

此外，还比较了五个配置彼此之间的差异。这样共有十对，每对分别在全部、单义和多义 BG 上比较，因此共 30 组比较。由于篇幅原因，它们列在表 E.6 中，这里只介绍主要结果。在全部 BG 上，校正后两个 Gemini 模型的准确率显著高于 Claude Haiku 4.5 和 DeepSeek-V4-Flash，高出 4.5 到 8.1 个百分点。Gemini 2.5 Pro 与 Gemini 2.5 Flash 之间（1.5 个百分点）不显著，Claude Haiku 4.5、GPT-5.5 和 DeepSeek-V4-Flash 三者之间也都不显著。Gemini 2.5 Pro 比 GPT-5.5 高 4.5 个百分点，校正前显著、校正后不显著。在单义和多义 BG 上，校正后只有 Gemini 2.5 Pro 与 Claude Haiku 4.5 之间的差异仍然显著。

The two Gemini models also differed from the other configurations in how they dealt with ambiguity. Their accuracy was 2.5 and 3.2 percentage points higher on the ambiguous than on the unambiguous assemblies, whereas that of DeepSeek-V4-Flash, GPT-5.5 and Claude Haiku 4.5 was 2.7, 7.0 and 8.1 percentage points lower, even though an allowed label is more likely to be chosen by chance for ambiguous assemblies. This suggests that the Gemini models handle ambiguity better, while the other models more often choose a class that is not supported by the documentation. The evidence is limited, however: the three other configurations misclassified on average only three to five of the 27 ambiguous assemblies per run, and after the correction, only the difference between Gemini 2.5 Pro and Claude Haiku 4.5 was significant. The finding is therefore a hypothesis that would need to be tested on more ambiguous assemblies.

两个 Gemini 模型在处理歧义上也和其他配置不同。它们在多义 BG 上的准确率比单义 BG 高 2.5 和 3.2 个百分点，而 DeepSeek-V4-Flash、GPT-5.5 和 Claude Haiku 4.5 分别低 2.7、7.0 和 8.1 个百分点，尽管多义 BG 凭运气选中允许标签的概率更高。这表明 Gemini 模型更会处理歧义，而其他模型更常选择资料不支持的类别。不过证据有限：另外三个配置平均每次只分错 27 个多义 BG 中的 3 到 5 个，校正后也只有 Gemini 2.5 Pro 和 Claude Haiku 4.5 之间的差异显著。因此这是一个假设，需要用更多多义 BG 来检验。

### ④ 如何解读（回应评论 96）

The confidence intervals of the individual configurations in Figure 5.2 already indicate a tendency: for Gemini 2.5 Pro, the lower bound of 94.6 % suggests that, on comparable assemblies, an accuracy well below this value would be unlikely, whereas the lower bounds of the other configurations are lower. Whether one configuration is better than another, however, can only be judged from the interval of their difference, as both were evaluated on the same assemblies. For Gemini 2.5 Pro and GPT-5.5, for example, the individual intervals overlap, while the interval of the difference excludes zero before the correction. Differences that do not remain significant after the correction, such as this one, can be taken as a tendency that would need to be confirmed on a larger set of assemblies. Overall, the two Gemini models form the leading group, the other three configurations do not differ significantly from the human annotators on all assemblies, and on the ambiguous assemblies their point estimates are below those of the human annotators.

图 5.2 中各配置自身的置信区间已经能显示出一种趋势：Gemini 2.5 Pro 的下限为 94.6 %，意思是在类似的 BG 上准确率远低于这个值的可能性很小，而其他配置的下限更低。但一个配置是否优于另一个，只能看两者差值的区间来判断，因为它们是在同一批 BG 上评估的。例如 Gemini 2.5 Pro 和 GPT-5.5 各自的区间有重叠，而差值的区间在校正前不包含 0。像这样校正后不再显著的差异，可以看作一种趋势，需要在更多 BG 上验证。总体来看，两个 Gemini 模型是领先的一组；其他三个配置在全部 BG 上与人工没有显著差异；在多义 BG 上，这三个配置的点估计都低于人工。

### 与 Word 旧版（r25）相比的修改

- 新节。旧 5.6 Performance Across Ambiguity Regimes（E1/E2/M 表、补充集验证、strict 与 allowed 的差别、多义 BG 中预测主标签 / 其他允许标签的比例）整节删去：新指标不再有 strict，不再按 E1/E2/M 报告（评论 94、102、104、105 随之不再适用）；十次运行已覆盖 185 个 BG，补充集单独验证也不需要（评论 99）。
- ① 人工准确率原在第 4.6 节，现放这里（第 4 章待办 8：4.6 加一句指向 5.6；评论 73、100）。新增“复核时不知标签来源，所以人工和 LLM 在同等条件下比较”。
- ② 表 5.5 新：LLM − 人工差值（BCa 区间，* / * 标记），数字来自 diff_mensch_llm.py（16.12.）。
- ③ LLM 两两比较：旧 5.5 的两两 bootstrap 检验段（四个配置、6 对、p = 0.042 / 0.084）改为五个配置、10 对、三个子集，Holm 按比较类型 × 子集分组。完整表放附录 E（含 p 值和两处“Perzentil anders”的注）。
- ④ 回应评论 96（下限更高是否意味着更有把握）：可以这样理解单个配置的区间，但比较两个配置要看差值区间；Pro−GPT 是例子。也可以把 ④ 的第一部分直接作为评论 96 的回复。
- 附录编号（18.12. 定）：A Codebook、B 模型 / 接口 / 配置概览、C 随机基线、D Prompt P1–P4、E 两两比较。表 5.5 只用一个标记：* = Holm 校正后显著；只在校正前显著的情况（GPT 单义）只在正文说明。
- **可选：** 多义 BG 上“预测主标签还是其他允许标签”的比例（旧表 5.6 那两行）。R3 下仍有主标签，若想保留可以再统计，但新结构里主标签不参与评估，建议不写。

---

## 5.7 Error Analysis | 错误分析

The previous sections showed how often the LLMs and the human annotators misclassified assemblies. This section examines which classes were confused and what caused the errors, in order to identify the limits of LLM-based classification and starting points for improvement.

前面几节说明了 LLM 和人工标注者分错的频率。本节考察哪些类别被混淆、错误由什么造成，以便找出基于 LLM 的分类的局限和改进的切入点。

The confusion matrices in Figure 5.3 show which classes were confused by the five configurations and by the workshop participants. Each row stands for a class of the reference and each column for the class that was assigned. The rows in the upper part contain the unambiguous assemblies, those in the lower part the ambiguous assemblies with their allowed labels in braces. Cells with a light blue background mark the classes that are allowed for the respective row: one class for unambiguous and several for ambiguous assemblies. Numbers in these cells (blue) are therefore correct classifications, while numbers in all other cells (orange background) are errors. As the values are averages over ten runs or over several participants, they are not whole numbers. For example, the row Combined unit (CU) of Gemini 2.5 Flash shows that, of 25 combined units, on average 20.8 per run were classified correctly, while 3.5 were classified as Multi-axis system (MAS) and 0.7 as Linear unit (LU).

图 5.3 中的混淆矩阵显示五个配置和研讨会参与者混淆了哪些类别。每一行代表参考中的一个类别，每一列代表实际给出的类别。上半部分的行是单义 BG，下半部分是多义 BG，允许的标签写在花括号中。浅蓝色背景的格子表示该行允许的类别：单义 BG 有一个，多义 BG 有多个。因此，这些格子里的数字（蓝色）是正确的分类，其他格子里的数字（橙色背景）是错误。由于数值是十次运行或多名参与者的平均值，所以不是整数。例如，Gemini 2.5 Flash 的 Combined unit（CU）一行表示：25 个组合单元中，平均每次运行分对 20.8 个，3.5 个被分为 Multi-axis system（MAS），0.7 个被分为 Linear unit（LU）。

For all five configurations, Combined unit was the unambiguous class with the lowest or second-lowest proportion of correct predictions, between 67.2 % for DeepSeek-V4-Flash and 94.4 % for Gemini 2.5 Pro. Combined units were mainly predicted as Linear unit or Multi-axis system, and multi-axis systems were in turn sometimes predicted as Combined unit. The human annotators also had the most difficulty with combined units, of which they classified only 62.5 % correctly, most often confusing them with Linear unit, followed by Multi-axis system and Rotary unit. The boundary between Combined unit and the classes with a single type of motion or a gantry structure was therefore the main difficulty for both. By contrast, some classes were hardly ever confused: the LLMs recognised grippers almost without errors, and the human annotators classified all robots correctly.

对所有五个配置，组合单元都是单义类别中正确率最低或第二低的类别，从 DeepSeek-V4-Flash 的 67.2 % 到 Gemini 2.5 Pro 的 94.4 %。组合单元主要被预测为直线单元或多轴系统，而多轴系统有时又被预测为组合单元。人工标注者同样在组合单元上最困难，只分对了 62.5 %，最常与直线单元混淆，其次是多轴系统和旋转单元。因此，组合单元与只有一种运动形式的类别或龙门结构之间的边界，对两者都是主要难点。相比之下，有些类几乎没有被混淆：LLM 识别夹爪几乎没有出错，人工标注者则把所有机器人都分对了。

**Figure 5.3: Confusion matrices of the five configurations (mean per run, 185 assemblies) and of the individual workshop annotations**

*[thesis/figures/fig_5_3_konfusion_r3_16cm.png（19.12. 16 cm 统一风格版；旧：fig_5_1_konfusion_r3_hoch.png，Word 用竖版；横版 fig_5_1_konfusion_r3.png，均有 .svg），脚本 scripts/13_confusion_human_llm/plot_km_r3.py，18.12. 按评论 107 重画]*

<img src="figures/fig_5_3_konfusion_r3_16cm.png" alt="Figure 5.3" width="720">

Note: MAS: Multi-axis system (Gantry), RU: Rotary unit, RO: Robot, GR: Gripper, LU: Linear unit, CU: Combined unit, NC: None of the classes; n: number of assemblies; %: accuracy. Workshop annotations: each assembly weighted equally (Section 5.2).

注：缩写见英文；n 为 BG 数，% 为准确率。研讨会标注：每个 BG 权重相同（5.2 节）。

To find out why the LLMs made these errors, the justifications that the prompt required for each classification (Section 5.1) were examined. All models provided such a justification, regardless of whether they generate internal reasoning tokens. The analysis covers the errors that occurred with prompt P3 in the fifteen single runs of the input comparison (Section 5.4) and in the ten runs of each of the five configurations (Section 5.5). A prediction counts as an error if it is not contained in the allowed label set of the reference. A total of 77 assemblies were misclassified at least once: 65 in the input comparison and 55 in the repeated runs, with 43 assemblies common to both. For each of these assemblies, the justifications from the erroneous runs were compared with the documentation in order to identify where the model went wrong, and the assembly was assigned one primary cause. A cause was only assigned if it was visible in the justification or could be linked to a property of the input, for example if the error occurred only with one input representation. The errors were counted per assembly rather than per run, because repeated runs of the same configuration often produced the same error. Each assembly was therefore counted only once, even if it was misclassified in several runs.

为了弄清 LLM 为什么会犯这些错误，考察了 prompt 要求模型为每次分类给出的理由（第 5.1 节）。所有模型都给出了这样的理由，无论它们是否生成内部推理 token。分析涵盖使用 prompt P3 时输入方式比较的十五次单次运行（5.4 节）和五个配置各十次的运行（5.5 节）中出现的错误。预测不在参考标准的允许标签集合内即算作错误。共有 77 个 BG 至少被分错一次：输入方式比较中 65 个，十次运行中 55 个，两者重叠 43 个。对其中每个 BG，把出错运行的理由与资料对照，找出模型在哪里出了错，并给该 BG 归入一个主要原因。只有当原因在理由中直接可见，或者能与输入的某个特点联系起来（例如错误只在某一种输入方式下出现）时，才归入相应原因。错误以 BG 为单位统计，而不是以运行次数为单位，因为同一配置的重复运行常常出现相同的错误。因此，每个 BG 只计一次，即使它在多次运行中都被分错。

The primary causes are shown in Figure 5.4. Actuator miscounting is the largest category and accounts for 42 of the 77 assemblies. For these assemblies, the actuators were not counted correctly according to the codebook. Most often, the models counted too many actuators (32 assemblies), for example by treating passive parts such as guide rods, bearings, frame profiles or the swivelling holder of an operator panel, or the movements inside a gripper, as axes of the main function. For ten assemblies, the models overlooked an axis or counted two actuators as one. For example, the lifting unit in Figure 5.5a has two servo motors: one lifts and lowers the unit via a ball screw, while the other rotates the round plate at its upper end via a toothed belt. With one translational and one rotational actuator, it is a Combined unit. However, in 36 of the 50 repeated runs, the models classified this assembly as Linear unit and described the second servo motor as an auxiliary function.

主要原因见图 5.4。执行器计数错误是最大的一类，占 77 个 BG 中的 42 个。对这些 BG，模型没有按 Codebook 正确统计执行器。最常见的是数出的执行器太多（32 个 BG），例如把导杆、轴承、型材框架或操作面板的摆动支架等被动零件，或夹爪内部的运动，当成实现主功能的轴。在 10 个 BG 中，模型漏看了一根轴，或把两个执行器算成一个。例如，图 5.5a 中的升降单元有两个伺服电机：一个通过滚珠丝杠使单元升降，另一个通过齿形带使其上端的圆盘旋转。它有一个平移执行器和一个旋转执行器，因此属于组合单元。但在 50 次重复运行中，有 36 次模型把这个 BG 判为直线单元，并把第二个伺服电机描述为辅助功能。

*[Figure 5.4: Primary causes of misclassification (number of assemblies, n = 77)]*（图 5.4：错误主要原因（BG 数，n = 77）。文件 `thesis/figures/fig_5_4_error_causes.png`。19.12. 取代原表 5.6（内容相同）。）

<img src="figures/fig_5_4_error_causes.png" alt="Figure 5.4" width="720">

Information overload (12 assemblies) occurred when the main drawing was outnumbered by supplier catalogues, manuals, quotations or data sheets, so that the model classified a purchased component instead of the assembly. Nine of the twelve assemblies were misclassified only with image input, where the documents of an assembly were sent as many page images; in their justifications, the models mainly described the purchased component. For the rotary unit in Figure 5.5b, for example, four of the five models with image input described only the purchased guided cylinder from its data sheet and classified the assembly as Linear unit, whereas the rotary module was recognised with PDF and text input.

信息过载（12 个 BG）出现在主图纸被供应商目录、手册、报价或数据表淹没的时候，模型分类的是外购件，而不是装配体本身。12 个 BG 中有 9 个只在图片输入时分错，此时一个 BG 的资料以大量页面图片的形式发送；模型的理由主要描述的是外购件。例如对图 5.5b 中的旋转单元，使用图片输入的五个模型中有四个只根据数据表描述了外购的导向气缸，把装配体判为直线单元，而用 PDF 和文本输入时识别出了旋转模块。

（图 5.5：Examples of misclassified assemblies，(a) 0804LR0554，(b) 0804GE7738。CAD 图只在 Word 里，不进 repo。）

The gantry test was misapplied in eleven assemblies. For these assemblies, the models confused double-sided guidance and a single-sided cantilever or were misled by part names such as “Portalachse”. In six assemblies, the cause lay in the documentation itself: drawings and bill of materials contradicted each other, the 3D model was faulty, or the component that determines the class was missing. For one robot, for example, the bill of materials lists the robot base, plates and fittings but not the robot itself, which appears only as a reference contour in the drawing; with text input, DeepSeek-V4-Flash therefore found no actuator and predicted None of the classes. These errors do not necessarily reflect faulty model reasoning. They were nevertheless counted as errors, because the reference labels were determined from the full documentation and apply equally to all input representations.

十一个 BG 的龙门判断出了错：模型混淆了双侧导向和单侧悬臂，或受到“Portalachse”等零件名称的误导。六个 BG 的原因在资料本身：图纸和 BOM 互相矛盾，3D 模型有误，或者决定类别的部件不在资料中。例如有一个机器人的 BOM 列出了机器人底座、板件和附件，但没有机器人本体，机器人只以参考轮廓出现在图纸中；因此 DeepSeek-V4-Flash 在文本输入下找不到执行器，预测为“不属于任何类别”。这些错误不一定反映模型推理有问题。但它们仍然算作错误，因为参考标签是根据全部资料确定的，对所有输入方式同样适用。

In the remaining six assemblies, the models misjudged the main function or did not apply their judgement: one base frame, for example, was described as passive and without actuators but was still classified as Combined unit. In two other assemblies, both with a sensor on a linear axis, the main function itself was misjudged. In the first, the axis only adjusts the position of the sensor. The assembly therefore has no handling function and belongs to None of the classes, but the models classified it as Linear unit. In the second, the slide does move parts, so the assembly is a Linear unit. However, its designation “Sensor” led Claude Haiku 4.5 in all ten runs to classify it as None of the classes. In both cases, the axis was recognised, but its purpose was judged incorrectly.

其余六个 BG 中，模型对主功能判断错误，或没有按自己的判断来分类：例如有一个底架，模型说明它是被动的、没有执行器，却仍把它判为组合单元。另外两个 BG 都是直线轴上装有传感器，模型对它们的主功能本身就判断错了。第一个的轴只用来调整传感器的位置，因此这个 BG 没有搬运功能，属于“不属于任何类别”，但模型把它判为直线单元。第二个的滑台确实在搬运工件，因此它是直线单元。但它的名称“Sensor”使 Claude Haiku 4.5 在全部十次运行中都把它判为“不属于任何类别”。两种情况下轴都被识别出来了，但对轴的用途判断错了。

Most errors therefore arose before the class was determined with the decision table (Section 4.1.2), namely when counting the actuators and identifying which documents describe the assembly. Errors in applying the class rules themselves, such as the gantry test, occurred less often. Two measures might therefore reduce the number of errors. The rules for counting the actuators could be explained in more detail, and supplier documents could be separated from the main drawing before the documents are sent to the model.

因此，大多数错误发生在用决策表（第 4.1.2 节）确定类别之前，也就是在统计执行器和判断哪些资料描述装配体本身的时候。类别规则本身的应用错误（如龙门判断）较少。因此，有两项措施可能减少错误：可以把执行器计数规则解释得更详细，也可以在把资料发给模型之前，把供应商资料与主图纸分开。

Probable causes of the human errors were also recorded during the review of the workshop results. Most errors were attributed to a wrong application of the codebook rules, for example when a Combined unit was not distinguished from a gantry or when the actuators of a gripper or ejector were counted as handling motions. Less often, the documentation was insufficient or the rules did not clearly cover the assembly. As with the LLMs, counting the actuators and the gantry test were thus sources of error. These causes reflect the reviewers' interpretation, as the participants did not explain every decision.

复核研讨会结果时也记录了人工错误的可能原因。大多数错误归因于用错 Codebook 规则，例如没有区分 Combined unit 和 Gantry，或把夹爪、顶出机构的驱动算作搬运动作。较少的情况是资料不足，或规则没有明确涵盖该 BG。因此和 LLM 一样，执行器计数和 Gantry 判断都是错误来源。由于参与者没有对每个决定都说明理由，这些原因反映的是复核者的判断。

### 与旧版（chapter_5.md 5.7）相比的修改（18.12.）
- 范围：P3 下输入方式比较（15 次单次运行，185 BG）+ 五个配置十次运行；按 R3。77 个 BG（输入比较 65、十次 55、重叠 43）；旧版 58（44 / 38 / 24）。
- **28.12. 更新**：9 个偶发 BG 也已按理由归类（计数多 5：CW9430、GR4842、JF2622、JU4254、KA8953；计数少 1：LL3638；龙门 1：CH8012；主功能 2：KC4801、KU2401），新数字 42 / 12 / 11 / 6 / 6，图 5.4 重画，“not analysed” 类删除。KA8953 有两个模型出错（共 11 次错误运行）。
- 新增 19 个 BG：7 个执行器计数（多数 4：TC:AS00215660、FE3750、JR9924、MB8153；少数 3：LR0554、CM8667、MB2849），1 个资料不完整（EU0861），2 个主功能判断（358312、JL5526），9 个偶发不逐个分析。明细：thesis/Fehler_Ursachen_neu_R3.md。
- “Other” 改名为 “Main function misjudged”（4 个：旧 2 个 = 计量龙门、FZ8322 名称否决；新 2 个）。
- 混淆模式改用 R3 十次运行矩阵（Konfusionsmatrizen_R3_185.md）和人工矩阵（KE 62.5 %）；删去旧的“35 次错误中 16 次”等数字。
- 例子：EN7325（旧 38/40，无新数）换成 LR0554（36/50：DeepSeek、GPT、Haiku 各 10/10，Flash 6/10，Pro 0）；GE7738 改为“五个图片输入模型中的四个”（GPT 对）；新增 358312 / JL5526 一对。
- 表 5.6 只给合计；如要按“输入比较 / 十次运行”分列，可从 Fehler_Ursachen_R3.xlsx（BG_Liste 的两列）透视后补上。
- 25.12.：信息过载 12 个中 9 个只在图片输入出错（KE7723 图片+文本，KK0664 PDF，JW4969 十次运行配置）；用户在新图片结果中抽查 3 个 Reasoning，仍主要描述快换装置。

---

## 5.8 Cost and Processing Time | 成本与处理时间

Besides accuracy, the cost and the processing time determine whether LLM-based classification is suitable for practical use, especially with a large number of assemblies. This section therefore first compares the configurations by their cost per assembly and relates it to their accuracy. It then reports the processing time.

除准确率外，成本和处理时间也决定了基于 LLM 的分类是否适合实际应用，尤其是在 BG 数量很大的时候。因此，本节先比较各配置每个 BG 的成本，并与准确率联系起来，然后报告处理时间。

The cost of the LLM-based classification was calculated from the token counts reported by the application programming interfaces (APIs) and the list prices of the platforms used, Vertex AI for the Claude and Gemini models and Azure AI Foundry for GPT-5.5 and DeepSeek-V4-Flash (Google Cloud, 2026; Microsoft, 2026). For the two Claude models, token counts were only recorded completely for the runs on the 70 assemblies of the second batch, because the script did not initially read the token counts returned by the Claude interface correctly. This was corrected before the second batch was run and did not affect the classification results. For the other four configurations, token counts are available for both batches. To compare all configurations on the same assemblies, Table 5.6 shows the means per assembly over these 70 assemblies and, for the configurations with ten runs, over all runs. The cost per assembly ranged from USD 0.004 with DeepSeek-V4-Flash to USD 0.089 with GPT-5.5 and USD 0.28 with the single run of Claude Opus 4.8. Extrapolated from these means, classifying all 185 assemblies once would cost between about USD 0.70 and USD 17, or about USD 52 with Claude Opus 4.8.

LLM 分类的成本按应用程序编程接口（API）报告的 token 数和所用平台的标价计算：Claude 和 Gemini 模型用 Vertex AI，GPT-5.5 和 DeepSeek-V4-Flash 用 Azure AI Foundry（Google Cloud, 2026; Microsoft, 2026）。两个 Claude 模型只有第二批 70 个 BG 的运行完整记录了 token 数，因为脚本最初没有正确读取 Claude 接口返回的 token 数。这个问题在运行第二批之前已经修正，对分类结果没有影响。其他四个配置两批都有 token 数。为了在相同的 BG 上比较所有配置，表 5.6 给出这 70 个 BG 上每个 BG 的平均值，十次运行的配置取所有运行的平均。每个 BG 的成本从 DeepSeek-V4-Flash 的 0.004 美元到 GPT-5.5 的 0.089 美元，Claude Opus 4.8 的单次运行为 0.28 美元。按这些平均值推算，把全部 185 个 BG 分类一次约需 0.70 到 17 美元，用 Claude Opus 4.8 约需 52 美元。

**Table 5.6: Mean token usage, cost and processing time per assembly**

| Configuration | Input tokens | Output tokens | Cost per assembly (USD) | Cost for 185 assemblies (USD) | Time per assembly (s) |
| --- | --- | --- | --- | --- | --- |
| Claude Haiku 4.5 (PDF) | 50,933 | 363 | 0.053 | 9.75 | 2.7 |
| Claude Opus 4.8 (PDF, single run) | 54,792 | 387 | 0.283 | 52.26 | 2.4 |
| Gemini 2.5 Flash (PDF) | 8,557 | 1,677 | 0.007 | 1.26 | 3.7 |
| Gemini 2.5 Pro (PDF) | 8,700 | 2,027 | 0.031 | 5.75 | 5.7 |
| GPT-5.5 (Image) | 17,747 | 301 | 0.089 | 16.50 | 4.5 |
| DeepSeek-V4-Flash (Text) | 22,201 | 146 | 0.004 | 0.70 | 0.8 |

Note: All values are means per assembly over the 70 assemblies of the second batch and all runs of the configuration. Output tokens include reasoning tokens. Costs are based on the list prices of December 2026 (Appendix B); the cost for 185 assemblies is extrapolated. Times refer to runs with seven parallel requests.

The number of input tokens depended on the extent of the documentation and on how each provider processes the input. Image token counts generally depend on the resolution rather than the content, while text token counts depend on the text length. PDF documents, however, are processed differently: according to the documentation, each page corresponds to a fixed number of tokens for Gemini, whereas Claude additionally receives the text extracted from each page together with the page image (Anthropic, 2026; Google, 2026). Consequently, the input token count of the two Gemini models was only about one sixth of that of the two Claude models for the same PDF documents (about 8,600 compared with 51,000 to 55,000 tokens per assembly). Text input used more input tokens than the PDF input of the Gemini models and the image input of GPT-5.5, with DeepSeek-V4-Flash receiving approximately 22,000 input tokens per assembly. Two reasons contribute to this. First, text input includes the full text of all documents, including lengthy data sheets, so its token count increases with the amount of text, while a page processed as an image is counted equally regardless of its text content. Second, the text files were small enough to be sent in full, whereas some large PDF documents had to be shortened to meet the request size limits.

输入 token 数一方面取决于文档的多少，另一方面取决于各提供方处理输入的方式。图片的 token 数一般取决于分辨率而不是内容，文本 token 数取决于文字长度。PDF 的处理方式则不同：按文档说明，Gemini 每页相当于固定数量的 token，而 Claude 除页面图片外还接收每页提取的文字（Anthropic, 2026; Google, 2026）。因此，同样的 PDF 文档，两个 Gemini 模型的输入 token 数只有两个 Claude 模型的约六分之一（每个 BG 约 8,600 对 51,000 到 55,000 个 token）。文本输入用的 token 比 Gemini 模型的 PDF 输入和 GPT-5.5 的图片输入更多，DeepSeek-V4-Flash 每个 BG 约 22,000 个输入 token。原因有两个：第一，文本输入包含所有文档的全部文字，包括很长的数据表，token 数随文字量增加，而作为图片处理的一页不论文字多少 token 数都一样；第二，文本文件小到可以完整发送，而一些很大的 PDF 文档为满足请求大小限制必须截短。

The number of output tokens depended mainly on whether a model used reasoning. The reasoning settings of the interfaces were left at their defaults for all models (Appendix B). By default, reasoning is switched on in the two Gemini models. They therefore generated about 1,700 (Flash) and 2,000 (Pro) output tokens per assembly, most of them reasoning tokens. GPT-5.5 also generated reasoning tokens (Appendix B), but its total output was much shorter, at about 300 tokens per assembly. The two Claude models and DeepSeek-V4-Flash, by contrast, did not generate reasoning tokens, so their output consisted only of the answer and its justification. Whether reasoning also influences the accuracy was not examined; this is discussed in Section 6.3.

输出 token 数主要取决于模型是否使用推理。所有模型的接口推理设置都保持默认（附录 B）。两个 Gemini 模型默认开启推理，因此每个 BG 生成约 1,700（Flash）和 2,000（Pro）个输出 token，其中大部分是推理 token。GPT-5.5 也生成了推理 token（附录 B），但总输出短得多，每个 BG 约 300 个 token。而两个 Claude 模型和 DeepSeek-V4-Flash 没有生成推理 token，因此它们的输出只包含答案和理由。推理是否也影响准确率，本文没有研究；第 6.3 节对此进行讨论。

The cost depends not only on the number of tokens but also on their price. For all models, an output token is more expensive than an input token, for Gemini 2.5 Pro eight times as expensive (Appendix B). Although this model generated far fewer output tokens than it received input tokens, the output therefore accounted for about two thirds of its cost. For the two Claude models, GPT-5.5 and DeepSeek-V4-Flash, by contrast, the cost arose mainly from the input.

成本不仅取决于 token 数，也取决于 token 的价格。所有模型的输出 token 都比输入 token 贵，Gemini 2.5 Pro 的输出 token 价格是输入的八倍（附录 B）。因此，虽然这个模型生成的输出 token 比输入 token 少得多，输出仍约占其成本的三分之二。而两个 Claude 模型、GPT-5.5 和 DeepSeek-V4-Flash 的成本主要来自输入。

Figure 5.6 compares the cost and the accuracy of the configurations. The closer a configuration is to the upper left corner, the better its balance of accuracy and cost; configurations towards the lower right are more expensive and less accurate. For comparison, the dashed line shows the accuracy of the human annotators, and the grey band shows its 95 % BCa interval. Among the configurations with ten runs, Gemini 2.5 Pro reached the highest accuracy (Table 5.4) at a cost of USD 0.031 per assembly. Gemini 2.5 Flash cost about one fifth of this and was 1.5 percentage points less accurate, a difference that was not significant (Section 5.6). DeepSeek-V4-Flash cost about one eighth as much as Gemini 2.5 Pro, but its accuracy was 6.0 percentage points lower. GPT-5.5 was about three times as expensive as Gemini 2.5 Pro with a lower accuracy in its ten-run configuration. Claude Opus 4.8 was run only once per configuration because of its cost of USD 0.28 per assembly, about five times the cost of Claude Haiku 4.5 for a similar number of tokens, reflecting the difference in list prices. As prices change frequently and may differ for enterprise contracts, the token counts in Table 5.6 allow the cost to be estimated with other prices.

图 5.6 比较了各配置的成本和准确率。一个配置越靠近左上角，准确率和成本之间的平衡就越好；越靠右下角，则越贵、越不准确。作为对比，虚线表示人工标注者的准确率，灰色带表示其 95 % BCa 置信区间。在十次运行的配置中，Gemini 2.5 Pro 准确率最高（表 5.4），每个 BG 成本为 0.031 美元。Gemini 2.5 Flash 的成本约为它的五分之一，准确率低 1.5 个百分点，差异不显著（5.6 节）。DeepSeek-V4-Flash 的成本约为 Gemini 2.5 Pro 的八分之一，但准确率低 6.0 个百分点。GPT-5.5 的成本约为 Gemini 2.5 Pro 的三倍，在其十次运行配置下准确率更低。Claude Opus 4.8 因成本较高每个配置只运行一次：每个 BG 0.28 美元，在 token 数相近的情况下约为 Claude Haiku 4.5 的五倍，反映了标价的差别。由于价格经常变化，企业合同的价格也可能不同，表 5.6 中的 token 数可用于按其他价格估算成本。

*[Figure 5.6: Cost per assembly and accuracy of the configurations]*（图 5.6：每个 BG 的成本与各配置的准确率。文件 `thesis/figures/fig_5_5_cost_accuracy.png`。）

<img src="figures/fig_5_5_cost_accuracy.png" alt="Figure 5.6" width="720">

### 处理时间

Besides the cost, the processing time is relevant when many assemblies have to be classified. It was recorded for the runs on the 70 assemblies of the second batch, in which seven requests were processed in parallel. Table 5.6 shows the mean time per assembly, calculated by dividing the mean duration of the runs by the 70 assemblies. Depending on the configuration, a run took on average between about one minute (DeepSeek-V4-Flash) and about seven minutes (Gemini 2.5 Pro), corresponding to 0.8 to 5.7 s per assembly. The mean, shortest and longest durations of the runs are listed in Table E.7. As the requests ran in parallel, these values describe the throughput of a run rather than the time for a single request. In the workshop, the engineers needed a mean of 31 s and the students 42 s per assembly (Section 4.5.3). These times are not directly comparable: the human annotators worked on one assembly at a time and searched for the information themselves in Teamcenter and DFC, whereas the LLMs processed several assemblies in parallel, and their times do not include the export and preparation of the documents. A main advantage of the LLM-based classification is that many assemblies can be processed in parallel at low cost.

除成本外，在需要分类大量 BG 时，处理时间也很重要。处理时间记录自第二批 70 个 BG 的运行，运行时同时处理七个请求。表 5.6 给出每个 BG 的平均时间，由各次运行的平均时长除以 70 个 BG 得到。不同配置跑完一次平均需要约 1 分钟（DeepSeek-V4-Flash）到约 7 分钟（Gemini 2.5 Pro），相当于每个 BG 0.8 到 5.7 秒。各配置运行的平均、最短和最长时长见表 E.7。由于请求是并行的，这些数值描述的是一次运行的吞吐量，而不是单个请求的耗时。研讨会中工程师每个 BG 平均用 31 秒，学生 42 秒（4.5.3 节）。这些时间不能直接比较：人工标注者一次处理一个 BG，并自己在 Teamcenter 和 DFC 中查资料；LLM 则并行处理多个 BG，时间也不包括文档的导出和准备。基于 LLM 的分类的一个主要优势是能以低成本并行处理大量 BG。

### 与 Word 旧版（r25）相比的修改

- 成本（18.12. 填入）：Claude 只有 70 BG 有 token 记录（9 月 115 BG 运行 Token_Usage_JSON 为空），所以所有配置统一用 70 BG、所有运行的平均（summarize_costs.py --nur70）；其他四个配置在 115 BG 上贵 3–18 %，排序相同。数据见 thesis/Ergebnisse_Kosten_R3.md。DeepSeek 缓存价 18.12. 改为 0.028（之前 0.1 × 输入），重跑后第四位小数可能略变。
- 价格来源：所用平台公开标价（Vertex AI：Claude、Gemini；Azure AI Foundry：GPT-5.5、DeepSeek），不引用内部 Farm 页面。**请确认 Claude 是经 Vertex AI 调用的**；Zotero 新增 Google Cloud (2026) Vertex AI pricing、Microsoft (2026) Azure AI Foundry pricing（访问日期 18.12.2026）。
- 新增：GPT-5.5 比 Pro 贵约三倍、准确率更低；价格会变、企业价格可能不同 → 表中 token 数可用于重算。
- 新增 Gemini 2.5 Flash 一行；Opus 注明单次运行。
- “Pro 的成本第二低”“DeepSeek 约八分之一、准确率低 4.7 个百分点”改为新数字（准确率差 6.0 = 97.2 − 91.2）；新增 Flash 与 Pro 比较一句（差 1.5 个百分点，不显著）。
- “Opus 因成本被排除在最终配置外”→“因成本每个配置只跑一次”；删去“1,150 次请求约 320 美元 vs 60 美元”（不再有选择步骤；如想保留可按新数字重算）。
- 表 5.8 → 表 5.6。
- 数据来源：scripts/15_cost_summary/summarize_costs.py → 05_Ergebnisse_R3\Kosten_5_8_R3_70BG.xlsx（18.12.2026）。价格：Haiku 1 / 5、Opus 5 / 25、Flash 0.30 / 2.50、Pro 1.25 / 10（≤ 200k）、GPT-5.5 5 / 30、DeepSeek 0.19 / 0.51（缓存 0.028），18.12. 已核对。
- 处理时间（18.12. 改为报告）：来源 thesis/experiment_run_timestamps.md（手写的 70 BG 运行起止时间），max_workers = 7（并发）。每 BG 中位数：Pro 5.6、Flash 3.7、Haiku 2.6、Opus 2.4（P2–P4）、DeepSeek 0.8 s；GPT 只有 API 延迟 5.4 s。写成吞吐量，单个请求 ≈ × 7（Pro 约 40 s，与人工 31–42 s 相当）。限制：并发、不含文档准备。标题改为 Cost and Processing Time；第 4 章 4.3、4.6 的“人工基准”由此保持一致。各模型均为 7 个并发（18.12. 确认）。

---

## 5.9 Summary | 小结

This chapter evaluated the LLM-based classification of 185 assemblies against the final reference and compared it with that of the human annotators. For prompt design, the codebook rules added in P3 increased the accuracy of the four models with PDF input by 4.3 to 8.1 percentage points, whereas P4 brought no consistent further improvement. Among the input representations, PDF and text input yielded similar mean accuracies of 95.3 % and 94.5 %, while image input was the least accurate for all four models compared, with a mean of 86.2 %. Even without any documentation, the models reached a mean accuracy of 86.4 %, as the designation often already indicated the class. The documentation was needed above all when the designation was unspecific or misleading.

本章以最终参考评估了 LLM 对 185 个 BG 的分类，并与人工标注者比较。在 prompt 设计方面，P3 加入的 Codebook 规则使四个 PDF 输入模型的准确率提高了 4.3 到 8.1 个百分点，而 P4 没有带来一致的进一步改善。在输入方式方面，PDF 和文本输入的平均准确率相近，分别为 95.3 % 和 94.5 %，而图片输入在所比较的四个模型上都最低，平均 86.2 %。即使没有任何资料，模型的平均准确率也达到 86.4 %，因为名称往往已经指向类别。资料主要在名称不具体或有误导时才需要。

Over ten runs with P3, the five configurations reached mean accuracies between 89.1 % and 97.2 %, compared with 89.3 % for the human annotators, and varied little between runs. The two Gemini models were significantly more accurate than the human annotators, while the other three configurations did not differ significantly from them. On the 27 ambiguous assemblies, Gemini 2.5 Pro was significantly more accurate and Claude Haiku 4.5 significantly less accurate than the human annotators.

用 P3 运行十次时，五个配置的平均准确率在 89.1 % 到 97.2 % 之间，人工标注者为 89.3 %；各次运行之间波动很小。两个 Gemini 模型显著高于人工标注者，另外三个配置与人工没有显著差异。在 27 个多义 BG 上，Gemini 2.5 Pro 显著高于人工，Claude Haiku 4.5 显著低于人工。

Most LLM errors resulted from miscounted actuators or from supplier documents that outweighed the main drawing. Combined unit was the most difficult class for the human annotators and also one of the most difficult classes for all LLM configurations. The cost ranged from USD 0.004 to 0.28 per assembly; Gemini 2.5 Pro, which reached the highest mean accuracy over ten runs, cost USD 0.031. The implications and limitations of these results are discussed in Chapter 6.

大多数 LLM 错误来自执行器数错，或供应商资料盖过了主图纸。Combined unit 对人工标注者是最难的类别，对所有 LLM 配置也是最难的类别之一。每个 BG 的成本为 0.004 到 0.28 美元；十次运行平均准确率最高的 Gemini 2.5 Pro 为 0.031 美元。这些结果的意义和局限在第六章讨论。

## 待办：5.7 错误分析（18.12.）
- ~~重新统计错误原因~~：已完成（18.12.），77 个 BG 全部归类，5.7 草稿已写。
- 剩余：~~图 5.1 按 R3 重画~~（18.12. 完成；缩写和行列顺序同 ICED 图 6：MAS RU RO GR LU CU NC）；人工错误记录（评论 112，照片）可补一两句；可选：9 个偶发 BG 也逐个归因。
- 评论 108 / 109：5.7 开头写方法（逐个读出错运行的 Reasoning、对照文档、每个 BG 一个主要原因）；每个类别说明依据：(1) 模型理由里直接可见，(2) 与数据特点相关（如只在图片输入出现）。
- 评论 110：R3 已把资料矛盾、几种类别都成立的 BG 标为多义（JX6656、KW8391、LK3617）；GT0312、KF8538 综合全部资料只有一个类别，仍为单义。
- 评论 112：人工出错原因——作者有部分记录（不太具体），白天拍照；定量部分用人工混淆矩阵（KE 召回 62.5 %，KE→LE 4.24、KE→MA 2.36、KE→RE 1.60）。
- 评论 107：图 5.1 白底、黑色分隔线、绿 / 红只用彩色粗体数字。

## 记录（18.12.）
- 5.2：R2（作者初步检查，非盲审）写明；用户确认：回答中出现过的所有标签都在 R3 中审阅；准确率只看允许集，主标签不影响结果。回应 Jonas 视角审阅第 14 点。

## 待办：文献（18.12.）
- 5.2 p 值反推 BCa 区间：Hall, P. (1992). *The Bootstrap and Edgeworth Expansion*. Springer（Section 3.12），ISBN 978-1-4612-4384-7；Thulin, M. (2024). *Modern Statistics with R* (2nd ed.). Chapman & Hall/CRC（Section 14.2）。依据：R 包 boot.pval 的文档引用这两处说明“由置信区间反推 p 值”。已核对（18.12.）：Thulin 第 2 版（2024，在线版 2.0.5），ISBN 9781032512440。7.4.3 Bootstrap hypothesis tests 直接给出“由区间反演 p 值、最小 α”的说明（示例用 studentised 区间）；14.2 The equivalence between confidence intervals and hypothesis tests 是理论依据；BCa 区间本身在 14.1 和 7.4.2。所以正文引 7.4.3 和 14.2，不说该书示范了 BCa 反演。boot.pval 文档支持 type = "bca"（只作备查）。

## 待办：附录编号
- 按正文首次引用排序：A Codebook（第 4 章）、B 模型 / 接口 / 配置概览（5.1）、C 随机基线（5.2）、D Prompt P1–P4（5.3）、E 两两比较（5.6）。
- **以后每加一个附录（如名称基线、人工时间箱线图、类别分布），都要按首次引用重新排，并改正文中所有 Appendix X / Table X.n。** 第 1–4 章若先引用某附录，它要排到前面（例如第 4 章的分布表、箱线图会排在 B 之前）。

## 待办：Jonas 评论 103（旧 5.6 表 5.6 上）
- 随机基线分开给出（放附录小表，正文一句引用）：全部 16.4 %（213 ÷ 1295）、单义 14.3 %（1/7）、多义 29.1 %（55 ÷ 189）。
- 只看名称的分类（计划 18.12. 做）：P3（加一句“只提供名称”）、单次运行、185 BG，输入只有德文和英文名称；模型：五个主模型（可加 Opus 4.8）；沿用文本输入流程，每个 BG 生成只含名称的 txt。评估：准确率（全部/单义/多义，BCa）+ 与同一模型完整文档结果的差值区间。结果放 5.4 输入方式比较或附录。

## 待办：旧版中“四个模型 / 四个最终配置”的各处（改为六个模型比较、五个十次运行配置）
- ~~5.3~~：已写（17.12.）。
- ~~5.4~~：已写（17.12.），两处待确认见 5.4 修改说明。
- ~~5.5~~：已写草稿（18.12.），数字齐全；“不足以排名”移到 5.6 按 Holm 重写。
- ~~原 5.6~~：删去，新 5.6 为人工与模型比较（18.12. 草稿）。
- 5.7：图 5.1 混淆矩阵 → 五个配置 + 人工（Excel KM_ 表）；0804EN7325“40 次中 38 次 Gantry”→ 50 次重数；0804GE7738 的例子按六个模型核对。
- 5.9 小结：“四个最终配置在主集上 89.7–96.4 %”换成新数字；第 6 章、摘要统一。

---

## 附录 B（配置概览）

已移到 `appendix_B.md`，表 B.2。

---

## 附录 C（随机基线，回应评论 103）

For a classifier that assigns one of the |C| = 7 classes uniformly at random, the probability of a correct prediction for assembly i is |L_i| / |C|, where L_i is its allowed label set. The expected accuracy of a subset G of assemblies is the mean of these probabilities:

E[Acc_G] = (1 / |G|) · Σ_{i ∈ G} |L_i| / |C|

对于从 |C| = 7 个类别中均匀随机选一个的分类器，BG i 被判对的概率是 |L_i| / |C|，L_i 为它的允许标签集。一组 BG（G）的期望准确率就是这些概率的平均值（公式同上）。

Table C.1: Expected accuracy of random class assignment

| Assemblies | Number | Allowed labels in total | Expected accuracy |
| --- | ---: | ---: | ---: |
| Unambiguous | 158 | 158 | 14.3 % |
| Ambiguous | 27 | 55 | 29.1 % |
| All | 185 | 213 | 16.4 % |

表 C.1：随机分配类别的期望准确率（列：BG 组 | 数量 | 允许标签总数 | 期望准确率）。多义 BG 中 26 个有 2 个允许标签，1 个有 3 个。

## 附录 E（十次运行的稳定性，从表 5.4 移来，22.12.）

Table E.x: Stability of the predictions across the ten runs (number of assemblies, n = 185)

| Configuration | Varying | Always wrong |
| --- | ---: | ---: |
| Claude Haiku 4.5 (PDF) | 6 | 16 |
| Gemini 2.5 Flash (PDF) | 36 | 1 |
| Gemini 2.5 Pro (PDF) | 16 | 1 |
| GPT-5.5 (Image) | 11 | 10 |
| DeepSeek-V4-Flash (Text) | 7 | 13 |

Note: Varying: assemblies that received more than one class across the ten runs; always wrong: assemblies misclassified in all ten runs.

（来自 stabilitaet_bg.py，18.12.；表号整理附录时再定。）

## 附录 E（各次运行的时长，25.12.，5.8 引用）

Table E.x: Duration of the runs with prompt P3 on the 70 assemblies of the second batch (seven parallel requests)

| Configuration | Recorded runs | Mean (min:s) | Shortest (min:s) | Longest (min:s) | Mean per assembly (s) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Claude Haiku 4.5 (PDF) | 9 | 3:06 | 2:39 | 3:50 | 2.7 |
| Claude Opus 4.8 (PDF) | 1 | 2:49 | – | – | 2.4 |
| Gemini 2.5 Flash (PDF) | 10 | 4:18 | 3:55 | 4:56 | 3.7 |
| Gemini 2.5 Pro (PDF) | 9 | 6:41 | 6:04 | 7:30 | 5.7 |
| GPT-5.5 (Image) | 9 | 5:14 | 4:19 | 6:05 | 4.5 |
| DeepSeek-V4-Flash (Text) | 10 | 0:57 | 0:45 | 1:01 | 0.8 |

Note: Mean per assembly: mean duration of a run divided by 70. For Claude Haiku 4.5, Gemini 2.5 Pro and GPT-5.5, the first of the ten runs was taken from the comparison of the input representations (Section 5.4); its duration was not recorded.

（由 experiment_run_timestamps.md 计算。Haiku、Pro、GPT-5.5 有 9 次记录：第一次沿用输入方式比较时的运行，之后补跑 9 次（用户 25.12. 确认）。表号整理附录时再定。）

## 附录 E（只给名称，25.12.，5.4 引用）

Table E.x: Accuracy (%) with the designation only and with the documentation (P3, single run, 185 assemblies, 95 % BCa intervals in brackets)

| Model | Designation only | With documentation | Difference (pp) | p | Adjusted p |
| --- | --- | --- | --- | ---: | ---: |
| Claude Haiku 4.5 | 90.8 [86.5; 94.1] | 91.9 [87.4; 95.1] | −1.1 [−5.9; +4.3] | 0.7332 | 0.7332 |
| Claude Opus 4.8 | 80.0 [74.1; 84.9] | 97.3 [94.1; 98.9] | −17.3 [−23.8; −11.9] | 0.0002 | 0.0009 |
| Gemini 2.5 Flash | 83.2 [77.8; 87.6] | 95.1 [91.4; 97.8] | −11.9 [−17.3; −7.0] | 0.0001 | 0.0009 |
| Gemini 2.5 Pro | 94.1 [89.7; 96.8] | 96.8 [93.5; 98.9] | −2.7 [−6.5; +0.5] | 0.1469 | 0.2939 |
| GPT-5.5 | 85.9 [81.1; 90.3] | 93.0 [88.6; 96.2] | −7.0 [−11.9; −2.7] | 0.0004 | 0.0017 |
| DeepSeek-V4-Flash | 84.3 [78.9; 88.6] | 90.8 [85.9; 94.1] | −6.5 [−11.9; −2.2] | 0.0025 | 0.0074 |
| Mean | 86.4 | 94.1 | −7.7 | | |

Note: With documentation: native input of each model (Table 5.2). Adjusted p: Holm procedure over the six comparisons.

Table E.x: Mean accuracy (%) of the six models by type of designation (P3, single run)

| Designation | Assemblies | Designation only | With documentation |
| --- | ---: | ---: | ---: |
| Indicates an allowed class | 154 | 97.7 | 97.4 |
| Unspecific (e.g. "axis system", "handling") | 23 | 40.6 | 85.5 |
| Points to a class that is not allowed | 8 | 0.0 | 56.3 |

### 附录 E.5：开头加一句（27.12.，从 5.2 移来）

The bootstrap resamples were drawn separately from the two batches, whereas the jackknife used for the BCa correction treated all 185 assemblies as one group. This simplification is expected to have little effect.

Bootstrap 是从两批中分别抽取的，而 BCa 修正所用的 jackknife 把 185 个 BG 当作一整组。预计这一简化影响很小。

### 附录 E.5：表 E.6 新版（26.12.，由 tools/word_patch/table_pairwise.py 从旧表换算，数值不变）

Table E.6: Pairwise differences in accuracy between the configurations (percentage points) with unadjusted and adjusted p-values (185 assemblies)

| More accurate | Less accurate | Difference | 95 % interval | p | Adj. p | Significant |
| --- | --- | --- | --- | --- | --- | --- |
| **All assemblies (n = 185)** |  |  |  |  |  |  |
| Gemini 2.5 Pro | Claude Haiku 4.5 | 8.1 | 3.9 to 12.9 | 0.0001 | 0.0013 | yes |
| Gemini 2.5 Flash | Claude Haiku 4.5 | 6.6 | 2.8 to 11.2 | 0.0001 | 0.0013 | yes |
| Gemini 2.5 Pro | DeepSeek-V4-Flash | 6.0 | 2.3 to 10.5 | 0.0003 | 0.0027 | yes |
| Gemini 2.5 Flash | DeepSeek-V4-Flash | 4.5 | 1.3 to 8.7 | 0.0037 | 0.0258 | yes |
| Gemini 2.5 Pro | GPT-5.5 | 4.5 | 1.1 to 8.8 | 0.0102 | 0.0610 | no |
| GPT-5.5 | Claude Haiku 4.5 | 3.5 | −0.8 to 8.5 | 0.1337 | 0.5347 | no |
| Gemini 2.5 Flash | GPT-5.5 | 3.1 | −0.4 to 7.4 | 0.0830 | 0.4148 | no |
| DeepSeek-V4-Flash | Claude Haiku 4.5 | 2.1 | −1.3 to 6.2 | 0.2345 | 0.5812 | no |
| Gemini 2.5 Pro | Gemini 2.5 Flash | 1.5 | −0.8 to 3.8 | 0.1937 | 0.5812 | no |
| GPT-5.5 | DeepSeek-V4-Flash | 1.5 | −2.4 to 5.7 | 0.4563 | 0.5812 | no |
| **Unambiguous assemblies (n = 158)** |  |  |  |  |  |  |
| Gemini 2.5 Pro | Claude Haiku 4.5 | 6.5 | 2.2 to 12.0 | 0.0023 | 0.0230 | yes |
| Gemini 2.5 Pro | DeepSeek-V4-Flash | 5.3 | 1.4 to 10.3 | 0.0069 | 0.0621 | no |
| Gemini 2.5 Flash | Claude Haiku 4.5 | 4.9 | 1.1 to 9.6 | 0.0069 | 0.0621 | no |
| Gemini 2.5 Flash | DeepSeek-V4-Flash | 3.7 | 0.3 to 8.2 | 0.0357 | 0.2497 | no |
| GPT-5.5 | Claude Haiku 4.5 | 3.4 | −1.4 to 8.6 | 0.1966 | 0.9831 | no |
| Gemini 2.5 Pro | GPT-5.5 | 3.2 | −0.6 to 7.6 | 0.1041 | 0.6245 | no |
| GPT-5.5 | DeepSeek-V4-Flash | 2.1 | −2.1 to 6.7 | 0.3414 | 1.0000 | no |
| Gemini 2.5 Pro | Gemini 2.5 Flash | 1.6 | −1.1 to 4.2 | 0.2169 | 0.9831 | no |
| Gemini 2.5 Flash | GPT-5.5 | 1.6 | −2.0 to 5.9 | 0.4408 | 1.0000 | no |
| DeepSeek-V4-Flash | Claude Haiku 4.5 | 1.3 | −2.5 to 5.9 | 0.5075 | 1.0000 | no |
| **Ambiguous assemblies (n = 27)** |  |  |  |  |  |  |
| Gemini 2.5 Pro | Claude Haiku 4.5 | 17.0 | 5.9 to 34.5 | 0.0032 | 0.0323 | yes |
| Gemini 2.5 Flash | Claude Haiku 4.5 | 16.3 | 3.8 to 34.5 | 0.0064 | 0.0578 | no |
| Gemini 2.5 Pro | GPT-5.5 | 12.6 | 3.3 to 27.7 | 0.0140 | 0.1122 | no |
| Gemini 2.5 Flash | GPT-5.5 | 11.9 | 1.4 to 28.1 | 0.0375 | 0.2626 | no |
| Gemini 2.5 Pro | DeepSeek-V4-Flash | 10.4 | 2.7 to 26.3 | 0.0406 | 0.2626 | no |
| Gemini 2.5 Flash | DeepSeek-V4-Flash | 9.6 | 0.0 to 26.0 | 0.0628 | 0.3141 | no |
| DeepSeek-V4-Flash | Claude Haiku 4.5 | 6.7 | 0.0 to 22.1 | 0.1395 | 0.5578 | no |
| GPT-5.5 | Claude Haiku 4.5 | 4.4 | −9.3 to 21.9 | 0.5012 | 1.0000 | no |
| DeepSeek-V4-Flash | GPT-5.5 | 2.2 | −9.6 to 13.6 | 0.8578 | 1.0000 | no |
| Gemini 2.5 Pro | Gemini 2.5 Flash | 0.7 | −1.4 to 6.0 | 0.7518 | 1.0000 | no |

Note: Difference in percentage points between the mean accuracies over ten runs with prompt P3 and native input; 95 % BCa interval of the difference. An interval that includes zero means that the other configuration could also be more accurate. Significant: adjusted p < 0.05 after Holm correction over the ten comparisons within each group of assemblies.

（More accurate = 准确率较高的配置，Less accurate = 较低的配置。区间含 0 表示也可能是另一个更准确。）
