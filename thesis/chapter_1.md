# 1 Introduction

[待写：章引言，2–3 句，说明本章内容]

## 1.1 Motivation and Industrial Context | 动机与工业背景

### ① 复用的价值与现状

[待写] 专用机械制造中复用已有 BG 可节省时间和成本，但很少系统地进行；项目之间的知识传递零散、不完整。
文献：Brière-Côté et al. (2010)、Karhunen et al. (2024)、Mustonen & Harkonen (2024)、Løkkegaard et al. (2023)。

### ② 按主功能分类的作用

[待写] 按主功能分类是让 BG 可检索、可复用的重要一步（Fastabend et al., 2026a）。人工分类耗时，规模大时不现实。

### ③ LLM 的机会与研究项目

[待写] LLM 无需训练数据、可按文字规则分类；本文所属的研究项目（4.2 中 „the research project outlined in Section 1.1“ 引用这里，需介绍）。

## 1.2 Problem Statement | 问题陈述

### ① 功能的主观性与歧义

[待写] 功能带有主观性，难以给出唯一的正确答案；有些 BG 按文档可以合理地归入不止一个类别（不用“单义/多义”术语，第 4 章再定义）。

### ② 文档的多样性

[待写] 文档类型多样（CAD 视图、图纸、BOM、数据表），完整程度不一。

### ③ 研究空缺

[待写] 缺少可靠的参考标签，也缺少人与 LLM 在同一规则下的直接比较（详见 2.7）。

## 1.3 Objectives and Research Questions | 研究目标与研究问题

### ① 研究目标

The objective of this thesis is to evaluate whether LLMs can classify industrial assemblies by their main function on the basis of their technical documentation as reliably as human engineers.

本文的目标是评估 LLM 能否像人类工程师一样可靠地，依据技术文档按主功能对工业 BG 进行分类。

### ② 研究问题

- **RQ1:** How can assemblies be classified by main function in a consistent, rule-based way, and how consistently do humans apply these rules?
- **RQ2:** How accurately do LLMs classify assemblies compared with human annotators, including assemblies whose documentation supports more than one class?
- **RQ3:** How do prompt design and input representation affect the classification accuracy?
- **RQ4（待定）:** What effort, in terms of time and cost, does LLM-based classification require compared with manual classification?

- RQ1：怎样按主功能对 BG 做一致的、基于规则的分类？人在应用这些规则时一致性如何？
- RQ2：与人工相比，LLM 的分类准确率如何？包括文档支持多个类别的 BG。
- RQ3：prompt 设计和输入方式如何影响分类准确率？
- RQ4（待定）：与人工分类相比，LLM 分类在时间和成本上需要多少投入？

## 1.4 Structure of the Thesis | 论文结构

[待写，最后写] 每章一句：第 2 章现状与基础，第 3 章方法，第 4 章分类框架与参考标签，第 5 章 LLM 实验，第 6 章讨论/总结。

---

## 待处理
- 1.1 ③：研究项目的名称和范围（问 Jonas 或查项目资料）。
- RQ4 是否保留。
- 1.4 等全文结构定稿后写。
