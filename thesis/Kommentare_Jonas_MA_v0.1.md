# Jonas 对 MA v0.1（Kapitel 4–5）的批注：逐条解析

来源：`MA_Duanni_Wang_v0.1_Fa.docx`（约两周前的版本，当时还没有 R3）。共 56 条批注，其中 2 条是空回复（第 31、35 条），实际 54 条。
章节号按论文正文的编号（4 = Classification Framework and Ground-Truth Establishment，5 = Experimental Evaluation）。

**批注前缀**（我的推断，Jonas 没有说明）：
- **S:** Struktur（结构：内容放的位置、章节顺序）
- **P:** Präzisierung（表述要更精确）
- **D:** Darstellung（图表的视觉呈现）

**状态标记**
- ✅ 已被最近的工作解决（R3、10 runs 全部 185 BG、同一组 Bootstrap、人工指标等），只需在文中更新
- ✏️ 改写即可（措辞、结构、补一句说明）
- ❓ 需要回答 Jonas 的问题（可以在回复里或文中回答）
- ➕ 需要补充内容或新的分析

**注意：** 文中很多数字还是 R1/R2 时期的（例如 M 有 28 个 BG、α = 0.806、Table 5.5 只用 115 BG、70 BG 只有 1 run），写下一版时都要换成 R3 的结果。

---

## 一览：按类型

| 类型 | 批注 |
|---|---|
| ✅ 已被最近工作解决 | 30、38、40、43、44（部分）、39/47（P/R/F1 暂时不用） |
| ❓ 要回答的问题 | 8、32、34（BCa，待补算）、41、42、48、52、56 |
| ➕ 新分析 / 新内容 | 2、5、24、26、28、46（随机基线、只看名称的基线）、53、54 |
| ✏️ 结构调整 | 3、7、9、10、33 |
| ✏️ 表述更精确 | 6、12、13、14、15、16、17、18、21、22、36、37、50、51、55 |
| 图表 | 20（AI 辅助声明）、49（混淆矩阵样式） |

---

## Kapitel 0：缩写表 / Methodology

### 1 · List of Abbreviations · ✏️
- **标注位置：** 缩写表里的 „TP“
- **批注：** „FN, FP?“
- **意思：** 有 TP（true positive），那 FN、FP 呢？如果正文用到了 FN/FP，缩写表也要列出。
- **怎么做：** 检查正文是否用到 FN/FP，用到就补上。P/R/F1 现在暂时不报告，如果最后正文里 TP 也不再出现，可以整条删掉。

### 2 · 3 Methodology（标题）· ➕
- **批注：** „Would also be valuable, to have chapter 1-3“
- **意思：** 他希望下次也能看到第 1–3 章（Introduction、State of the Art、Methodology），这次只有第 4–5 章有实质内容。
- **怎么做：** 下一版把第 1–3 章的初稿也一起发。

---

## 4.1 Assembly Dataset

### 3 · ✏️ 结构
- **标注位置：** „…with the primary set used for the main experiments and the supplementary set for additional experiments“
- **批注：** „Etwas umständlich partitioniert. Du kannst direkt über die 199 BG schreiben, wenn einmal geklärt ist, dass die in zwei Schüben klassifiziert wurden.“
- **意思：** 把数据集拆成 primary / supplementary 讲得太绕。只要交代一次“199 个 BG 分两批在 Workshop 里分类”，后面直接把它们当一个数据集写。
- **怎么做：** 现在所有分析都基于 185 BG（10 runs 也覆盖全部），更适合按一个整体来写，两批只作为数据来源的说明出现一次。

### 4 · ✏️
- **标注位置：** „…at sites in several countries, including Germany, China and Turkey“
- **批注：** „Welche sonst noch?“
- **意思：** “including”表示还有其他国家，那还有哪些？
- **怎么做：** 要么列全，要么去掉 “including”，写成只有这三国（如果确实只有这三国）。

### 5 · ➕
- **标注位置：** „main assemblies and subassemblies“
- **批注：** „Welcher Anteil wovon? Was ist der Unterschied zwischen beiden?“
- **意思：** 主组件和子组件各占多少？两者区别是什么？
- **怎么做：** 给出定义（例如 Hauptbaugruppe = 设备级的独立功能单元，Unterbaugruppe = 主组件里的组成部分），再给出数量或比例。

### 6 · ✏️ 用词
- **标注位置：** „…the conditions under which assemblies are retrieved in engineering practice“
- **批注：** „Documented, not retrieved“
- **意思：** 用词不对。资料多少不一，反映的是组件在实际中被“记录 / 文档化”的情况，而不是被“检索”的情况。
- **怎么做：** retrieved → documented。

### 7 · S ✏️ 结构
- **标注位置：** 介绍 Teamcenter 和 DFC 两个系统的段落
- **批注：** „S: Einführungen wie diese stehen eher vor dem Ergebnisteil“
- **意思：** 这类系统介绍应该放在更前面、作为背景，而不是夹在数据集描述中间。结合他之前说的“数据来源和数据集放在 Workshop 章开头”，大概是希望把 Teamcenter/DFC 的介绍放到第 4 章最前面（或第 3 章）。
- **怎么做：** 把系统介绍挪到章首。不确定的话，可以问他具体想放哪里。

### 8 · ❓
- **标注位置：** „five CAD screenshots“
- **批注：** „All inserted into LLMs?“
- **意思：** 这 5 张 CAD 截图是不是都给了 LLM？
- **怎么做：** 在文中写清楚每种输入方式（pdf / image / text）分别给了 LLM 哪些资料。如果截图只给了人或只在某种输入里使用，要明确说出来。

### 9 · S ✏️ 结构
- **标注位置：** „Table 4.1“（各类别的分布）
- **批注：** „S: Ich würde erst die Klassen und das Codebook erklären, bevor du den Datensatz erklärst.“
- **意思：** Table 4.1 按 7 个类别展示分布，但读者这时还不知道有哪些类别。应该先讲类别和 Codebook（现在的 4.2），再讲数据集。
- **怎么做：** 调换顺序（4.2 放到 4.1 前面），或者把类别分布表挪到类别介绍之后。

### 10 · ✏️
- **标注位置：** „…each of the 199 assemblies was assigned an initial class label…“
- **批注：** „Wie genau? Siehe letzter Kommentar: Hier fehlt dir die Möglichkeit, auf das Codebook zu referenzieren.“
- **意思：** 初始标签具体是怎么定的？这正是第 9 条的问题：Codebook 还没介绍，这里就没法引用它。
- **怎么做：** 按第 9 条调整顺序后，在这里写明初始标签的确定方式（依据名称、Teamcenter 资料和 Codebook 规则的人工预审）。

---

## 4.2.1 Classes

### 11 · 备注
- **标注位置：** „Section 2.1“
- **批注：** „Currently open“
- **意思：** 引用的 2.1 节目前还没写。
- **怎么做：** 写第 2 章时补上；或者确认引用的确实是要写的那一节。

### 12 · ✏️ 精确
- **标注位置：** „…each assembly is assigned to exactly one class according to its dominant main function“
- **批注：** „In welchem Kontext: Ground Truth Bildung, Labeling der Menschen, LLM Labeling?“
- **意思：** “每个组件只分到一个类别”说的是哪个环节：参考答案的建立、人工标注，还是 LLM 标注？而且参考答案里明明允许多义（M）。
- **怎么做：** 写清楚这是 Codebook 的规则：每个标注者 / 每个 LLM 只给一个类别；参考答案层面则允许多个合法标签。

### 13 · P ✏️
- **标注位置：** „…the handling classes are distinguished by the number of rotary (R) and translational (T) actuators“
- **批注：** „P: mainly distinguished – es gibt auch weitere Kriterien“
- **意思：** 不只靠 R/T 数量区分，还有 Gantry 测试、夹取功能、主功能是否属于搬运等其他标准。
- **怎么做：** 改成 “mainly distinguished”，或者补一句还有哪些标准。

### 14 · ✏️ 精确
- **标注位置：** „It thereby differs from the Multi-Axis System (Gantry), which provides a freely addressable workspace…“
- **批注：** „Nur qualitativ, aber nicht explizit abgegrenzt. Was ist der Gantry-Test konkret?“
- **意思：** KE 和 MA 的区别只做了定性描述，没有明确的边界。Gantry 测试具体是什么？
- **怎么做：** 在正文写出 Gantry 测试的三个条件：(a) 轴互相正交；(b) 至少两条水平轴；(c) X 轴两侧导向。三条全满足为 MA，否则为 KE（Codebook S2 Fall B 和 Grenzfall 6.6）。

---

## 4.2.2 Decision Logic

### 15 · P ✏️
- **标注位置：** „Classification follows a fixed sequence of steps.“
- **批注：** „P: Human Workshop Classification, Ground Truth Classification?“
- **意思：** 和第 12 条一样，“分类”指谁的分类？
- **怎么做：** 写成 “The codebook prescribes the following sequence…”，即这是 Codebook 规定的流程。

### 16 · P ✏️
- **标注位置：** „Unless the image clearly shows the motion sequence…“
- **批注：** „P: image and designation are observed as unambiguous class indicator by the participants. Wer bewertet, ob image clear ist? Auch bezieht es sich nicht nur auf die motion sequence, sondern z.B. auf Aktoren oder Gantry-Kriterium. Hier fehlt noch etwas Präzision.“
- **意思：** 他建议改成“参与者认为图片和名称足以明确判断类别时”。他的两个疑问：谁来判断图片是否“清楚”？而且图片要说明的不只是运动过程，还有执行器、Gantry 标准等。
- **怎么做：** 按他的建议改写：判断由分类者自己做出；需要从资料中看出的不只是运动过程，还包括执行器数量等。

### 17 · P ✏️（重要）
- **标注位置：** „Second, the actuators are counted.“
- **批注：** „P: Das könntest du nur für die Bildung der Ground Truth benennen, wie genau die Teilnehmer vorgegangen sind, können wir nicht sagen. Wir erhalten ja nur das Label inkl. Zusatzinformationen. … Wenn du dich auf den Inhalt des Codebooks beziehst, also die Regeln, müsstest du es anders formulieren.“
- **意思：** 这样写好像在描述参与者实际怎么做，但我们并不知道他们是否真的数了执行器，只拿到了标签和备注。只能说参考答案的建立是这样做的，或者说 Codebook 规定要这样做。
- **怎么做：** 把整个 Decision Logic 改写成“Codebook 规定……”（规则描述），不要写成“分类者做了……”（行为描述）。

### 18 · P ✏️
- **标注位置：** „If the main function is not a handling function, the assembly is assigned to None…“
- **批注：** „P: not determined by the class definition. Wir können nicht ausschließen, dass die Klassendefinitionen alle denkbaren handling functions beinhalten. Auch ist es Ansichtssache, ob z.B. ein Förderband als handling unit angesehen wird.“
- **意思：** NC 不应只定义为“不是搬运功能”，而应是“不被任何类别定义覆盖”。7 个类别不一定涵盖所有搬运功能，而且某样东西算不算搬运（例如传送带）本身就有争议。
- **怎么做：** 改成 “If the main function is not covered by the class definitions…”。

### 19 · ✏️（需在 Word 里确认）
- **标注位置：** 这一段里的单个字母 „A“
- **批注：** „R“
- **意思：** 应该是笔误：某处写成了 A，应为 R（rotary）。
- **怎么做：** 在 Word 里点开这条批注，看标的是哪个 A。

### 20 · 图 4.2（流程图）· ✏️
- **批注：** „KI-Unterstützung bei Abb. bitte transparent machen (Erklärung zur KI-Unterstützung am Dokumentende)“
- **意思：** 这张图如果用了 AI 辅助制作，要在文末的 AI 使用声明里说明。
- **怎么做：** 在 AI 使用声明里列出哪些图 / 哪些工作用了 AI 辅助。

### 21 · P ✏️
- **标注位置：** 图题 „Classification decision flowchart“
- **批注：** „P: Codebook Classification decision flowchart“
- **意思：** 图题要写明这是 Codebook 的流程，和第 15、17 条一致。

### 22 · ✏️（内容已过时）
- **标注位置：** 讲 8 个边界情况的那段结尾
- **批注：** „Veraltet? Ich meine hier lassen wir ja Mehrdeutigkeit zu oder?“
- **意思：** 这段读起来像“每个组件靠边界情况最终定成唯一一个类别”，但参考答案允许多义，前后不一致。
- **怎么做：** 补一句：边界情况规定单个标注者应选哪个类别；参考答案层面，若多个类别都符合资料和 Codebook，则记为多义（M）。

---

## 4.3 Workshop

### 23 · ✏️ 补充
- **标注位置：** „They then classified the assemblies individually…“
- **批注：** „Vorher: Fragen zum Schema beantwortet und Beispiele besprochen.“
- **意思：** 漏了一步：读完 Codebook、开始分类之前，先回答了大家对分类方案的问题，并一起讨论了例子。
- **怎么做：** 把这一步补进流程描述。

---

## 4.4 Evaluation Procedure

### 24 · ➕
- **标注位置：** 讲 E1/E2/M 合法标签的段落
- **批注：** „Now we know the rules, why items are E1, E2, M. In a later chapter it would be a good idea to discuss the reasons for that. And to examine which of these reasons are supported by the evidence found.“
- **意思：** 现在只说明了分到 E1/E2/M 的规则。后面（讨论章）应该分析为什么会多义，并检查哪些原因有证据支持。
- **怎么做：** 在 Discussion 里分析多义的成因，例如：资料缺失或矛盾（见第 52 条）、类别边界本身模糊（KE 与其他类）、输入方式不同导致信息不同（见第 56 条）。可以用 R3 的变化表和 Review 的 Anmerkungen 作为证据。

### 25 · 表扬
- **标注位置：** „Because the regimes were themselves assigned partly on the basis of participant agreement, restricting the calculation to E1 and E2 tends to raise α…“
- **批注：** „Very worthy detail“
- **意思：** 这个说明（只算 E1/E2 会抬高 α）很有价值，保留。

---

## 4.5 Results

### 26 · ➕
- **标注位置：** M 的类别分布那段
- **批注：** „Would be worthy to have diagrams or tables for the distributions in the appendix.“
- **意思：** 附录里加多义组合分布的图或表。
- **怎么做：** 用 R3 的数据（27 个 M，组合明细已有）做一张表或图放附录。正文里的数字也要换成 R3 的。

### 27 · ✏️ 删除
- **标注位置：** „Including regime M in the analysis of the full dataset yielded an α of 0.751…“
- **批注：** „Irrelevant, as ambiguity cannot be captured.“
- **意思：** 包含 M 的 α 没有意义：多义 BG 上本来就有几个合法答案，α 会把它们当成分歧。
- **怎么做：** 删掉这个数，或者只在脚注里提一句。注意和第 25 条的关系：要保留的是“只算 E1/E2 会抬高 α”这个说明，含 M 的 α 值本身可以去掉。数字也要换成 R3 的（人工 α = 0.779，单义 BG）。

### 28 · ➕
- **标注位置：** 标注时间（工程师 31 s、学生 42 s）
- **批注：** „Box-Plot diagram for distribution or similar would be good in appendix.“
- **意思：** 附录里加一张标注时间分布的箱线图。

### 29 · ✏️ 补充
- **标注位置：** 4.6 Implications 最后一句
- **批注：** „And for the human performance on the task“
- **意思：** Workshop 不仅提供参考标签和时间基线，也提供人在这个任务上的表现（Accuracy）作为基线。
- **怎么做：** 补上这一点。现在已经有人工 Accuracy（Mensch je BG，公式 2）和按类别的结果可以引用。

---

## 5.1 Setup and Configurations

### 30 · ✅ / ✏️
- **标注位置：** „Table 5.1: Experimental stages“
- **批注：** „Can be in appendix. Also format the table caption according to the reference document. Maybe we need further runs for the supplementary set. I'll let you know.“
- **意思：** 这张表可以放附录；表题格式按参考文档（学校模板）来；补充集可能还要补跑。
- **状态：** 补跑已经完成（70 BG 也有 10 runs，GPT/DeepSeek 的 P1/P2/P4 也补齐了）。剩下的是挪到附录、调整表题格式。

### 32 · ❓ / ✏️
- **标注位置：** 模型和设置的段落（temperature 0 等）
- **批注：** „Also the LLMs rationale for the decision was captured, wasn't it?“
- **意思：** LLM 给出的分类理由（Reasoning）也记录了吧？要写进设置说明。
- **怎么做：** 写明每次请求都输出 Predicted_Label 和 Reasoning。后面的错误分析（第 50、51 条）依赖这一点。

---

## 5.2 Ground Truth Revision and Evaluation Metrics

### 33 · S ✏️ 结构
- **标注位置：** „Allowed Accuracy“
- **批注：** „S: kommt in st.d.t“
- **意思：** “st.d.t” 应该是 Stand der Technik。这个指标的概念和文献（Beyer et al.、Shankar et al.）放到第 2 章，第 5 章只写怎么用。
- **注意：** 第 5.2 节标题还叫 “Ground Truth Revision”，现在参考答案已是 R3（最终 Review），这一节要整体更新。

### 34 · ⏳（BCa：12-09 已加入脚本，待公司电脑重跑后发给 Jonas）
- **标注位置：** Bootstrap 置信区间那段
- **批注：** „Sehr gute Konsequenz: Ist es sinnvoll, BCa als Erweiterung zu Bootstrap zu verwenden? Wie umgehst du, dass z.B. bei F1-Ziehungen eine 0-Teilung entsteht (wenn kein Element einer Klasse gezogen wird)?“
- **意思：** 他表扬了处处用 Bootstrap。两个问题：要不要用 BCa（偏差校正加速）区间？F1 在某次抽样里抽不到某个类别时会出现除以 0，怎么处理？
- **可以这样回答：**
  - BCa：percentile 区间对 Accuracy 这种均值型指标已经足够，2000 次抽样也够。BCa 主要在分布明显偏斜、贴近 0 或 1 时更好；可以在文中提一句作为局限，或者对接近 100 % 的值（如 E1）做个对比。
  - **后续情况：** 12-09 Jonas 邮件里再次问最终数值是否用了 BCa，并认为因为数值接近 100 %，BCa 更合适。目前用的是 percentile 法；12-09 已在同一组抽样上加 BCa（jackknife 加速项），表格里的 95%-KI 改为 BCa，Percentile 作对照保留。论文方法部分要相应写成 BCa。
  - 除以 0：F1 现在暂时不报告。按类别的 Accuracy 如果某次抽样没抽到该类别，这次抽样记为空值，计算区间时忽略，Bootstrap 值文件的 Info 里已经写明。小类别（如 MA 只有 16 个 BG）的区间因此要谨慎解读。

### 36 · ✏️ 精确
- **标注位置：** „The Holm procedure (Holm, 1979) was used to adjust the p-values for the six pairwise comparisons per metric…“
- **批注：** „Unkonkret: Wofür genau?“
- **意思：** 太笼统：具体比较的是什么、检验的假设是什么？
- **怎么做：** 写明是哪些配置两两比较（4 个配置 → 6 对）、比较哪个指标、零假设是什么（两配置的指标相同），以及检验是怎么做的（配对 Bootstrap 差值）。现在有了同一组抽样，可以直接用 2000 个差值来做。

---

## 5.4 Input Representation

### 37 · ✏️ 语气
- **标注位置：** „The reasoning of these classifications points to two causes that occurred only with this representation…“
- **批注：** „Gut, aber zu scharf formuliert. Es ist wahrscheinlich, aber nicht erwiesen, dass dies die Ursache ist.“
- **意思：** 分析得好，但说得太肯定了：这些原因可能成立，但没有被证明。
- **怎么做：** 用 “suggests”、“likely” 等更谨慎的措辞，并说明依据是 LLM 的推理文本（见第 51 条）。

---

## 5.5 Final Configurations and Stability

### 38 · ✅
- **标注位置：** „Table 5.5: Results of the final configurations (115 assemblies, 10 runs)“
- **批注：** „Warum nicht mit dem gesamten Datenset?“
- **意思：** 为什么只用 115 个，不用全部？
- **状态：** 已解决。现在 10 runs 覆盖全部 185 BG，主结果可以直接用 185。

### 39 · ✅（P/R/F1 暂时不报告）
- **标注位置：** „Strict Macro-F1“
- **批注：** „Achtung: Ist strict F1 hier eine sinnvolle Metrik? Damit gehen doch viele M-Regime-Items, die zwar abweichend, aber korrekt klassifiziert wurden, so in die Rechnung ein, dass der Wert nach unten gezogen wird oder? Außerdem haben wir ja auch allowed Macro Precision und allowed Macro Recall… Warum nicht allowed Macro F1? Zumindest als zusätzliche 4. Zeile erscheint das konsistent.“
- **意思：** Strict F1 会把 M 上“选了另一个合法标签”的情况算成错误，把数值拉低，不太合理。既然有 allowed P 和 allowed R，为什么不报 allowed F1？
- **状态：** Jonas 12-01 说 P/R/F1 暂时不算，正文可以先删掉这部分。以后要加的话，按他的意见用 allowed 版本，并且只在单义 BG 上算（宏平均 P/R 在多义 BG 上没有明确定义）。

### 40 · ✅
- **标注位置：** 一个置信区间 „[76.7–90.2]“
- **批注：** „Folgendes für Bootstrap berücksichtigt?: Wurden immer dieselben Ziehungen von Baugruppen für die Modelle kompiliert, oder wurde für jedes Modell bzw. jede Konfiguration einzeln 2000-fach randomisiert? Ersteres wäre ein leicht stärkerer Indikator für Vergleichbarkeit. …“
- **意思：** 各模型是不是用的同一组抽样？
- **状态：** 已解决：现在所有计算用同一组 2000 次抽样，正文要写明这一点。

### 41 · ❓（理解问题）
- **标注位置：** 配对 Bootstrap 检验后只有一个差异显著的那段
- **批注：** „Verständnisfrage: Eine Tendenz dafür liefern sie schon oder? Die untere Intervallgrenze von Allowed Acc. bei Gemini z.B. ist ja deutlich höher als bei den anderen. Wenn ich Gemini nutze, kann ich mir also sicherer sein, eine Acc über 93 % zu bewirken, als bei den anderen Modellen. Ist das eine korrekte Schlussfolgerung?“
- **意思：** 他问：虽然大多不显著，但 Gemini 的区间下限明显更高，能不能说“用 Gemini 更有把握达到 93 % 以上”？
- **可以这样回答：** 部分正确。区间下限更高，说明在这类组件上，Gemini 的真实 Accuracy 有 95 % 的把握不低于这个值，这是一个合理的倾向性解读。但它说的是期望 Accuracy，不是每次使用的保证；两个模型谁更好，要看两者差值的区间是否包含 0，而不能只比较各自的区间。现在用同一组抽样可以直接算差值区间，这是更严谨的回答方式。

---

## 5.6 Performance Across Ambiguity Regimes

### 42 · ❓
- **标注位置：** „The results of the final configurations for all 185 assemblies…“
- **批注：** „Was spricht dagegen, die 15 Kalibrierungsbaugruppen auch miteinzubeziehen? Was genau wurde anhand dieser Baugruppen kalibriert? Der Extraktionsprompt z.B. ist es ja nicht.“
- **意思：** 为什么不把用于校准的组件也算进来？到底用它们校准了什么？
- **可以这样回答：** 这些是 Label-Konfiguration / Prompt Engineering 用的 BG（R3 里是 14 个，不是 15 个，要核对正文写的数字）。它们用于开发和调试 Prompt（例如类别标签和规则的措辞）；如果放进评估，模型等于在“见过”的样本上被测，会高估效果（数据泄漏）。要说清楚具体校准了什么（哪个 Prompt、哪些部分），没校准的部分（如他提到的提取 Prompt）也要说明。

### 43 · ✅
- **标注位置：** „classified in ten runs“（115 BG 10 runs，70 BG 1 run）
- **批注：** „Weshalb denn diese Inkonsistenz und nicht direkt die 10 Runs mit allen BG?“
- **状态：** 已解决，现在 185 BG 都有 10 runs。正文里“primary set 10 runs、supplementary set 1 run、等权处理”的说明可以删掉。

### 44 · ✅（部分）
- **标注位置：** E1/E2 的结果段落
- **批注：** „Wie ist hier der Vergleich zu den Annotatoren? Eigentlich wäre es sinnvoll (zumindest für die wichtigsten Werte), dieselben Metriken für menschliche und maschinelle Annotation zu dokumentieren.“
- **意思：** 同样的指标应该人和 LLM 都报告，便于比较。
- **状态：** 人工的 Accuracy 已有：全部 / 单义 / 多义 / E1 / E2 / M，以及按类别的结果和 α，都带 Bootstrap。正文要把人工结果放进同一张表，并说明 E1 上人工按定义是 100 %。

### 45 · ✏️
- **标注位置：** „Table 5.6: Allowed Accuracy by ambiguity regime (185 assemblies)“
- **批注：** „Warum für 185 BG nur die Accuracy-Werte?“
- **意思：** 185 BG 为什么只报 Accuracy？
- **怎么做：** 现在 P/R/F1 暂时不报，Accuracy 是主指标，这个问题基本不存在了。可以补上按类别的 Accuracy 和人工对比，让 185 BG 的结果更完整。

### 46 · ➕（新分析）
- **标注位置：** 一个置信区间 „[94.6–99.6]“
- **批注：** „Finde es sehr gut, dass mit den Bootstrap-Intervallen überall gearbeitet wird. Das hebt das wissenschaftliche Niveau. Was ich zusätzlich zum Berichten noch sinnvoll finde (kann aber auch in den Anhang): Für alles die Werte, die durch zufällige Klassenzuweisungen erreicht werden würden. Ein randomisierter Schätzer würde ja z.B. auf dem M-Regime schon definitionsgemäß doppelt so viele Treffer landen. Auch interessant wäre, wie gut eine Klassifikation abschneidet, die nur den Namen der Baugruppe sieht (das hatten wir ja z.B. schon in der Qualifikationsaufgabe).“
- **意思：** 两个新的基线：
  1. **随机基线：** 随机猜类别能达到的 Accuracy。单义 BG 是 1/7 ≈ 14 %；多义 BG 有 2 个合法标签时是 2/7，所以随机猜在 M 上天然更容易对。这能说明“M 上 Accuracy 高”有多少来自规则本身。
  2. **只看名称的基线：** 只给 LLM 组件名称（designation），看能分对多少。这能说明资料本身带来多少增益。
- **怎么做：**
  - 随机基线可以直接算，期望值为每个 BG 的 |L_i| / 7 取平均，不用跑模型，可以加进 Bootstrap 表。
  - 名称基线需要新跑一次实验。可以问 Jonas 是否必须做，以及用哪个模型。

### 47 · ✅ / ❓
- **标注位置：** Gemini 在 M 上 99.7 % 正确但只有 60.3 % 是主标签那句
- **批注：** „Ich vermute deswegen fällt auch strict F1 so stark ab in Tabelle 5.5, oder?“
- **回答：** 对。Strict 指标只认主标签，Gemini 在 M 上常选另一个合法标签，所以 strict 值偏低。现在不报 F1，这个问题自然消失；如果还要讲 strict，可以用这个例子说明为什么 Allowed 指标更合适。

### 48 · ❓（解读）
- **标注位置：** 各模型在 M 上选非主标签的比例那段
- **批注：** „Das ist ja interessant: Können wir daraus interpretieren, dass Gemini mit Mehrdeutigkeit besser umgehen kann, während die anderen Modelle dadurch verwirrt werden und dann häufiger ein falsches Label wählen. Zumindest die Hypothese scheint gerechtfertigt. Zwar überlappen sich stets die Intervalle, doch die Tendenz für die Stärke von Gemini scheint signifikant.“
- **意思：** 他提出一个假设：Gemini 更会处理多义，其他模型容易被混淆而选错。他问这个解读是否成立。
- **可以这样回答：** 作为假设可以写，但要谨慎：M 只有 27 个 BG，区间又有重叠。“选非主标签的比例高”本身不说明“更会处理多义”，因为非主标签也是对的。更直接的证据是 M 上的 Allowed Accuracy 差值，可以用同一组抽样算 Gemini − 其他模型的差值区间：不包含 0 才能说“显著”，否则只能说“有倾向”。

---

## 5.7 Error Analysis

### 49 · D 图（Figure 5.1 混淆矩阵）
- **批注：** „D: gut, aber bitte deutlich die Zellen AA, AB, AC, usw. durch schwarze Linien trennen. Hellgrau ist zu unscheinbar. Nullen in hellgrau passt wiederum gut. Vielleicht reicht bei grün und rot auch die farbige fette Zahl. Hintergrund kann weiß sein. Auf Diagonale finde ich das so gut wie es ist.“
- **意思：** 图整体不错，几处修改：
  - 格子之间用黑线分隔，浅灰线太不显眼
  - 0 用浅灰显示保留
  - 绿色 / 红色格子：只把数字加粗着色，背景改成白色
  - 对角线保持现在的样子
- **怎么做：** 修改绘图脚本。另外人工矩阵要换成按 BG 归一化的版本（合计 185），和 Klassen_Alpha 一致。

### 50 · ❓ / ✏️
- **标注位置：** „Most often, the models counted too many actuators (23 assemblies)…“
- **批注：** „How do you know? Ich vermute durch die Auswertung der Begründungen (Rationale) des LLMs oder? Ist das oben als Ausgabe spezifiziert?“
- **意思：** 你是怎么知道的？是看了 LLM 的推理吧？前面设置部分有没有写 LLM 会输出推理？
- **怎么做：** 在 5.1 写明输出包括 Reasoning（见第 32 条），在 5.7 写明错误原因是通过阅读 LLM 推理归纳的，最好说明怎么归纳的（谁看、按什么类别）。

### 51 · ✏️（科学性，重要）
- **标注位置：** „Information overload (…)“
- **批注：** „Ja hier ist wichtig klar zu benennen, woher du auf die Ursache schließt bzw. schließen kannst. Die Schlussfolgerung ist plausibel und ich persönlich denke, dass sie stimmt. Doch das macht sie noch nicht zu einer Tatsache. … Hat das LLM das selbst so erklärt bzw. geht es aus der Erklärung deutlich hervor oder ist das eine beobachtete Korrelation zwischen Fehler und Daten-Charakter. 1+2 ist stärker als 2 alleine … Dennoch markiert es die Grenze zwischen Wissenschaft und Behauptung.“
- **意思：** 每个错误原因都要说明依据来自哪里：
  1. LLM 自己的推理里明确体现了这个原因；
  2. 观察到错误和数据特征（例如资料很长）之间有关联。

  两者都有，证据最强。只有其一也可以，但要写明是哪种。这是“科学结论”和“主张”的界限。
- **怎么做：** 在 Table 5.7 或正文里，给每类原因标出证据类型（推理文本 / 相关性 / 两者）。

### 52 · ❓（讨论）
- **标注位置：** „In five assemblies, the cause lay in the documentation itself…“
- **批注：** „Aber müsste dies dann nicht durch eine Mehrdeutigkeit in der Ground Truth abgefangen werden? Was denkst du? Das ist ja einer der Gründe, aus der sich Mehrdeutigkeit ergeben kann.“
- **意思：** 如果资料本身有矛盾或缺失，参考答案是不是应该把它标成多义？这正是多义的成因之一，他问你的看法。
- **可以这样回答：** 在最终 Review（R3）里，这类情况已经按 BG 逐个重新判断：如果另一种分类同样符合资料，就记为多义（R3 里有 5 个 E1 因此变成 M）。剩下的错误，是资料矛盾、但参考答案依据完整资料仍能明确判断的情况。这一点也可以写进讨论（和第 24 条一起）。要先确认这 5 个 BG 在 R3 里现在的状态。

### 53 · ➕
- **标注位置：** „Table 5.7: Primary causes of misclassification“
- **批注：** „Tabelle bezieht sich nur auf LLM-Misklassifikation? Was ist mit Ursachen menschlicher Missklassifikation?“
- **意思：** 这张表只分析了 LLM 的错误，人的错误原因呢？
- **怎么做：** 人没有推理文本，只有标签和少量备注，所以原因分析会弱一些。可以做的是：看人工错误集中在哪些类别 / 哪些混淆（例如 KE 被判成 LE/MA，混淆矩阵里很明显），结合 Review 的 Anmerkungen 推测原因，并明确说明这只是推测。

### 54 · ➕
- **标注位置：** „The following three assemblies illustrate the causes.“
- **批注：** „Hier wären Bilder der Baugruppen hilfreich.“
- **意思：** 这三个例子配上组件图片会更好理解。
- **怎么做：** 从 Ground-Truth 表的截图里取这三张（0804GE7738、0804EN7325 和第三个）。

### 55 · ✏️ 精确
- **标注位置：** „…although the assembly has only two linear axes“
- **批注：** „Aber Gantry darf ja auch 2 Achsen haben (vermute hier ist es dann X Z Achse)“
- **意思：** Gantry 也可以只有 2 条轴，所以“只有两条直线轴”不足以说明它不是 Gantry。他猜这里是 X 和 Z。
- **怎么做：** 写清楚是一条水平轴加一条竖直轴（X/Z），因此 Gantry 测试条件 (b)“至少两条水平轴”不满足，按 6.6 是 KE。

### 56 · ❓（讨论，Jonas 认为很有意思）
- **标注位置：** „DeepSeek-V4-Flash noted the designation „Roboter“ but, finding no actuator in the bill of materials, predicted None of the Available Classes.“
- **批注：** „Aber ist es ein Fehler, wenn es nicht aus den Daten hervorgeht? Das können wir so werten, aber müssen es dann konsistent tun. Und existiert hier dann nicht nach dem ansonsten angewendeten Verfahren für die Textdaten eine Mehrdeutigkeit, die bei den anderen eindeutig ist? Finde das ein sehr spannendes Beispiel.“
- **意思：** 如果 DeepSeek 拿到的文本资料里确实看不出有执行器（机器人本体可能不在 BOM 里），判成 NC 还算错误吗？可以算，但要始终按同一规则处理。另外，按我们定义多义的方法，这个 BG 是不是“对文本输入多义、对其他输入单义”？
- **可以这样回答 / 讨论：** 参考答案是基于完整资料（所有输入方式的信息总和）定义的，所以 NC 记为错误，所有模型、所有输入方式都按这个规则处理，这样是一致的。但这个例子说明，不同输入方式拿到的信息量不同，有些错误其实是“信息不够”而不是“模型推理错”。可以在讨论里把这类错误单独标出（与第 52 条的“资料问题”合并成一类）。最好先查这个 BG 在 R3 里的状态（之前提到过 KF8538、JW4969 这类 BOM 里只有机器人底座的情况）。

---

## 建议的处理顺序

1. **先更新数据（✅ 类）：** 全部换成 R3、185 BG、10 runs、同一组 Bootstrap；删掉 115/70 BG 的不一致说明和 strict F1。
2. **改写 4.2 Decision Logic（第 12、15–18、21、22 条）：** 统一写成“Codebook 规定……”，并区分参考答案层面和标注者层面。
3. **调整第 4 章结构（第 3、7、9、10 条）：** 先讲类别和 Codebook，再讲数据集。
4. **在 5.7 写明错误分析的依据（第 37、50、51 条）。**
5. **回答他的问题（第 34、41、42、48、52、56 条）：** 可以写一封邮件集中回答，也可以直接写进正文。
6. **补充分析（第 26、28、46、53、54 条）：** 随机基线可以直接算；名称基线要新跑实验，先问他是否必须做。
