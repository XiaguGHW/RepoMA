# 名称基线：只给德 / 英文名称 vs. 完整资料（25.12.2026）

P3（`P3_original.txt`），每个模型一次，185 个 BG，最终参考 R3，95 % BCa 区间。从 `Name_only_R3.xlsx` 的照片抄录。
“完整资料”= 表 5.2 的 P3 列（GPT-5.5 图片，DeepSeek 文本，其余 PDF）；数值与表 5.2 一致，已核对。

| Model | Names only, all | Full input, all | Difference (pp), all | p | p (Holm) |
| --- | --- | --- | --- | ---: | ---: |
| Claude Haiku 4.5 | 90.8 [86.5; 94.1] | 91.9 [87.4; 95.1] | −1.1 [−5.9; +4.3] | 0.7332 | 0.7332 |
| Claude Opus 4.8 | 80.0 [74.1; 84.9] | 97.3 [94.1; 98.9] | −17.3 [−23.8; −11.9] * | 0.0002 | 0.0009 |
| Gemini 2.5 Flash | 83.2 [77.8; 87.6] | 95.1 [91.4; 97.8] | −11.9 [−17.3; −7.0] * | 0.0001 | 0.0009 |
| Gemini 2.5 Pro | 94.1 [89.7; 96.8] | 96.8 [93.5; 98.9] | −2.7 [−6.5; +0.5] | 0.1469 | 0.2939 |
| GPT-5.5 | 85.9 [81.1; 90.3] | 93.0 [88.6; 96.2] | −7.0 [−11.9; −2.7] * | 0.0004 | 0.0017 |
| DeepSeek-V4-Flash | 84.3 [78.9; 88.6] | 90.8 [85.9; 94.1] | −6.5 [−11.9; −2.2] * | 0.0025 | 0.0074 |
| Mean | 86.4 | 94.2 | −7.7 | | |

| Model | Names only, unambiguous (158) | Full | Diff. | Names only, ambiguous (27) | Full | Diff. |
| --- | --- | --- | --- | --- | --- | --- |
| Claude Haiku 4.5 | 90.5 [85.4; 94.0] | 91.8 [86.8; 95.5] | −1.3 [−7.0; +4.4] | 92.6 [76.0; 100] | 92.6 [72.0; 100] | 0.0 [−14.3; +15.4] |
| Claude Opus 4.8 | 78.5 [71.6; 84.1] | 98.1 [94.7; 99.4] | −19.6 [−26.7; −13.8] | 88.9 [68.4; 96.7] | 92.6 [76.0; 100] | −3.7 [−17.9; +8.0] |
| Gemini 2.5 Flash | 82.3 [76.4; 87.2] | 94.3 [90.0; 97.3] | −12.0 [−18.0; −6.8] | 88.9 [72.7; 97.0] | 100 | −11.1 [−27.3; −3.0] |
| Gemini 2.5 Pro | 93.7 [88.8; 96.8] | 96.8 [93.0; 98.8] | −3.2 [−7.5; 0.0] | 96.3 [80.1; 100] | 96.3 [82.3; 100] | 0.0 [−10.5; +10.3] |
| GPT-5.5 | 84.8 [79.0; 89.5] | 93.7 [89.1; 96.8] | −8.9 [−14.7; −4.3] | 92.6 [76.0; 100] | 88.9 [71.0; 97.0] | +3.7 [0.0; +20.5] |
| DeepSeek-V4-Flash | 83.5 [77.4; 88.6] | 91.1 [86.0; 94.8] | −7.6 [−14.1; −2.5] | 88.9 [72.7; 97.0] | 88.9 [72.7; 97.0] | 0.0 |

Holm 只对“全部”六个比较校正。

## 解读要点

- 名称本身信息量很大（80.0–94.1 %，随机 16.4 %）。完整资料平均多 7.7 个百分点；六个模型中四个校正后显著，Gemini 2.5 Pro 和 Claude Haiku 4.5 不显著。
- 不能推出“资料没用”，也不能推出“名称就够”：数据集中很多名称直接含类别词（Roboter、Greifer、Dreheinheit、Portal、Hubeinheit）。需按“名称是否含类别词”分开评估。
- 须同步检查的正文：2.2、3.2（“designation alone is insufficient for reliably determining …”）、4.4（初始标签多与名称一致）、第 6 章局限。
- 理由会编造（见 HANDOFF），讨论中一起写。
- 名称和类别几乎一一对应（25.12.，R3，仓库中能对上名称的 179 个 BG）：每个德文名称取一个最合适的类别，最多可对上 170 个（95 %，上限值，由参考标签事后选出）。例外集中在 Portal、Hubeinheit、Dreheinheit、Rotationseinheit、Wendevorrichtung、Sensor、Handling。因此本数据集难以显示资料的作用；写入局限（6.x）。
- 分组改为“同名 BG 是否有共同类别”，由 `evaluate_name_only.py` 新版输出（待运行）。

## Auswertung nach Art der Benennung (25.12., aus dem Blatt „Je BG“, 6 Modelle je BG)

Kontrolle: 45 BG mit mindestens einem Fehler bei „nur Benennung“, zusammen 151 Fehler = 1.110 − 959, stimmt mit der Gesamttabelle überein.

| Benennung | BG | Names only | Full input |
| --- | ---: | ---: | ---: |
| nennt eine zutreffende Klasse / Funktion | 154 | 97.7 % (903/924) | 97.4 % (900/924) |
| unspezifisch (Achssystem / axis system 9, Handhabung 5, Handlingseinheit 5, Handling 2, Handhabungsgerät 2) | 23 | 40.6 % (56/138) | 85.5 % (118/138) |
| irreführend: nennt eine nicht zulässige Klasse | 8 | 0.0 % (0/48) | 56.3 % (27/48) |

Irreführend (0 von 6 → mit Unterlagen): 0804GY2577 Wendevorrichtung 6, 0804JL5526 Sensor 6, 0804LK3617 Dreheinheit 4, 0804MB2849 Hubeinheit 4, 0804EB6690 Rotationseinheit 3, 0804306221 Portal 2, 0804EN7325 Portal 1, 0804LR0554 Hubeinheit 1.
Sieben davon sind Combined unit, Sensor ist Linear unit.

Einschränkung: Einteilung nach Sichtung der Ergebnisse (explorativ); „irreführend“ ist über die Referenz definiert; zwei Gruppen sind klein. Die ältere Gruppierung (gleiche Benennung mit / ohne gemeinsame Klasse: 115 / 60 / 10 BG) zeigt den Unterschied kaum (+6,7 / +6,4 / +28,3) und wird nicht verwendet.
