# Ergebnisse unter R3 für 185 BG – alle Konfigurationen (Excel „Ergebnisse unter R3“, Screenshots 17.12.2026)

Allowed-Label-Set Accuracy in %, 95-%-BCa-Intervall in Klammern. n: gesamt 185, eindeutig 158, mehrdeutig 27.
P1–P4: Einzellauf je Prompt; pdf / Bild / text: Einzellauf mit P3.
eindeutig / mehrdeutig / Gesamt: Hauptkonfiguration mit 10 Läufen; Claude Opus 4.8 nur Einzellauf P3 + PDF (aus Kostengründen auf 185 BG nur ein vollständiger Durchlauf; bestätigt 17.12.).
Prompt-Vergleich jeweils mit dem nativen Eingabeformat (GPT-5.5: Bild, DeepSeek: Text, übrige: PDF; bestätigt 17.12.).

## Accuracy
| Modell | P1 | P2 | P3 | P4 | pdf | Bild | text | eindeutig | mehrdeutig | Gesamt |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Gemini 2.5 Pro | 91.9 [87.3; 95.1] | 91.4 [86.5; 95.1] | 96.8 [93.5; 98.9] | 97.8 [94.6; 99.5] | 96.8 [93.5; 98.9] | 87.6 [82.2; 91.5] | 97.3 [94.6; 98.9] | 96.8 [93.7; 98.4] | 99.3 [96.0; 100.0] | 97.2 [94.6; 98.6] |
| Gemini 2.5 Flash | 90.8 [85.9; 94.1] | 90.8 [85.9; 94.6] | 95.1 [91.4; 97.8] | 95.1 [91.4; 97.4] | 95.1 [91.4; 97.8] | 84.3 [78.9; 89.2] | 96.8 [93.5; 98.9] | 95.3 [92.3; 97.2] | 98.5 [92.2; 100.0] | 95.7 [93.1; 97.5] |
| Claude Haiku 4.5 | 80.0 [73.5; 85.4] | 83.8 [77.8; 88.6] | 91.9 [87.4; 95.1] | 92.4 [88.1; 95.7] | 91.9 [87.4; 95.1] | 84.3 [78.9; 88.6] | 91.4 [86.5; 94.6] | 90.3 [85.0; 94.2] | 82.2 [63.8; 93.6] | 89.1 [84.4; 93.1] |
| Claude Opus 4.8 | 94.6 [90.8; 97.3] | 92.4 [88.1; 95.7] | 97.3 [94.1; 98.9] | 96.2 [92.4; 98.4] | 97.3 [94.1; 98.9] | 88.6 [83.5; 92.4] | 92.4 [87.6; 95.7] | 98.1 [94.7; 99.4] | 92.6 [76.0; 100.0] | 97.3 [94.1; 98.9] |
| GPT-5.5 | 93.0 [89.2; 96.2] | 92.4 [88.1; 95.7] | 93.0 [88.6; 96.2] | 91.9 [87.6; 95.1] | – | 93.0 [88.6; 96.2] | 96.8 [93.0; 98.4] | 93.7 [89.3; 96.7] | 86.7 [70.1; 96.5] | 92.6 [88.5; 95.6] |
| DeepSeek-V4-Flash | 91.9 [87.6; 95.1] | 93.0 [88.6; 96.2] | 90.8 [85.9; 94.1] | 90.3 [85.4; 94.1] | – | – | 90.8 [85.9; 94.1] | 91.6 [86.6; 94.9] | 88.9 [72.7; 97.0] | 91.2 [86.6; 94.5] |

## Macro-Precision / Macro-Recall / Macro-F1 (nur eindeutige BG)
| Modell | P1 | P2 | P3 | P4 | pdf | Bild | text | eindeutig |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Gemini 2.5 Pro | 92.4 / 92.8 / 92.3 | 91.6 / 91.8 / 90.5 | 96.5 / 96.8 / 96.5 | 98.1 / 98.1 / 98.0 | 96.5 / 96.8 / 96.5 | 88.2 / 87.5 / 87.6 | 97.2 / 97.7 / 97.2 | 96.9 / 96.7 / 96.7 |
| Gemini 2.5 Flash | 89.8 / 89.9 / 89.3 | 90.7 / 90.9 / 90.2 | 94.2 / 94.7 / 94.1 | 94.1 / 94.1 / 94.0 | 94.2 / 94.7 / 94.1 | 83.7 / 83.8 / 83.6 | 95.9 / 96.6 / 96.0 | 95.1 / 95.6 / 95.1 |
| Claude Haiku 4.5 | 81.6 / 79.6 / 77.2 | 85.8 / 84.2 / 82.9 | 91.7 / 92.5 / 91.8 | 93.3 / 94.1 / 93.4 | 91.7 / 92.5 / 91.8 | 83.2 / 84.1 / 83.4 | 91.5 / 91.3 / 91.2 | 90.3 / 91.2 / 90.5 |
| Claude Opus 4.8 | 95.9 / 95.6 / 95.6 | 93.6 / 93.7 / 93.4 | 98.4 / 97.8 / 98.0 | 96.2 / 96.3 / 96.2 | 98.4 / 97.8 / 98.0 | 91.4 / 88.4 / 89.3 | 93.8 / 92.1 / 92.6 | 98.4 / 97.8 / 98.0 |
| GPT-5.5 | 93.5 / 94.2 / 93.5 | 93.4 / 93.3 / 92.8 | 94.1 / 93.3 / 93.5 | 92.7 / 92.7 / 92.5 | – | 94.1 / 93.3 / 93.5 | 97.6 / 97.7 / 97.5 | 94.0 / 93.3 / 93.5 |
| DeepSeek-V4-Flash | 91.8 / 92.2 / 91.9 | 93.2 / 94.1 / 93.2 | 91.2 / 90.8 / 90.7 | 91.3 / 90.5 / 90.3 | – | – | 91.2 / 90.8 / 90.7 | 91.6 / 91.3 / 91.1 |

## 115 BG (Accuracy, nur zur Information; Rest der Tabelle im Screenshot abgeschnitten)
| Modell | P1 | P2 | P3 | P4 | pdf | Bild | text | eindeutig | mehrdeutig | Gesamt |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Gemini 2.5 Pro | 87.8 | 87.0 | 95.7 | 96.5 | 95.7 | 81.7 | 95.7 | 95.6 | 99.0 | 96.3 |
| Gemini 2.5 Flash | 88.7 | 88.7 | 93.0 | 92.2 | 93.0 | 77.4 | 96.5 | 94.1 | 98.1 | 94.9 |
| Claude Haiku 4.5 | 83.5 | 83.5 | 90.4 | 88.7 | 90.4 | 77.4 | 89.6 | 88.8 | 85.7 | 88.3 |
| Claude Opus 4.8 | 93.9 | 91.3 | 97.4 | 93.9 | 97.4 | 84.3 | 91.3 | 98.9 | 90.5 | 97.4 |
| GPT-5.5 | 88.7 | 87.8 | 88.7 | 87.0 | – | 88.7 | 95.7 | 89.4 | 82.9 | 88.2 |

## Einzelnachweis 0804EN7325 (Detail_BG_R3.xlsx, 10 Läufe, Referenz R3: Kombinierte Einheit, eindeutig/E2)
| Modell | korrekt / 10 | Vorhersagen |
| --- | --- | --- |
| Gemini 2.5 Pro | 2 | 8 × Gantry, 2 × Kombinierte Einheit (Lauf 4, 6) |
| Gemini 2.5 Flash | 3 | 7 × Gantry, 3 × Kombinierte Einheit (Lauf 1, 3, 5) |
| Claude Haiku 4.5 | 0 | 10 × Gantry |
| GPT-5.5 | 0 | 10 × Gantry |
| DeepSeek-V4-Flash | 0 | 10 × Gantry |
Summe: 45 von 50 Läufen Gantry, 5 × Kombinierte Einheit (alt, vier Konfigurationen: 38 von 40).

## Fehler im Eingabevergleich (Einzelläufe P3, 185 BG; aus Accuracy × 185)
| Modell | pdf | Bild | text |
| --- | ---: | ---: | ---: |
| Gemini 2.5 Pro | 6 | 23 | 5 |
| Gemini 2.5 Flash | 9 | 29 | 6 |
| Claude Haiku 4.5 | 15 | 29 | 16 |
| Claude Opus 4.8 | 5 | 21 | 14 |
| GPT-5.5 | – | 13 | 6 |
| DeepSeek-V4-Flash | – | – | 17 |
Summe 214 Fehler, davon 115 mit Bildeingabe.

## Einzelnachweis 0804GE7738 (Detail_BG_R3.xlsx, 10 Läufe, Referenz R3: mehrdeutig {Rotationseinheit, Kombinierte Einheit})
| Modell | korrekt / 10 | Vorhersagen |
| --- | --- | --- |
| Gemini 2.5 Pro | 10 | 6 × Rotationseinheit, 4 × Kombinierte Einheit |
| Gemini 2.5 Flash | 10 | 10 × Kombinierte Einheit |
| Claude Haiku 4.5 | 10 | 10 × Rotationseinheit |
| GPT-5.5 | 10 | 10 × Rotationseinheit |
| DeepSeek-V4-Flash | 10 | 10 × Rotationseinheit |
In den 10-Lauf-Konfigurationen kein Fehler mehr. Alter Text in 5.7 bezog sich auf Bildeingabe (Einzellauf) (siehe unten).

### 0804GE7738 mit Bildeingabe (P3, Einzellauf, 02_Input_P3/115BG)
| Modell | Vorhersage | korrekt (R3) |
| --- | --- | --- |
| Gemini 2.5 Pro | Lineareinheit | nein |
| Gemini 2.5 Flash | Lineareinheit | nein |
| Claude Haiku 4.5 | Lineareinheit | nein |
| Claude Opus 4.8 | Lineareinheit | nein |
| GPT-5.5 | Rotationseinheit | ja |

Begründungen (Kurzfassung):
- Die vier falschen Läufe beschreiben nur den geführten Pneumatikzylinder (Hub entlang einer Achse) und zählen R=0, T=1 → Lineareinheit.
- Claude Opus 4.8 (bestätigt durch alten 5.7-Text) nennt ausdrücklich, dass die Benennung „Rotationseinheit“ der technischen Dokumentation widerspreche, und entscheidet sich trotzdem für Lineareinheit.
- GPT-5.5 stützt sich auf die Benennung „rotation unit“/„Rotationseinheit“ und wertet den Zylinder als Antriebs-/Hilfskomponente → R=1, T=0.

Folgerung für 5.7: Das Beispiel bleibt gültig, aber nur für die Bildeingabe (4 von 5 Modellen falsch). Mit PDF-/Text-Eingabe in den 10-Lauf-Konfigurationen 50 von 50 korrekt.
