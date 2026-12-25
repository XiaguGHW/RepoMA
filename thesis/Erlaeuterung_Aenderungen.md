# 论文修改逐条讲解（按当前章节顺序）

对应文件：`MA_Duanni_Wang_v0.2_r25.docx`（发给 Jonas 时改名为 v0.2）。
顺序 = 文档里从前到后的顺序（第 4 章已调整为先 Codebook、后数据集）。
每处都写：原文 → 改后 → 改后的中文意思 → 改了什么；有 Jonas 评论的再写评论和回复（附中文）。
“修订”= Word 里显示为修订标记；“直接改”= 不显示修订。

---

## 缩略语表（List of Abbreviations）

### FN、FP 两行（修订）
- **改后**：新增 FN = False Negative，FP = False Positive。
- **中文**：FN 假阴性（属于该类却没被判成该类），FP 假阳性（不属于该类却被判成该类）。
- **Jonas 评论 9**：„FN, FP?“ —— 缩略语表里只有 TP，FN 和 FP 呢？
- **回复**：„FN und FP ergänzt“ —— 已补上 FN 和 FP。

## 第 3 章 Methodology

### 标题处（只回复）
- **Jonas 评论 25**：„Would also be valuable, to have chapter 1-3“ —— 最好也有第 1–3 章。
- **回复**：„Kapitel 1–3 werden noch ergänzt.“ —— 第 1–3 章之后补上。

---

## 第 4 章 Classification Framework and Ground-Truth Establishment

### 章引言，倒数第三句（修订）
- **原文**：First, the assembly dataset and the codebook defining the functional classes are presented.
- **改后**：First, the codebook that defines the functional classes is presented, followed by the assembly dataset.
- **中文**：本章先介绍定义各功能类别的 Codebook，然后介绍 BG 数据集。
- **改了什么**：配合第 4 章新顺序（先 Codebook 后数据集），并把过长的主语拆开。

### 整章顺序（直接改）
- **改了什么**：原 4.2 Classification Scheme and Codebook 移到前面成为 4.1（4.1.1 Classes、4.1.2 Decision Logic）；原 4.1 Assembly Dataset 变成 4.2。表号互换：表 4.1 = Classes of the codebook，表 4.2 = Distribution of assemblies by functional class。正文里的 Table 4.1/4.2、Section 4.1、Section 4.1.2 等引用已跟着改。
- **原因**：Jonas 评论 37（见 4.2 表 4.2 那段）。
- **注意**：Word 里 Ctrl + A、F9 更新目录和图表目录。

### 类名大小写（直接改，仅一处修订）
- **改了什么**：全文类名统一成只有首词首字母大写：Linear unit、Rotary unit、Combined unit、Multi-axis system (Gantry)、None of the available classes（和 Jonas 的论文一致）。只在评论 19 那处（4.1.2 第三段）保留修订，其余直接改。
- **图**：图 4.2（决策流程图）、图 4.4 的类名也已改成小写；图 4.1 在 r23 换成了 Zwischenpräsentation（15.10.2026）第 5 页里的新版本（类名已是小写），按原宽度插入、高度按比例。该图含 BG 的 CAD 图片，不放进 repo。

---

## 4.1 Classification Scheme and Codebook

### 4.1.1 Classes，第 1 段（修订）
- **原文**：Following the concept of main function introduced in Section 2.1, each assembly is assigned to exactly one class according to its dominant main function, that is, the purpose for which the assembly exists in the process. The classification scheme includes six categories for handling functions and one category for assemblies that fall outside those six (Figure 4.1, Table 4.1). Apart from the gripper, the handling classes are distinguished by the number of rotary (R) and translational (T) actuators that realize the motion sequence.
- **改后**：Following the concept of main function introduced in Section 2.1, the classification scheme comprises seven classes defined by the dominant main function, that is, the purpose for which the assembly exists in the process: six classes for handling functions and one for assemblies that fall outside them (Figure 4.1, Table 4.1). Apart from the gripper, the handling classes are mainly distinguished by the number of rotary (R) and translational (T) actuators that realize the motion sequence. N in Figure 4.1 denotes the number of assemblies initially assigned to each class in the dataset (Section 4.2).
- **中文**：按照 2.1 节引入的主功能概念，分类方案包含七个类别，由主导主功能决定，也就是 BG 在工艺中存在的目的：六个搬运功能类别，加一个用于不属于这六类的 BG（图 4.1、表 4.1）。除抓手外，各搬运类别**主要**按实现运动过程的旋转（R）和平移（T）执行器数量区分。图 4.1 中的 N 表示数据集里最初分到每一类的 BG 数量（见 4.2）。
- **改了什么**：
  1. 删掉 “each assembly is assigned to exactly one class”（Jonas 问“在哪个场景下只给一个类”，这句容易引起误解），改为描述方案本身有七类；categories 统一为 classes。
  2. distinguished → mainly distinguished（还有其他标准，如 Gantry 测试）。
  3. 新增最后一句解释图 4.1 里的 N（调整顺序后数据集在后面，所以加引用 4.2）。
- **Jonas 评论 42**：„Currently open“（标在 Section 2.1 上）—— 2.1 节目前还空着。
  **回复**：„Abschnitt 2.1 wird noch ergänzt.“ —— 2.1 节之后补上。
- **Jonas 评论 43**：„In welchem Kontext: Ground Truth Bildung, Labeling der Menschen, LLM Labeling?“ —— “只分一个类”是在哪个场景下？建立参考标签、人工标注还是 LLM 标注？
  **回复（你自己改写的）**：„Gemeint war die initiale Einteilung beim Zusammenstellen des Datensatzes. Laut Codebook vergeben die Teilnehmenden eine Klasse, bei Mehrdeutigkeit optional eine Zweitwahl; das LLM gibt eine Hauptklasse aus, optional Alternativklassen bei Mehrdeutigkeit (kaum genutzt). Die Referenzlabels entstanden erst im Review.“ —— 指的是汇编数据集时的初始分类。按 Codebook，参与者给一个类，有歧义时可选填第二选择；LLM 输出一个主类，有歧义时可选输出备选类（几乎没用到）。参考标签是后来在 review 中确定的。
- **Jonas 评论 44**：„P: mainly distinguished – es gibt auch weitere Kriterien“ —— 不够精确：应写“主要按……区分”，因为还有其他标准。
  **回复**：„korrigiert: mainly distinguished“ —— 已改为 mainly distinguished。

### 4.1.1 图 4.1 和表 4.1 的排版（直接改，r22）
- **问题**：图 4.1 和表 4.1 紧挨着，中间有三个空段落，表格被分页拆成两半，页面中间留下大片空白。
- **改了什么**：Combined unit 和 None of the available classes 这两段移到图 4.1 和表 4.1 之间；删掉三个空段落；表 4.1 设为不跨页拆分（整张表放在同一页）。现在是：第 1 段 → 图 4.1 → 两段说明 → 表 4.1 和注释 → 4.1.2。文字内容没有改。

### 4.1.1 Classes，Combined unit 那段（修订）
- **新增句**：An assembly is assigned to Multi-axis system (Gantry) only if it passes the gantry test: its linear axes are orthogonal and span a Cartesian workspace, at least two of them are horizontal (X and Y), and the first horizontal axis (X) is guided on both sides, so that both ends of the Y-axis are guided along X (portal or bridge structure).
- **中文**：只有通过 Gantry 测试的 BG 才归为多轴系统（Gantry）：直线轴互相正交、构成笛卡尔工作空间；至少两条是水平轴（X 和 Y）；第一条水平轴（X）两侧导向，使 Y 轴两端都沿 X 导向（门式或桥式结构）。
- **改了什么**：把 Codebook 里 Gantry 测试的三条标准写进正文。
- **Jonas 评论 47**：„Nur qualitativ, aber nicht explizit abgegrenzt. Was ist der Gantry-Test konkret?“ —— 只是定性描述，没有明确界定。Gantry 测试具体是什么？
  **回复**：„korrigiert: Gantry-Test mit den drei Kriterien aus dem Codebook ergänzt“ —— 已补上 Codebook 里 Gantry 测试的三条标准。

### 4.1.2 标题（修订，r25）
- **原文**：Decision Logic → **改后**：Codebook Decision Logic
- **中文**：Codebook 的决策逻辑。
- **改了什么**：标题点明这是 Codebook 规定的逻辑，不是参与者的实际做法；和图 4.2 标题 „Codebook classification decision flowchart“ 写法一致。

### 4.1.2 Decision Logic，第 1 段（修订）
- **原文**：Classification follows a fixed sequence of steps. … Unless the image clearly shows the motion sequence, the designation and image must be supplemented by at least one additional source from Teamcenter or DFC, such as …
- **改后**：The codebook prescribes a fixed sequence of steps for classification. … Unless the classifier can recognize the motion sequence unambiguously from the image, the designation and image must be supplemented by at least one additional source from Teamcenter or DFC (Section 4.2), such as the 3D view, the drawing or the bill of materials.
- **中文**：Codebook 规定了固定的分类步骤。首先确定 BG 的运动过程和主功能。除非分类者能从图片中毫无疑问地看出运动过程，否则名称和图片之外必须至少再看 Teamcenter 或 DFC（见 4.2）里的一个资料，比如 3D 视图、图纸或 BOM。
- **改了什么**：
  1. 主语改为 “The codebook prescribes”，表明这是 Codebook 的规定，不是参与者实际怎么做的。
  2. “image clearly shows” 改为 “classifier can recognize … unambiguously”，明确由分类者判断，和 Codebook 原文一致。
  3. 加引用 (Section 4.2)，因为 Teamcenter/DFC 在 4.2 才介绍；以后这段介绍移到第 3 章时改成 3.2。
- **Jonas 评论 49**：„P: Human Workshop Classification, Ground Truth Classification?“ —— 不够精确：这里说的是工作坊人工分类，还是参考标签的分类？
  **回复**：„korrigiert: als Vorgabe des Codebooks formuliert“ —— 已改成 Codebook 的规定。
- **Jonas 评论 50**：„P: … Wer bewertet, ob image clear ist? Auch bezieht es sich nicht nur auf die motion sequence, sondern z.B. auf Aktoren oder Gantry-Kriterium. Hier fehlt noch etwas Präzision.“ —— 谁来判断图片是否清楚？而且这不只关系到运动过程，还关系到执行器或 Gantry 标准。这里还不够精确。
  **回复**：„korrigiert: Die Einschätzung liegt bei der klassifizierenden Person. Das Kriterium bleibt wie im Codebook der Bewegungsablauf.“ —— 已改：由分类者自己判断；判断标准和 Codebook 一样，仍是运动过程。

### 4.1.2 Decision Logic，第 2 段（修订）
- **原文**：Second, the actuators are counted.
- **改后**：Second, the codebook requires the actuators to be counted.
- **中文**：第二，Codebook 要求数执行器。
- **改了什么**：同上，写成 Codebook 的规则，不说参与者实际数了。
- **Jonas 评论 51**：„P: Das könntest du nur für die Bildung der Ground Truth benennen, wie genau die Teilnehmer vorgegangen sind, können wir nicht sagen. … Wenn du dich auf den Inhalt des Codebooks beziehst, also die Regeln, müsstest du es anders formulieren.“ —— 这只能用来描述参考标签的建立；参与者具体怎么做的我们不知道，只拿到了标签和附加信息。如果说的是 Codebook 的规则，就要换个写法。
  **回复**：„korrigiert: als Regel des Codebooks formuliert, nicht als tatsächliches Vorgehen der Teilnehmenden“ —— 已改成 Codebook 的规则，而不是参与者的实际做法。

### 4.1.2 Decision Logic，第 3 段（修订）
- **原文**：If the main function is not a handling function, the assembly is assigned to None of the Available Classes.
- **改后**：If the main function is not covered by any of the class definitions, the assembly is assigned to None of the available classes.
- **中文**：如果主功能不在任何类别定义的范围内，该 BG 归为“None of the available classes”（不属于任何可用类别）。
- **改了什么**：“不是搬运功能”改为“不被任何类别定义覆盖”；类名大小写在这里用修订显示。
- **Jonas 评论 52**：„P: not determined by the class definition. Wir können nicht ausschließen, dass die Klassendefinitionen alle denkbaren handling functions beinhalten. Auch ist es Ansichtssache, ob z.B. ein Förderband als handling unit angesehen wird.“ —— 应写“类别定义无法确定”。我们不能保证类别定义涵盖所有搬运功能；比如输送带算不算搬运单元也是见仁见智。
  **回复**：„korrigiert: not covered by any of the class definitions“
- **Jonas 评论 53**：„R“（标在 None of the Available Classes 上）—— 拼写问题（大小写）。
  **回复**：„korrigiert: Klassennamen durchgehend wie im Paper“ —— 已改：全文类名按论文（Paper）的写法。

### 4.1.2 图 4.3 附近（只回复）
- **Jonas 评论 54**：„KI-Unterstützung bei Abb. bitte transparent machen (Erklärung zur KI-Unterstützung am Dokumentende)“ —— 图片用了 AI 辅助，请在文末的 AI 声明中写清楚。
  **回复**：„korrigiert: KI-Unterstützung bei den Abbildungen in der Erklärung am Dokumentende ergänzt“ —— 已在文末声明里补上图片的 AI 辅助。（声明见本文件最后）

### 图 4.2 标题（修订）
- **原文**：Classification decision flowchart
- **改后**：Codebook classification decision flowchart
- **中文**：Codebook 分类决策流程图。
- **另外（直接改）**：图本身重新生成：类名小写；Gantry 菱形改成问句 „Case B: Gantry test passed?“，里面列出三条标准 (a)(b)(c)；分支写 yes/no；Case A 同样格式。源文件 `thesis/figures/fig_4_2_decision_flowchart.dot`。
- **Jonas 评论 56**：„P: Codebook Classification decision flowchart“ —— 建议标题加上 Codebook。
  **回复**：„korrigiert: Codebook classification decision flowchart“

### 图 4.4（直接改）
- 类名改成小写；只替换了改动的格子，BG 图片保留。脚本 `thesis/figures/make_fig_4_4.py`（repo 里的版本不含 CAD 图片）。

### 4.1.2 最后一段（修订）
- **新增句**：The codebook requires one class per assembly, with an optional second choice if the assignment is ambiguous; where the documentation supports several classes, the reference allows several labels (Section 4.5.1).
- **中文**：Codebook 要求每个 BG 给一个类，分配有歧义时可选填第二选择；如果文档支持多个类别，参考标签允许多个标签（见 4.5.1）。
- **改了什么**：补一句说明“一个类”和“多标签”的关系。
- **Jonas 评论 57**：„Veraltet? Ich meine hier lassen wir ja Mehrdeutigkeit zu oder?“ —— 这是不是过时了？我们不是允许多义吗？
  **回复**：„korrigiert: Satz ergänzt. Laut Codebook eine Klasse, bei Mehrdeutigkeit optional eine Zweitwahl; die Referenz lässt mehrere Labels zu, wenn die Dokumentation mehrere Klassen stützt.“ —— 已补一句。按 Codebook 给一个类，有歧义时可选第二选择；文档支持多个类时，参考标签允许多个。

---

## 4.2 Assembly Dataset

### 第 1 段（修订）
- **原文**：… The dataset consists of two parts: a primary set of 129 assemblies and a supplementary set of 70 assemblies, both subject to the same documentation requirements. Both sets were classified in labeling workshops and provide a common test basis for the human classification reported in this chapter and the LLM experiments in Chapter 5, with the primary set used for the main experiments and the supplementary set for additional experiments. …
- **改后**：… The assemblies were compiled and classified in labeling workshops in two batches of 129 and 70 assemblies, both subject to the same documentation requirements. The dataset provides a common test basis for the human classification reported in this chapter and the LLM experiments in Chapter 5. …
- **中文**：本研究使用 BMG 搬运技术领域的 199 个 BG。它们分两批（129 个和 70 个）汇编，并在标注工作坊中分类，两批的文档要求相同。该数据集是本章人工分类和第 5 章 LLM 实验的共同测试基础。
- **改了什么**：不再分“主集/补充集”两个数据集，改成一个 199 个 BG 的数据集、分两批；删掉“主集用于主实验、补充集用于附加实验”。
- **Jonas 评论 31**：„Etwas umständlich partitioniert. Du kannst direkt über die 199 BG schreiben, wenn einmal geklärt ist, dass die in zwei Schüben klassifiziert wurden.“ —— 分得有点繁琐。交代一次这些 BG 是分两批分类的，后面直接说 199 个 BG 就行。
  **回复**：„korrigiert: Datensatz als 199 BG beschrieben, die in zwei Schüben klassifiziert wurden. Die Aufteilung nach Verwendung (14 für das Prompt Engineering, 115 für die Auswahl, 185 für die finale Evaluation) erkläre ich in Kapitel 5.“ —— 已改成 199 个 BG、分两批分类。按用途的划分（14 个做 prompt engineering、115 个用于选择、185 个用于最终评估）放在第 5 章说明。

### 第 2 段（修订）
- **原文**：The dataset comprises main assemblies and subassemblies designed and manufactured in-house by BMG; …
- **改后**：The dataset comprises custom-engineered assemblies designed and manufactured in-house by BMG; complete workstations and purchased components are not considered.
- **中文**：数据集由 BMG 自行设计和制造的定制 BG 组成；完整工位和外购件不在其中。
- **改了什么**：去掉主装配/子装配的区分。
- **Jonas 评论 32**：„Welche sonst noch?“（标在 Germany, China and Turkey 上）—— 还有哪些国家？
  **未回复**：待你查其他国家。
- **Jonas 评论 33**：„Welcher Anteil wovon? Was ist der Unterschied zwischen beiden?“ —— 两者各占多少？有什么区别？
  **回复**：„korrigiert: Unterscheidung entfernt. Für die Klassifikation spielt die Ebene keine Rolle, entscheidend ist die Hauptfunktion der Baugruppe.“ —— 已删去区分。层级对分类没有影响，关键是 BG 的主功能。

### 第 3 段（修订）
- **原文**：This variation reflects the conditions under which assemblies are retrieved in engineering practice … The supplementary set was compiled to improve the balance among classes in the overall dataset.
- **改后**：This variation reflects the conditions under which assemblies are documented in engineering practice and was retained in the dataset. The second batch was compiled to improve the balance among classes in the overall dataset.
- **中文**：这种差异反映了工程实践中 BG 文档的实际情况，因此保留在数据集里。第二批是为了让整个数据集各类别更均衡而汇编的。
- **改了什么**：retrieved → documented；supplementary set → second batch。
- **Jonas 评论 34**：„Documented, not retrieved“ —— 应该是“记录/编写文档”，不是“检索”。
  **回复**：„korrigiert: documented“

### 第 4 段，Teamcenter/DFC 和五张截图（只回复，正文暂不动）
- **Jonas 评论 35**：„S: Einführungen wie diese stehen eher vor dem Ergebnisteil“ —— 结构问题：这类系统介绍一般放在结果部分之前。
  **回复**：„Wird in Kapitel 3.2 (Situationsanalyse) verschoben, sobald das Kapitel geschrieben ist.“ —— 第 3 章写好后，这段移到 3.2（现状分析）。
  **待办**：移过去后，4.1.2 里的 (Section 4.2) 改成 (Section 3.2)；4.2 只留数据来源一句。
- **Jonas 评论 36**：„All inserted into LLMs?“（标在 five CAD screenshots 上）—— 这些截图都输入给 LLM 了吗？
  **回复**：„korrigiert: in Abschnitt 5.4 ergänzt. Die fünf Screenshots wurden in allen drei Repräsentationen verwendet: in der PDF-Repräsentation als PDF, in der Bild-Repräsentation als Bilder in derselben Anfrage, in der Text-Repräsentation per OCR, wobei dort kaum Text entsteht.“ —— 已在 5.4 补充。五张截图三种输入方式都用了：PDF 模式里转成 PDF，图片模式里和其他图片在同一个请求中，文本模式里经 OCR，但几乎提取不出文字。（正文修改见 5.4）

### 第 5 段，初始标签（修订 + 整段前移）
- **原文**：Prior to the workshops, each of the 199 assemblies was assigned an initial class label based on its designation and documentation in Teamcenter and a manual preliminary review. These initial labels are provisional …
- **改后**：Prior to the workshops, each of the 199 assemblies was assigned an initial class label according to the classes of the codebook (Section 4.1.1), based on its designation and documentation in Teamcenter and a manual preliminary review. For the first batch, these labels were provided with the dataset; for the second batch, they were assigned by the author and in most cases match the class indicated by the designation. These initial labels are provisional because assembly designations do not always indicate the functional class. Their revision is described in Sections 4.4 and 4.5.
- **中文**：工作坊之前，199 个 BG 每个都按 Codebook 的类别（4.1.1）给了一个初始标签，依据是名称、Teamcenter 里的文档和人工初审。第一批的标签随数据集一起提供；第二批由作者分配，大多与名称所示的类别一致。这些初始标签只是暂定的，因为 BG 名称不一定反映功能类别。标签的修订见 4.4 和 4.5 节。
- **改了什么**：加对 Codebook 类别的引用；补上两批初始标签各自的来源；整段移到表 4.2 之前（直接改），因为表 4.2 统计的就是这些初始标签。
- **Jonas 评论 39**：„Wie genau? Siehe letzter Kommentar: Hier fehlt dir die Möglichkeit, auf das Codebook zu referenzieren.“ —— 具体怎么分的？见上一条评论：这里没法引用 Codebook（因为当时 Codebook 写在数据集后面）。
  **回复**：„korrigiert: Verweis auf die Klassen des Codebooks und Herkunft der initialen Labels ergänzt. Der erste Schub lag bereits klassifiziert vor, die Baugruppen des zweiten Schubs habe ich selbst zugeordnet, meist passend zur Benennung.“ —— 已补充对 Codebook 类别的引用和初始标签的来源。第一批原本就已分好类，第二批是我自己分的，大多和名称一致。

### 第 6 段，表 4.2 说明（修订）
- **原文**：Table 4.2 shows the distribution of assemblies across the seven classes defined in the codebook (Section 4.1).
- **改后**：Table 4.2 shows the distribution of these initial labels across the seven classes. With between 22 and 31 assemblies per class, the dataset is approximately balanced.
- **中文**：表 4.2 显示这些初始标签在七个类别中的分布。每类有 22 到 31 个 BG，数据集大致均衡。
- **改了什么**：说明表里统计的是初始标签。
- **Jonas 评论 37**：„S: Ich würde erst die Klassen und das Codebook erklären, bevor du den Datensatz erklärst.“ —— 结构：建议先讲类别和 Codebook，再讲数据集。
  **回复**：„korrigiert: Reihenfolge geändert, Klassen und Codebook stehen jetzt vor dem Datensatz.“ —— 已调整顺序，类别和 Codebook 现在在数据集之前。

### 表 4.2 列名（修订）
- **原文**：Primary set / Supplementary set → **改后**：Batch 1 / Batch 2
- **中文**：第一批 / 第二批。

---

## 4.3 Workshop Design and Implementation

### 第 1 段（修订）
- **新增句**：Open questions about the classification scheme were then answered and examples were discussed.
- **中文**：随后解答了关于分类方案的疑问，并讨论了示例。
- **改了什么**：补上工作坊开始时答疑和讨论示例这一步。
- **Jonas 评论 60**：„Vorher: Fragen zum Schema beantwortet und Beispiele besprochen.“ —— 之前还回答了关于方案的问题、讨论了例子。
  **回复**：„korrigiert: Schritt ergänzt“ —— 已补上这一步。

## 4.4 Evaluation Procedure

### 允许标签集那段（只有评论，未回复）
- **Jonas 评论 63**：现在读者知道 E1、E2、M 的划分规则了；后面最好讨论这些划分的原因，并检查哪些原因有证据支持。

### α 计算那段（修订）
- **原文**：… without distinguishing between the primary and the supplementary set. … restricting the calculation to E1 and E2 tends to raise α; the value for all assemblies is therefore reported for comparison.
- **改后**：… without distinguishing between the two batches. … restricting the calculation to E1 and E2 tends to raise α.
- **中文**：α 在整个数据集上对 E1 和 E2 的 BG 计算，不区分两批。……由于 regime 本身部分依据参与者的一致程度划分，只算 E1 和 E2 往往会让 α 偏高。
- **改了什么**：primary/supplementary set → the two batches；删掉“因此也报告全部 BG 的值作对比”（见 4.5.2，Jonas 认为全部 BG 的 α 没有意义）。
- **Jonas 评论 64**：„Very worthy detail“ —— 这个细节很有价值。
  **回复**：„korrigiert: Teilsatz zum Wert für alle Baugruppen gestrichen, siehe Kommentar unten. Die Erklärung selbst bleibt.“ —— 已删去关于全部 BG 的 α 值那半句（见下面的评论）；解释本身保留。

## 4.5 Results

### 4.5.1 regime 分布那段（只有评论，未回复）
- **Jonas 评论 67**：最好在附录里加分布的图或表。

### 4.5.2 Inter-Annotator Agreement（修订）
- **删掉的两句**：Including regime M in the analysis of the full dataset yielded an α of 0.751, which falls between 0.667 and 0.800 and supports only tentative conclusions. The difference between the two values reflects the exclusion of the assemblies whose classification remained ambiguous after the review.
- **中文（删掉的内容）**：把 M 也算进去，全数据集的 α 为 0.751，介于 0.667 和 0.800 之间，只能得出初步结论。两个值的差异来自排除了 review 后仍有歧义的 BG。
- **改后段落中文**：对 E1 和 E2 计算的 Krippendorff's α 为 0.806，超过 0.800 的阈值，说明一致性可靠（2.5 节）。分类明确的 BG 一致程度高，说明 Codebook 能支持一致的分类，review 后的参考标签适合作为第 5 章 LLM 实验的参考。
- **Jonas 评论 69**：„Irrelevant, as ambiguity cannot be captured.“ —— 没有意义，因为 α 无法反映多义性。
  **回复**：„korrigiert: Satz und Vergleich gestrichen. Die α-Werte werden noch auf R3 aktualisiert.“ —— 已删去这句和对比。α 值之后还会更新为 R3 的结果。

### 4.5.3 Annotation Time（只有评论，未回复）
- **Jonas 评论 71**：附录里最好加箱线图之类的时间分布图。

## 4.6 Implications for the LLM Evaluation（修订）
- **原文**：… and a human baseline for the time required.
- **改后**：… and a human baseline for the time required and for the classification performance.
- **中文**：工作坊结果为第 5 章提供参考标签、区分明确和多义 BG 的依据，以及人工在所需时间**和分类表现**上的基准。
- **Jonas 评论 73**：„And for the human performance on the task“ —— 还有人工在这个任务上的表现。
  **回复**：„korrigiert“

---

## 第 5 章 Experimental Evaluation

## 5.1 Setup and Configurations

### 第 1 段，输出格式预实验（修订）
- **改后全文**：The experiments are based on the 199 assemblies of the dataset. A preliminary experiment was conducted before the main experiments to establish what information the models should return for each assembly. Fourteen assemblies from the first batch, two per class, were classified with Gemini 2.5 Pro in four output formats, which required either only the primary class or additional information such as alternative classes and an assessment of ambiguity. The format requiring only the primary class achieved results at least as good as those of the other formats. … All subsequent experiments therefore adopted this output format. In this format, alternative classes could optionally be given in case of ambiguity; they were rarely used and are not considered in the evaluation. The 14 assemblies were excluded from the evaluation, which thus covers 185 assemblies: the remaining 115 assemblies of the first batch, hereafter the primary set, and the 70 assemblies of the second batch, hereafter the supplementary set. …
- **中文**：实验基于数据集的 199 个 BG。主实验前做了一个预实验，确定模型对每个 BG 应返回哪些信息：从第一批中每类取 2 个、共 14 个 BG，用 Gemini 2.5 Pro 按四种输出格式分类；这些格式要么只**要求**主类别，要么还要求备选类别和**歧义判断**等附加信息。只要求主类别的格式效果至少不比其他格式差，因此后续实验都用这种格式。**在这种格式下，有歧义时可以选填备选类别；备选类别很少使用，评估中不考虑。**这 14 个 BG 不参与评估，所以评估共 185 个：第一批剩下的 115 个（下称 primary set）和第二批的 70 个（下称 supplementary set）。
- **改了什么**：requested/requesting → required/requiring（是强制要求）；补 “an assessment of ambiguity”；新增备选类别那句；primary/supplementary set 在这里重新定义为“第一批剩下的 115 个 / 第二批 70 个”（第 5 章其余地方沿用这两个名称）。
- **评论**：这段没有 Jonas 的评论，是为了和真实的 L1–L4 输出格式一致、并配合“两批”的写法而改的。

### 表 5.1（只有评论，未回复）
- **Jonas 评论 77**：表可以放附录；表标题格式按参考文档改；也许还需要对 supplementary set 多跑几次，他之后告诉你。

### 模型和温度那段（修订）
- **原文**：The temperature was set to 0 for all models.
- **改后**：The temperature was set to 0 for all models that support this parameter; GPT-5.5 only allows its default temperature. ……（段末新增）In addition to the predicted class, each response contained the data used and a justification of the decision.
- **中文**：所有支持该参数的模型温度都设为 0；GPT-5.5 只允许使用默认温度。……除了预测的类别，每个回答还包含所用的资料和判断理由。
- **Jonas 评论 79**：„Also the LLMs rationale for the decision was captured, wasn't it?“ —— LLM 的判断理由也记录下来了，对吧？
  **回复**：„korrigiert: Temperatur angepasst, GPT-5.5 erlaubt nur die Standard-Temperatur. Außerdem ergänzt, dass jede Antwort neben der Klasse die verwendeten Daten und eine Begründung enthält.“ —— 已修改温度的说法，GPT-5.5 只允许默认温度。另外补充了每个回答除类别外还包含所用资料和理由。

## 5.2 Ground Truth Revision and Evaluation Metrics

### 公式那段（只有评论，未回复）
- **Jonas 评论 82**：„S: kommt in st.d.t“ —— 结构：这部分应放到 State of the Art（第 2 章）。

### Bootstrap 那段（只回复）
- **Jonas 评论 83**：„Sehr gute Konsequenz: Ist es sinnvoll, BCa als Erweiterung zu Bootstrap zu verwenden? Wie umgehst du, dass z.B. bei F1-Ziehungen eine 0-Teilung entsteht (wenn kein Element einer Klasse gezogen wird)?“ —— 做法很好。用 BCa 作为 bootstrap 的扩展是否合适？抽样时如果某类一个都没抽到，F1 会除以 0，怎么处理？
  **回复**：„BCa wird jetzt verwendet, die Werte sind neu berechnet. Text und Werte in Kapitel 5 passe ich noch an, die 0-Teilung bei F1 kläre ich dabei mit.“ —— 现在用 BCa，数值已重算。第 5 章正文和数值之后再改，F1 除零问题届时一起处理。
- **Jonas 评论 85**：„Unkonkret: Wofür genau?“ —— 不具体：具体用于什么？（未回复，第 5 章更新时处理）

## 5.4 Input Representation

### 第 1 段（修订）
- **改动 1**：The PDF representation contains all PDF files, **including the CAD screenshots converted to PDF**, …
- **中文**：PDF 输入方式包含所有 PDF 文件，**其中也包括转成 PDF 的 CAD 截图**。
- **改动 2（新增句）**：In the image representation, if a request exceeded the size limit, multi-page documents were truncated; the pages actually sent were logged.
- **中文**：图片输入方式中，如果请求超出大小限制，多页文档会被截短；实际发送的页数都有记录。
- **原因**：回答评论 36（截图是否都输入了，见 4.2 第 4 段）。

### 图片输入的错误原因那段（修订）
- **原文**：The reasoning of these classifications points to two causes …
- **改后**：The reasoning of these classifications suggests two likely causes …
- **中文**：这些分类的理由表明有两个**可能的**原因……（原来是“指向两个原因”，语气太肯定）
- **Jonas 评论 90**：„Gut, aber zu scharf formuliert. Es ist wahrscheinlich, aber nicht erwiesen, dass dies die Ursache ist.“ —— 很好，但说得太绝对。这很可能是原因，但没有被证明。
  **回复**：„korrigiert: vorsichtiger formuliert“ —— 已改得更谨慎。

## 5.5–5.7（只有评论，尚未处理，第 5 章更新到 R3 时一起改）
- **93**（表 5.5）：为什么不用整个数据集？
- **94**（Strict Macro-F1）：strict F1 是否合适？M 里选了其他允许标签的会被算错、拉低数值；而且已有 allowed macro precision/recall。
- **95**（表 5.5 区间）：bootstrap 时各模型是否用的同一组抽样？同一组更有可比性。（现已是同一组 2000 次抽样，可在回复里说明）
- **96**：区间虽重叠，但下限高（如 Gemini）是否说明更有把握达到高准确率？
- **98、99**（5.6）：为什么不把 14 个校准 BG 也算进去？它们具体校准了什么？为什么 115 跑 10 次、70 跑 1 次，不直接对全部 BG 跑 10 次？
- **100**：和人工标注者比较如何？最好对人和模型报告相同指标。
- **102**（表 5.6）：为什么 185 个 BG 只报 Accuracy？
- **103**：附录里最好报告随机分类能达到的值作为基线。
- **104、105**：strict F1 下降是否因此？能否推断 Gemini 更善于处理歧义？（作为假设是合理的）
- **107**（图 5.1 混淆矩阵）：格子之间用黑线分隔；彩色加粗数字即可，背景可白色。
- **108、109**（5.7）：你怎么知道原因的？是看 LLM 的理由吗？要写清楚原因是从哪里推断的。
- **110**：Gantry 测试用错的情况，是否本应体现为参考标签里的歧义？
- **112**（表 5.7）：只有 LLM 的错误原因？人工错误的原因呢？
- **113**：这里加 BG 图片会有帮助。
- **114**：Gantry 也可以只有 2 条轴。
  **回复**：„Richtig: Laut Codebook reichen zwei Achsen, wenn beide horizontal sind (X, Y); eine vertikale Achse ist optional. Ich prüfe die Achsanordnung von 0804EN7325 und präzisiere den Satz.“ —— 对，按 Codebook 两条轴也可以，只要都是水平的（X、Y），竖直轴可有可无。我会核对 0804EN7325 的轴布置，并把这句改准确。
- **115**：资料里看不出来的算不算错？如果算，就要一致处理；这种情况是否也构成歧义？

---

## 文末 AI 声明（修订）
- **原文（德语）**：Erklärung zur sprachlichen Unterstützung mithilfe KI — Zur sprachlichen Verbesserung dieser Arbeit wurden KI-gestützte Tools wie ChatGPT und Google Gemini verwendet. …
- **改后**：
  > Declaration on AI Assistance
  > Claude (Anthropic) and Google Gemini were used for language improvement and translation as well as for creating and laying out the figures. Claude was also used to generate Python code for the LLM experiments and the data analysis. All AI-generated content was reviewed by the author.
- **中文**：AI 辅助声明。语言润色、翻译以及图片制作和排版使用了 Claude（Anthropic）和 Google Gemini。LLM 实验和数据分析的 Python 代码也借助 Claude 生成。所有 AI 生成的内容都经过作者审核。
- **改了什么**：换成英文（与论文语言一致），工具改为实际使用的 Claude 和 Gemini，补上图片和代码。对应评论 54。

---

## 待办
- 评论 32：补其他国家。
- 评论 114：核对 0804EN7325 的轴布置，再改正文。
- Teamcenter/DFC 那段：写第 3 章时移到 3.2，并把 4.1.2 的 (Section 4.2) 改成 (Section 3.2)。
- 第 5 章：更新到 R3 / 185 / BCa，包括标黄处和上面 5.5–5.7 的评论。


## r26（18.12.2026）第 4 章
- 4.2：„at sites in several countries, including Germany, China and Turkey“ → „at sites in Germany, China and Turkey“（只有这三个国家）。回复评论 32：„korrigiert: Es sind nur diese drei Länder, „several countries, including“ entfernt.“
- 4.5.1 第一段末尾加：In the final reference used in Chapter 5, 105 of the 185 evaluated assemblies fall into regime E1, 53 into E2 and 27 into M (Section 5.2).（第 5 章最终参考标签下，185 个 BG 中 E1 105、E2 53、M 27。）
- 4.5.2 α = 0.806 不变（18.12. 确认：加上 70 个 BG 后的值）。
- 4.6 第一段末尾加：The human accuracy is reported together with the LLM results in Section 5.6, as it is calculated against the final reference labels.（人工准确率和 LLM 结果一起在 5.6 报告，因为它用最终参考标签计算。）对应评论 73。
- 4.6 第二段：结果“按 E1、E2、M 分别报告”及三句解释 → “按全部、单义（E1+E2，只有一个允许类别）、多义（M，资料和 Codebook 支持多个类别）报告”。
- 4.6 第三段：删去 Allowed Accuracy 的命名和对 E1/E2/M 的解释，改为一句：预测类别在允许标签集中即算正确（4.4 节）；指标定义见 2.6 节。
- 4.6 最后一句：“描述实验设置后，用复核后的 GT 评估并比较处理时间” → “用最终参考标签评估 LLM 分类，与人工标注者比较，并比较成本和处理时间”。
- 技术：修订标记的 id 统一重新编号（r25 中有 20 个重复 id）。

## r27（18.12.2026）
- 4.1 第一段，在 „… the procedure for borderline cases.“ 之后加：The class definitions are based on existing taxonomies in the company and on distinctions between handling devices in the literature (Hesse & Malisa, 2024).（类别定义的依据是公司内部已有的分类，以及文献中对搬运设备的区分。）引用方式同 ICED 第 2 节。
- **待你做：** (Hesse & Malisa, 2024) 目前是纯文本，要在 Word 里删掉后用 Zotero 插入引用。Zotero 条目：Hesse, S., & Malisa, V. (2024). Grundlagen der Handhabungstechnik (6. Aufl.). Hanser. DOI 10.3139/9783446480711（Add Item by Identifier）。

## r28（18.12.2026）：第 7 类改名为 None of the classes
- 与 ICED 论文一致：全文 11 处 “None of the available classes” → “None of the classes”（修订模式删除 “available ”；4.1 一处原有的 A→a 修订一并处理）。
- md 草稿同步：chapter_4.md、chapter_5_R3.md（中文“不属于任何可用类别”→“不属于任何类别”）；图脚本 make_fig_4_4.py 标签已改，**图 4.4 需在本地重新生成后替换 Word 中的图片**（图片里的文字不会随正文修订改变）。图 5.1（plot_km_r3.py）已用新名称。

## v0.3_r29（18.12.2026）：第 1–5 章整理为干净版
- 基础：r28 接受全部修订。第 1–3 章和第 5 章正文由 chapter_1-3.md、chapter_5_R3.md 的英文部分生成（不带修订标记）；第 4 章保留 Word 原文，只改 4.2 文档来源段（DFC/Teamcenter 说明移到 3.2，只留数据来源）和 „Teamcenter or DFC (Section 4.2)“ → (Section 3.2)。
- 批注：保留第 4 章及其他未替换部分的批注（49 条）；挂在旧第 1–3、5 章文字上的 37 条批注随旧文字删除（原文见 r28）。
- 新文字中的引用是纯文本，需在 Word 中换成 Zotero 字段；公式 2.1–2.4 为 Word 公式；图 3.1、图 5.1（竖版）已插入；表题和图题用 STYLEREF/SEQ 字段。
- 打开后全选按 F9 更新目录、图表目录和编号。第 5 章表 5.6（错误原因）与表 5.7（成本）按出现顺序交换了编号。
- 生成脚本：tools/word_build/（build.py、assemble.py、prune.py）。

## v0.3_r30（19.12.2026）
- 图统一风格（蓝色，16.5 cm 版心宽）：新增图 1.1 论文结构（1.4 节加引用句）；图 3.1、4.2 换新版；第 5 章新增图 5.1 准确率与 BCa 区间、图 5.3 错误原因、图 5.4 成本与准确率；混淆矩阵改为图 5.2。
- 表 5.4 精简（均值 ± SD，删 Macro-P/R，区间移到图 5.1）；原表 5.6（错误原因）由图 5.3 取代；成本表改为表 5.6。
- 表格：“± ”和区间不再断行，表格不跨页拆开。
- 未换：图 4.4 仍为旧图（含 CAD，类别名仍是 “None of the available classes”），需在公司电脑用 make_fig_4_4_v2.py 生成后手动替换；图 4.1、4.3 未改。

## v0.3_r31（19.12.2026 晚）
- 5.2 ① 开头新增一段（3 句；r33 起不写 12 / 16 等具体数字，只做情况说明）+ 新图 5.1 “参考标签的形成过程”：上排 初始标签 → 第一版参考（R1）→ 中间版（R2，非盲检查，185 BG 中 12 个改动）；下排 独立盲审 → 最终参考（R3，与 R2 相比 16 个改动），只通过“主标签”用虚线与上排相连。
- 第 5 章其余图顺延：准确率 5.2、混淆矩阵 5.3、错误原因 5.4、成本 5.5（文件名同步改）。
- 数字来源：R1_185BG.md（115/45/25）、R2_185BG.md（110/44/31）、R3_Aenderungen_gegenueber_R2.md（105/53/27）。
- 已解决（见 HANDOFF：0804EN7325 按 E2 处理，49/28 正确）：第 4 章 4.5.1 写 199 BG 中 E2 49、M 28，而 R1.md 为 E2 48、M 29（差别在 0804EN7325：R1 中为 M 但无其他允许标签）。

## v0.3_r35（20.12.2026）
- 5.2 ①：非盲检查的原因补半句（LLM 预测指出 workshop 未考虑到的分类）。
- 4.4：定义 E1/E2/M 的段落末尾加一句：第 5 章把 E1、E2 合并为单义，M 称为多义。
- md 同步：chapter_1-3.md（图 3.1 文件）、chapter_4.md（图 4.2–4.4 文件说明 + 上句）、chapter_5.md 标为已过时、HANDOFF.md 目录改为第 6 章 Discussion and Conclusion。
- Word 生成步骤：assemble.py → prune.py → swap_fig42.py → patch_ch4.py。

## v0.3_r36（21.12.2026）
- 第 4 章导语：GT 迭代那句补上最后一步（LLM 实验后的盲审确定最终参考，见 5.2）；结尾删去重复的“第 5 章还会介绍最终复核”。Word 通过 patch_ch4.py 同步。

## v0.3_r37（22.12.2026）第 4 章送审版
- 第 4 章逐节修改（4.1–4.6）全部写入 Word；md 与 Word 第 1–5 章英文正文逐段比对一致。
- 图 4.1、4.4：类别名改为 “None of the classes”，4.4 为统一风格新版（含 CAD，只在 Word 中，不进 repo）；图 4.3：“class 7” 改为 “None of the classes”。
- 参与者 6 名工程师 / 10 名学生；α (E1+E2) = 0.808；3.3 末尾新增分工说明和 Fastabend et al. (2027)。
- 生成步骤：assemble.py → prune.py → swap_fig42.py → swap_figs_ch4.py → patch_ch4.py。

## v0.3_r38（22.12.2026）
- 4.1.2：判断由分类者作出，除运动过程外也写明执行器和轴的布置（Jonas 评论 #50）。
- 批注回复：改 5 条（α、数据集划分、2.1、人工表现、图片判断），补 4 条，删去对表扬的回复。脚本 patch_comments.py（在 patch_ch4.py 之后运行）。
- 承诺待做：第 6 章讨论 E1/E2/M 的原因；附录加 M 组合分布图表和标注用时箱线图。

## v0.3_r39（22.12.2026）第 4 章送 Jonas 版：批注回复修改清单
- 第 13 页 4.1.1 “In welchem Kontext…”：回复改为说明正文已改（已写入 patch_comments.py）。
- 图 4.2：菱形改为 “Main function covered by a class definition?”（图已更新，生成 r39 时自动换入）。
- AI 使用声明：暂改为 Google Gemini and Claude …（patch_ch4.py）；定稿前问 Jonas。
- 第 16–17 页 4.1.2 末尾：章节引用 4.5.1 → 4.4。
- 第 21 页 4.4 “Now we know the rules…”：回复补充 4.5.1、5.2、5.7，讨论在第 6 章。

## 待生成的下一版 Word：第 5 章批注（v0.1 的批注，r39 里没有）

生成时把 Jonas 的第 5 章批注连同回复放到新正文的对应位置。

- 旧第 21 页，5.5 “Ist strict F1 hier eine sinnvolle Metrik?”（22.12. 已改）：表 5.4 加回 Macro-P/R、新增人工一行，Varying / Always wrong 移到附录 E；5.2、5.5、5.6 正文同步。
  建议回复：„korrigiert: Strict F1 entfernt. Tabelle 5.4 enthält jetzt Macro-Precision, -Recall und -F1 für die eindeutigen Baugruppen, auch für die menschliche Annotation. Für die mehrdeutigen Baugruppen wird nur die Accuracy angegeben.“
- 旧第 25 页，图 5.1（现图 5.3）混淆矩阵（22.12. 已改）：格子线改为黑色。建议回复：„korrigiert: Zellen durch schwarze Linien getrennt.“
- 发第 5 章时问 Jonas：P/R/F1 是否保留在正文（01.12. 的约定是按类别结果和矩阵里不要 P/R/F1）。
- **进度（22.12. 晚）：** 第 5 章批注暂停。已看：旧第 15 页表 5.1、旧第 16 页 rationale、strict F1、混淆矩阵。待确认：附录表号（模型版本 B.1，实验概览改 B.2，价格表顺延 B.3）。下一条：旧第 17 页 “S: kommt in st.d.t”。
- **顺序：** 用户先看第 1–3 章并解决问题，然后生成一版 Word（r40，含到那时为止的全部修改）。

### 第 1–3 章（下一版 Word r40）
- 第 1 章引言段：加一句为什么按主功能分类，研究问题改为 “how reliably … compared with human annotators”。
- 1.1 最后一句：改为论文在合作项目中做什么（LLM 和人按同样规则分类同一批 BG 并比较），避免与 1.2、1.3 重复。
- 缩写在首次出现处写全称：BMG（1.1 第二段）、LLMs（第 1 章引言段）、PLM（3.2 第一段）。
- **缩写规则（22.12. 定）：** 专业 / 公司缩写首次出现写“全称（缩写）”，之后只用缩写；CAD、PDF、USD 和产品名（SAP、Teamcenter）不解释。
- **缩写表（Word，r40 时改）：** 最终内容按字母顺序：AI Artificial Intelligence；API Application Programming Interface；BCa Bias-Corrected and Accelerated；BMG Bosch Manufacturing Solutions；CAD Computer-Aided Design；DFC Documentation Tool for Customers；IKTD Institute for Engineering Design and Industrial Design；LLM Large Language Model；OCR Optical Character Recognition；PDM Product Data Management；PLM Product Lifecycle Management。删除 KI、TP、TN、FP、FN。
- **批注“FN, FP?”（缩写表，TP 旁，回复 id 133）：** 回复改为 „korrigiert: TP, TN, FP und FN werden im Text nicht mehr verwendet und sind aus dem Verzeichnis entfernt.“ 注意：TP 行删除后批注锚点要移到缩写表标题或相邻行，否则批注会丢。
- **缩写检查第 1–5 章（22.12. 完成）：** 1.1 generative artificial intelligence (AI)；2.3、3.1、5.2 去掉重复的全称（LLM、BMG、BCa）；5.1 P1–P4 加 (Section 5.3)；5.8 application programming interfaces (APIs)。第 4 章无需修改。
- 1.1 第二段：BMG 现状一句加引用 Fastabend et al. (2026b)，“rarely recorded explicitly” 按来源改为 “insufficiently represented in the existing systems”。
- 1.1（最终）：研究合作（IKTD–BMG）从第三段移到第二段开头，第二段顺序为 合作 → BMG 现状 → 按功能分类的作用 → 人工分类太费力；第三段只讲 LLM 和本文做法。取代上面 1.1 的两条旧记录。
- 1.1 第三段：LLM 能力一句改为引用 Brown et al. (2020)，删去“直接处理技术文档”和 (Section 2.3)。
- 1.2 末段第一句：“classify … by their main function” 改为 “identify the main function of industrial assemblies from such documentation”，减少与 1.3 目标句的重复。
- 1.3 目标段：不再重复“能否可靠分类”，改为具体步骤（分类方案与人的一致性 → 评估 LLM → prompt 与输入的影响），并引出 RQ1–RQ3。
- 1.4：开头引出图 1.1，写各章之间的衔接并标出 RQ1–RQ3，不再逐章罗列主题。
- 第 2 章：新增章引言（一段）。
- 2.1：第一段 “Accordingly, assemblies are classified by their main function, while …”；第二段 “The classes used in this thesis …”。2.1 不提 codebook，因为此时还没介绍。
- 2.1 第一段末：删去夹爪 / 升降轴的例子（4.1.2 已有），只留 “The system boundary is the assembly as a whole.”
- 第 2 章不再提 codebook（3.3 才首次介绍）：2.2 末 “the requirement in this thesis”，2.4 “how much of the classification scheme they contain”，2.7 末 “under the same classification rules”。
- 2.1：删去“搬运设备的区分”一段，设备清单并入 4.1（Hesse & Malisa）；自动分类一段的首句去掉与 1.1 重复的内容。
- 2.1 标题改为 “Functional Classification of Assemblies”；末句说明 LLM 方法为什么在 2.7 讲。
- 2.2 第一段：四类文档加编号 (a)–(d)（全文句内列举统一用字母，同 4.1.1 gantry test）；删去 DIN 199-1 一句及文献（没读过正文，也没有用到）。参考文献表中如有 DIN 199-1 一并删除。
- 2.2 第二段末：改写并删去 (Section 4.1.2)、(Section 2.3)。章节引用只在读者必须查另一节时才写。
- 2.3：删去三处成本 / 计费内容，成本只在 5.8 讲。
- 2.3 第二段：说明三种形式尽可能用同样的文档，差别在于保留的信息；附录 B.3 补充跳过附加 PDF 的原因（待确认运行时没用跳过截图的选项）。
- 2.3 第三段：温度参数的解释改得更易懂。
- 2.4 第一段：写明本文 P1–P3 为 zero-shot；P4 加入文字描述的边界情况及正确类别，沿用 few-shot 思路，但不是带文档的完整示例（用户 23.12. 查看最终 prompt 后确认）。附录 D 仍需最终 prompt 原文；仓库里的 `scripts/task3_prompt_development.md` 是旧草稿。
- 2.4 第二段：删去首句，直接从 Sclar et al. (2024) 开始。
- 2.5 第一段：先引入 label、reference label / ground truth 的概念，再讲标签错误和歧义。
- 第 2 章公式编号改为按出现顺序：α (2.1)，Accuracy (2.2)，P/R (2.3a/b)，Macro-F1 (2.4)；公式 XML 存入 `tools/word_build/eqs.json`，Word 同步。
- 2.5 第二段：加过渡（标签可靠性取决于标注者的一致性），并解释 chance-corrected。
- 2.5：引出 Cohen’s κ / Fleiss’ κ 并说明为什么不适用；新增文献 Cohen (1960)、Fleiss (1971)，需加入 Zotero 和 Word 参考文献表。
- 2.5 标题改为 “Reference Labels and Inter-Annotator Agreement”。
- 2.6 开头加两句引入；公式符号与 ICED 论文一致：允许标签集 A_i 改为 L_i（2.6、附录 C、Word 公式）。
- 2.6：用文字解释 precision、recall 和 F1 的含义。
- 2.6：说明为什么用各类 F1 的平均（Opitz & Burst 2019：另一种算法在错误分布不均时会虚高；已核对原文）。
- 2.6 bootstrap 段：先引入为什么需要置信区间、95 % 的含义，再讲 bootstrap 和百分位区间。
- 2.6：百分位区间可能偏移 → “For this reason, this thesis uses the … BCa interval”。
- 2.6 显著性段：从头解释什么是显著、为什么看 0、p 值的含义；显著性水平不再用 α（与 Krippendorff’s α 冲突），5.2 同步。
- 2.6 多重比较：解释 family，说明 Holm 与 Bonferroni 的区别。
- 23.12.：`chapter_1-3.md` 拆分为 `chapter_1.md`、`chapter_2.md`、`chapter_3.md`（内容不变，Word 输出一致）；文件头和“待处理汇总”并入 HANDOFF.md。
- 2.6：p 值从显著性段移到多重比较段，说明 Holm 校正为什么需要它；“区间是否重叠不够”移到差值计算之前。
- 2.6 多重比较：用 0.95¹⁰ ≈ 60 % 的计算说明总风险。
- 2.6：p 值不写推导，只写与 95 % 区间的对应关系；推导的技术说明在 5.2。
- 2.6：写出 Holm 的具体做法（排序后乘以 m、m−1、…）和 Bonferroni 的区别。
- 2.6、5.2：不再用 family，改为 group；2.6 加例子（所有模型与人工标注者的比较）。
- 2.7：开头加两句引入，接上 2.1 的已有方法。
- 2.7 ①：分成三段（引入与检索 / 基于名称 / 基于图像）。
- Jonas 第 5 章批注 “S: kommt in st.d.t”（旧第 17 页）：已解决，指标定义在 2.6。回复：„korrigiert: Definition der Metriken nach Abschnitt 2.6 verschoben, Abschnitt 5.2 beschreibt nur noch die Anwendung.“
- 2.7：省略数据集名称（Oregon State Design Repository、ABC），只写类型；“frozen” 改为直白说法；Gao 暂写 2026。
- 2.7：Gao et al. 不写方法名 KDH-CAD，改为描述做法。
- 2.7：Gao、Liu 两篇简化并补结果（92.6 %；最多 +23.4 个百分点，GPT-4o，人工偏好数据集，ICLR 2026 摘要已核对）。
- 2.7 末句：先写人工、再写 LLM；删去 (Section 1.3)。
- 第 3 章：新增章引言。第 1、2 章已由用户逐段看完（23.12.）。
- 3.1：Bosch Manufacturing Solutions (2026) 只在第二句引用一次。
- 3.2：`[citation]`（DFC 内部来源）在 Word 里自动标黄（build.py）。
- 3.2 ②：“formally defined relations” 改为 “support tracing data along predefined links”（23.12. 已对照原文，原文没有举例）；Fastabend et al. (2026b) 整段只引用一次。
- 3.2 ③：2026b 只引用一次；句子拆短；数字（78 %、83 %、84 %、48 人、169 条）已对照两篇原文。
- 3.2 ③：“designations varied considerably” 改为原文的具体例子（Lifting Unit / Lifter / Linear Unit）。
- 待问 Jonas：文本输入偏好比例，CIRP 论文 36 % / 87 %，DESIGN 论文 81 %，哪个对？确认前正文不写数字。
- 3.3：最终参考一句改为“两名复核者独立判断、不知道来源”，与 ICED 论文和 5.2 一致（原 “reviewed once more” 不准确）。

## v0.3_r40（23.12.2026）
包含到此为止第 1–5 章的全部修改、更新后的缩写表、批注 “FN, FP?” 的新回复、标黄的 [citation]。英文正文与 md 逐段一致（120 段）。生成：`bash tools/word_build/baue.sh r41`。第 5 章的 Jonas 批注尚未放入。

## r40 之后
- 3.2 最后一段（原文和修改版）：写明 64.6 % 来自 48 名工程师的研究（2026a），不是 92 人的调查（2026b）；“cannot be compensated” 按原文。
- 第 1–3 章的修改版（`chapter_N_alternating_sentences.md`）与原文 `chapter_N.md` 保持独立，不合并（用户 23.12.）。审阅完成的版本：第 1 章 490572b，第 2 章 e7ded01，第 3 章 9a81750 + 上面一处。生成 Word 前先问用哪一套。
- **v0.3_r41（23.12.2026）**：第 1–3 章用修改版（`FASSUNG=ueberarbeitet bash tools/word_build/baue.sh r41`），第 4、5 章、图片和表格与 r40 相同。用途：用户加 Zotero 引用后，请 Jonas 看第 1–4 章。

## 25.12.2026：5.8 处理时间改为平均值

- 表 5.6 的用时全部改为“P3 各次运行的平均时长 ÷ 70”；GPT-5.5 用手写记录（4.5 s），不再用 API 延迟 5.4 s。Opus 只用 P3 一次（2.4 s）。
- 删去“单个请求约为 7 倍”的估计：GPT-5.5 按此得 31 s，API 报告的延迟为 5.4 s（中位数），差约 6 倍，估计不可靠；依赖它的“单个请求不一定比人快”也删去。
- 新增附录表：各次运行的时长。这些修改在 Word r41 之后，尚未进 Word。
