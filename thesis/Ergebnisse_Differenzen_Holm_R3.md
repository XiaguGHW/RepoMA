# Differenzen mit BCa, p-Werten und Holm (R3, 185 BG, Lauf 16.12.2026)

Quelle: diff_mensch_llm.py (Konsole, Screenshots). Holm je Familie = Vergleichsart × Teilmenge.
`*` = 0 nicht im 95-%-BCa-Intervall (ohne Korrektur), `H` = signifikant nach Holm. Werte in Prozentpunkten.

## LLM − Mensch je BG (Familie: 5 Tests je Teilmenge)
| Modell | alle | eindeutig | mehrdeutig |
| --- | --- | --- | --- |
| Gemini 2.5 Pro | +7.8 [+5.2; +10.9] * H (p_Holm 0.0012) | +8.3 [+5.3; +12.1] * H (0.0011) | +5.2 [+1.8; +13.9] * H (0.0016) |
| Gemini 2.5 Flash | +6.4 [+3.8; +9.2] * H (0.0012) | +6.7 [+3.7; +9.9] * H (0.0011) | +4.5 [−0.2; +13.6] (0.1520) |
| Claude Haiku 4.5 | −0.2 [−4.9; +3.9] (0.9278) | +1.8 [−3.4; +6.1] (0.5134) | −11.8 [−29.6; −2.3] * H (0.0442) |
| GPT-5.5 | +3.3 [−0.7; +7.0] (0.3340) | +5.1 [+0.8; +9.3] * (0.0769) | −7.4 [−20.7; +0.0] (0.1520) |
| DeepSeek-V4-Flash | +1.8 [−2.6; +5.6] (0.8443) | +3.0 [−1.9; +7.1] (0.4742) | −5.1 [−18.7; +0.8] (0.1520) |

ohne Korrektur 2 / 3 / 2 = 7 (wie bisher), nach Holm 2 / 2 / 2 = 6 (GPT-5.5 eindeutig entfällt).

## LLM − LLM (Familie: 10 Tests je Teilmenge)
| Paar | alle | eindeutig | mehrdeutig |
| --- | --- | --- | --- |
| Pro − Flash | +1.5 [−0.8; +3.8] (0.5812) | +1.6 [−1.1; +4.2] (0.9831) | +0.7 [−1.4; +6.0] (1.0000) |
| Pro − Haiku | +8.1 [+3.9; +12.9] * H (0.0013) | +6.5 [+2.2; +12.0] * H (0.0230) | +17.0 [+5.9; +34.5] * H (0.0323) |
| Pro − GPT | +4.5 [+1.1; +8.8] * (0.0610) | +3.2 [−0.6; +7.6] (0.6245) | +12.6 [+3.3; +27.7] * (0.1122) |
| Pro − DeepSeek | +6.0 [+2.3; +10.5] * H (0.0027) | +5.3 [+1.4; +10.3] * (0.0621) | +10.4 [+2.7; +26.3] * (0.2626), Perzentil anders |
| Flash − Haiku | +6.6 [+2.8; +11.2] * H (0.0013) | +4.9 [+1.1; +9.6] * (0.0621) | +16.3 [+3.8; +34.5] * (0.0578) |
| Flash − GPT | +3.1 [−0.4; +7.4] (0.4148) | +1.6 [−2.0; +5.9] (1.0000) | +11.9 [+1.4; +28.1] * (0.2626), Perzentil anders |
| Flash − DeepSeek | +4.5 [+1.3; +8.7] * H (0.0258) | +3.7 [+0.3; +8.2] * (0.2497) | +9.6 [+0.0; +26.0] (0.3141) |
| Haiku − GPT | −3.5 [−8.5; +0.8] (0.5347) | −3.4 [−8.6; +1.4] (0.9831) | −4.4 [−21.9; +9.3] (1.0000) |
| Haiku − DeepSeek | −2.1 [−6.2; +1.3] (0.5812) | −1.3 [−5.9; +2.5] (1.0000) | −6.7 [−22.1; +0.0] (0.5578) |
| GPT − DeepSeek | +1.5 [−2.4; +5.7] (0.5812) | +2.1 [−2.1; +6.7] (1.0000) | −2.2 [−13.6; +9.6] (1.0000) |

ohne Korrektur 5 / 4 / 5, nach Holm 4 / 1 / 1.

## Kernaussagen
- Alle BG: Pro und Flash signifikant besser als Haiku und DeepSeek (nach Holm); Pro − Flash kein Unterschied; Pro − GPT nur ohne Korrektur.
- Eindeutig / mehrdeutig: nach Holm nur Pro − Haiku signifikant.
- Pro vs. GPT: Einzelintervalle überlappen, Differenz ohne Korrektur trotzdem signifikant (Beispiel, warum Differenzintervalle nötig sind).
- Mensch: Pro (alle drei Teilmengen) und Flash (alle, eindeutig) signifikant besser; Haiku auf mehrdeutigen signifikant schlechter.

## Unkorrigierte p-Werte (p BCa; Fotos aus Differenzen_Mensch_LLM_R3.xlsx, 25.12.; Holm nachgerechnet, passt)
| Vergleich | alle | eindeutig | mehrdeutig |
| --- | ---: | ---: | ---: |
| Gemini 2.5 Pro − Mensch | 0.0002 | 0.0002 | 0.0003 |
| Gemini 2.5 Flash − Mensch | 0.0003 | 0.0002 | 0.0649 |
| Claude Haiku 4.5 − Mensch | 0.9278 | 0.5134 | 0.0111 |
| GPT-5.5 − Mensch | 0.1113 | 0.0256 | 0.0507 |
| DeepSeek-V4-Flash − Mensch | 0.4221 | 0.2371 | 0.1023 |
| Pro − Flash: LLM | 0.1937 | 0.2169 | 0.7518 |
| Pro − Haiku: LLM | 0.0001 | 0.0023 | 0.0032 |
| Pro − GPT: LLM | 0.0102 | 0.1041 | 0.0140 |
| Pro − DeepSeek: LLM | 0.0003 | 0.0069 | 0.0406 |
| Flash − Haiku: LLM | 0.0001 | 0.0069 | 0.0064 |
| Flash − GPT: LLM | 0.0830 | 0.4408 | 0.0375 |
| Flash − DeepSeek: LLM | 0.0037 | 0.0357 | 0.0628 |
| Haiku − GPT: LLM | 0.1337 | 0.1966 | 0.5012 |
| Haiku − DeepSeek: LLM | 0.2345 | 0.5075 | 0.1395 |
| GPT − DeepSeek: LLM | 0.4563 | 0.3414 | 0.8578 |
