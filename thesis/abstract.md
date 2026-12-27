# Abstract | 摘要

（Word 中放在目录之前；英文和德文各一页以内。）

In special-purpose machine building, reusing existing assemblies can save time and costs. Suitable assemblies are, however, difficult to find, because engineers search mainly by identification numbers and designations, whereas the function of an assembly is hardly represented in the existing systems. This thesis therefore examines whether large language models (LLMs) can classify assemblies by their main function on the basis of technical documentation, and how accurately they do so compared with human annotators.

在专用机械制造中，复用现有 BG 可以节省时间和成本。然而合适的 BG 很难找到，因为工程师主要按编号和名称搜索，而现有系统几乎没有体现 BG 的功能。因此，本文研究大语言模型（LLM）能否依据技术资料按主功能对 BG 分类，以及与人工标注者相比有多准确。

A codebook with seven classes was developed, which derives the class from the number and type of the actuators. In labeling workshops, 16 participants applied it to 199 handling assemblies of Bosch Manufacturing Solutions. For assemblies whose documentation supports more than one class, several labels were allowed. On 185 of these assemblies, six LLMs were evaluated with four prompt variants and with PDF, image and text input. Five configurations were run ten times and compared with the human annotators.

本文建立了一个含七个类别的 Codebook，根据执行器的数量和类型得出类别。在标注研讨会中，16 名参与者用它对 Bosch Manufacturing Solutions 的 199 个搬运 BG 分类。对资料支持多个类别的 BG，允许多个标签。在其中 185 个 BG 上，用四种 prompt 变体以及 PDF、图片和文本输入评估了六个 LLM。五个配置各运行十次，并与人工标注者比较。

The human annotators applied the rules consistently (Krippendorff's α = 0.808 for the unambiguous assemblies) and reached an accuracy of 89.3 %. The five configurations achieved between 89.1 % and 97.2 %. On all assemblies, the two Gemini models were significantly more accurate than the human annotators, and none of the configurations was significantly less accurate. For the models with PDF input, adding the codebook rules to the prompt increased the accuracy by 4.3 to 8.1 percentage points. PDF and text input were superior to image input. The designation alone was often sufficient; the documentation was needed above all when the designation was unspecific or misleading. Most LLM errors resulted from miscounted actuators or from supplier documents that outweighed the main drawing.

人工标注者应用规则较为一致（单义 BG 的 Krippendorff's α = 0.808），准确率为 89.3 %。五个配置达到 89.1 % 到 97.2 %。两个 Gemini 模型显著高于人工，没有配置显著低于人工。对 PDF 输入的模型，在 prompt 中加入 Codebook 规则使准确率提高 4.3 到 8.1 个百分点。PDF 和文本输入优于图片输入。仅凭名称往往就够了；资料主要在名称不具体或有误导时才需要。大多数 LLM 错误来自执行器数错，或供应商资料盖过了主图纸。

The results show that LLMs can support engineers in classifying assemblies, provided that explicit rules are available and critical cases are reviewed. The approach was integrated into a software prototype, the Bosch Assembly Assistant.

结果表明，只要有明确的规则并对关键情况进行复核，LLM 可以辅助工程师对 BG 分类。该方法已整合到软件原型 Bosch Assembly Assistant 中。

# Kurzfassung | 德文摘要

Im Sondermaschinenbau kann die Wiederverwendung vorhandener Baugruppen Zeit und Kosten sparen. Geeignete Baugruppen sind jedoch schwer zu finden, da überwiegend nach Identnummern und Benennungen gesucht wird und die Funktion einer Baugruppe in den bestehenden Systemen kaum abgebildet ist. Diese Arbeit untersucht daher, ob große Sprachmodelle (Large Language Models, LLMs) Baugruppen anhand technischer Dokumente nach ihrer Hauptfunktion klassifizieren können und wie genau sie dies im Vergleich zu Menschen tun.

Dazu wurde ein Codebook mit sieben Klassen entwickelt, das die Klasse aus Anzahl und Art der Aktoren ableitet. In Labeling-Workshops wandten 16 Teilnehmende es auf 199 Handhabungsbaugruppen von Bosch Manufacturing Solutions an. Für Baugruppen, deren Dokumentation mehr als eine Klasse zulässt, wurden mehrere Labels zugelassen. An 185 dieser Baugruppen wurden sechs LLMs mit vier Prompt-Varianten sowie mit PDF-, Bild- und Texteingabe untersucht. Fünf Konfigurationen wurden je zehnmal ausgeführt und mit den menschlichen Annotierenden verglichen.

Die Annotierenden wandten die Regeln konsistent an (Krippendorffs α = 0,808 für die eindeutigen Baugruppen) und erreichten eine Genauigkeit von 89,3 %. Die fünf Konfigurationen erzielten zwischen 89,1 % und 97,2 %. Über alle Baugruppen hinweg waren die beiden Gemini-Modelle signifikant genauer als die Annotierenden, und keine Konfiguration war signifikant schlechter. Bei den Modellen mit PDF-Eingabe erhöhte die Aufnahme der Codebook-Regeln in den Prompt die Genauigkeit um 4,3 bis 8,1 Prozentpunkte. PDF- und Texteingabe waren der Bildeingabe überlegen. Oft genügte bereits die Benennung; die Dokumentation wurde vor allem bei unspezifischen oder irreführenden Benennungen benötigt. Die meisten Fehler der LLMs entstanden durch falsch gezählte Aktoren oder dadurch, dass Lieferantenunterlagen die Hauptzeichnung überlagerten.

Die Ergebnisse zeigen, dass LLMs die Klassifikation von Baugruppen unterstützen können, sofern explizite Regeln vorliegen und kritische Fälle geprüft werden. Der Ansatz wurde in einen Software-Prototyp, den Bosch Assembly Assistant, integriert.
