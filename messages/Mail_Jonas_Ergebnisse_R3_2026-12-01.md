# Mail an Jonas – Ergebnisse mit R3 (01.12.2026)

**Betreff:** Ergebnisse mit R3: Accuracy, Bootstrap, klassenweise Accuracy und Krippendorffs Alpha

**Anhänge (aus 05_Ergebnisse_R3):** einzeln: Wiederhollaeufe_R3.xlsx, Ergebnisse_unter_R3.xlsx, Mensch_Accuracy_R3.xlsx, Klassen_Alpha_R3.xlsx; als Bootstrap_R3.zip: Bootstrap_Ziehungen_R3.xlsx und die vier Bootstrap_Werte_…_R3.xlsx

<!-- alte Liste: Wiederhollaeufe_R3.xlsx, Ergebnisse_unter_R3.xlsx, Mensch_Accuracy_R3.xlsx, Klassen_Alpha_R3.xlsx, Bootstrap_Ziehungen_R3.xlsx, Bootstrap_Werte_Wiederhollaeufe_R3.xlsx, Bootstrap_Werte_Ergebnisse_R3.xlsx, Bootstrap_Werte_Mensch_R3.xlsx, Bootstrap_Werte_Klassen_R3.xlsx -->

---

Hallo Jonas,

anbei die Ergebnisse mit der finalen Referenz R3.

Accuracy und Bootstrap:
- Wiederhollaeufe_R3.xlsx: 10 runs je Modell, 185 und 115 BG, alle / eindeutig / mehrdeutig
- Ergebnisse_unter_R3.xlsx: Übersicht P1–P4, pdf/Bild/text, eindeutig/mehrdeutig/Gesamt
- Mensch_Accuracy_R3.xlsx: menschliche Annotation, ebenfalls mit Bootstrap. „Mensch“ = korrekte / alle Klassifikationen (jede Klassifikation gleich gewichtet); „Mensch je BG“ = Anteil korrekter Klassifikationen je Baugruppe, gemittelt über die Baugruppen (jede Baugruppe gleich gewichtet). Beispiel: BG A mit 10 Klassifikationen, alle korrekt, und BG B mit 2 Klassifikationen, beide falsch, ergeben „Mensch“ = 10/12 = 83 % und „Mensch je BG“ = (100 % + 0 %)/2 = 50 %. Die LLM-Accuracy gewichtet ebenfalls jede Baugruppe gleich; für den direkten Vergleich passt daher „Mensch je BG“ besser.

Alle Intervalle beruhen auf denselben 2000 Ziehungen (Bootstrap_Ziehungen_R3.xlsx): Ziehung b enthält in jeder Rechnung dieselben Baugruppen. Die 2000 Accuracy-Werte stehen in den Dateien Bootstrap_Werte_…_R3.xlsx, je eine zur gleichnamigen Ergebnistabelle (Wiederhollaeufe, Ergebnisse, Mensch, Klassen), jeweils ab Zeile 8, eine Zeile je Ziehung; oben Punktschätzer und 95%-KI). Für Differenzen, z. B. Mensch − LLM, kann man zwei Spalten zeilenweise subtrahieren und daraus das Intervall bilden. Die Bootstrap-Dateien sind im Anhang Bootstrap_R3.zip zusammengefasst.

Klassenweise Accuracy und Krippendorffs Alpha (Klassen_Alpha_R3.xlsx):
- Klassenweise Accuracy nach Variante a) nur für eindeutige Baugruppen, mit Bootstrap; die mehrdeutigen Baugruppen als Liste darunter wie in deiner Schemaabbildung. Für Menschen und Gemini 2.5 Pro, zusätzlich für die anderen 10-run-Modelle.
- Krippendorffs Alpha (nominal) auf den eindeutigen Baugruppen für Menschen und alle Modelle mit 10 runs. Kodierer sind die Teilnehmenden bzw. die 10 Läufe. Das klassenweise Alpha ist je Klasse binär berechnet (Klasse vs. Rest).

Ein Hinweis zur menschlichen Annotation: E1 sind per Definition die Baugruppen mit einstimmiger menschlicher Annotation. Die Accuracy der Menschen auf E1 ist daher 100 %, und auch Alpha auf den eindeutigen Baugruppen wird dadurch nach oben gezogen. Für den Vergleich Mensch vs. LLM sind E2 und M aussagekräftiger.

Precision, Recall und F1 stehen noch in einigen Tabellen, können aber vorerst ignoriert werden.

Viele Grüße
Duanni

---

## 中文翻译（仅供自己理解，不发送）

你好 Jonas，

附件是用最终参考 R3 得出的结果。

Accuracy 和 Bootstrap：
- Wiederhollaeufe_R3.xlsx：每个模型 10 次运行，185 和 115 BG，全部 / 单义 / 多义
- Ergebnisse_unter_R3.xlsx：总览，P1–P4、pdf/图片/文本、单义/多义/总体
- Mensch_Accuracy_R3.xlsx：人工标注，同样带 Bootstrap。“Mensch” = 正确分类数 / 全部分类数（每条分类权重相同）；“Mensch je BG” = 每个 BG 的正确比例再对所有 BG 取平均（每个 BG 权重相同）。例子：BG A 有 10 条分类全对，BG B 有 2 条分类全错，则 “Mensch” = 10/12 = 83 %，“Mensch je BG” = (100 % + 0 %)/2 = 50 %。LLM 的 Accuracy 也是每个 BG 权重相同，所以直接比较时 “Mensch je BG” 更合适。

所有区间都基于同一组 2000 次抽样（Bootstrap_Ziehungen_R3.xlsx）：第 b 次抽样在每项计算里都是同一批 BG。2000 个 Accuracy 值在 Bootstrap_Werte_…_R3.xlsx 文件里，每个文件对应同名的结果表（Wiederhollaeufe、Ergebnisse、Mensch、Klassen），都是从第 8 行开始，每次抽样一行；上方是点估计和 95% 置信区间）。如果要算差值，比如人 − LLM，可以把两列逐行相减，再由此得出区间。所有 Bootstrap 文件都打包在附件 Bootstrap_R3.zip 里。

按类别的 Accuracy 和 Krippendorffs Alpha（Klassen_Alpha_R3.xlsx）：
- 按类别的 Accuracy 按方案 a)，只算单义 BG，带 Bootstrap；多义 BG 作为清单列在下面，和你的示意图一样。对象是人工和 Gemini 2.5 Pro，另外也算了其他 10-run 模型。
- Krippendorffs Alpha（nominal）在单义 BG 上，对象是人工和所有 10-run 模型。编码者分别是各位参与者和 10 次运行。按类别的 Alpha 是每个类别做二值计算（该类 vs 其余）。

关于人工标注的一点说明：E1 按定义就是人工标注一致的 BG，所以人工在 E1 上的 Accuracy 是 100 %，单义 BG 上的 Alpha 也因此被抬高。比较人和 LLM 时，E2 和 M 更有说服力。

Precision、Recall 和 F1 还留在部分表格里，暂时可以忽略。

祝好
Duanni
