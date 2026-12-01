# Mail an Jonas – Ergebnisse mit R3 (01.12.2026)

**Betreff:** Ergebnisse mit R3: Accuracy, Bootstrap, klassenweise Accuracy und Krippendorffs Alpha

**Anhänge (aus 05_Ergebnisse_R3):** Wiederhollaeufe_R3.xlsx, Ergebnisse_unter_R3.xlsx, Input_P3_Teilmengen_R3.xlsx, Prompt_P3_Teilmengen_R3.xlsx, Mensch_Accuracy_R3.xlsx, Klassen_Alpha_R3.xlsx, Bootstrap_Ziehungen_R3.xlsx, Bootstrap_Werte_Wiederhollaeufe_R3.xlsx, Bootstrap_Werte_Ergebnisse_R3.xlsx, Bootstrap_Werte_Mensch_R3.xlsx, Bootstrap_Werte_Klassen_R3.xlsx

---

Hallo Jonas,

anbei die Ergebnisse mit der finalen Referenz R3.

Accuracy und Bootstrap:
- Wiederhollaeufe_R3.xlsx: 10 runs je Modell, 185 und 115 BG, alle / eindeutig / mehrdeutig
- Ergebnisse_unter_R3.xlsx: Übersicht P1–P4, pdf/Bild/text, eindeutig/mehrdeutig/Gesamt
- Input_P3_Teilmengen_R3.xlsx und Prompt_P3_Teilmengen_R3.xlsx: Einzelläufe nach E1/E2/M
- Mensch_Accuracy_R3.xlsx: menschliche Annotation, ebenfalls mit Bootstrap

Alle Intervalle beruhen auf denselben 2000 Ziehungen (Bootstrap_Ziehungen_R3.xlsx): Ziehung b enthält in jeder Rechnung dieselben Baugruppen. Die 2000 Accuracy-Werte stehen in den Dateien Bootstrap_Werte_…_R3.xlsx (ab Zeile 8, eine Zeile je Ziehung; oben Punktschätzer und 95%-KI). Für Differenzen, z. B. Mensch − LLM, kann man zwei Spalten zeilenweise subtrahieren und daraus das Intervall bilden.

Klassenweise Accuracy und Krippendorffs Alpha (Klassen_Alpha_R3.xlsx):
- Klassenweise Accuracy nach Variante a) nur für eindeutige Baugruppen, mit Bootstrap; die mehrdeutigen Baugruppen als Liste darunter wie in deiner Schemaabbildung. Für Menschen und Gemini 2.5 Pro, zusätzlich für die anderen 10-run-Modelle.
- Krippendorffs Alpha (nominal) auf den eindeutigen Baugruppen für Menschen und alle Modelle mit 10 runs. Kodierer sind die Teilnehmenden bzw. die 10 Läufe. Das klassenweise Alpha ist je Klasse binär berechnet (Klasse vs. Rest).

Ein Hinweis zur menschlichen Annotation: E1 sind per Definition die Baugruppen mit einstimmiger menschlicher Annotation. Die Accuracy der Menschen auf E1 ist daher 100 %, und auch Alpha auf den eindeutigen Baugruppen wird dadurch nach oben gezogen. Für den Vergleich Mensch vs. LLM sind E2 und M aussagekräftiger.

Precision, Recall und F1 stehen noch in einigen Tabellen, können aber vorerst ignoriert werden.

Viele Grüße
Duanni
