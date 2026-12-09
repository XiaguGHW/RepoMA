**Betreff:** Kommentare zum ICED-Paper (v11)

Hallo Jonas,

hier meine Kommentare zum Paper. Die ersten Punkte betreffen die Umstellung auf BCa (Werte aus den gestern geschickten Tabellen).

1. Methodik, Bootstrap-Absatz: Den Satz „The 2.5th and 97.5th percentiles of the resulting values form the interval.“ würde ich ersetzen durch:
   „The intervals are computed as bias-corrected and accelerated (BCa) intervals from the 2000 resampled values, with the acceleration estimated by the jackknife, leaving out one assembly at a time (Efron & Tibshirani, 1993).“
2. Human classification: Die Intervalle ändern sich zu 89.3% (86.4%; 91.7%), 88.5% (85.3%; 91.2%) und 94.0% (84.5%; 98.2%).
3. Figure 4 und Figure 5: Die Intervalle in den Beschriftungen sind noch die Perzentil-Werte. Die neuen Werte stehen in Wiederhollaeufe_R3.xlsx (10 Läufe), Ergebnisse_unter_R3.xlsx (Einzelläufe Bild/Text) und Differenzen_Mensch_LLM_R3.xlsx (Figure 5).
4. Die Aussagen zur Signifikanz bleiben gleich: Auch mit BCa sind dieselben sieben Differenzen signifikant. Ebenso überlappt das Intervall von Gemini 2.5 Pro weiterhin nicht mit denen von Claude Haiku 4.5 und DeepSeek V4 Flash.
5. Das Intervall für α der Reviewer ist in meinen Skripten nicht berechnet. Soll es ebenfalls als BCa angegeben werden?

Viele Grüße
Duanni

---

**中文翻译**

**主题：** 对 ICED Paper（v11）的意见

Jonas 你好，

这是我对 Paper 的意见。前几点是改用 BCa 带来的修改（数值来自昨天发的表格）。

1. 方法部分的 Bootstrap 段落：建议把 „The 2.5th and 97.5th percentiles of the resulting values form the interval.“ 这句换成：
   „The intervals are computed as bias-corrected and accelerated (BCa) intervals from the 2000 resampled values, with the acceleration estimated by the jackknife, leaving out one assembly at a time (Efron & Tibshirani, 1993).“
   （区间按 BCa 法由 2000 个重抽样值计算，加速项用 Jackknife 估计，每次去掉一个 BG。）
2. Human classification：区间改为 89.3%（86.4%; 91.7%）、88.5%（85.3%; 91.2%）和 94.0%（84.5%; 98.2%）。
3. Figure 4 和 Figure 5：图里标注的区间还是 Percentile 的值。新值在 Wiederhollaeufe_R3.xlsx（10 次运行）、Ergebnisse_unter_R3.xlsx（Bild/Text 单次运行）和 Differenzen_Mensch_LLM_R3.xlsx（Figure 5）里。
4. 关于显著性的表述不变：用 BCa 时，显著的仍是同样的七个差值。Gemini 2.5 Pro 的区间也仍然和 Claude Haiku 4.5、DeepSeek V4 Flash 不重叠。
5. 评审 α 的区间不在我的脚本里计算。这个区间是否也要改成 BCa？

祝好
Duanni
