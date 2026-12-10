**Betreff:** Kommentare zum ICED-Paper (v11)

Hallo Jonas,

ich habe das Paper gelesen, es liest sich sehr gut. Die Zahlen habe ich mit unseren Ergebnissen abgeglichen; bis auf die Intervalle (Umstellung auf BCa) stimmen sie überein. Hier meine Kommentare:

1. Evaluation Metrics, Bootstrap-Absatz: Den Satz „The 2.5th and 97.5th percentiles of the resulting values form the interval.“ würde ich ersetzen durch:
   „The intervals are computed as bias-corrected and accelerated (BCa) intervals from the 2000 resampled values, with the acceleration estimated by the jackknife, leaving out one assembly at a time (Efron & Tibshirani, 1993).“
2. Im selben Absatz steht „185 assemblies are drawn with replacement“. Gezogen wurde getrennt nach Haupt- und Ergänzungsdatensatz (115 + 70 Baugruppen). Ich weiß nicht, ob das im Paper erwähnt werden soll.
3. Human classification: Die Intervalle ändern sich zu 89.3% (86.4%; 91.7%), 88.5% (85.3%; 91.2%) und 94.0% (84.5%; 98.2%).
4. Figure 4 und Figure 5: Die Intervalle in den Beschriftungen sind noch die Perzentil-Werte. Die neuen Werte stehen in Wiederhollaeufe_R3.xlsx (10 Läufe), Ergebnisse_unter_R3.xlsx (Einzelläufe Bild/Text) und Differenzen_Mensch_LLM_R3.xlsx (Figure 5). Die Aussagen zur Signifikanz bleiben gleich: Auch mit BCa sind dieselben sieben Differenzen signifikant, und das Intervall von Gemini 2.5 Pro überlappt weiterhin nicht mit denen von Claude Haiku 4.5 und DeepSeek V4 Flash.
5. LLM classification: „pure text input leads to the highest accuracies in a single run“ – für Claude Haiku 4.5 liegt Text (91.4%) knapp unter PDF (91.9%).
6. Das Intervall für α der Reviewer ist in meinen Skripten nicht berechnet. Soll es ebenfalls als BCa angegeben werden?

Viele Grüße
Duanni

---

**中文翻译**

**主题：** 对 ICED Paper（v11）的意见

Jonas 你好，

Paper 我读完了，写得很好。数字我和我们的结果核对过，除了区间（改用 BCa）以外都一致。以下是我的意见：

1. Evaluation Metrics 的 Bootstrap 段落：建议把 „The 2.5th and 97.5th percentiles of the resulting values form the interval.“ 这句换成：
   „The intervals are computed as bias-corrected and accelerated (BCa) intervals from the 2000 resampled values, with the acceleration estimated by the jackknife, leaving out one assembly at a time (Efron & Tibshirani, 1993).“
   （区间按 BCa 法由 2000 个重抽样值计算，加速项用 Jackknife 估计，每次去掉一个 BG。）
2. 同一段写的是 „185 assemblies are drawn with replacement“。实际是按主数据集和补充数据集分开抽的（115 + 70 个 BG）。我不确定 Paper 里是否要提到这一点。
3. Human classification：区间改为 89.3%（86.4%; 91.7%）、88.5%（85.3%; 91.2%）和 94.0%（84.5%; 98.2%）。
4. Figure 4 和 Figure 5：图里标注的区间还是 Percentile 的值。新值在 Wiederhollaeufe_R3.xlsx（10 次运行）、Ergebnisse_unter_R3.xlsx（Bild/Text 单次运行）和 Differenzen_Mensch_LLM_R3.xlsx（Figure 5）里。关于显著性的表述不变：用 BCa 时，显著的仍是同样的七个差值；Gemini 2.5 Pro 的区间也仍然和 Claude Haiku 4.5、DeepSeek V4 Flash 不重叠。
5. LLM classification：„pure text input leads to the highest accuracies in a single run“——Claude Haiku 4.5 的 Text（91.4%）略低于 PDF（91.9%）。
6. 评审 α 的区间不在我的脚本里计算。这个区间是否也要改成 BCa？

祝好
Duanni
