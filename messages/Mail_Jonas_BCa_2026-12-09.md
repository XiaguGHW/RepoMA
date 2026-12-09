**Betreff:** BCa-Intervalle (R3)

Hallo Jonas,

danke dir! Für die bisherigen Werte wurde kein BCa verwendet, sondern das Perzentil-Intervall (2,5- und 97,5-%-Perzentil der 2000 Bootstrap-Werte). Da viele Werte nahe 100 % liegen und die Bootstrap-Verteilung dort schief ist, finde ich BCa hier auch passender.

Ich habe die Intervalle jetzt als BCa neu berechnet, auf Basis derselben 2000 Ziehungen. Die Beschleunigung habe ich über das Jackknife bestimmt (jeweils eine Baugruppe weggelassen). Die Punktschätzer bleiben gleich. Im Anhang die aktualisierten Tabellen; die Spalte „95%-KI“ enthält jetzt das BCa-Intervall.

In den Bootstrap-Dateien stehen unter dem Punktschätzer das BCa- und zum Vergleich das Perzentil-Intervall. Neu ist das Blatt „Jackknife“, das man für BCa-Intervalle von Differenzen braucht.

Das Paper lese ich mir gern durch und melde mich mit Kommentaren.

Viele Grüße
Duanni

---

**中文翻译**

**主题：** BCa 区间（R3）

Jonas 你好，

谢谢！之前的数值用的不是 BCa，而是 Percentile 区间（2000 个 Bootstrap 值的 2.5 % 和 97.5 % 分位数）。因为很多值接近 100 %，那里的 Bootstrap 分布是偏斜的，我也觉得这里用 BCa 更合适。

我现在用 BCa 重新算了区间，用的还是同一组 2000 次抽样。加速项用 Jackknife 求（每次去掉一个 BG）。点估计不变。附件是更新后的表格，“95%-KI”这一列现在是 BCa 区间。

Bootstrap 文件里，点估计下面是 BCa 区间，另外列出 Percentile 区间作对照。新增的 Blatt „Jackknife“ 用于计算差值的 BCa 区间。

Paper 我会认真读，有意见再跟你说。

祝好
Duanni
