# Nachricht an Jonas: geplante Struktur Kapitel 5

Betreff: Geplante Umstellung von Kapitel 5

Hallo Jonas,

bei der Überarbeitung von Kapitel 5 würde ich die Struktur gern an das ICED-Paper anlehnen und vorab kurz mit dir abstimmen:

- Alle Ergebnisse beziehen sich auf die 185 BG. Die Aufteilung in 115 und 70 entfällt, da inzwischen alle Konfigurationen auf allen 185 BG gelaufen sind.
- Statt einer schrittweisen Auswahl vergleiche ich die Konfigurationen in parallelen Abschnitten: Prompts P1–P4, Eingabeformate PDF/Bild/Text, Stabilität über die 10 Läufe, Vergleich mit den menschlichen Annotationen und Fehleranalyse.
- Je Modell wurde eine Konfiguration zehnmal ausgeführt: P3, das dieselben Codebook-Regeln wie für die Teilnehmenden enthält, mit dem Eingabeformat, das das Modell nativ verarbeitet. Das beschreibe ich im Versuchsaufbau.
- Die Intervalle sind BCa. Unterschiede zwischen den Modellen und gegenüber den Menschen prüfe ich mit BCa-Differenzintervallen auf denselben Ziehungen, mit Holm-Korrektur.
- Die 14 BG, mit denen das Ausgabeformat getestet und die Formulierung der Prompts angepasst wurde, bleiben ausgeschlossen, da die Prompts auf sie abgestimmt sind.

Wenn du damit einverstanden bist, setze ich es so um. Falls du etwas anders sehen würdest, gib mir gern Bescheid.

Viele Grüße
Duanni

---

## 中文

Jonas 你好，

修改第 5 章时，我想参照 ICED 论文调整结构，先和你简单确认一下：

- 所有结果都基于 185 个 BG。不再分 115 和 70，因为现在所有配置都已经在全部 185 个 BG 上跑过了。
- 不再按“逐步选择”的顺序写，而是分节平行比较各配置：P1–P4 prompt、PDF/图片/文本输入、10 次运行的稳定性、和人工标注的比较，以及错误分析。
- 每个模型有一个配置跑了 10 次：P3（和参与者拿到的 Codebook 规则相同），用模型原生支持的输入格式。这一点在实验设计里说明。
- 区间用 BCa。模型之间以及模型和人工之间的差异，用同一组抽样上的 BCa 差值区间检验，并做 Holm 校正。
- 用来测试输出格式、调整 prompt 措辞的 14 个 BG 仍然排除在外，因为 prompt 是针对它们调过的。

如果你同意，我就按这个改。如果你有不同看法，请告诉我。

祝好
Duanni
