# Mail an Jonas – Klassenweise Accuracy, Alpha, E1 ohne Review (02.12.2026)

**Betreff:** Klassenweise Accuracy, Krippendorffs Alpha und E1-Baugruppen ohne Review (R3)

**Anhänge (aus 05_Ergebnisse_R3):** Klassen_Alpha_R3.xlsx, Bootstrap_Werte_Klassen_R3.xlsx, E1_ohne_Review_R3_Bilder.xlsx

---

Hallo Jonas,

anbei wie angekündigt die klassenweise Accuracy und Krippendorffs Alpha sowie die Übersicht der E1-Baugruppen ohne Review.

Dateien
- Klassen_Alpha_R3.xlsx: Übersicht der klassenweisen Accuracy, Konfusionsmatrizen je Quelle (KM_Mensch_…, KM_Pro_… usw.) und Krippendorffs Alpha
- Bootstrap_Werte_Klassen_R3.xlsx: die 2000 Bootstrap-Werte je Klasse (dieselben Ziehungen wie bisher). Diese Datei ersetzt die Version aus dem gestrigen ZIP: Die Spalten der Menschen sind jetzt nach Gleichung (2) berechnet, die LLM-Spalten sind unverändert.
- E1_ohne_Review_R3_Bilder.xlsx: die 56 E1-Baugruppen, die nicht im Review waren

Klassenweise Accuracy
- Variante a): nur eindeutige Baugruppen, mit 95%-KI; mehrdeutige Baugruppen als Liste darunter. Die Konfusionsmatrizen sind wie die KM_-Blätter aufgebaut, ohne Precision/Recall/F1.
- Menschen nach deiner Gleichung (2), also jede Baugruppe gleich gewichtet. Für Menschen, Gemini 2.5 Pro und die übrigen 10-run-Modelle.

Krippendorffs Alpha
- Nominal, auf den eindeutigen Baugruppen. Kodierer = Teilnehmende bzw. die 10 Läufe; klassenweises Alpha binär (Klasse vs. Rest).
- E1 sind per Definition die Baugruppen mit einstimmiger menschlicher Annotation. Das zieht das Alpha der Menschen auf den eindeutigen Baugruppen nach oben.

E1 ohne Review
- Eine Zeile je Baugruppe, Aufbau wie die Review-Tabellen ohne Review-Spalten. Review (129) und diese Liste (56) ergeben zusammen die 185 Baugruppen.
- Begründung: Da alle LLM-Läufe übereinstimmen, steht eine vollständige LLM-Begründung stellvertretend, ausgewählt wie in den Review-Tabellen (Gemini 2.5 Pro bevorzugt, P3). Die Spalte „Begründung aus“ nennt Modell, Prompt und Eingabe; alle Begründungen stehen im Blatt „LLM-Reasoning“.

Für die Grafik: Die Zahlen dort entsprechen noch R2. Mit R3 (185 BG):
- LU 24, RU 19, GR 24, MAS 16, RO 23, CU 25, NC 27, Ambiguous 27
- Ambiguous mit CU (17): CU+LU 5, CU+RO 5, CU+MAS 3, CU+RU 3, CU+MAS+NC 1
- Ambiguous ohne CU (10): GR+NC 4, RU+GR 2, RU+NC 2, MAS+NC 2

Viele Grüße
Duanni

---

## 中文翻译（仅供自己理解，不发送）

你好 Jonas，

附件是之前说好的按类别 Accuracy 和 Krippendorffs Alpha，以及没进 Review 的 E1 BG 总览。

文件
- Klassen_Alpha_R3.xlsx：按类别 Accuracy 总览、每个来源的混淆矩阵（KM_Mensch_…、KM_Pro_… 等）和 Krippendorffs Alpha
- Bootstrap_Werte_Klassen_R3.xlsx：每个类别的 2000 个 Bootstrap 值（和之前同一组抽样）。这个文件替换昨天 ZIP 里的版本：人工的列现在按公式 (2) 计算，LLM 的列没有变化。
- E1_ohne_Review_R3_Bilder.xlsx：没进 Review 的 56 个 E1 BG

按类别的 Accuracy
- 方案 a)：只算单义 BG，带 95% 置信区间；多义 BG 列在下面。混淆矩阵的结构和 KM_ 表一样，没有 Precision/Recall/F1。
- 人工按你的公式 (2)，即每个 BG 等权。对象是人工、Gemini 2.5 Pro 和其余 10-run 模型。

Krippendorffs Alpha
- Nominal，在单义 BG 上算。编码者 = 各位参与者或 10 次运行；按类别的 Alpha 为二值（该类 vs 其余）。
- E1 按定义就是人工标注一致的 BG，这会抬高人工在单义 BG 上的 Alpha。

没进 Review 的 E1
- 每个 BG 一行，结构和 Review 表一样，只是没有 Review 列。Review（129）加这张表（56）正好是 185 个 BG。
- Begründung：所有 LLM 运行都一致，所以用一条完整的 LLM 推理代表，选法和 Review 表相同（优先 Gemini 2.5 Pro、P3）。“Begründung aus”列写明模型、Prompt 和输入；所有推理都在“LLM-Reasoning”表里。

关于示意图：图里的数字还是 R2 的。按 R3（185 BG）：
- LU 24、RU 19、GR 24、MAS 16、RO 23、CU 25、NC 27、多义 27
- 含 CU 的多义（17）：CU+LU 5、CU+RO 5、CU+MAS 3、CU+RU 3、CU+MAS+NC 1
- 不含 CU 的多义（10）：GR+NC 4、RU+GR 2、RU+NC 2、MAS+NC 2

祝好
Duanni
