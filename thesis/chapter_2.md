# 2 State of the Art

[待写：章引言，2–3 句]

## 2.1 Functional Classification and Reuse | 功能分类与复用

### ① 主功能的概念

[待写] 主功能（Hauptfunktion）的定义：BG 在工艺中存在的目的。4.1.1 引用本节（Jonas 评论 42：„Currently open“）。
文献：主功能 / 功能建模的经典文献（待查）。

### ② 搬运技术的功能划分

[待写] 搬运技术的功能和装置分类，作为 Codebook 七个类别的依据。文献：Hesse & Malisa (2024)。

### ③ 分类与设计复用

[待写] 分类对复用和检索的作用；AI 辅助的 CAD 复用。文献：Fastabend et al. (2026b)。

## 2.2 Technical Documentation | 技术文档

### ① BG 文档的组成

[待写] 3D/CAD 视图、技术图纸、BOM、数据表；各自包含的信息。具体系统（Teamcenter、DFC）放 3.2。

## 2.3 LLMs and Multimodal Models | 大语言模型与多模态模型

### ① 基本原理

[待写] LLM 与多模态模型的工作方式。

### ② 文档输入方式

[待写] PDF、图片、文本输入的处理方式（Anthropic, 2026；Google, 2026）；OCR（Smith, 2007）。

### ③ 输出的非确定性

[待写] 温度参数、相同请求输出不同（Atil et al., 2024）。

## 2.4 Prompt Design | Prompt 设计

### ① 基本策略

[待写] Zero-shot、将规则写入 prompt、示例与例外。

### ② 措辞敏感性

[待写] 措辞或格式的细微变化会影响结果（Sclar et al., 2024）。为 5.3 的 P1–P4 提供背景。

## 2.5 Human Annotation and Reference Label | 人工标注与参考标签

### ① 参考标签的问题

[待写] 参考标签本身的错误和歧义（Beyer et al., 2020；Shankar et al., 2020）；允许标签集的思路。

### ② 标注者一致性：Krippendorff's α

[待写] α 的适用性（任意人数、不同标注者组合、名义数据）；阈值 0.800 可靠、0.667 初步结论。4.4、4.5.2 引用本节。需补 Krippendorff 原始文献。

## 2.6 Evaluation Metrics and Statistical Inference | 评价指标与统计推断（新增）

### ① 评价指标

[待写] Accuracy、Macro-Precision、Macro-Recall、Macro-F1 的定义和公式（从 5.2 移来，Jonas 评论 82）。文献：Sokolova & Lapalme (2009)；Opitz & Burst (2019)。

### ② Bootstrap 置信区间与 BCa

The bootstrap estimates the uncertainty of a statistic by repeatedly drawing samples of the same size with replacement from the observed data and recalculating the statistic for each resample (Efron & Tibshirani, 1993). The percentile interval uses the 2.5th and 97.5th percentiles of the resampled values. When the sampling distribution is skewed or bounded, for example for accuracies close to 100 %, this interval can be shifted. The bias-corrected and accelerated (BCa) interval corrects for this with two quantities: a bias correction z₀, derived from the share of resampled values below the point estimate, and an acceleration a, which captures the skewness and is estimated by the jackknife, that is, by recalculating the statistic with one observation left out at a time (Efron, 1987).

Bootstrap 通过从观测数据中有放回地反复抽取同样大小的样本，并对每个样本重新计算统计量，来估计统计量的不确定性（Efron & Tibshirani, 1993）。百分位区间取重抽样值的第 2.5 和第 97.5 百分位。当抽样分布偏斜或有界时（例如准确率接近 100 %），这个区间会偏移。BCa（偏差校正和加速）区间用两个量来修正：偏差校正 z₀，由重抽样值中低于点估计的比例得出；加速度 a，反映偏斜程度，用 jackknife 估计，即每次去掉一个观测值重新计算统计量（Efron, 1987）。

### ③ 差异的显著性

Two configurations can be compared by calculating the difference of their values in each resample, with both evaluated on the same resampled items (Koehn, 2004; Berg-Kirkpatrick et al., 2012). If the 95 % interval of these differences excludes zero, the difference is significant at the 5 % level. Overlapping intervals of the individual values do not imply that the difference is not significant, so the interval of the difference is required.

比较两个配置时，可在每次重抽样中计算两者数值之差，两者在同一批重抽样的样本上评估（Koehn, 2004；Berg-Kirkpatrick et al., 2012）。如果这些差值的 95 % 区间不包含 0，则差异在 5 % 水平上显著。两个单独区间重叠并不意味着差异不显著，因此需要差值的区间。

### ④ 多重比较

When many comparisons are made, the probability that at least one of them appears significant by chance increases. The Holm procedure adjusts the p-values of a family of comparisons so that this probability remains at the chosen level, while being less conservative than the Bonferroni correction (Holm, 1979; Bender & Lange, 2001).

进行多次比较时，至少有一个比较因偶然而显得显著的概率会增大。Holm 方法调整一组比较的 p 值，使这一概率保持在设定水平，同时比 Bonferroni 校正不那么保守（Holm, 1979；Bender & Lange, 2001）。（回应 Jonas 评论 85：校正的目的）

## 2.7 Related Work and Research Gap | 相关研究与研究空缺（原 2.6）

### ① LLM 在机械设计与 CAD 分类中的应用

[待写] Meltzer et al. (2024)；Elhambakhsh et al. (2025)；Grandi & Riquelme (2025)；Gao et al. (2027)；Liu et al. (2026)；Shahwan et al. (2015)。

### ② 研究空缺

[待写] 缺少：按主功能对工业 BG 分类、基于真实文档、人与 LLM 在同一规则下比较、并显式处理歧义 → 引出 1.3 的研究问题。

---

## 待处理
- 2.1 主功能的经典文献；Krippendorff 原始文献；Efron (1987) 加入参考文献。
- 2.6 ① 公式从 5.2 移来后，5.2 只保留怎么用。
- 新增 2.6 后，原 2.6 改为 2.7，全文引用需检查。
