# Mail an Jonas – Rückfrage Mensch vs. Mensch je BG (02.12.2026)

**Betreff:** AW: Rückfrage Mensch vs. Mensch je BG

---

Hallo Jonas,

ja, genau: „Mensch je BG“ entspricht deiner Gleichung (2), jede Baugruppe zählt gleich. „Mensch“ fasst alle Urteile zusammen (korrekte Urteile / alle Urteile).

Beim Lesen ist mir noch ein Satz im Absatz vor Gleichung (2) aufgefallen:

„Equation (1) sums the true positive predictions over all judgments, which would weight assemblies with more judgments more heavily.“

Nach meinem Verständnis könnte man ihn etwas präziser so formulieren:

„Pooling all judgments into one accuracy, i.e. dividing the number of correct judgments by the total number of judgments, would weight assemblies with more judgments more heavily.“

Mein Gedanke dabei: Gleichung (1) hat |G| im Nenner. Ein kleines Beispiel: Baugruppe A mit 10 Urteilen, alle korrekt; Baugruppe B mit 2 Urteilen, beide falsch.
- Gleichung (1) direkt auf die Urteile: (10 + 0) / 2 = 500 %
- gepoolt („Mensch“): (10 + 0) / (10 + 2) = 83 %
- Gleichung (2) („Mensch je BG“): (10/10 + 0/2) / 2 = 50 %

Was meinst du, passt das so?

Viele Grüße
Duanni

---

## 中文翻译（仅供自己理解，不发送）

你好 Jonas，

对，正是这样：“Mensch je BG”对应你的公式 (2)，每个 BG 权重相同。“Mensch”把所有判断合在一起算（正确判断数 / 全部判断数）。

读的时候我还注意到公式 (2) 前面那段里的一句话：

“Equation (1) sums the true positive predictions over all judgments, which would weight assemblies with more judgments more heavily.”
（公式 (1) 会把所有判断中的真阳性预测加总，这会让判断较多的 BG 权重更大。）

按我的理解，这句或许可以表达得更精确一些：

“Pooling all judgments into one accuracy, i.e. dividing the number of correct judgments by the total number of judgments, would weight assemblies with more judgments more heavily.”
（把所有判断合并成一个 Accuracy，即用正确判断数除以判断总数，会让判断较多的 BG 权重更大。）

我的想法是：公式 (1) 的分母是 |G|。举个小例子：BG A 有 10 个判断，全对；BG B 有 2 个判断，都错。
- 公式 (1) 直接用在这些判断上：(10 + 0) / 2 = 500 %
- 合并计算（“Mensch”）：(10 + 0) / (10 + 2) = 83 %
- 公式 (2)（“Mensch je BG”）：(10/10 + 0/2) / 2 = 50 %

你觉得这样可以吗？

祝好
Duanni
