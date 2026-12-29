# Jonas 的批注（28.12.2026）：原文、翻译、解释和改法

- 来源：`MA_Duanni_Wang_v0.4_Fa.docx`，内容相当于 v1.1（27.12.）。他只读了第 1、2 章。这两章到 v1.4 没有变过，所以批注全部有效；在 **v1.4** 里也能看到（批注作者 Philipp Jonas Fastabend，日期 28.12.）。
- 页码是论文页脚上的页码，在你的 Word 里可能差一页，请以章节和批注所在的句子为准。
- 他用的缩写：**Q** = Quelle（缺出处）、**D** = Darstellung（图的呈现）、**S** = Struktur（顺序、结构）、**P** = Präzision（表述不够准确）。这是按上下文理解的，他没有写明。
- “建议改法”里的英文是草稿，**全部已写进正文**，等你确认。标 ⚠ 的句子引用前要先核对原文。

## 总览

| # | 位置 | 一句话 | 类型 | 状态 |
|---|---|---|---|---|
| 1 | 封面、内封 | 先英文标题，后德文 | 小改 | ✅ 用户已改并回复 |
| 2 | 第 1 页，第 1 章引言 | 好 | 称赞 | 不用改 |
| 3 | 第 1 页，1.1 第 1 段 | 注明依据 ICED 论文 | 小改 | ✅ 已写进 md，等下一版 Word |
| 4 | 第 1 页，1.1 第 2 段 | 引用格式对吗 | 格式 | ✅ 用户已改并回复 |
| 5 | 第 1 页，1.2 第 1 段 | “and” 语法对吗 | 小改 | ✅ 已写进 md，等下一版 Word |
| 6 | 第 3 页，图 1.1 | 字太小，配色和版式 | 图 | ✅ v1.5，已回复 |
| 7 | 第 4 页，2.1 标题 | 文献和细节要多一些 | **补写** | ✅ 已写进 md，等下一版 Word |
| 8 | 第 4 页，2.1 第 1 段 | 缺出处 | 小改 | ✅ 已写进 md，页码已核对 |
| 9 | 第 4 页，2.1 第 2 段 | 缺出处 | 小改 | ✅ 已写进 md（和第 7 条一起） |
| 10 | 第 4 页，2.2 第 1 段 | 先一般性地解释技术文档 | **补写** | ✅ 已写进 md，等下一版 Word |
| 11 | 第 5 页，2.2 第 2 段 | 有没有出处 | 小改 | ✅ 已写进 md，等下一版 Word |
| 12 | 第 6 页，2.3 第 2 段 | 现有技术和自己的方法混在一起 | **改写** | ✅ 已写进 md，等下一版 Word |
| 13 | 第 6 页，2.4 末句 | 这样收尾很好 | 称赞 | 不用改 |
| 14 | 第 7 页，2.5 第 1 段 | 先解释 agreement 和多人标注 | **补写** | ✅ 已写进 md，等下一版 Word |
| 15 | 第 7 页，2.5 κ / α 段 | 补充多义时系数的局限 | 小改 | ✅ v1.5，已回复 |
| 16 | 第 8 页，2.6 | 为什么用 bootstrap | **补写** | ✅ 已写进 md，等下一版 Word |
| 17 | 第 9 页，2.6 显著性水平 | 解释得好 | 称赞 | 不用改 |
| 18 | 第 9 页，2.6 p 值 | 有意思的扩展 | 称赞 | 不用改 |
| 19 | 第 10 页，2.7 第 2 段 | 文献和 ICED 草稿太像 | **补写** | ✅ 已写进 md，等下一版 Word |
| 20 | 第 21 页，图 4.4 | 图的字体字号和正文一致 | 图 | ✅ v1.5，已回复 |

---

## 1. 封面：标题顺序
- **位置**：批注挂在目录标题 “Table of Contents” 上，说的是前面的两页封面。
- **原文**：Erst englischer Titel dann deutscher auf deckblättern, da arbeit auf englisch geschrieben ist
- **翻译**：封面上先写英文标题，再写德文标题，因为论文是用英文写的。
- **解释**：论文语言是英文，所以英文标题是主标题，德文是译名。
- **怎么改**：两页封面都调换顺序。顺便改正内封的错字 “assemly” → “assembly”。标题要和注册时的一致；封面上的 Abgabetag 也要检查。
- **回复**：korrigiert: englischer Titel steht jetzt zuerst

## 2. 第 1 章引言：gut
- **翻译**：好。不用改，也不用回复。

## 3. 1.1 第 1 段：缺 ICED 论文的引用
- **位置**：段首 “In special-purpose machine building, …”
- **原文**：Verweis / Zitat auf ICED-Paper oder SSP-Abstract fehlt hier. Dieser Absatz ist ja dort der Einleitungstext. Bitte ergänzen.
- **翻译**：这里缺少对 ICED 论文或 SSP 摘要的引用。这一段在那里就是引言的文字。请补上。
- **解释**：这段的思路和文献与你们共同的论文很像。即使是同一个项目的论文，也要写明来源，否则可能被当作没有标注的引用（自我抄袭 / 抄袭）。
- **怎么改**：整段依据同一来源时，IKTD 模板的写法是把引用放在段末句号之后。在段末加：
  > The motivation in this paragraph follows Fastabend et al. (2027), a paper from the same research collaboration.
  >
  > 本段的动机依据 Fastabend et al. (2027)，该论文来自同一个合作研究项目。
- **回复**：Verweis ergänzt

## 4. 1.1 第 2 段：引用格式
- **位置**：“… in the existing systems (Fastabend, Zheng, et al., 2026).”
- **原文**：Verweis korrekt formatiert?
- **翻译**：这个引用的格式对吗？
- **解释**：按 APA 7 是对的：三篇论文第一作者和年份都相同，所以要多写一个名字来区分。但 IKTD 模板要求的是 Harvard 格式，区分用 2026a / b / c。
- **怎么改**：换成 `iktd-harvard-english.csl` 后，Zotero 会自动变成 (Fastabend *et al.*, 2026a)，不用手改。最后和新文献一起换。
- **回复**：korrigiert: Zitierstil auf die IKTD-Vorgaben umgestellt

## 5. 1.2 第 1 段：语法
- **位置**：“… the chosen system boundary (Pahl et al., 2021, p. 16), **and** different engineers may describe …”
- **原文**：Grammar correct here?
- **翻译**：这里语法对吗？
- **解释**：语法没有错，但句子太长，中间又隔着引用，读起来像断开了。
- **怎么改**：拆成两句：
  > Which functions are regarded as main functions depends on the viewpoint and the chosen system boundary (Pahl et al., 2021, p. 16). **Different engineers may therefore describe the same assembly in different ways.**
  >
  > 哪些功能算主功能，取决于观察角度和所选的系统边界。**因此，不同的工程师可能对同一个 BG 有不同的描述。**
- **回复**：Satz geteilt

## 6. 图 1.1：图的呈现
- **位置**：1.4 节，Structure of the thesis。
- **原文**：D: Schriftgrösse in abbildung nicht kleiner als im Text wenn möglich. Schrift (insbesondere Hellgrau, ist hier sehr klein). Bitte Schriftgrösse und Schriftart der Abbildungen nach möglichkeit an den Text anpassen. Farbschema /Layout nach Möglichkeit an den Stuttgarter Maschinenbau Folienmaster noch anpassen. So sehen die Abbildungen sehr stark nach KI Unterstützung aus. Ich selbst sehe das nicht kritisch, denn die Unterstützung ist hinten angemerkt und erlaubt, aber es könnte sein dass mein Gruppenleiter das anmerkt.
- **翻译**：图中的字号尽量不要比正文小，尤其是浅灰色的字，这里非常小。请尽量让图的字号和字体与正文一致。配色和版式尽量按 Stuttgarter Maschinenbau 的 PPT 模板调整。现在的图看起来很像是在 AI 帮助下做的。我自己不介意，因为文末已经注明，而且是允许的，但我的组长可能会提出来。
- **解释**：三个要求：字够大、字体一致、像研究所的风格。邮件里他说也可以参照 ICED 论文的图。
- **怎么改**：全文的图已按 ICED 论文的样式重画（Arial，11–12 pt，蓝和深灰，直角框）。例外：图 5.3 约 8 pt；图 6.2 是截图，约 7 pt，建议重截；图 E.1 要用新脚本重跑。
- **回复**：korrigiert: Abbildungen einheitlich neu erstellt, Schrift wie im Text, Layout nach dem ICED-Paper

## 7. 2.1 整节：文献和细节太少
- **位置**：标题 “Functional Classification of Assemblies”。
- **原文**：In diesem Kapitel wäre eine etwas umfangreichere Quellenarbeit und etwas ausführlichere Details hilfreich.
- **翻译**：这一节如果文献工作更充分一些、细节更详细一些，会更好。
- **解释**：2.1 是全文的理论基础，但现在讲“功能”只引用了 Pahl/Beitz。他想看到别人怎样描述和分类功能。
- **怎么改**（29.12. 已写进 md；最终文字以 `chapter_2_alternating_sentences.md` 2.1 为准，下面是当时的草稿）：2.1 从 2 段变成 4 段：主功能概念（原有）→ 功能的标准化描述（新）→ 搬运功能（新）→ 自动分类方法（扩充，同时解决第 9 条）。

  **第 1 段补两句**（放在 “… where the system boundary is drawn (Pahl et al., 2021, p. 16).” 之后，“In this thesis, …” 之前）
  > The two cannot always be sharply separated. The term function is also used with different meanings: it can refer to the intended behavior of a system, to the desired effects of this behavior or to the purpose for which the system is used (Pahl et al., 2021, p. 16).
  >
  > 两者并不总能清楚地区分。“功能”一词本身也有不同的含义：它可以指系统预期的行为、这种行为产生的期望效果，或使用该系统的目的。

  后面原有的 “In this thesis, the main function of an assembly denotes the purpose for which it exists in the process” 正好对应第三种含义。

  **新段 A：功能的标准化描述**
  > Functions are usually described by a noun and a verb, for example “increase pressure” (Pahl et al., 2021, p. 15). Several authors have proposed sets of generally applicable functions, such as converting, connecting, guiding and storing, but no single form of representing functions has become generally accepted (Pahl et al., 2021, pp. 16–17). One standardized vocabulary is the functional basis of Stone and Wood (2000). It expresses a product function as a verb–object pair: the verb names an operation and the object a flow of material, energy or signals. Hirtz et al. (2002) merged this vocabulary with one developed independently at the National Institute of Standards and Technology (NIST). Standardized terms are intended to make functional models repeatable (Hirtz et al., 2002) and to support the archiving and exchange of design information (Stone & Wood, 2000). Without them, the same function may be recorded under different names, which makes it harder to find similar solutions.
  >
  > 功能通常用一个名词和一个动词来描述，例如“提高压力”（Pahl et al., 2021, S. 15）。多位作者提出过通用功能的集合，例如转换、连接、引导和存储，但还没有一种功能表示形式得到普遍采用（Pahl et al., 2021, S. 16–17）。Stone 和 Wood (2000) 的 functional basis 是一套标准化词汇，它把产品功能写成“动词 + 对象”，动词表示操作，对象表示物料、能量或信号流。Hirtz et al. (2002) 把这套词汇与美国国家标准与技术研究院（NIST）独立开发的另一套词汇合并。标准化术语的目的是让功能模型可以重复得到，并支持设计信息的存档和交流。没有统一术语，同一功能可能以不同名称记录，相似的方案就更难找到。

  **新段 B：搬运功能**
  > For handling technology, Dang and Berger (2015) summarize the five groups of handling functions defined in the guideline VDI 2860: storing, changing quantities, moving, securing and checking. The group of moving functions includes rotating, sliding, swivelling and positioning. Handling devices can be grouped in a similar way: Hesse and Malisa (2024) treat linear, swivel, rotary and gantry units as devices for moving, and grippers as devices for securing. These vocabularies describe elementary functions, whereas a complete assembly often combines several of them. A lifting and swivelling unit with a gripper, for example, moves and secures a part. Assigning such an assembly to a single class therefore requires a decision about which function is the main one.
  >
  > 在搬运技术中，Dang 和 Berger (2015) 归纳了 VDI 2860 所定义的五组搬运功能：存放、改变数量、移动、固定和检查。移动功能包括转动、平移、摆动和定位等。搬运设备也可以类似地分组：Hesse 和 Malisa (2024) 把直线、摆动、旋转和门架单元归为移动设备，把夹爪归为固定设备。这些词汇描述的是基本功能，而一个完整的 BG 往往组合了几种功能。例如，带夹爪的升降摆动单元既移动又固定零件。因此，要把这样的 BG 归入一个类别，就必须判断哪一项是主功能。

  **原第 2 段扩充：自动分类方法**（粗体是新的）
  > **Researchers have investigated automated approaches to identify functions in CAD models, for example to find existing designs with a specific function more quickly (Han et al., 2019).** Rule-based methods infer the functional designation of components, such as screws or nuts, from their geometric interfaces in CAD assembly models (Shahwan et al., 2015). **Ontology-based methods link CAD models to formally defined functions: Han et al. (2019) divide an assembly model into functional regions and relate their structure to functions.** Machine learning approaches learn the classification from labeled examples (Fastabend et al., 2026c). **Ferrero et al. (2022), for instance, represent product assemblies as graphs and use a graph neural network to predict the function of each component. The micro-averaged F1 score was 0.62 for the broadest function level and 0.42 for the most specific one. The authors point out that data on product functions are often sparse and depend on individual interpretation.** **These approaches** require work up front, either to formalize the rules **or the ontology**, or to compile and curate enough training data. LLM-based approaches, which may avoid **this effort**, are discussed in Section 2.7, after the necessary fundamentals have been introduced.
  >
  > **研究者探索了自动识别 CAD 模型功能的方法，例如为了更快地找到具有特定功能的已有设计。**基于规则的方法根据零件在 CAD 装配模型中的几何接触面，推断零件（例如螺钉或螺母）的功能名称。**基于本体的方法把 CAD 模型与形式化定义的功能联系起来：Han et al. (2019) 把装配模型划分为功能区域，并把区域的结构与功能对应起来。**机器学习方法从带标签的样本中学习分类。**例如，Ferrero et al. (2022) 把产品装配体表示为图，用图神经网络预测每个零件的功能。在最宽泛的功能层级上，微平均 F1 为 0.62，在最具体的层级上为 0.42。作者指出，产品功能数据往往稀少，而且取决于个人的理解。****这些方法**都需要前期投入，即形式化规则**或本体**，或整理足够的训练数据。基于 LLM 的方法可能避免**这些投入**，在介绍完必要的基础之后，于 2.7 节讨论。
- **文献**：
  - Stone & Wood (2000)、Hirtz et al. (2002)、Han et al. (2019)：已在 `zotero_neue_literatur.ris`
  - 新增 Ferrero et al. (2022), DOI 10.1115/1.4052720（**Jonas 的 KickOff 资料里有**，预印本 arXiv 2107.07042）；Dang & Berger (2015), ASEAN Engineering Journal Part A 5(2)：见 `zotero_neue_literatur_2.ris`
  - Hesse & Malisa (2024)：已在 Zotero；页码按目录 S. 201, 213, 217, 249（移动）、S. 340（夹爪）
- **核对情况**：Pahl et al. S. 14–17 已在第 9 版原页上核对（29.12. 照片）；三种含义在原书中引自 Vermaas (2009)。Stone & Wood、Hirtz、Han、Ferrero 只看了摘要（F1 原值 0.617 / 0.624 / 0.415，来自 Autodesk Research 页面）；五组功能取自 Dang & Berger 的转述，没有看 VDI 2860 原文，所以引用 Dang & Berger。VDI 2860:1990-05 已撤回（DIN Media 网站）；按用户意见正文不写，Jonas 问起时可以说明。Dang & Berger 第五组写的是 “controlling”，这里按德文 Kontrollieren 译为 “checking”。段 A 最后一句和段 B 最后三句是自己的推论，没有引用。
- **回复**：Abschnitt erweitert, Quellen ergänzt

## 8. 2.1 第 1 段第 1 句：缺出处
- **位置**：“… the intended relationship between its inputs and outputs.”
- **原文**：Q
- **翻译**：出处？
- **解释**：这是定义，后面第 4 句才出现引用，读者看不出第 1 句也来自 Pahl/Beitz。
- **怎么改**（29.12. 已写进 md）：第 1 句写明来源和页码 p. 14；段中原来的 p. 16 保留：
  > **Pahl et al. (2021, p. 14) describe a technical system by its function**, that is, the intended relationship between its inputs and outputs. **According to the authors, the overall function** can often be divided into several subfunctions. … Whether a function is treated as main or auxiliary depends on where the system boundary is drawn (Pahl et al., 2021, p. 16).
  >
  > **Pahl et al.（2021，S. 14）用功能来描述技术系统**，也就是输入与输出之间预期的关系。**按照作者的说法，总功能**往往可以划分为若干分功能。……一项功能属于主功能还是辅助功能，取决于系统边界如何划定（Pahl et al., 2021, S. 16）。

  页码已核对（29.12.，第 9 版 PDF 原页）：功能定义和总功能分解都在 S. 14。
- **回复**：Quelle ergänzt

## 9. 2.1 第 2 段第 1 句：缺出处
- **位置**：“… because classifying assemblies manually by their main function takes considerable effort (Section 1.1).”
- **原文**：Q
- **翻译**：出处？
- **解释**：只指向 1.1 节还不够，这个判断本身需要文献支持。
- **怎么改**：引用自动给装配体标注功能的研究，例如 Han et al. (2019)，他们提出这种方法是为了更快找到具有特定功能的 CAD 装配模型：
  > Researchers have investigated automated approaches, for example to find CAD assembly models with a specific function more quickly (Han et al., 2019).
  >
  > 研究者探索了自动化方法，例如为了更快地找到具有特定功能的 CAD 装配模型。
- **新文献**：⚠ *Structure-function correlations analysis and functional semantic annotation of mechanical CAD assembly model*, Assembly Automation, DOI 10.1108/AA-09-2017-109。用 DOI 导入 Zotero，**作者和年份以 Zotero 为准**。
- **回复**：Quelle ergänzt

## 10. 2.2 第 1 段：先一般性地解释技术文档
- **位置**：段首 “The technical documentation considered in this study comprises …”
- **原文**：Erstmal allgemein technische Dokumentation erklären, bevor du auf das konkrete Setup eingehst. Was ist TD, welche TD gibt es, …
- **翻译**：先一般性地解释技术文档，再讲你的具体情况。什么是技术文档，有哪些技术文档，……
- **解释**：现在一开头就是“本研究考虑的四种文档”，缺少“技术文档是什么”。顺序应该是从一般到具体。
- **怎么改**（29.12. 已写进 md，用 Vajna et al. 2018 代替 VDI 4500；最终文字以 chapter_2 2.2 为准，引用已合并到段末）：在最前面加一段：
  > Technical product documentation comprises all technical documents created during the life cycle of a product (Vajna et al., 2018, p. 636). Documents for production typically include technical drawings, bills of materials, and work and assembly plans, which should be derived from the 3D model as completely and automatically as possible (Vajna et al., 2018, p. 288). In product development, CAD data are the main carriers of information. They represent the three-dimensional shape of a product as well as its material and technological properties (Vajna et al., 2018, p. 525).
  >
  > 技术产品文档包括在产品生命周期中产生的全部技术文件（Vajna et al., 2018, S. 636）。用于生产的文件通常有技术图纸、物料清单以及工艺和装配计划，它们应尽可能完整、自动地从三维模型中导出（Vajna et al., 2018, S. 288）。在产品开发中，CAD 数据是主要的信息载体，它们表示产品的三维形状以及材料和工艺特性（Vajna et al., 2018, S. 525）。

  原来的第 1 段接在后面，开头改为：
  > **Four types of documents are relevant to the functional classification of assemblies:** (a) three-dimensional CAD models and their views, …
  >
  > **对 BG 的功能分类来说，有四类文档比较重要：**(a) 三维 CAD 模型及其视图，……

- **同时加强第 11 条**（Vajna S. 58；已写进 md）：
  > The four document types described above do not necessarily state an assembly's main function explicitly. **Technical drawings and bills of materials record only product characteristics, such as geometry, spatial arrangement, tolerances, materials and part structure. Information about product properties, which include the function, can be represented only implicitly or in additional documents (Vajna et al., 2018, p. 58).** CAD models **likewise** contain information on geometry, tolerances and material (Jeon et al., 2016), **while data sheets** describe individual purchased components rather than the assembly as a whole. Names are not a reliable indication either, …
  >
  > 上述四种文档不一定会明确写出 BG 的主功能。**技术图纸和物料清单只记录产品的特征，例如几何、空间布置、公差、材料和零件结构。功能等产品属性的信息，只能隐含地或在附加文件中表示（Vajna et al., 2018, S. 58）。**CAD 模型**同样**包含几何、公差和材料信息（Jeon et al., 2016），**而数据表**描述的是单个外购件，而不是整个 BG。名称也不能作为可靠依据，……
- **核对**：S. 58、288、525、636 已和书的原页核对（29.12. 照片）。VDI 4500 不再需要。
- **回复**：Allgemeine Einführung ergänzt

## 11. 2.2 第 2 段第 1 句：有没有出处
- **位置**：“No single document necessarily states an assembly's main function explicitly.”
- **原文**：Q: gibt es dafür eine Quelle?
- **翻译**：这个说法有出处吗？
- **解释**：这是一个很强的一般性判断。没有出处的话，读者会问你怎么知道。
- **怎么改**（29.12. 已写进 md）：
  > The four document types described above do not necessarily state an assembly's main function explicitly. CAD models contain information on geometry, tolerances and material (Jeon et al., 2016). Technical drawings specify dimensions and tolerances, bills of materials list the constituent parts, and data sheets describe individual purchased components rather than the assembly as a whole. Names are not a reliable indication either, because they are not always assigned according to a uniform standard: the names designers give to components may be inconsistent (Shahwan et al., 2015, sec. 4.3), and the same assembly may be given different designations (Fastabend et al., 2026a; Section 3.2).
  >
  > 上述四种文档不一定会明确写出 BG 的主功能。CAD 模型包含几何、公差和材料信息（Jeon et al., 2016）。技术图纸规定尺寸和公差，物料清单列出组成零件，数据表描述的是单个外购件，而不是整个 BG。名称也不能作为可靠依据，因为起名不一定遵循统一的标准：设计者给零件起的名称可能不一致（Shahwan et al., 2015, 第 4.3 节），同一个 BG 也可能有不同的名称（Fastabend et al., 2026a；3.2 节）。
- **新文献**：Jeon et al. (2016), Computers in Industry 77, DOI 10.1016/j.compind.2016.01.002。引言已核对；原文只说“包含”，没有说“主要”，所以不写 mainly。
- **回复**：Aussage umformuliert und Quelle hinzugefügt

## 12. 2.3 第 2 段：现有技术和自己的方法混在一起
- **位置**：“For a fair comparison, this thesis used the same documents in all three forms wherever possible (Section 5.4).”
- **原文**：Hier vermischt du den St.d.T. etwas mit deiner Forschungsmethode. Kommt an ein paar stellen im Kapitel vor. St.d.T: Wie werden die Probleme aktuell gelöst, was sind Rahmenbedingungen und schwierigkeiten, aber auch möglichkeiten und Chanchen (alles durch quellen belegt). Methode: Wie ist dein konkretes Vorgehen in der Masterarbeit, um die Forschungsfragen bestmöglich zu beantworten. Dabei benutzt du den vorher erklärten St.d.T. zum Begründen deines Lösungsweges. Ich denke an den meisten stellen passt das schon ganz gut, kann an manchen aber noch präziser getrennt werden.
- **翻译**：这里你把现有技术和自己的研究方法混在了一起，本章有几处都这样。现有技术：目前怎样解决这些问题，有哪些条件和困难，也有哪些可能性和机会，都要有文献依据。方法：你在论文里具体怎么做，才能最好地回答研究问题；这时用前面讲过的现有技术来说明你为什么这样做。我觉得大部分地方已经不错，但有些地方可以分得更清楚。
- **解释**：第 2 章只讲“别人怎么做、已知什么”，“本文怎么做”放到第 3–5 章。例外见第 13 条：段末用一句很短的话引出方法是可以的。
- **怎么改**：逐处处理（正文第 2 章里所有 “in this thesis / in this study”）：

  | 位置 | 句子 | 处理 |
  |---|---|---|
  | 2.1 第 1 段 | In this thesis, the main function … The system boundary is the assembly as a whole. | 定义留一句，“哪些执行器不算”和系统边界移到 4.1 |
  | 2.2 第 1 段 | considered in this study | 按第 10 条改写 |
  | 2.2 第 2 段 | serve as clues in this study … / has to be consulted in this thesis … / This also motivates … | 前两句删掉（4.1 和 4.3 已讲），只留最后一句 |
  | 2.3 第 2 段 | For a fair comparison, this thesis used … | **删掉**，5.4 已写 |
  | 2.3 第 3 段 | which is why one configuration per model was run repeatedly … | 保留，是简短的段末句 |
  | 2.4 第 1 段 | The four prompt variants in this thesis differ …（3 句） | 移到 5.3，这里删掉 |
  | 2.4 第 2 段 | For this reason, several prompt variants … | 保留，他称赞了这一句 |
  | 2.5 第 2 段 | In this thesis, agreement is measured with … / as in this thesis | 缩成段末一句 |
  | 2.6 | this thesis uses …（95 %、Macro-F1、BCa） | 保留，都是一句话的选择，且给了理由 |
- **回复**：Methode in Kap. 4 und 5 verschoben bzw. gekürzt

## 13. 2.4 末句：称赞
- **位置**：“For this reason, several prompt variants were compared for each model in this thesis (Section 5.3).”
- **原文**：Als schlusssatz passen die methodischen entscheidungen auch schon im St.d.T. aber dort nur sehr kurz (so wie hier). Gut!
- **翻译**：作为段落的结尾句，方法上的决定也可以放在现有技术里，但只能很短，就像这里这样。很好！
- **解释**：不用改。这一句是第 12 条的参照标准。

## 14. 2.5 第 1 段：先讲 agreement 是什么
- **位置**：“Disagreement among annotators therefore does not necessarily indicate an error …”
- **原文**：S: bevor du details zu disagreement erklärst würde ich erstmal erklären, was agreement beim annotieren ist und warum überhaupt mehrfachannotation betrieben wird. Was du schreibst ist alles korrekt, beginnt allerdings schon auf einer tieferen Detailebene.
- **翻译**：在讲不一致的细节之前，我会先解释标注中的一致性是什么，以及为什么要由多人标注。你写的都对，只是一开始就进入了较深的细节。
- **解释**：缺一个铺垫：为什么要多人标注 → 什么是一致性 → 然后才是不一致意味着什么。
- **怎么改**（29.12. **最终版，已写进** `chapter_2_alternating_sentences.md` 2.5 ①–③）：原来的一段分成三段。

  **第 1 段：样本、标注和标签（替换原文前 3 句）**
  > In classification, an item is any object to be classified, such as a text, an image or an assembly. Annotation is the process of assigning a class to each item according to defined rules; the assigned class is called its label, and the people who assign the labels are called annotators (Artstein & Poesio, 2008, p. 557). To evaluate automated classification, the correct class of each item must be known. Reference labels, also called ground truth, are usually assigned by human annotators and serve as the standard for comparing results.
  >
  > 在分类任务中，样本（item）是指任何需要分类的对象，例如一段文本、一张图片或一个 BG。标注（annotation）是按既定规则给每个样本分配类别的过程。分配给样本的类别称为标签（label），分配标签的人称为标注者（annotator）（Artstein & Poesio, 2008, S. 557）。评估自动分类时，需要知道每个样本的正确类别。参考标签也称为 ground truth，通常由人工标注者给出，用作比较分类结果的基准。

  **第 2 段：多人标注与一致性（全部是新的）**
  > Items are often labeled by several annotators working independently, because the mistakes of a single annotator, or a different interpretation of the rules, would otherwise remain unnoticed. Agreement refers to the extent to which annotators give the same labels to the same items. If they agree consistently, this suggests that they understand the annotation guidelines in a similar way. This reliability is necessary to demonstrate the validity of a classification scheme (Artstein & Poesio, 2008, pp. 556, 574), but it does not prove that the labels are correct.
  >
  > 样本通常由多名标注者各自独立标注，否则单个标注者的错误或对规则的不同理解可能无法被发现。一致性指的是不同标注者给同一样本分配相同标签的程度。如果他们的标注结果持续一致，说明他们对标注指南的理解可能相近。这种可靠性是证明分类方案有效的必要条件（Artstein & Poesio, 2008, S. 556, 574），但并不能证明标签一定正确。

  **第 3 段：参考标签也可能有误（原文，改了第 1 句和最后一句）**
  > Reference labels can therefore contain errors. Reviews of labels in widely used benchmark datasets found that some were incorrect or incomplete and that many items had more than one valid label (Beyer et al., 2020; Shankar et al., 2020). Disagreement among annotators therefore does not necessarily indicate an error; for some items, it reflects genuine ambiguity that a single reference label cannot represent (Plank, 2022). One way to address this is to establish the reference labels through an explicit review and record the set of allowed labels for each item, so that every label supported by the evidence counts as correct (Beyer et al., 2020; Shankar et al., 2020). Section 2.6 defines the corresponding metric.
  >
  > 因此，参考标签也可能有误。对常用基准数据集标签的复核发现，部分标签有误或不完整，而且许多样本有多个有效标签（Beyer et al., 2020；Shankar et al., 2020）。因此，标注者之间的分歧不一定意味着有人出错。对某些样本而言，这种分歧反映的是真实的歧义，单个参考标签无法表达这种歧义（Plank, 2022）。一种处理方法是通过明确的复核流程确定参考标签，并为每个样本记录允许标签集，使每个有证据支持的标签都计为正确（Beyer et al., 2020；Shankar et al., 2020）。第 2.6 节定义了相应的评价指标。

  **和原文的对照**
  | 原文 | 现在 |
  |---|---|
  | Evaluating automated classification requires knowing the correct class for each item. | To evaluate automated classification, the correct class of each item must be known. |
  | The class assigned to an item is called its label. | 删掉，第 1 段开头已经定义 |
  | However, such labels are not free of error. | Reference labels can therefore contain errors. |
  | Disagreement among annotators therefore …（批注挂在这句上） | 不变 |
  | The corresponding metric is defined in Section 2.6. | Section 2.6 defines the corresponding metric. |

- **文献**：Artstein & Poesio (2008)，已在 Zotero，不用新加；第 556、557、574 页已在全文核对（29.12.）。
- **回复**：Annotation und Agreement vorab erklärt

## 15. 2.5 第 2 段：多义时系数的局限
- **位置**：“… Fleiss' κ assumes an equal number of ratings per item (Fleiss, 1971).”
- **原文**：Gut gegenübergestellt. Ergänzen: Grenzen der Koeffizienten bei Mehrdeutigkeit (hinsichtlich der aussagekraft). Ebenso: Welche Schlussfolgerungen zieht man üblicherweise aus dem Koeffizienten? → ah okay das folgt noch danach
- **翻译**：对比得很好。请补充：存在多义时，这些系数在说明力方面的局限。另外：一般从系数得出什么结论？→ 啊好的，后面写了。
- **解释**：κ 和 α 默认每个对象只有一个正确答案。两个人对多义的 BG 各选一个合理的类别，也会算作不一致。第二个问题他自己收回了。Word 显示的 “Fehlender Inhalt” 只是因为那个箭头符号，没有丢内容。
- **怎么改**：✅ 已写进 md（用户 29.12. 同意），接在 α 阈值那句后面：
  > Both kinds of coefficient assume that each item has exactly one correct category. If an item can reasonably be assigned to several categories, different but equally valid choices are counted as disagreement. A low value can therefore result from ambiguous items and does not necessarily indicate careless annotation or unclear guidelines.
  >
  > 这两类系数都假设每个对象只有一个正确类别。如果一个对象可以合理地归入多个类别，不同但同样成立的选择也会被算作不一致。因此，数值低可能来自对象本身的歧义，不一定说明标注不仔细或规则不清楚。
- **回复**：Grenzen ergänzt

## 16. 2.6：为什么用 bootstrap
- **位置**：“The bootstrap can produce such intervals by …”
- **原文**：Why using bootstrap? What would be the alternatives? (t-test, Willis, ANOVA, …) Ich denke auch, dass Bootstrap gut geeignet ist, aber wie würdest du das begründen? Der Schritt von Bootstrap zu BCa ist hingegen gut erklärt.
- **翻译**：为什么用 bootstrap？有哪些替代方法？（t 检验、Willis、ANOVA……）我也觉得 bootstrap 很合适，但你怎么说明理由？而从 bootstrap 到 BCa 这一步解释得很好。
- **解释**：正文只讲了 bootstrap 怎么做，没讲为什么选它。“Willis” 可能指 Kruskal-Wallis 检验，或者 Wilcoxon 检验。答辩时也很可能问到。
- **理由**：
  1. t 检验和 ANOVA 假设正态分布，准确率不一定满足。
  2. Kruskal-Wallis 要求样本组互相独立，而各分类器分类的是同一批 BG。
  3. Wilcoxon 适合成对结果，但不直接给出单个准确率的区间。
  4. bootstrap 不需要特定的分布，单个准确率和两个准确率之差都能算出区间。
- **怎么改**（29.12. 已写进 md）：接在 “… about 95 % of the resulting intervals would contain the true value.” 后面。
  > Several statistical methods could be used for this purpose. The t-test and analysis of variance (ANOVA) assume normally distributed values (Demšar, 2006, pp. 6, 10). This assumption may not hold for accuracy, which can only lie between 0 and 100 %: the closer it is to one of these limits, the less symmetric its distribution becomes. Rank-based tests do not require a normal distribution. The Kruskal–Wallis test compares several independent samples (Kruskal & Wallis, 1952). It is therefore not suitable when the classifiers are evaluated on the same items, because their results are then not independent. The Wilcoxon signed-rank test can be used when two classifiers are evaluated on the same items. It calculates the difference between the two results for each item and ranks these differences (Demšar, 2006, pp. 7–8). However, neither the Kruskal–Wallis test nor the Wilcoxon signed-rank test directly provides an interval for a single accuracy.
  >
  > An alternative is the bootstrap, which estimates the uncertainty of a value by repeatedly resampling the observed data (Efron & Tibshirani, 1993). It does not require a particular distribution and can provide intervals both for a single accuracy and for the difference between two accuracies. It is also used for a variety of tasks in natural language processing (Dror et al., 2018, p. 1388).
  >
  > 为此可以使用几种统计方法。t 检验和方差分析（ANOVA）假设数值服从正态分布（Demšar, 2006, S. 6, 10）。准确率不一定满足这个假设，因为它只能在 0 到 100 % 之间：越接近其中一个边界，分布就越不对称。基于秩的检验不要求正态分布。Kruskal-Wallis 检验比较多个互相独立的样本组（Kruskal & Wallis, 1952）。因此，如果各分类器在同一批样本上评估，它就不适用，因为这时的结果不是互相独立的。Wilcoxon 符号秩检验可以用于两个分类器在同一批样本上评估的情况。它计算每个样本上两个结果的差值，并对这些差值排序（Demšar, 2006, S. 7–8）。但 Kruskal-Wallis 检验和 Wilcoxon 符号秩检验都不直接给出单个准确率的区间。
  >
  > 另一种方法是 bootstrap，它通过对观测数据反复重抽样来估计一个数值的不确定性（Efron & Tibshirani, 1993）。它不要求特定的分布，既能给出单个准确率的区间，也能给出两个准确率之差的区间。它也用于自然语言处理中的多种任务（Dror et al., 2018, S. 1388）。

  然后**另起一段**，原文的句子只改开头：
  - 原文：The bootstrap can produce such intervals by repeatedly drawing …
  - 改为：**To obtain an interval,** samples of the same size **are repeatedly drawn** with replacement from the observed data, **and the statistic is calculated again** for each sample (Efron & Tibshirani, 1993).
  - 中文：**为了得到区间**，从观测数据中有放回地反复抽取同样大小的样本，并对每次重抽样重新计算统计量（Efron & Tibshirani, 1993）。

  思路：什么是区间 → 可以怎么算 → 其他方法有什么不足 → bootstrap 是什么 → 为什么适合 → 具体怎么做。
- **新文献**：Dror et al. (2018)，已在 `zotero_neue_literatur.ris`；Demšar (2006)，*Journal of Machine Learning Research* 7, 1–30，已加进 `zotero_neue_literatur_2.ris`。两篇的页码都已在全文核对（29.12.）。Kruskal & Wallis (1952)，*Journal of the American Statistical Association* 47(260), 583–621，已加进 `zotero_neue_literatur_2.ris`。
- **没有出处的一句**：“This assumption may not hold for accuracy …” 是自己的推理，不是文献里的话，所以不引用。
- **答辩时的补充理由**：Dror et al. (2018, S. 1388) 建议分布未知时首选基于抽样的方法（bootstrap、置换检验），也指出测试集较小时 bootstrap 效果较差，但没有给出“多小算小”的界限；本文有 185 个 BG，区间的宽度本身就反映了样本数量有限。Wilcoxon 一次只能比较两个分类器，比较多个成对结果要用 Friedman 检验（Demšar, 2006, S. 11）；本文也是两两比较，再用 Holm 校正，所以这不是不用 Wilcoxon 的理由，真正的理由是它不直接给出单个准确率的区间。LLM 准确率是十次运行的平均，人工准确率是多名标注者的平均，不是简单的对 / 错；同一 BG 的结果互相不独立。bootstrap 按整个 BG 抽样，正好能处理（5.2 ④）。
- **注意**：旧草稿说 bootstrap 也用于 Macro-F1，和 5.2 不符（宏指标不报告区间），已删。“Willis”：批注原文就是这样写的，没有这个名字的常用检验。最可能是 **Kruskal-Wallis**（拼写最接近，而且常和 t-test、ANOVA 一起出现），所以正文两种都写：Kruskal-Wallis 和 Wilcoxon。
- **回复**：Begründung und Alternativen ergänzt

## 17. 2.6 显著性水平：Gut erklärt
- **翻译**：解释得好。不用改。

## 18. 2.6 p 值：Interessante Erweiterung
- **翻译**：有意思的扩展。不用改。

## 19. 2.7 第 2 段：文献和 ICED 草稿太像
- **位置**：“The most closely related study reviewed here is by Elhambakhsh et al. (2025), …”
- **原文**：Quellen entsprechen sehr stark dem ICED-Draft. Das bitte transparent machen oder um weitere Quellen erweitern.
- **翻译**：文献和 ICED 草稿非常一致。请说明这一点，或者补充更多文献。
- **解释**：他给了两个选择：写明关系，**或者**增加文献。最好两样都做。
- **怎么改**（29.12. 已写进 md）：
  1. 第 1 段末尾，“…, and also drew on the reference lists of the studies found.” 换成：
     > In addition, the reference lists of the studies found were checked for further relevant studies. This section and the research gap build on Fastabend et al. (2027), a paper from the same research collaboration, and extend it with work on LLMs for technical documentation.
     >
     > 此外，还查看了所找到文献的参考文献列表，以寻找更多相关研究。本节和研究空缺以 Fastabend et al. (2027) 为基础，该论文来自同一个合作研究项目；本节还补充了关于 LLM 处理技术文档的研究。
  2. “Vision-based methods …” 段之后加一段：
     > A further line of research examines how well multimodal models understand technical documentation. The DesignQA benchmark combines textual design requirements, CAD images and engineering drawings; the tested models had difficulty recognizing components in CAD images and analyzing drawings (Doris et al., 2025). However, this benchmark tests question answering and not the functional classification of assemblies.
     >
     > 另一个研究方向考察多模态模型对技术文档的理解能力。DesignQA 基准结合了文字形式的设计要求、CAD 图片和工程图纸；被测模型在识别 CAD 图片中的零部件和分析图纸方面有困难（Doris et al., 2025）。不过，这个基准测试的是问答，而不是 BG 的功能分类。
- **背景**：2.7 原来的 5 篇（Elhambakhsh、Meltzer、Grandi & Riquelme、Gao、Liu）在 ICED 里全部都有；三个研究空缺也依据 ICED 引言。
- **新文献**：Doris et al. (2025), *DesignQA*, J. Comput. Inf. Sci. Eng. 25(2), 021009（arXiv 2404.07917），已在 `zotero_neue_literatur.ris`；摘要已核对（29.12.）。2.1 节也新增了 Han 2019 和 Ferrero 2022，两者都不在 ICED 文献里。
- **回复**：Bezug zum ICED-Paper genannt, Quellen ergänzt

## 20. 图 4.4：字体和字号
- **位置**：4.4 节，三种歧义情况的例子。
- **原文**：Schriftart und Schriftgröße der Abbildungen wie im Text bitte.
- **翻译**：图的字体和字号请和正文一样。
- **怎么改**：和第 6 条一起处理，已重画（Arial 11–12 pt）。
- **回复**：korrigiert: siehe Abbildung 1.1

---

## 新文献一览（要导入 Zotero）
| 文献 | DOI / 编号 | 用在 |
|---|---|---|
| Stone & Wood 2000 | 在 Zotero 里按标题搜索 | 2.1 |
| Hirtz et al. 2002 | 10.1007/s00163-001-0008-3 | 2.1 |
| Structure-function correlations … | 10.1108/AA-09-2017-109 | 2.1 |
| VDI 4500 Blatt 1, 2006 | 手动建条目 | 2.2 |
| Automatic CAD model retrieval … | 10.1016/j.compind.2016.01.002 | 2.2 |
| Dror et al. 2018 | 10.18653/v1/P18-1128 | 2.6 |
| Doris et al. 2025 (DesignQA) | arXiv 2404.07917 | 2.7 |
