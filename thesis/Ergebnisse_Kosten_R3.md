# Kosten je Baugruppe (5.8) – summarize_costs.py, Stand 18.12.2026

Quelle: Token_Usage_JSON der Läufe (03_Wiederholung_10runs; Opus: 02_Input_P3\70BG\Claude_Opus, PDF).
Preise (USD je 1 Mio. Token) = öffentliche Listenpreise der genutzten Plattformen (Vertex AI für Claude/Gemini, Azure AI Foundry für GPT-5.5 und DeepSeek), Stand 18.12.2026 geprüft: Haiku 1/5, Opus 5/25, Flash 0,30/2,50, Pro 1,25/10 (>200k: 2,5/15), GPT-5.5 5/30, DeepSeek-V4-Flash 0,19/0,51 (Cache 0,028); Cache-Lesen sonst 0,1 × Input. DeepSeek-Cache seit 18.12. korrigiert (vorher 0,1 × Input) – Einfluss vernachlässigbar.

## Hauptergebnis: 70 BG (alle Modelle auf derselben Menge; `--nur70`)
| Konfiguration | Anfragen | Input-Token (Mittel) | Output-Token (Mittel, inkl. Reasoning) | USD je BG | USD für 185 BG (hochgerechnet) |
|---|---|---|---|---|---|
| DeepSeek-V4-Flash (Text) | 700 | 22 201 | 146 | 0,0038 | 0,70 |
| Gemini 2.5 Flash (PDF) | 700 | 8 557 | 1 677 | 0,0068 | 1,26 |
| Gemini 2.5 Pro (PDF) | 700 | 8 700 | 2 027 | 0,0311 | 5,75 |
| Claude Haiku 4.5 (PDF) | 700 | 50 933 | 363 | 0,0527 | 9,75 |
| GPT-5.5 (Bild) | 700 | 17 747 | 301 | 0,0892 | 16,50 |
| Claude Opus 4.8 (PDF) | 70 (Einzellauf) | 54 792 | 387 | 0,2825 | 52,26 |

## Vergleich 115 BG / 70 BG (alle 185 BG, ohne `--nur70`)
| Konfiguration | Anfragen | USD je BG (185) | 115 BG | 70 BG |
|---|---|---|---|---|
| DeepSeek | 1850 | 0,0042 | 0,0045 | 0,0038 |
| Gemini Flash | 1850 | 0,0069 | 0,0070 | 0,0068 |
| Gemini Pro | 1850 | 0,0322 | 0,0328 | 0,0311 |
| GPT-5.5 | 1850 | 0,0924 | 0,0943 | 0,0892 |
| Claude Haiku | 780 | – | (nur 8 BG lesbar) | 0,0527 |
| Claude Opus | 70 | – | – | 0,2825 |

Auf den 115 BG lagen die Kosten der vier anderen Modelle 3–18 % höher als auf den 70 BG; die Reihenfolge ist gleich.

## Befunde zur Datenlage
- Läufe vom September (115 BG, Haiku und Opus, alle Eingabeformen): Token_Usage_JSON fast immer leer (`{}`), nur 0–8 Zeilen lesbar → Claude-Kosten nur aus den 70 BG.
- `03_Wiederholung_10runs\...\_backup_vor_merge` enthält alte Kopien vor dem Nachlauf (gleiche Dateinamen) → im Skript ausgeschlossen.
- 14 Vorversuchs-BG ausgeschlossen; je Datei jede BG nur einmal.
- Gemini-Pro-10-Läufe auf 115 BG heißen `prompt_development_P5_gemini-2.5-pro_caching_2026-09-11_*` (Name P5) → bestätigt (18.12.): P3-Prompt, damals andere Nummerierung.
- Zeit aus Startzeiten aufeinanderfolgender Läufe (Pro 10,9 s, GPT 7,8 s …) enthält Pausen → nicht verwenden; Zeiten aus experiment_run_timestamps.md.
