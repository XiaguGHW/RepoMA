# 第 1–3 章提纲（预建，17.12.2026）

状态：三章在 Word 里目前只有标题和占位文字（„The body of Chapter …“）。本文件规划每节写什么、
从第 4/5 章移过来什么、对应哪些 Jonas 评论、可用哪些文献。尚未写正文。
相关文件：`Entwurf_1.3_Forschungsfragen.md`、`Gliederung_Kapitel5_R3.md`（第 5 章和第 4 章待改）。

Jonas 评论 25：„Would also be valuable, to have chapter 1–3“ —— 已回复“之后补上”。

---

## 第 1 章 Introduction

### 1.1 Motivation and Industrial Context
- 专用机械制造（Sondermaschinenbau）里复用已有 BG 能省时间和成本，但实际很少系统地做；
  项目之间的知识传递零散、不完整。
- 按主功能分类 BG，是让 BG 可检索、可复用的重要一步。
- 人工分类耗时，规模大时不现实 → LLM 可以不经训练、按文字规则分类，是否可行是本文的出发点。
- 可用文献（ICED 参考文献里已有）：Brière-Côté et al. (2010)、Karhunen et al. (2024)、
  Mustonen & Harkonen (2024)、Løkkegaard et al. (2023)、Fastabend et al. (2026a)。

### 1.2 Problem Statement
- 功能带有主观性，难以给出唯一的“正确答案”；有些 BG 按文档可以合理地归入不止一个类别
  （为 RQ2 和第 4 章的单义/多义铺垫，这里不用这两个术语）。
- 文档类型多样（CAD 视图、图纸、BOM、数据表），质量参差不齐。
- 缺少：可靠的参考标签、人与 LLM 在同一规则下的直接比较。

### 1.3 Objectives and Research Questions
- 见 `Entwurf_1.3_Forschungsfragen.md`（目标 + RQ1–RQ3，RQ4 待定）。

### 1.4 Structure of the Thesis
- 每章一句；最后写（结构定稿后）。

---

## 第 2 章 State of the Art

### 2.1 Functional Classification and Reuse
- 主功能（Hauptfunktion）的概念；4.1.1 引用了这一节（评论 42：„Currently open“，已回复“之后补上”）。
- 搬运技术（Handhabungstechnik）的功能分类，作为 Codebook 类别的依据：Hesse & Malisa (2024)。
- 设计复用与分类：Fastabend et al. (2026b)（AI 辅助的 CAD 复用综述）。

### 2.2 Technical Documentation
- BG 文档的组成：3D/CAD 视图、图纸、BOM、数据表；不同来源和质量。
- 具体系统（Teamcenter、DFC）不在这里，放 3.2。

### 2.3 LLMs and Multimodal Models
- LLM 和多模态模型的基本原理；PDF / 图片 / 文本输入的处理方式（Anthropic 2026、Google 2026 的文档）。
- OCR（Tesseract：Smith 2007）。
- 输出的非确定性、温度参数（Atil et al. 2024）。

### 2.4 Prompt Design
- Zero-shot、规则写进 prompt、示例；措辞敏感性（Sclar et al. 2024）。
- 为 5.3 的 P1–P4 提供理论背景。

### 2.5 Human Annotation and Reference Label
- 人工标注、参考标签（ground truth）的问题：标签噪声、歧义（Beyer et al. 2020、Shankar et al. 2020）。
- Krippendorff's α 及阈值 0.800 / 0.667（4.4、4.5.2 引用这里）。需补 Krippendorff 的原始文献。
- 允许标签集（allowed label set）的思路。

### 2.6（新增）Evaluation Metrics and Statistical Inference
- 从 5.2 移过来（评论 82：„kommt in St.d.T“）：Accuracy、Macro-Precision/Recall/F1 的定义和公式
  （Sokolova & Lapalme 2009、Opitz & Burst 2019）。
- Bootstrap 置信区间；percentile 与 BCa 的区别和原理（偏差修正 z₀、加速度 a）
  （Efron & Tibshirani 1993；需补 Efron 1987 原文）。
- 显著性：同一组抽样上的差值区间，不含 0 即显著；不能只看单个区间是否重叠
  （Koehn 2004、Berg-Kirkpatrick et al. 2012）。
- 多重比较：Holm 校正的目的（控制做多次比较时出现偶然显著的概率，评论 85）（Holm 1979、Bender & Lange 2001）。
- 编号：插在 2.5 之后，原 2.6 顺延为 2.7。

### 2.7 Related Work and Research Gap（原 2.6）
- LLM 用于机械设计和 CAD 分类：Meltzer et al. (2024)、Elhambakhsh et al. (2025)、Grandi & Riquelme (2025)、
  Gao et al. (2027)、Liu et al. (2026)、Shahwan et al. (2015)。
- 研究缺口：按主功能对工业 BG 分类、基于真实文档、与人在同一规则下比较、并显式处理歧义 → 引出 RQ。

---

## 第 3 章 Methodology

### 3.1 Industrial Partner
- Bosch Manufacturing Solutions（BMG）、专用机械制造、搬运技术领域。

### 3.2 Situation Analysis
- 现在 BG 文档怎么存、怎么找：Teamcenter（PLM）和 DFC 的介绍——从 4.2 移过来（评论 35，已回复）。
- 移过来后：4.1.2 中 „Teamcenter or DFC (Section 4.2)“ 改为 Section 3.2；4.2 只留数据来源一句。
- 现状问题：复用依赖个人经验，检索困难。

### 3.3 Research Approach
- 研究流程图（类似 ICED 的方法图）：Codebook → 工作坊人工分类 → LLM 实验 → review 形成参考标签 → 评估。
- RQ 与方法的对应：RQ1 → 第 4 章（Codebook、工作坊、α）；RQ2 → 5.6；RQ3 → 5.3、5.4；RQ4 → 时间和成本。

---

## 需要补的文献
- Krippendorff（α 的原始文献）
- Efron (1987)（BCa）
- Hesse & Malisa (2024)、Fastabend et al. (2026a/b) 等 ICED 中的文献（第 1、2 章）
- 主功能 / 功能建模的经典文献（2.1），待查
