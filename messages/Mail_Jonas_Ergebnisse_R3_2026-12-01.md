# Mail an Jonas – Ergebnisse mit R3 (01.12.2026)

**Betreff:** Ergebnisse mit R3: Accuracy, Bootstrap, klassenweise Accuracy und Krippendorffs Alpha

**Anhänge (aus 05_Ergebnisse_R3):** einzeln: Wiederhollaeufe_R3.xlsx, Ergebnisse_unter_R3.xlsx, Mensch_Accuracy_R3.xlsx, Klassen_Alpha_R3.xlsx; als Bootstrap_R3.zip: Bootstrap_Ziehungen_R3.xlsx und die vier Bootstrap_Werte_…_R3.xlsx

---

Hallo Jonas,

anbei die Ergebnisse mit der finalen Referenz R3.

Dateien
- Wiederhollaeufe_R3.xlsx: 10 runs je Modell (185 und 115 BG; alle / eindeutig / mehrdeutig)
- Ergebnisse_unter_R3.xlsx: Übersicht P1–P4, pdf/Bild/text, eindeutig/mehrdeutig/Gesamt
- Mensch_Accuracy_R3.xlsx: menschliche Annotation
- Klassen_Alpha_R3.xlsx: klassenweise Accuracy und Krippendorffs Alpha
- Bootstrap_R3.zip: Ziehungen und alle 2000 Bootstrap-Werte

Bootstrap
- Alle Intervalle beruhen auf denselben 2000 Ziehungen (Bootstrap_Ziehungen_R3.xlsx).
- Je Ergebnistabelle eine Datei Bootstrap_Werte_…_R3.xlsx: oben Punktschätzer und 95%-KI, ab Zeile 8 eine Zeile je Ziehung. Für Differenzen (z. B. Mensch − LLM) die Spalten zeilenweise subtrahieren und daraus das Intervall bilden.

Menschen
- „Mensch“ = korrekte / alle Klassifikationen; „Mensch je BG“ = Anteil korrekter Klassifikationen je BG, gemittelt über die BG. Beispiel: BG A 10 von 10 korrekt, BG B 0 von 2 → 83 % bzw. 50 %. Die LLM-Accuracy gewichtet jede BG gleich, für den Vergleich passt daher „Mensch je BG“.
- E1 sind per Definition die BG mit einstimmiger menschlicher Annotation. Die Mensch-Accuracy auf E1 ist daher 100 %, und Alpha auf den eindeutigen BG wird nach oben gezogen. Für den Vergleich Mensch vs. LLM sind E2 und M aussagekräftiger.

Klassenweise Accuracy und Alpha
- Klassenweise Accuracy nach Variante a) nur für eindeutige BG, mit Bootstrap; mehrdeutige BG als Liste darunter. Für Menschen, Gemini 2.5 Pro und die übrigen 10-run-Modelle.
- Krippendorffs Alpha (nominal) auf den eindeutigen BG. Kodierer = Teilnehmende bzw. die 10 Läufe; klassenweises Alpha binär (Klasse vs. Rest).

Precision, Recall und F1 stehen noch in einigen Tabellen und können vorerst ignoriert werden.

Viele Grüße
Duanni

---

## 中文翻译（仅供自己理解，不发送）

你好 Jonas，

附件是用最终参考 R3 得出的结果。

文件
- Wiederhollaeufe_R3.xlsx：每个模型 10 次运行（185 和 115 BG；全部 / 单义 / 多义）
- Ergebnisse_unter_R3.xlsx：总览，P1–P4、pdf/图片/文本、单义/多义/总体
- Mensch_Accuracy_R3.xlsx：人工标注
- Klassen_Alpha_R3.xlsx：按类别的 Accuracy 和 Krippendorffs Alpha
- Bootstrap_R3.zip：抽样和全部 2000 个 Bootstrap 值

Bootstrap
- 所有区间都基于同一组 2000 次抽样（Bootstrap_Ziehungen_R3.xlsx）。
- 每张结果表对应一个 Bootstrap_Werte_…_R3.xlsx：上方是点估计和 95% 置信区间，从第 8 行开始每次抽样一行。要算差值（比如人 − LLM）就把两列逐行相减，再由此得出区间。

人工
- “Mensch” = 正确分类数 / 全部分类数；“Mensch je BG” = 每个 BG 的正确比例，再对所有 BG 取平均。例子：BG A 10 条全对，BG B 2 条全错 → 分别是 83 % 和 50 %。LLM 的 Accuracy 每个 BG 权重相同，所以比较时用 “Mensch je BG” 更合适。
- E1 按定义就是人工标注一致的 BG，所以人工在 E1 上的 Accuracy 是 100 %，单义 BG 上的 Alpha 也被抬高。比较人和 LLM 时，E2 和 M 更有说服力。

按类别的 Accuracy 和 Alpha
- 按类别的 Accuracy 按方案 a)，只算单义 BG，带 Bootstrap；多义 BG 列在下面。对象是人工、Gemini 2.5 Pro 和其余 10-run 模型。
- Krippendorffs Alpha（nominal）在单义 BG 上算。编码者 = 各位参与者或 10 次运行；按类别的 Alpha 为二值计算（该类 vs 其余）。

Precision、Recall 和 F1 还留在部分表格里，暂时可以忽略。

祝好
Duanni
