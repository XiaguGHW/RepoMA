# 论文修改逐条讲解

对应文件：最新为 `MA_Duanni_Wang_v0.2_r21.docx`（发给 Jonas 时改名为 v0.2）。类名只在第 19 条那处保留修订标记；第 4 章顺序调整未用修订标记。各条后注明是哪一轮（r12 等）改的。
页码按 v0.1 目录估算（修订后可能前后差一页）；行号在 Word 里会随排版变化，所以用“第几段、哪句话”来定位。编号 = Jonas 批注序号（见 `Kommentare_Jonas_MA_v0.1.md`）。
批注前的字母：P = 不够精确（Präzision），R = 拼写（Rechtschreibung），其余见 Jonas 的缩写表。

---

## 第 4 章之前

### 1 · 缩写表（约第 VIII 页）
- **Jonas**：„FN, FP?“ —— 中文：缩写表里缺 FN、FP。
- **怎么改**：在 CAD 后面加两行：FN = False Negative，FP = False Positive（修订模式）。
- **回复**：„FN und FP ergänzt“（r21 按你在 Word 里的改法） —— 中文：已补上 FN 和 FP。

### 2、11 · 第 1–3 章 / 2.1 节
- **Jonas**：2：„Would also be valuable to have chapter 1–3“；11：„Currently open“ —— 中文：第 1–3 章最好也有；2.1 节目前还空着。
- **回复**：2：„Kapitel 1–3 werden noch ergänzt.“；11：„Abschnitt 2.1 wird noch ergänzt.“ —— 中文：之后会补上。

## 第 4 章

### 10 · 4.1 Assembly Dataset（约第 5 页），Table 4.1 后那段第 1 句
- **原文**：„Prior to the workshops, each of the 199 assemblies was assigned an initial class label based on its designation and documentation in Teamcenter and a manual preliminary review.“
- **Jonas**：„Wie genau? … Hier fehlt dir die Möglichkeit, auf das Codebook zu referenzieren.“ —— 中文：具体怎么分的？
- **怎么改**：在这句后面加：„For the primary set, these labels were provided with the dataset; for the supplementary set, they were assigned by the author and in most cases match the class indicated by the designation.“
- **改完的意思**：主数据集拿到时已经带有类别；补充数据集是你自己分的，大多与名称所指的类别一致。
- **回复**：„korrigiert: Herkunft der initialen Labels ergänzt. Der Primärdatensatz lag bereits klassifiziert vor, die ergänzten Baugruppen habe ich selbst zugeordnet, meist passend zur Benennung.“

### 14 · 4.2.1 Classes（约第 7 页），Combined unit 那段
- **原文**：„It thereby differs from the Multi-axis system (Gantry), which provides a freely addressable workspace, and from the Robot …“
- **Jonas**：„Nur qualitativ, aber nicht explizit abgegrenzt. Was ist der Gantry-Test konkret?“ —— 中文：只是定性描述，没有明确划界。Gantry 测试具体是什么？
- **怎么改**：段中加一句：„An assembly is assigned to Multi-axis system (Gantry) only if it passes the gantry test: its linear axes are orthogonal and span a Cartesian workspace, at least two of them are horizontal (X and Y), and the first horizontal axis (X) is guided on both sides, so that both ends of the Y-axis are guided along X (portal or bridge structure).“
- **改完的意思**：按 Codebook 写出三条标准：轴互相正交、至少两条水平轴（X、Y）、X 轴两侧导向（门架/桥式）。
- **回复**：„korrigiert: Gantry-Test mit den drei Kriterien aus dem Codebook ergänzt“

### 6 · 4.1 Assembly Dataset（约第 4–5 页），第 3 段第 4 句
- **原文**：„This variation reflects the conditions under which assemblies are **retrieved** in engineering practice …“
- **Jonas**：„Documented, not retrieved“
  - 中文：应该用 documented（被记录/归档），而不是 retrieved（被检索/调取）。
- **怎么改**：retrieved → **documented**
- **改完的意思**：资料多少不一，反映的是工程实践中 BG 被**记录归档**的真实情况。
- **回复**：„korrigiert: documented“
  - 中文：已改为 documented。
### 12 · 4.2.1 Classes（约第 6 页），第 1 段第 1 句
- **原文**：„Following the concept of main function introduced in Section 2.1, each assembly is assigned to **exactly one class** according to its dominant main function …“
- **Jonas**：„In welchem Kontext: Ground Truth Bildung, Labeling der Menschen, LLM Labeling?“
  - 中文：这里说“每个 BG 只归入一个类别”，指的是哪种情境？建立参考答案、人工标注，还是 LLM 标注？（三者情况不同。）
- **怎么改**（你自己改的，我在 v0.3 里照样做了）：整段改为
  > Following the concept of main function introduced in Section 2.1, the classification scheme comprises seven classes defined by the dominant main function, that is, the purpose for which the assembly exists in the process: six classes for handling functions and one for assemblies that fall outside them (Figure 4.1, Table 4.2). Apart from the gripper, the handling classes are mainly distinguished by … motion sequence. N in Figure 4.1 denotes the number of assemblies initially assigned to each class in the dataset (Section 4.2). [r16，调整顺序后改写；原为 „To compose the dataset, each assembly was initially assigned to one class (N in Figure 4.1); the reference labels were established later in the review.“]
- **改完的意思**：
  - 第一句只说“分类体系有七个类别，按主功能定义”，不再笼统地说每个 BG 只有一个类别。
  - 原来第二句（六类 + 一类）合并进第一句，避免重复。
  - 最后一句说明：图 4.1 的 N 是组建数据集时的**初步分类**；参考标签是后来 Review 时才确定的。
- **回复**（你的最终版）：„Gemeint war die initiale Einteilung beim Zusammenstellen des Datensatzes. Laut Codebook vergeben die Teilnehmenden eine Klasse, bei Mehrdeutigkeit optional eine Zweitwahl; das LLM gibt eine Hauptklasse aus, optional Alternativklassen bei Mehrdeutigkeit (kaum genutzt). Die Referenzlabels entstanden erst im Review.“
  - 中文：这里指的是组建数据集时的初步分类。按 Codebook，参与者给一个类别，有歧义时可选第二选择；LLM 给一个主类别，有歧义时可选给备选类别（很少用到）。参考标签是在 Review 中才确定的。

### 13 · 4.2.1 Classes（约第 6 页），第 1 段最后一句
- **原文**：„Apart from the gripper, the handling classes are **distinguished** by the number of rotary (R) and translational (T) actuators …“
- **Jonas**：„P: mainly distinguished – es gibt auch weitere Kriterien“
  - 中文：不够精确，应写“**主要**按……区分”，因为还有别的标准（例如 Gantry 标准）。
- **怎么改**：加 **mainly** → „are mainly distinguished by …“
- **改完的意思**：执行器数量是**主要**依据，但不是唯一依据。
- **回复**（你的版本）：„korrigiert: mainly distinguished“
  - 中文：已改为 mainly distinguished。

### 15 · 4.2.2 Decision Logic（约第 8 页），第 1 段第 1 句
- **原文**：„**Classification** follows a fixed sequence of steps.“
- **Jonas**：„P: Human Workshop Classification, Ground Truth Classification?“
  - 中文：不够精确。这里的“分类”指什么？Workshop 里人的分类，还是建立参考答案时的分类？
- **怎么改**：→ „**The codebook prescribes** a fixed sequence of steps for classification.“
- **改完的意思**：明确这是 **Codebook 规定**的步骤，不是在描述参与者实际怎么做（我们并不知道他们实际怎么做）。
- **回复**：„korrigiert: als Vorgabe des Codebooks formuliert“
  - 中文：已改，写成 Codebook 规定的流程。
### 16 · 4.2.2 Decision Logic（约第 8 页），第 1 段第 3 句
- **原文**：„**Unless the image clearly shows the motion sequence**, the designation and image must be supplemented by at least one additional source …“
- **Jonas**：„P: … Wer bewertet, ob image clear ist? Auch bezieht es sich nicht nur auf die motion sequence, sondern z.B. auf Aktoren oder Gantry-Kriterium.“
  - 中文：不够精确。谁来判断图片是否“清楚”？而且不只涉及运动过程，还涉及执行器或 Gantry 标准。
- **怎么改**：→ „**Unless the classifier can recognize the motion sequence unambiguously from the image**, …“
- **改完的意思**：
  - 判断者明确了：是**分类者本人**。
  - 依据保持 Codebook 原文（Codebook 只写了“除非从图片能毫无疑问地看出运动过程”），所以没有加执行器、Gantry。
- **回复**：„korrigiert: Die Einschätzung liegt bei der klassifizierenden Person. Das Kriterium bleibt wie im Codebook der Bewegungsablauf.“
  - 中文：已改，判断在于分类者本人。标准与 Codebook 一致，仍是运动过程。
### 17 · 4.2.2 Decision Logic（约第 8 页），第 2 段第 1 句
- **原文**：„Second, **the actuators are counted**.“
- **Jonas**：„P: Das könntest du nur für die Bildung der Ground Truth benennen … wie genau die Teilnehmer vorgegangen sind, können wir nicht sagen … Wenn du dich auf den Inhalt des Codebooks beziehst, also die Regeln, müsstest du es anders formulieren.“
  - 中文：只有建立参考答案时，你才能这样说。参与者具体怎么做的，我们说不准（我们只拿到标签和附加信息），即使很可能，也不代表他们真的数了执行器。如果你说的是 Codebook 的规则，就要换个说法。
- **怎么改**：→ „Second, **the codebook requires the actuators to be counted**.“
- **改完的意思**：第二步是 Codebook **要求**对执行器计数，而不是声称参与者确实这样做了。
- **回复**：„korrigiert: als Regel des Codebooks formuliert, nicht als tatsächliches Vorgehen der Teilnehmenden“
  - 中文：已改，写成 Codebook 的规则，而不是参与者的实际做法。
### 18 · 4.2.2 Decision Logic（约第 8–9 页），第 3 段第 2 句
- **原文**：„If the main function is **not a handling function**, the assembly is assigned to None of the Available Classes.“
- **Jonas**：„P: not determined by the class definition. Wir können nicht ausschließen, dass die Klassendefinitionen alle denkbaren handling functions beinhalten …“
  - 中文：应写成“不在类别定义范围内”。我们不能保证类别定义涵盖了所有搬运功能，而且某样东西（例如传送带）算不算搬运单元也见仁见智。
- **怎么改**：→ „If the main function is **not covered by any of the class definitions**, …“
- **改完的意思**：第 7 类是“不符合任何类别定义”的 BG，而不是“非搬运功能”的 BG。
- **回复**：„korrigiert: not covered by any of the class definitions“
  - 中文：已改为 not covered by any of the class definitions。
### 19 · 4.2.2 Decision Logic（约第 9 页），同一段：类名
- **原文**：„None of the **A**vailable Classes“
- **Jonas**：„R“
  - 中文：拼写问题。大写字母不对。
- **怎么改**：所有类名按 Jonas 在 ICED Paper 里的写法，只有首个单词首字母大写，正文和表格里一共 74 处：
  - Linear unit
  - Rotary unit
  - Combined unit
  - Multi-axis system
  - None of the available classes

  图 4.1 是图片，没有改。
- **改完的意思**：类名写法统一，和 Paper 一致。
- **回复**：„korrigiert: Klassennamen durchgehend wie im Paper“
  - 中文：已改，类名全文统一按 Paper 的写法。
- **修订显示**：只有这一处（Available → available、Classes → classes）保留修订标记；其余 70 多处类名已直接改好，不显示修订，避免太乱。

- **待确认**：Paper 里第 7 类叫 „None of the classes“，论文里叫 „None of the available classes“，要不要统一，可以问 Jonas。

### 20 · 4.2.2 Decision Logic，图 4.2（KI 声明）
- **Jonas**：„KI-Unterstützung bei Abb. bitte transparent machen (Erklärung zur KI-Unterstützung am Dokumentende)“
  - 中文：请把图的 AI 辅助写明，放在文末的 AI 辅助声明里。
- **怎么改**：文末原来的德语声明（只提 ChatGPT/Gemini 改语言）换成英语：
  > Declaration on AI Assistance
  > Claude (Anthropic) and Google Gemini were used for language improvement and translation as well as for creating and laying out the figures. Claude was also used to generate Python code for the LLM experiments and the data analysis. All AI-generated content was reviewed by the author.
- **改完的意思**：Claude 和 Gemini 用于语言润色、翻译以及图的制作和排版；Claude 还用于生成实验和数据分析的 Python 代码；所有 AI 生成内容都经作者检查。
- **回复**：„korrigiert: KI-Unterstützung bei den Abbildungen in der Erklärung am Dokumentende ergänzt“
  - 中文：已改，文末声明里补上了图的 AI 辅助。

### 21 · 4.2.2 Decision Logic（约第 9 页），图 4.2 标题
- **原文**：„Figure 4.2: Classification decision flowchart“
- **Jonas**：„P: Codebook Classification decision flowchart“
  - 中文：建议在标题里写明是 Codebook 的流程图。
- **怎么改**：→ „Figure 4.2: **Codebook** classification decision flowchart“
- **改完的意思**：这张流程图画的是 Codebook 的规则，不是参与者的实际做法。
- **注意**：图目录要在 Word 里右键 → „Felder aktualisieren“ 才会跟着变。
- **回复**：„korrigiert: Codebook classification decision flowchart“
  - 中文：已改为 Codebook classification decision flowchart。
### 22 · 4.2.2 Decision Logic（约第 9 页），第 4 段末尾
- **原文**（段末）：„… since its kinematics are no longer exclusively rotary. Appendix A contains the full codebook and all borderline cases.“
- **Jonas**：„Veraltet? Ich meine, hier lassen wir ja Mehrdeutigkeit zu, oder?“
  - 中文：这是不是过时了？我们不是允许多义了吗？（这段读起来像每个 BG 只有一个类别。）
- **怎么改**：在 „Appendix A contains …“ 前加一句：
  > The codebook requires one class per assembly, with an optional second choice if the assignment is ambiguous; where the documentation supports several classes, the reference allows several labels (Section 4.5.1).
- **改完的意思**：Codebook 要求每个 BG 给一个类别，有歧义时可另选第二个；文档支持多个类别时，参考答案允许多个标签（见 4.5.1）。这样把 Codebook 的规则和参考答案的多义分开说清楚了。
- **回复**：„korrigiert: Satz ergänzt. Laut Codebook eine Klasse, bei Mehrdeutigkeit optional eine Zweitwahl; die Referenz lässt mehrere Labels zu, wenn die Dokumentation mehrere Klassen stützt.“
  - 中文：已改，补了一句。按 Codebook 给一个类别，有歧义时可选第二选择；文档支持多个类别时，参考答案允许多个标签。
### 23 · 4.3 Workshop Design and Implementation（约第 10 页），第 2 段
- **原文**：„… participants began by spending approximately ten minutes reading the codebook. **They** then classified the assemblies individually …“
- **Jonas**：„Vorher: Fragen zum Schema beantwortet und Beispiele besprochen.“
  - 中文：在那之前，还回答了关于分类体系的问题，并讨论了例子。（少写了一步。）
- **怎么改**：在 „They then classified …“ 前加：„Open questions about the classification scheme were then answered and examples were discussed.“
- **改完的意思**：先读 Codebook → 答疑、讨论例子 → 再各自分类。
- **回复**：„korrigiert: Schritt ergänzt“
  - 中文：已改，补上了这一步。
### 25 · 4.4 Evaluation Procedure（约第 11–12 页），α 那段第 3 句
- **原文**：„… restricting the calculation to E1 and E2 tends to raise α**; the value for all assemblies is therefore reported for comparison**.“
- **Jonas**：„Very worthy detail“
  - 中文：这个细节很有价值（是表扬，不是要改）。
- **怎么改**：保留“只算 E1/E2 会抬高 α”这个说明；删掉后半句“因此也报告全部 BG 的值作对照”，因为第 27 条要求删掉包含 M 的 α。
- **改完的意思**：只说明这个偏差，不再报告包含 M 的 α。
- **回复**：„korrigiert: Teilsatz zum Wert für alle Baugruppen gestrichen, siehe Kommentar unten. Die Erklärung selbst bleibt.“
  - 中文：已改，删掉了关于全部 BG 那个值的半句（见下一条批注），这个说明本身保留。
### 27 · 4.5.2 Inter-Annotator Agreement（约第 13 页），第 1 段第 3–4 句
- **原文**：„Including regime M in the analysis of the full dataset yielded an α of 0.751 … The difference between the two values reflects the exclusion of the assemblies whose classification remained ambiguous after the review.“
- **Jonas**：„Irrelevant, as ambiguity cannot be captured.“
  - 中文：这个没有意义，因为 α 无法体现多义。
- **怎么改**：这两句都删掉。
- **改完的意思**：只报告 E1/E2 上的 α。
- **注意**：0.806 还是旧数字，之后要换成 R3 的值（人工 α = 0.779，158 个单义 BG）。
- **回复**：„korrigiert: Satz und Vergleich gestrichen. Die α-Werte werden noch auf R3 aktualisiert.“
  - 中文：已改，这句和对比都删了。α 的数值之后还会更新为 R3 的结果。
### 29 · 4.6 Implications for the LLM Evaluation（约第 14 页），第 1 段末句
- **原文**：„… and a human baseline for the time required.“
- **Jonas**：„And for the human performance on the task“
  - 中文：还要加上：也提供了人在这个任务上表现的基线。
- **怎么改**：→ „… a human baseline for the time required **and for the classification performance**.“
- **改完的意思**：Workshop 既提供了人工耗时的基线，也提供了人工分类表现的基线。
- **回复**：„korrigiert“
  - 中文：已改。

---

## 第 5 章

### （无批注）· 第 5 章开头，5.1 之前（约第 15 页）：预实验的输出格式
- **原文**：„… in four output formats, which **requested** either only the primary class or additional information such as alternative classes. The format **requesting** only the primary class achieved results … All subsequent experiments therefore adopted this output format.“
- **为什么改**：最终格式（L1）**必须**给主类别，备选类别是**可选**的；L2–L4 是**强制**要求额外信息。原文看不出这个区别。
- **怎么改**：
  - requested / requesting → **required / requiring**
  - 补上 „and an assessment of ambiguity“
  - 段末加：„In this format, alternative classes could optionally be given in case of ambiguity; they were rarely used and are not considered in the evaluation.“
- **改完的意思**：四种格式里，只强制要求主类别的那种效果最好，后续都用它；这种格式下，有歧义时可以选择性给备选类别，但很少用，评价时不考虑。
- **回复**：无（没有对应批注）。

### 32 · 5.1 Setup and Configurations（约第 15 页），第 1 段
- **原文**：„The temperature was set to 0 for all models. … The token usage of each request was recorded for the cost analysis.“
- **Jonas**（批注挂在段末）：„Also the LLMs rationale for the decision was captured, wasn't it?“
  - 中文：LLM 做决定的理由也记录了吧？（应该写进去。）
- **怎么改**：
  - 温度：→ „The temperature was set to 0 for all models that support this parameter; GPT-5.5 only allows its default temperature.“
  - 段末加：„In addition to the predicted class, each response contained the data used and a justification of the decision.“
- **改完的意思**：
  - 能设温度的模型都设为 0，GPT-5.5 只能用默认温度。
  - 每个回答除了类别，还包含用到的数据和判断理由。
- **回复**：„korrigiert: Temperatur angepasst, GPT-5.5 erlaubt nur die Standard-Temperatur. Außerdem ergänzt, dass jede Antwort neben der Klasse die verwendeten Daten und eine Begründung enthält.“
  - 中文：已改：温度调整了，GPT-5.5 只允许默认温度。另外补充了每个回答除类别外还包含用到的数据和判断理由。
### 37 · 5.4 Input Representation（约第 19 页），图片输入错误分析那段第 2 句
- **原文**：„The reasoning of these classifications **points to two causes** that occurred only with this representation.“
- **Jonas**：„Gut, aber zu scharf formuliert. Es ist wahrscheinlich, aber nicht erwiesen, dass dies die Ursache ist.“
  - 中文：写得好，但说得太绝对。这很可能是原因，但没有被证明。
- **怎么改**：→ „The reasoning of these classifications **suggests two likely causes** …“
- **改完的意思**：从推理理由看，**可能**有两个原因（不再说成确定的结论）。
- **回复**：„korrigiert: vorsichtiger formuliert“
  - 中文：已改，措辞更谨慎。

---

## 回复的写法
统一用 korrigiert: 开头，简短，不加不必要的引号和括号。

## 第 5 章（只回复）
### 34 · 5.2，Bootstrap 那段
- **Jonas**：BCa 是否合适？F1 抽样时某类没被抽到会出现除以 0，怎么处理？
- **回复**：„BCa wird jetzt verwendet, die Werte sind neu berechnet. Text und Werte in Kapitel 5 passe ich noch an, die 0-Teilung bei F1 kläre ich dabei mit.“ —— 中文：现在用 BCa，数值已重算；第 5 章正文和数值之后再改，F1 除零问题届时一起处理。

### 55 · 5.7 错误分析，0804EN7325
- **Jonas**：Gantry 也可以只有 2 条轴（他猜这里是 X–Z）。
- **回复**：„Richtig: Laut Codebook reichen zwei Achsen, wenn beide horizontal sind (X, Y); eine vertikale Achse ist optional. Ich prüfe die Achsanordnung von 0804EN7325 und präzisiere den Satz.“ —— 中文：对，按 Codebook 两条轴也可以，只要都是水平的（X、Y），竖直轴可有可无。我会核对这个 BG 的轴布置并改准这句话。
- **待办**：查 0804EN7325 的两条轴是否都水平，再改正文。

### 8 · 4.1 数据集，“five CAD screenshots”（v0.10）
- **Jonas**：„All inserted into LLMs?“ —— 这些截图都输入给 LLM 了吗？
- **修改 1**（5.4 Input Representation）：„The PDF representation contains all PDF files**, including the CAD screenshots converted to PDF**, …“ —— PDF 模式包含全部 PDF，截图也转成了 PDF。
- **修改 2**（同一段，Tesseract 引用之后，v0.11 缩短）：新增 „In the image representation, if a request exceeded the size limit, multi-page documents were truncated; the pages actually sent were logged.“ —— 图片模式下，请求超出大小限制时，多页文档会被截短；实际发送的页数有记录。
- **回复**：„korrigiert: in Abschnitt 5.4 ergänzt. Die fünf Screenshots wurden in allen drei Repräsentationen verwendet: in der PDF-Repräsentation als PDF, in der Bild-Repräsentation als Bilder in derselben Anfrage, in der Text-Repräsentation per OCR, wobei dort kaum Text entsteht.“ —— 中文：已在 5.4 补充。五张截图三种模式都用了：PDF 模式里是 PDF，图片模式里和其他图片在同一个请求里，文本模式里经过 OCR，但几乎提取不出文字。

### 9b · 4.1 数据集，Jonas 评论 „Etwas umständlich partitioniert …“（r12）
- **Jonas**：分得有点繁琐；交代一次这些 BG 分两批分类后，直接说 199 个 BG 即可。
- **修改**：4.1 开头改为 „The assemblies were compiled and classified in labeling workshops in two batches of 129 and 70 assemblies, both subject to the same documentation requirements. The dataset provides a common test basis …“；删掉 „with the primary set used for the main experiments and the supplementary set for additional experiments“。第 4 章其余处 primary/supplementary set 改为 first/second batch 或 the two batches；表 4.1 列名改为 Batch 1 / Batch 2。5.1 里定义：the remaining 115 assemblies of the first batch, hereafter the primary set, and the 70 assemblies of the second batch, hereafter the supplementary set（第 5 章其余沿用这两个名称）。
- **回复**：„korrigiert: Datensatz als 199 BG beschrieben, die in zwei Schüben klassifiziert wurden. Die Aufteilung nach Verwendung (14 für das Prompt Engineering, 115 für die Auswahl, 185 für die finale Evaluation) erkläre ich in Kapitel 5.“

### 9c · 4.1，„main assemblies and subassemblies“（r13）
- **Jonas**：„Welcher Anteil wovon? Was ist der Unterschied zwischen beiden?“ —— 两者各占多少？区别是什么？
- **修改**：改为 „The dataset comprises custom-engineered assemblies designed and manufactured in-house by BMG“。
- **回复**：„korrigiert: Unterscheidung entfernt. Für die Klassifikation spielt die Ebene keine Rolle, entscheidend ist die Hauptfunktion der Baugruppe.“ —— 已删去区分；分类与层级无关，取决于 BG 的主功能。

### 9 · 第 4 章顺序（r14，评论 37，未用修订标记）
- **Jonas**：„Ich würde erst die Klassen und das Codebook erklären, bevor du den Datensatz erklärst.“ —— 先讲类别和 Codebook，再讲数据集。
- **修改（直接改，不显示修订）**：原 4.2 Classification Scheme and Codebook 移到前面成为 4.1（4.1.1 Classes、4.1.2 Decision Logic），原 4.1 Assembly Dataset 成为 4.2。表号互换：表 4.1 = Classes of the codebook，表 4.2 = Distribution of assemblies by functional class；正文引用随之改为 Table 4.1/4.2、Section 4.1、Section 4.1.2；章引言改为 „First, the codebook defining the functional classes and the assembly dataset are presented.“ 图号不变。
- **回复**：„korrigiert: Reihenfolge geändert, Klassen und Codebook stehen jetzt vor dem Datensatz.“
- **注意**：在 Word 里全选后按 F9 更新目录、图表目录。

### 7 · 4.2 Teamcenter/DFC 那段（r17，评论 35）
- **Jonas**：„S: Einführungen wie diese stehen eher vor dem Ergebnisteil“ —— 这类系统介绍应放在结果部分之前。
- **处理**：暂不移动；写第 3 章时移到 3.2 Situation Analysis，4.2 只留数据来源一句；4.1.2 中 „Teamcenter or DFC (Section 4.2)“ 届时把 4.2 改成 3.2（r20 已先加引用 Section 4.2）。
- **回复**：„Wird in Kapitel 3.2 (Situationsanalyse) verschoben, sobald das Kapitel geschrieben ist.“ —— 第 3 章写好后移到 3.2（现状分析）。

### 10b · 4.2 初始标签引用 Codebook + 章引言（r18，评论 39）
- **修改 1**：„… was assigned an initial class label according to the classes of the codebook (Section 4.1.1), based on its designation …“ —— 初始标签按 Codebook 的类别（4.1.1）给出。
- **修改 2**（章引言）：„First, the codebook that defines the functional classes is presented, followed by the assembly dataset.“ —— 先介绍定义类别的 Codebook，然后是数据集。
- **回复（更新原回复）**：„korrigiert: Verweis auf die Klassen des Codebooks und Herkunft der initialen Labels ergänzt. Der erste Schub lag bereits klassifiziert vor, die Baugruppen des zweiten Schubs habe ich selbst zugeordnet, meist passend zur Benennung.“ —— 已补充对 Codebook 类别的引用和初始标签来源。第一批原本就已分类，第二批是我自己分的，大多和名称一致。

### 4.2 段落顺序（r19）
- 初始标签那段 „Prior to the workshops …“ 移到表 4.2 那段之前（未用修订标记）。
- 表 4.2 那句改为 „Table 4.2 shows the distribution of these initial labels across the seven classes.“（修订标记）—— 表 4.2 统计的是初始标签。

## 待你提供的信息
- 4：除 Germany、China、Turkey 外还有哪些国家

## 图的更新（v0.6–v0.8）
- 图 4.2：类名小写；Gantry 菱形改成问句 „Case B: Gantry test passed?“ + 三条标准（X, Y 定义），分支 yes/no；Case A 同格式。源文件 `thesis/figures/fig_4_2_decision_flowchart.dot`
- 图 4.4：类名小写。论文里的版本含 BG 图片（不在 repo，repo 是公开的），所以只替换了变动的单元格文字；脚本 `thesis/figures/make_fig_4_4.py` 已更新
- 图 4.1：类名仍是大写，源文件不在 repo，需要自己改
- 换图不显示为修订
