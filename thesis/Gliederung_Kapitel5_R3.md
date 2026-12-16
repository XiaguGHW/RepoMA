# 第 5 章新结构提纲（R3 / 185 / BCa）

状态：草案，待确认三点（见末尾）。文档尚未修改。

对应关系：R3 中 E1 + E2 = 单义 U（158），M = 多义 A（27）。第 4 章继续用 E1/E2/M 描述 review 结果，第 5 章只用 U / A。

## 5.1 Setup and Configurations（小改）
- 199 BG：14 个用于开发 prompt（输出格式预实验 L1–L4，以及调试 P1–P4 的措辞），不参与评估；115 个用于选择配置；185 个（115 + 70）用于最终评估。
- 14 个 BG 的用途（已确认）：只用于 L1–L4 输出格式预实验和 P1–P4 措辞调试，不用于 Codebook 定义的校准。（Jonas 的 ICED 论文写的是 calibrate the class definitions and the prompt，与此不完全一致。）
- 建议句：Fourteen assemblies from the first batch, two per class, were used to develop the prompts: they served for a preliminary experiment on the output format and for refining the wording of the prompt variants P1–P4. Because the prompts were adapted to them, they were excluded from the evaluation.
- 表 5.1 → 附录（评论 77）。

## 5.2 Reference Labels and Evaluation Metrics（重写）
- 参考标签 R3；表 5.2 改为类别 × U / A。
- LLM：Allowed-label-set Accuracy（全部 / U / A）；Macro-P/R/F1 只在 U 上（Allowed = Strict）。
- 人工：按 BG 平均的 Accuracy（同 ICED 式 2），人与模型同一指标（评论 100）。
- 统计：2000 次，按 115 + 70 分层，共用同一组抽样（评论 95）；BCa，jackknife 每次去掉一个 BG（未分层，注明简化）；差异 = BCa 差值区间 + 由 BCa 反推的 p 值，Holm 校正（沿用原论文思路，引用 Holm 1979、Bender & Lange 2001）；Macro-F1 不做 bootstrap，无除零问题（评论 83）。脚本中未出现的类的 P/F1 记为空值、不进平均，需写一句。
- 公式与 BCa 原理移到第 2 章新小节（评论 82）。

## 5.3 Prompt Design（换数）
- 115 BG，P1–P4，单次运行，Accuracy + BCa，R3。

## 5.4 Input Representation（换数）
- 115 BG，P3，pdf / 图片 / 文本，R3；截图与截页说明保留。

## 5.5 Final Configurations（原 5.5 + 5.6 合并，185 BG）
- 主表：每模型 Accuracy（全部 / U / A，BCa）、10 次运行 SD、U 上 Macro-P/R/F1；加人工一行。
- LLM − 人工差值（diff_mensch_llm，15 组中 7 组显著）。
- 稳定性沿用原写法。
- 70 BG 验证一句（评论 98、99）。
- 删 E1/E2/M 表（评论 94、102、104、105 随之解决）。

## 5.6 LLM 一致性作为准确率指标（可选）
- 同 ICED：五模型一致时 99.6 %，覆盖 73.0 %。

## 5.7 Error Analysis（换数 + 方法说明）
- 混淆矩阵 185 / R3，黑色分隔线、白底（评论 107）。
- 错误原因由 LLM 理由对照文档推断（评论 108、109）；补人工错误原因（评论 112）；Gantry 两轴（评论 114，待核对 0804EN7325）。

## 5.8 Cost（基本不动）

## 待确认
1. 已定：LLM 两两之间也算 BCa 差值区间；p 值由 BCa 反推，Holm 校正，每组（比较类型 × 全部/U/A）单独校正（LLM − 人工 5 个，LLM − LLM 10 个）。第 2 章写校正目的（评论 85），5.5 结论写趋势 + 校正后显著的差异（评论 96）。
2. 是否加 5.6 一致性分析。
3. 5.3 / 5.4 是否只报 115（建议是；185 单次结果放附录）。
