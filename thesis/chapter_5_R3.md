# 5 Experimental Evaluation（新版草稿，R3 / 185 BG / BCa）

状态：第 5 章重写的工作稿（替代旧的 chapter_5.md）；结构见 `Gliederung_Kapitel5_R3.md`。
格式：英文正文后附中文。章首和 5.1 已于 17.12.2026 定稿（待你通读）；5.2 起为草稿。
定稿后整体搬进 Word（第 5 章重写幅度大，不逐句做修订标记，改为在评论里说明）。

The LLM-based classification is evaluated in this chapter against the reference labels established in Chapter 4 and finalised after the experiments. After the experimental design, the reference labels, metrics and statistical methods are described. The chapter then compares the prompt variants and the input representations, examines the variability across repeated runs, compares the LLMs with the human annotators and with each other, and analyses the errors. It concludes by comparing the cost and processing time with those of the human classification.

本章以第 4 章建立、并在实验后最终确定的参考标签为基准，评估基于 LLM 的分类。先介绍实验设计，再说明参考标签、指标和统计方法。随后比较各 prompt 变体和输入方式，考察重复运行之间的波动，将 LLM 与人工标注者以及 LLM 之间相互比较，并分析错误。最后将成本和处理时间与人工分类进行比较。

---

## 5.1 Experimental Design | 实验设计

### ① 数据集与排除的 14 个 BG

The experiments are based on the 199 assemblies of the dataset. Fourteen assemblies from the first batch, two per class, were used to develop the prompts: they served for a preliminary experiment on the output format and for refining the wording of the prompt variants P1–P4. Because the prompts were adapted to them, they were excluded from the evaluation, which therefore covers 185 assemblies. All results refer to the final reference labels described in Section 5.2.

实验基于数据集中的 199 个 BG。第一批中每类取 2 个、共 14 个 BG 用于开发 prompt：既做了输出格式的预实验，也用来调整 P1–P4 的措辞。由于 prompt 是针对它们调整的，这 14 个 BG 不参与评估，因此评估共涉及 185 个 BG。所有结果均以 5.2 节所述的最终参考标签为准。

### ② 输出格式

In the preliminary experiment, Gemini 2.5 Pro classified the 14 assemblies in four output formats, which required either only the primary class or additional information such as alternative classes and an assessment of ambiguity. The format requiring only the primary class achieved results at least as good as those of the other formats. It corresponds to the codebook rule of assigning one class to each assembly and allows predictions to be evaluated directly against the allowed label sets, so all experiments adopted this format. Alternative classes could optionally be given in case of ambiguity; they were rarely used and are not considered in the evaluation. In addition to the predicted class, each response contained the data used and a justification of the decision.

预实验中，Gemini 2.5 Pro 按四种输出格式对这 14 个 BG 分类：有的只要求主类别，有的还要求备选类别和歧义判断等附加信息。只要求主类别的格式效果至少不比其他格式差。它符合 Codebook“每个 BG 给一个类别”的规则，也能直接与允许标签集比较，因此所有实验都采用这种格式。有歧义时可以选填备选类别，但很少使用，评估中也不考虑。除预测类别外，每个回答还包含所用的资料和判断理由。

### ③ 模型、配置与运行次数

Six models from four providers were used: Claude Haiku 4.5 and Claude Opus 4.8 (Anthropic), Gemini 2.5 Flash and Gemini 2.5 Pro (Google), GPT-5.5 (OpenAI) and DeepSeek-V4-Flash (DeepSeek) (access and model versions in Appendix B). Each model classified all 185 assemblies once with each of the four prompt variants, using its native input representation (PDF for the Gemini and Claude models, images for GPT-5.5 and text for DeepSeek-V4-Flash), and once with prompt P3 in each input representation it supports (overview in Appendix [X]). To assess the variability of the outputs, one configuration per model was run ten times: prompt P3, which contains the same codebook rules as given to the human annotators, with the native input representation of the model. Claude Opus 4.8 was run only once per configuration because of its cost. The comparisons were first carried out on the 115 assemblies of the first batch and later extended to all 185 assemblies; all reported values refer to the 185 assemblies.

共使用了四家公司的六个模型：Claude Haiku 4.5 和 Claude Opus 4.8（Anthropic）、Gemini 2.5 Flash 和 Gemini 2.5 Pro（Google）、GPT-5.5（OpenAI）以及 DeepSeek-V4-Flash（DeepSeek）（访问方式和模型版本见附录 B）。每个模型都用其原生输入方式（Gemini 和 Claude 用 PDF、GPT-5.5 用图片、DeepSeek-V4-Flash 用文本），以四个 prompt 变体各对全部 185 个 BG 分类一次；并用 prompt P3 在它支持的每种输入方式下各运行一次（概览见附录 [X]）。为评估输出的波动，每个模型选一个配置运行十次：prompt P3（包含与人工标注者相同的 Codebook 规则）加该模型的原生输入方式。Claude Opus 4.8 因成本较高，每个配置只运行一次。这些比较最初在第一批的 115 个 BG 上进行，后来扩展到全部 185 个；文中所有数值均基于 185 个 BG。

### ④ 技术设置

A separate request was submitted for each assembly, with no information carried over from earlier requests. The temperature was set to 0 for all models that support this parameter; GPT-5.5 only allows its default temperature. As the codebook rules define a correct class for each assembly, the aim is to obtain the most probable output and to limit variation between outputs, while a temperature of 0 also supports reproducibility. Even so, identical requests can produce different outputs (Atil et al., 2024). Requests that returned an empty output were identified after each run and repeated individually, so that a valid output containing one of the seven class names was available for every assembly. All documents of an assembly were sent in a single request. For assemblies with extensive documentation, the request size limits of the platforms required the documents to be shortened; the same procedure was used for the PDF and the image representation, so that both received the same content and differed only in the format: multi-page documents were truncated, which mainly affected long supplier catalogues and manuals, and the pages actually sent were logged. The extracted text was small enough to be sent in full in every case. The token usage of each request was recorded for the cost analysis.

每个 BG 单独提交一个请求，不带入之前请求的任何信息。所有支持该参数的模型温度都设为 0；GPT-5.5 只允许默认温度。由于 Codebook 规则为每个 BG 规定了正确类别，目标是得到最可能的输出、减少输出之间的差异，温度 0 也有助于结果复现。尽管如此，相同的请求仍可能得到不同的输出（Atil et al., 2024）。每次运行后找出返回空输出的请求并单独重发，因此每个 BG 都有一个包含七个类名之一的有效输出。一个 BG 的所有文档在一个请求中发送。文档较多的 BG 受平台请求大小限制，需要截短文档；PDF 和图片输入采用相同的做法，使两者内容相同、只有格式不同：截短多页文档（主要涉及较长的供应商目录和手册），实际发送的页数均有记录。提取出的文本较小，在所有情况下都能完整发送。每个请求的 token 用量都记录下来，用于成本分析。

### 与 Word 旧版（r25）相比的修改

章首
- 删去“先报告 prompt 和输入方式的选择（selection）”“最终配置的稳定性”“各歧义 regime 下的表现”，改为平行比较的顺序：prompt 与输入方式比较 → 重复运行的波动 → 与人工及 LLM 之间的比较 → 错误分析 → 成本与时间。
- 参考标签改为“第 4 章建立、实验后最终确定”。

5.1
- 标题 Setup and Configurations → Experimental Design。
- ①：14 个 BG 的用途改为“开发 prompt：输出格式预实验 + 调整 P1–P4 措辞”（原文只说预实验）；删去 primary set / supplementary set 的定义（第 5 章不再按两批分开报告）；保留“结果以 5.2 的最终参考标签为准”。
- ②：输出格式段基本保留；“exactly one class”改为“one class”；把“回答还包含所用资料和理由”移到这一段。
- ③：删去“各阶段依次进行、在主集上选择、主集结果可能偏乐观、用补充集检验”整段（Cawley & Talbot, 2010 的引用随之不再使用，可从参考文献删去）；改为说明每个模型做了哪些配置、哪个配置跑十次及原因、Opus 只跑一次；补一句“比较最初在 115 个上做，后扩展到 185 个”。
- 表 5.1：旧表“实验阶段”（115 / 70 / 阶段顺序）删除；新的配置概览表放附录（17.12. 定，符合 Jonas 评论 77），正文写“overview in Appendix [X]”。第 5 章后面的表号依次前移。
- ④：截短说明合并为一句，PDF 与图片同一做法，并说明原因（内容相同、只差格式）；新增“文本都能完整发送”；新增“相同请求仍可能输出不同（Atil et al., 2024）”（原在旧 5.1 第二段）；“图片输入的截短”不再放在 5.4。
- Jonas 评论：98（14 个 BG 的用途）、99（现在 185 个 BG 都是十次运行）、77（旧表移除）可据此回复。

---

## 5.2 Reference Labels, Metrics and Statistical Analysis | 参考标签、指标与统计方法

### ① 实验后的参考标签复核

After the LLM experiments, the reference labels were reviewed once more, after an initial check by the author. Every combination of an assembly and a label assigned to it, whether by a participant or by an LLM configuration, was reviewed. Two reviewers judged each combination independently as admissible or inadmissible, based on whether the label can be justified by applying the codebook rules to the documentation of the assembly. They did not know whether a label had been assigned by humans, by LLMs or by both. If both reviewers agreed, their judgment applied; otherwise, a third reviewer decided. Of the 382 combinations of assembly and label, the two reviewers agreed in 97.6 %, corresponding to a Krippendorff's α of 0.952 (95 % interval [0.917; 0.983]); the nine disagreeing cases were resolved by the third reviewer. In total, 213 labels were rated admissible and 169 inadmissible. The admissible labels form the allowed label set of an assembly. The previous primary label was retained if it remained admissible; otherwise, the first admissible label became the primary label. Assemblies with only one admissible label are unambiguous, assemblies with several admissible labels are ambiguous.

LLM 实验之后，在作者初步核对的基础上，对参考标签再次复核。每个“BG-标签”组合都经过复核，标签无论来自参与者还是 LLM 配置。两名复核者独立判断每个组合是“允许”还是“不允许”，标准是：把 Codebook 规则套用到该 BG 的文档上，这个标签能否成立。复核者不知道某个标签是人工、LLM 还是两者都给出的。两人一致即采用；不一致时由第三名复核者决定。在 382 个“BG-标签”组合中，两名复核者在 97.6 % 的情况下一致，对应 Krippendorff's α 为 0.952（95 % 区间 [0.917; 0.983]）；9 个不一致的情况由第三名复核者裁定。共有 213 个标签被判为允许，169 个为不允许。允许的标签构成该 BG 的允许标签集。原主标签若仍被允许则保留，否则取第一个允许的标签作为主标签。只有一个允许标签的 BG 为单义，有多个允许标签的为多义。

### ② 最终分布

According to the final reference, 105 of the 185 assemblies fall into regime E1, 53 into E2 and 27 into M. In the following, regimes E1 and E2 are combined as unambiguous assemblies (158), since each has exactly one allowed label, and regime M forms the ambiguous assemblies (27). Table 5.1 shows their distribution across the classes. Combined unit is among the allowed labels of 17 of the 27 ambiguous assemblies; the most frequent combinations are Combined unit with Linear unit and Combined unit with Robot (five assemblies each), followed by Gripper with None of the available classes (four assemblies).

按最终参考标签，185 个 BG 中 105 个属于 E1，53 个属于 E2，27 个属于 M。下文把 E1 和 E2 合称为单义 BG（158 个），因为它们都只有一个允许标签；M 即多义 BG（27 个）。表 5.1 给出它们在各类别中的分布。27 个多义 BG 中，有 17 个的允许标签包含 Combined unit；最常见的组合是 Combined unit 与 Linear unit、Combined unit 与 Robot（各 5 个），其次是 Gripper 与 None of the available classes（4 个）。

Table 5.1: Evaluated assemblies by class and ambiguity (final reference, primary label)

| Class | E1 | E2 | Unambiguous | Ambiguous (M) | Total |
| --- | ---: | ---: | ---: | ---: | ---: |
| Gripper | 13 | 11 | 24 | 4 | 28 |
| Linear unit | 17 | 7 | 24 | 3 | 27 |
| Rotary unit | 13 | 6 | 19 | 7 | 26 |
| Robot | 23 | 0 | 23 | 5 | 28 |
| Multi-axis system (Gantry) | 12 | 4 | 16 | 5 | 21 |
| Combined unit | 4 | 21 | 25 | 3 | 28 |
| None of the available classes | 23 | 4 | 27 | 0 | 27 |
| Total | 105 | 53 | 158 | 27 | 185 |

表 5.1：按类别和歧义情况划分的评估 BG（最终参考标签，按主标签计）

### ③ 指标

The main metric is the allowed-label-set accuracy, hereafter accuracy (Section 2.6): a prediction counts as correct if it is contained in the allowed label set of the assembly. It is reported for all assemblies and separately for the unambiguous and the ambiguous assemblies. For the configurations with ten runs, the accuracy is calculated per run and averaged over the runs; the standard deviation across the runs describes their variability. For the unambiguous assemblies, which have a single allowed label, macro-averaged precision, recall and F1 are reported in addition; classes that a configuration never predicts are excluded from the macro precision. The human annotators are evaluated with the same metric: for each assembly, the share of admissible judgments is calculated, and these shares are averaged over the assemblies, so that each assembly enters with equal weight regardless of its number of judgments. The metric can be read as the expected accuracy of a single annotation of a randomly selected assembly. As a reference point, a classifier that chooses one of the seven classes at random reaches an expected accuracy of 16.4 % on all assemblies, 14.3 % on the unambiguous and 29.1 % on the ambiguous assemblies (Appendix [Y]). As most ambiguous assemblies have two allowed labels, the chance level on this subset is about twice as high, so accuracies on unambiguous and ambiguous assemblies are not directly comparable.

主要指标是允许标签集准确率，下文简称准确率（2.6 节）：预测类别在该 BG 的允许标签集中即算正确。分别报告全部 BG、单义 BG 和多义 BG 上的值。对运行十次的配置，每次运行单独计算准确率再取平均；运行之间的标准差反映波动。对只有一个允许标签的单义 BG，另外报告宏平均的 precision、recall 和 F1；某配置从未预测的类别不计入宏 precision。人工标注者用同一指标评估：对每个 BG 计算允许判断所占比例，再在所有 BG 上取平均，这样每个 BG 不论判断次数多少都等权。该指标可理解为随机选一个 BG、随机取一次标注时的期望准确率。作为参照，从七个类别中随机选一个的分类器，期望准确率在全部 BG 上为 16.4 %，在单义 BG 上为 14.3 %，在多义 BG 上为 29.1 %（附录 [Y]）。由于大多数多义 BG 有两个允许标签，这一子集上的随机水平约高出一倍，因此单义和多义 BG 上的准确率不能直接比较。

（回应 Jonas 评论 103：随机分类的基线；计算见附录 [Y]。）

### ④ 统计方法

With 185 assemblies, the results could change noticeably if other assemblies had been selected. 95 % bootstrap confidence intervals are therefore reported for all accuracies, including those of single runs (Efron & Tibshirani, 1993). In each of 2,000 resamples, the assemblies were drawn with replacement, separately within the two batches of 115 and 70 assemblies, and each drawn assembly entered together with all its LLM predictions and human judgments. All configurations and the human annotators were evaluated on the same resamples. The intervals are bias-corrected and accelerated (BCa) intervals (Section 2.6), with the acceleration estimated by leaving out one assembly at a time; this jackknife does not take the stratification into account, which is a minor simplification. The macro-averaged metrics are reported as point estimates.

185 个 BG 的样本量下，如果选的是其他 BG，结果可能会明显不同。因此对所有准确率（包括单次运行的）报告 95 % bootstrap 置信区间（Efron & Tibshirani, 1993）。在 2,000 次重抽样中，分别在 115 和 70 两批内有放回地抽取 BG，每个抽到的 BG 连同它的全部 LLM 预测和人工判断一起进入计算。所有配置和人工标注者都在同一组重抽样上评估。区间采用 BCa 区间（2.6 节），加速度通过每次去掉一个 BG 来估计；这个 jackknife 没有考虑分层，是一个小的简化。宏平均指标只报告点估计。

Differences between two configurations, or between a configuration and the human annotators, were calculated in each resample on the same assemblies, and a BCa interval was formed for the differences (Koehn, 2004; Berg-Kirkpatrick et al., 2012). A difference is considered significant if its 95 % interval does not contain zero. The corresponding two-sided p-values were obtained by inverting the BCa interval. To account for multiple comparisons, the p-values were adjusted with the Holm procedure (Holm, 1979) separately for each family of comparisons, that is, for the comparisons with the human annotators and for the pairwise comparisons between the LLMs, each within all, unambiguous and ambiguous assemblies (Bender & Lange, 2001).

两个配置之间、或某个配置与人工标注者之间的差异，在每次重抽样中于同一批 BG 上计算，并对差值构造 BCa 区间（Koehn, 2004；Berg-Kirkpatrick et al., 2012）。差值的 95 % 区间不包含 0 即视为显著。对应的双侧 p 值通过反推 BCa 区间得到。为处理多重比较，p 值按比较组分别用 Holm 方法校正（Holm, 1979）：与人工标注者的比较、LLM 两两之间的比较，各自在全部、单义和多义 BG 中分组校正（Bender & Lange, 2001）。

### 与 Word 旧版（r25）相比的修改

- 标题：Ground Truth Revision and Evaluation Metrics → Reference Labels, Metrics and Statistical Analysis。
- ① 复核：旧文是作者一人复核“有配置预测出允许集之外类别的 BG”，并列出具体改动（两个主标签改动、7 个 BG 移入 M、3 个 M 改了允许集、199 个 BG 上 E1 117 / E2 47 / M 35）。新文改为 R3 的复核：所有“BG-标签”组合、两人独立盲审、第三人裁定，附一致性（382 组合、97.6 %、α 0.952、9 个分歧、213 / 169）；作者初步核对（R2）一句带过；补充主标签和单义 / 多义的确定规则。旧文中逐条列出的改动删去。
- ② 分布：数字换成 R3、185 个 BG：E1 105 / E2 53 / M 27；E1 和 E2 合称单义（158），M 为多义（27）。表格从“主集 / 补充集 × E1/E2/M”改为“类别 × E1 / E2 / 单义 / 多义”，表号由 5.2 变为 5.1。新增多义 BG 中 Combined unit 和常见组合的说明。
- ③ 指标：删去式 5.1–5.3（Allowed Accuracy、Allowed Precision/Recall、Strict Macro-F1）及“只报 strict F1”的说明，公式移到 2.6（评论 82）。不再区分 Allowed / Strict：准确率分全部 / 单义 / 多义；宏指标只在单义 BG 上算。新增人工按 BG 平均的准确率（评论 100）、十次运行的平均与标准差、随机基线 16.4 %（评论 103）。
- ④ 统计：百分位区间 → BCa；新增按两批分层抽样、所有配置和人工共用同一组抽样（评论 95）、jackknife 的简化；宏指标不做 bootstrap（评论 83 的除零问题由此不存在）。差异检验：旧文为四个指标各 6 对比较的 paired bootstrap p 值 + Holm；新文为 BCa 差值区间 + 由 BCa 反推的 p 值 + Holm，按“比较类型 × 全部/单义/多义”分组（评论 85、96）。Miller (2024) 不再引用（若想保留，可放在 bootstrap 那句）。
- 已回应 / 可回复的 Jonas 评论：82、83、85、95、100、103；94（strict F1）、102（185 只报 Accuracy）随新指标消失。

## 待办：Jonas 评论 103（旧 5.6 表 5.6 上）
- 随机基线分开给出（放附录小表，正文一句引用）：全部 16.4 %（213 ÷ 1295）、单义 14.3 %（1/7）、多义 29.1 %（55 ÷ 189）。
- 只看名称的分类（计划 18.12. 做）：P3（加一句“只提供名称”）、单次运行、185 BG，输入只有德文和英文名称；模型：五个主模型（可加 Opus 4.8）；沿用文本输入流程，每个 BG 生成只含名称的 txt。评估：准确率（全部/单义/多义，BCa）+ 与同一模型完整文档结果的差值区间。结果放 5.4 输入方式比较或附录。

## 待办：旧版中“四个模型 / 四个最终配置”的各处（改为六个模型比较、五个十次运行配置）
- 5.3：表 5.3（四个模型、PDF）→ 六个模型、原生输入、185 BG；“P3 比 P2 高 3.7–8.8 个百分点”“四个模型平均在 P3 最高”重写。
- 5.4：“图片输入对四个模型都最差，低 9–14 个百分点”“四个模型共 129 个错误，其中 80 个为图片输入”按 185 BG 重算。
- 5.5：“根据 5.3、5.4 选出四个最终配置”→ 五个十次运行配置（规则确定，非选择）；“不足以给四个配置排名”按 Holm 结果重写。
- 原 5.6：“四个配置 Strict Accuracy 相差 1.4 个百分点”删去，并入 5.5。
- 5.7：图 5.1 混淆矩阵 → 五个配置 + 人工（Excel KM_ 表）；0804EN7325“40 次中 38 次 Gantry”→ 50 次重数；0804GE7738 的例子按六个模型核对。
- 5.9 小结：“四个最终配置在主集上 89.7–96.4 %”换成新数字；第 6 章、摘要统一。

---

## 附录 [X]（配置概览，从 5.1 移来）

Table [X]: Configurations evaluated on the 185 assemblies

| Model | Provider | Prompt comparison P1–P4 (one run each) | Input comparison with P3 (one run each) | Ten runs |
| --- | --- | --- | --- | --- |
| Gemini 2.5 Pro | Google | PDF | PDF, image, text | P3, PDF |
| Gemini 2.5 Flash | Google | PDF | PDF, image, text | P3, PDF |
| Claude Haiku 4.5 | Anthropic | PDF | PDF, image, text | P3, PDF |
| Claude Opus 4.8 | Anthropic | PDF | PDF, image, text | – |
| GPT-5.5 | OpenAI | image | image, text | P3, image |
| DeepSeek-V4-Flash | DeepSeek | text | text | P3, text |

表 [X]：在 185 个 BG 上评估的配置（列：模型 | 提供方 | prompt 比较 P1–P4（各一次）| 用 P3 的输入方式比较（各一次）| 十次运行）

---

## 附录 [Y]（随机基线，回应评论 103）

For a classifier that assigns one of the |C| = 7 classes uniformly at random, the probability of a correct prediction for assembly i is |A_i| / |C|, where A_i is its allowed label set. The expected accuracy of a subset G of assemblies is the mean of these probabilities:

E[Acc_G] = (1 / |G|) · Σ_{i ∈ G} |A_i| / |C|

对于从 |C| = 7 个类别中均匀随机选一个的分类器，BG i 被判对的概率是 |A_i| / |C|，A_i 为它的允许标签集。一组 BG（G）的期望准确率就是这些概率的平均值（公式同上）。

Table [Y]: Expected accuracy of random class assignment

| Assemblies | Number | Allowed labels in total | Expected accuracy |
| --- | ---: | ---: | ---: |
| Unambiguous | 158 | 158 | 14.3 % |
| Ambiguous | 27 | 55 | 29.1 % |
| All | 185 | 213 | 16.4 % |

表 [Y]：随机分配类别的期望准确率（列：BG 组 | 数量 | 允许标签总数 | 期望准确率）。多义 BG 中 26 个有 2 个允许标签，1 个有 3 个。
