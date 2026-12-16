# Wiederholläufe (10 runs), Ground Truth R3 – Allowed-Label-Set Accuracy

Quelle: Excel „Wiederholläufe“ (Screenshots 16.12.2026). Mittelwert = Accuracy je Lauf, gemittelt über 10 Läufe;
SD = Standardabweichung der Lauf-Werte (Prozentpunkte); 95%-KI = BCa. Macro-Werte nur eindeutige BG (Allowed = Strict).

## 185 BG (alle 185, eindeutig 158, mehrdeutig 27)
| Modell | Läufe | Alle MW | SD | KI | Eind. MW | SD | KI | Mehrd. MW | SD | KI | Macro-P | Macro-R | Macro-F1 |
| --- | ---: | ---: | ---: | --- | ---: | ---: | --- | ---: | ---: | --- | ---: | ---: | ---: |
| Gemini 2.5 Pro | 10 | 97.2 | 0.66 | [94.6; 98.6] | 96.8 | 0.73 | [93.7; 98.4] | 99.3 | 1.56 | [96.0; 100.0] | 96.9 | 96.7 | 96.7 |
| Gemini 2.5 Flash | 10 | 95.7 | 1.52 | [93.1; 97.5] | 95.3 | 1.77 | [92.3; 97.2] | 98.5 | 1.?? (im Screenshot verdeckt) | [92.2; 100.0] | 95.1 | 95.6 | 95.1 |
| Claude Haiku 4.5 | 10 | 89.1 | 0.47 | [84.4; 93.1] | 90.3 | 0.43 | [85.0; 94.2] | 82.2 | 1.56 | [63.8; 93.6] | 90.3 | 91.2 | 90.5 |
| GPT-5.5 | 10 | 92.6 | 0.63 | [88.5; 95.6] | 93.7 | 0.52 | [89.3; 96.7] | 86.7 | 1.91 | [70.1; 96.5] | 94.0 | 93.3 | 93.5 |
| DeepSeek-V4-Flash | 10 | 91.2 | 0.51 | [86.6; 94.5] | 91.6 | 0.60 | [86.6; 94.9] | 88.9 | 0.00 | [72.7; 97.0] | 91.6 | 91.3 | 91.1 |

## 115 BG (alle 115, eindeutig 94, mehrdeutig 21)
| Modell | Läufe | Alle MW | SD | KI | Eind. MW | SD | KI | Mehrd. MW | SD | KI | Macro-P | Macro-R | Macro-F1 |
| --- | ---: | ---: | ---: | --- | ---: | ---: | --- | ---: | ---: | --- | ---: | ---: | ---: |
| Gemini 2.5 Pro | 10 | 96.3 | 0.82 | [92.1; 98.4] | 95.6 | 1.06 | [90.7; 98.2] | 99.0 | 2.01 | [95.3; 100.0] | 96.6 | 95.8 | 96.1 |
| Gemini 2.5 Flash | 10 | 94.9 | 2.30 | [91.3; 97.2] | 94.1 | 2.71 | [89.9; 96.8] | 98.1 | 2.46 | [90.6; 100.0] | 94.6 | 95.6 | 94.7 |
| Claude Haiku 4.5 | 10 | 88.3 | 0.46 | [81.6; 93.5] | 88.8 | 0.56 | [81.5; 94.0] | 85.7 | 0.00 | [66.7; 96.2] | 88.5 | 91.3 | 89.3 |
| GPT-5.5 | 10 | 88.2 | 1.02 | [81.7; 93.0] | 89.4 | 0.87 | [82.0; 94.6] | 82.9 | 2.46 | [62.7; 95.3] | 89.5 | 89.3 | 88.9 |
| DeepSeek-V4-Flash | 10 | 87.0 | 0.86 | [80.4; 92.2] | 87.3 | 1.06 | [79.9; 92.7] | 85.7 | 0.00 | [66.7; 96.2] | 88.7 | 89.3 | 88.5 |

Hinweise
- Alle Konfigurationen mit 10 Läufen auch für 185 BG (kein Rückfall auf Einzelläufe) -> Kommentar 99 erledigt.
- Mensch je BG (BCa): alle 89.3 [86.4; 91.7], eindeutig 88.5 [85.3; 91.2], mehrdeutig 94.0 [84.5; 98.2].
- Weitere Blätter in der Datei: KM_<Modell>_185 / _115 (Konfusionsmatrizen).
