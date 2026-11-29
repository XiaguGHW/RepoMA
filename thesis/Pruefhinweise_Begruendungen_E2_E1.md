# Prüfhinweise zu den Begründungen im Review-Template E2/E1

Grundlage: `Review_E2_E1_Template.xlsx` (101 BG, 251 Zeilen). Gelesen wurden nur die sichtbaren Spalten Nr., SAP, Label und Begründung. Abgeglichen wird gegen das Codebook V2 (Abschnitt 3 Zählregeln, Abschnitt 4 Entscheidungsablauf, Abschnitt 6 Grenzfälle).

Die Hinweise betreffen nur die Logik der jeweiligen LLM-Begründung. Sie sind **kein Urteil** darüber, ob das Label passed oder failed ist; das entscheidet das Review anhand der Dokumente. Zeilen ohne Begründung (nur menschlich vergeben, Label-Konfiguration) sind nicht enthalten.

Klassenkürzel: LE, RE, GR, MA, RO, KE, SO (siehe `tools/notiz_klassenkuerzel.md`).

中文说明：只读了可见列（Nr.、SAP、Label、Begründung），对照 Codebook V2 第 3 节计数规则、第 4 节决策流程、第 6 节边界情况。这些提示只针对 LLM 推理的逻辑，**不是** passed/failed 判断；没有推理的行（仅人工标注、Label-Konfiguration）不在其中。

## 1 Begründung widerspricht sich selbst（推理自相矛盾）

Die eigene Zählung oder Beschreibung führt nach Codebook zu einer anderen Klasse als der genannten.

自己的计数或描述按 Codebook 推出的是另一个类别。

| Zeile | Nr. | SAP | Label | Hinweis | 中文 |
|---|---|---|---|---|---|
| 190 | 75 | 0804GT5112 | LE | Zählt selbst R=0, T=2 (nach S2 Fall B, also MA/KE), schließt aber auf LE; Orthogonalität wird verwechselt. | 自己数出 R=0、T=2（按 S2 属 Fall B，即 MA/KE），却得出 LE；还把正交关系弄混了。 |
| 227 | 89 | 1800257202 | MA | Stellt selbst R=0, T=0 und „keine Antriebe“ fest, schließt trotzdem auf MA. Nach 6.8 wäre das SO. | 自己写了 R=0、T=0、“没有驱动”，仍判 MA。按 6.8 应为 SO。 |
| 180 | 70 | 0804JT7787 | MA | Beschreibt ein statisches Gestell ohne Achsen und nennt es trotzdem Gantry. Nach 6.8 SO. | 描述的是没有轴的静态机架，却叫它 Gantry。按 6.8 为 SO。 |
| 209 | 82 | 0804KC4801 | KE | Stellt fest: passiv, keine Aktoren, Hauptfunktion keine Handhabung (S1). Wählt dann KE „als Trägerstruktur“; das gibt das Codebook nicht her. | 自己说：被动、无执行器、主功能不是搬运（S1）。然后又“作为承载结构”选 KE，Codebook 不支持。 |
| 172 | 66 | 0804KU2401 | SO | Nennt einen doppeltwirkenden Pneumatikzylinder, behauptet dann „keine eigenständige Aktorik“; ein ausdrücklicher Schluss auf eine Klasse fehlt. | 提到双作用气缸，随后又说“没有独立执行器”；没有明确得出类别。 |
| 171 | 66 | 0804KU2401 | KE | R=0, T≥1 ergäbe LE; außerdem wird eine andere BG-Nummer (0804.GN5.690) genannt. | R=0、T≥1 应为 LE；另外写的是另一个 BG 号（0804.GN5.690）。 |
| 234 | 92 | 0804LL3638 | LE | Listet ein Portalgestell und drei Servoregler, zählt aber nur T=1. Es wird nicht erklärt, welche Achsen die Regler antreiben. | 列出门架和三个伺服控制器，却只数 T=1；没说明这些控制器驱动哪些轴。 |
| 251 | 99 | 0804JR9924 | KE | Zählt R=2, T=0 (nach Tabelle RO) und schließt auf KE; die Achsen sind laut anderen Zeilen manuelle Einstellachsen. | 数出 R=2、T=0（按表为 RO）却判 KE；其他行说这些是手动调节轴。 |

## 2 R/T-Zählung passt nicht zur Matrix（R/T 计数与矩阵不符）

Die Zählung selbst wird nicht in Frage gestellt, aber der Schritt von R/T zur Klasse folgt nicht der Tabelle in S2.

计数本身不质疑，但从 R/T 到类别这一步不符合 S2 表格。

| Zeile | Nr. | SAP | Label | Hinweis | 中文 |
|---|---|---|---|---|---|
| 61 | 20 | 0804KZ9488 | RO | T≥1 und R≥2 ergibt nach Tabelle KE, nicht RO. | T≥1 且 R≥2 按表是 KE，不是 RO。 |
| 44 | 15 | 0804FU6515 | RO | R=1, T=2 ergibt nach Tabelle KE. „Kartesischer Roboter/Portalroboter“ ist keine Codebook-Regel. | R=1、T=2 按表是 KE。“直角坐标机器人/门架机器人”不是 Codebook 规则。 |
| 200 | 78 | 0804JK3979 | KE | R=0, T=1 ergibt LE; „komplexe Struktur“ ist kein Kriterium. | R=0、T=1 应为 LE；“结构复杂”不是判据。 |
| 248 | 98 | 0804LM0799 | KE | R=0, T=1 ergibt LE; „Antrieb + Führung + Steuerung“ macht keine KE. | R=0、T=1 应为 LE；“驱动+导轨+控制”不构成 KE。 |
| 241 | 95 | 0804MC3545 | KE | R=0, T=1 ergibt LE; „mehrere Subsysteme (Achse + Motor + Struktur)“ ist kein Kriterium. | R=0、T=1 应为 LE；“多个子系统（轴+电机+结构）”不是判据。 |
| 11 | 3 | 0804KY5559 | KE | Keine R/T-Zählung. KE nur wegen „zwei Funktionsmodulen“ (Greifer + passive Ausgleichseinheit). Greifaktoren zählen nicht, die Ausgleichseinheit ist passiv (vgl. Z. 10). | 没有 R/T 计数。仅因“两个功能模块”（夹爪+被动补偿单元）判 KE。夹取执行器不计，补偿单元是被动的（参见第 10 行）。 |
| 48 | 16 | 0804KM9359 | KE | KE wegen „Rotation + Greifen“. Greifen zählt nicht (Abschnitt 3), es bleibt R=1, T=0, also RE (vgl. 6.2). | 因“旋转+夹取”判 KE。夹取不计（第 3 节），剩 R=1、T=0，即 RE（参见 6.2）。 |
| 217 | 84 | 0804LS4641 | KE | KE wegen „Rotationsmodul + Greifer“. Gleiches Muster wie Z. 48; außerdem ist die Drehdurchführung (DVR) ein passives Element. | 因“旋转模块+夹爪”判 KE，与第 48 行同一模式；而且旋转接头（DVR）是被动件。 |
| 112 | 40 | 0804KU1103 | KE | KE aus „Werkzeugwechsler + Greifer“ ohne R/T-Zählung. Verriegelung und Greifen zählen nicht. | 由“换刀装置+夹爪”判 KE，没有 R/T 计数。锁紧和夹取都不计。 |
| 101 | 35 | 0804KV5835 | KE | T=1 plus Greiffunktion wird zu KE gerechnet. Greifen zählt nicht, also LE (6.1). | 把 T=1 加上夹取功能算成 KE。夹取不计，应为 LE（6.1）。 |

## 3 Gantry-Test fehlt oder ist falsch angewendet（Gantry 测试缺失或用错）

Für MA müssen alle drei Kriterien (a) orthogonal, (b) mindestens zwei horizontale Achsen, (c) X-Achse beidseitig geführt erfüllt sein.

MA 要求三条全满足：(a) 正交，(b) 至少两条水平轴，(c) X 轴两侧导向。

| Zeile | Nr. | SAP | Label | Hinweis | 中文 |
|---|---|---|---|---|---|
| 50 | 17 | 0804CH8012 | MA | Eine horizontale und eine vertikale Achse, trotzdem „Gantry-Test erfüllt“. Kriterium (b) fehlt, nach 6.6 KE. | 一条水平轴一条竖直轴，却说“Gantry 测试通过”。缺 (b)，按 6.6 为 KE。 |
| 27 | 9 | 0804GV7647 | MA | Horizontale Achse mit daran verfahrbarer Vertikalachse als „typische Portalbauweise“. Nach 6.6 KE. | 水平轴上挂竖直轴被当作“典型门架结构”。按 6.6 为 KE。 |
| 139 | 52 | 0804KZ8712 | MA | Eine horizontale und eine vertikale Spindelachse; (b) nicht erfüllt (6.6). „Gantry axis“ im Festo-Typencode ist nur ein Name. | 一水平一竖直丝杠轴；(b) 不满足（6.6）。Festo 型号里的“Gantry axis”只是名称。 |
| 230 | 90 | 0804BN2123 | MA | Horizontale Achse mit vertikaler Achse auf dem Schlitten; (b) nicht erfüllt (6.6). | 水平轴的滑块上装竖直轴；(b) 不满足（6.6）。 |
| 16 | 5 | 0804LH5422 | MA | MA allein aus R=0, T≥2. Die Kriterien (a)–(c) werden nicht geprüft. | 只凭 R=0、T≥2 判 MA，没有检查 (a)–(c)。 |
| 40 | 14 | 0804CE5532 | MA | MA allein aus R=0, T≥2 („2-Achs-Portal“). (a)–(c) werden nicht geprüft; Z. 39 sieht dieselben Teile als eine vertikale Achse. | 只凭 R=0、T≥2（“两轴门架”）判 MA，没查 (a)–(c)；第 39 行把同样的零件看作一条竖直轴。 |
| 70 | 23 | 0804FT6844 | MA | „Entspricht Portalbauweise“ ohne Prüfung von (a)–(c). | “符合门架结构”，但没检查 (a)–(c)。 |
| 76 | 25 | 0804HH8872 | MA | MA aus zwei orthogonalen Achsen, ohne Prüfung von (b) und (c). | 由两条正交轴判 MA，没查 (b) 和 (c)。 |
| 191 | 75 | 0804GT5112 | MA | Prüft nur (a) und (c); (b) wird übersprungen. Z. 190 zur selben BG beschreibt eine Horizontal-/Vertikalanordnung. | 只查了 (a) 和 (c)，跳过 (b)。同一 BG 的第 190 行描述的是水平/竖直布置。 |
| 9 | 2 | 0804FK2694 | KE | Kriterium (c) „nicht eindeutig bestätigt“ wird als NEIN gewertet. Das Codebook verlangt ein NEIN, hier ist eher die Zeichnung zu prüfen. | 把 (c)“无法明确确认”当成“否”。Codebook 要求明确的否，这里应该去看图纸。 |
| 204 | 80 | 0804LM7661 | KE | Wie Z. 9: (c) „nicht eindeutig bestätigbar, Bilder nicht auswertbar“ wird als NEIN gewertet; zusätzlich wird der Dosierkopf diskutiert, der nicht zählt. | 同第 9 行：(c)“无法确认、图片无法判读”被当成否；还讨论了不计入的点胶头。 |

## 4 Gestell, Halterung oder Profil ohne Aktorik als Achssystem gedeutet（无执行器的机架/支架/型材被当成轴系统）

Keine Aktoren, keine Greiffunktion: nach S1 bzw. 6.8 wäre SO naheliegend. Die Achsen werden aus Profilen, Rahmengeometrie oder Bildern abgeleitet.

没有执行器、没有夹取功能：按 S1 或 6.8 应偏向 SO。轴是从型材、框架几何或图片推出来的。

| Zeile | Nr. | SAP | Label | Hinweis | 中文 |
|---|---|---|---|---|---|
| 178 | 69 | 0804KU7061 | MA | Gestell aus Strebenprofilen; „potenzielle“ Freiheitsgrade der Raumstruktur werden als Gantry gewertet. Die BOM enthält laut eigener Aussage keine Antriebe. | 铝型材机架；把空间结构“潜在的”自由度当成 Gantry。它自己也说 BOM 里没有驱动。 |
| 208 | 82 | 0804KC4801 | MA | Grundgestell; Profillängen, Leg-Sets und Gussets werden als „Multi-Achs-Führung“ gedeutet. | 底座机架；把型材长度、支腿组件、角撑解读为“多轴导向”。 |
| 212 | 83 | 0804LD6387 | MA | Grundgestell; X/Y-Achsen „erkennbar“ aus der 3D-Ansicht, Eckstützen als „beidseitige Führung“. | 底座机架；X/Y 轴从 3D 图“看出来”，四角立柱当成“两侧导向”。 |
| 225 | 88 | 1800257228 | MA | Statischer Rahmen mit R=0, T=0 wird als „Gantry“ definiert. | R=0、T=0 的静态框架被定义为“Gantry”。 |
| 253 | 100 | 1800257200 | MA | Wie Z. 225. | 同第 225 行。 |
| 222 | 87 | AS00215660 | MA | Strebenprofile und „Gelenke“ als Achsen; keine Aktoren. | 把铝型材和“关节”当成轴；没有执行器。 |
| 223 | 87 | AS00215660 | KE | Bedienkasten; zwei „Linearachsen“ aus den CAD-Bildern, keine Aktoren genannt. | 操作箱；两条“直线轴”来自 CAD 图，没提到执行器。 |
| 232 | 91 | 3843106114 | LE | Einzelnes Strebenprofil (Befestigung für Info-Tafel, vgl. Z. 233) als Lineareinheit; T=1 aus der Profillänge. | 单根铝型材（信息板支架，见第 233 行）被判 LE；T=1 来自型材长度。 |
| 78 | 26 | 0804JX8777 | LE | Bedienungstafel; Strebenprofil als „verschiebbare Schiene“, keine Aktoren (vgl. Z. 79). | 操作面板；铝型材被当成“可移动导轨”，没有执行器（见第 79 行）。 |
| 80 | 27 | 0804LM2565 | LE | Sensorhalterung; „vertikale Linearführung“ ohne Aktor (vgl. Z. 81). | 传感器支架；“竖直直线导轨”但没有执行器（见第 81 行）。 |
| 173 | 67 | 0804LH9239 | LE | Bedienpultbefestigung; Strebenprofile als „Linearantrieb“. | 操作台固定架；铝型材被当成“直线驱动”。 |
| 174 | 67 | 0804LH9239 | KE | Bedienpultbefestigung; eine Zylinderschraube wird als Hubachse, ein Lagerbock als Schwenkachse gezählt. | 操作台固定架；把一颗圆柱头螺钉当成升降轴、一个轴承座当成摆动轴。 |
| 193 | 76 | 0804GA4441 | MA | Bedienpultbefestigung; Profile als X/Z-Achsen, die manuelle 0–320°-Drehbarkeit als R. Ergibt nach eigener Zählung R=1, T=2, also nicht MA. | 操作台固定架；型材当 X/Z 轴，手动 0–320° 旋转当 R。按它自己的计数是 R=1、T=2，也不是 MA。 |
| 206 | 81 | 0804LW5713 | KE | Haltearm für ein Bedienpanel; R und T aus Bildern ohne Aktor; Hauptfunktion ist keine Handhabung (S1). | 操作面板支臂；R 和 T 从图片推出，没有执行器；主功能不是搬运（S1）。 |
| 93 | 32 | 3842998383 | LE | Passive Rollenbahn (Schwerkraft, vgl. Z. 94); T=1 nur aus der Bezeichnung. 6.8 nennt passive Schienen ausdrücklich. | 被动辊道（靠重力，见第 94 行）；T=1 只来自名称。6.8 明确提到被动轨道。 |

## 5 Manuelle Einstellachsen gezählt（计入了手动调节轴）

Abschnitt 3: manuelle Einstell- und Justageachsen, die im Prozess nicht bewegt werden, zählen nicht.

第 3 节：过程中不运动的手动调节/校准轴不计入。

| Zeile | Nr. | SAP | Label | Hinweis | 中文 |
|---|---|---|---|---|---|
| 249 | 99 | 0804JR9924 | RE | „0–320° rotable“ der Gehäusekupplung als R=1; laut Z. 252 manuell justierbar. | 外壳联轴器的“0–320° 可旋转”被当成 R=1；第 252 行说是手动调节。 |
| 250 | 99 | 0804JR9924 | RO | Gehäusekupplung und Winkelstück als Gelenkachsen (R≥2); keine Antriebe. | 外壳联轴器和角件被当成关节轴（R≥2）；没有驱动。 |
| 194 | 76 | 0804GA4441 | KE | Gleiche Gehäusekupplung „0–320° rotable“ als R=1, dazu eine „Hubachse mit Zylinder 9“; laut Z. 195 manuell. | 同一个“0–320° 可旋转”联轴器当 R=1，另加“带 9 号气缸的升降轴”；第 195 行说是手动。 |

## 6 Führungen, passive Teile oder Greif-/Endeffektoraktoren als Achse gezählt（导轨、被动件或夹爪/末端执行器内部执行器被当成轴）

Nur Aktoren zählen; Führungen gehören zum Aktor, den sie führen. Aktoren im Greifer zählen nicht.

只数执行器；导轨属于它所导向的执行器。夹爪内部的执行器不计入。

| Zeile | Nr. | SAP | Label | Hinweis | 中文 |
|---|---|---|---|---|---|
| 202 | 79 | 0804AG8297 | KE | Führungsschiene und Führungswagen als eigene horizontale T-Achse; sie führen den Zylinder (vgl. Z. 201). | 导轨和滑块被当成独立水平 T 轴；它们只是给气缸导向（见第 201 行）。 |
| 237 | 93 | 0804EM7937 | KE | Zwei Führungswellen als „rotatorische Aktoren“ (R=1). | 两根导向轴被当成“旋转执行器”（R=1）。 |
| 189 | 74 | 0804GZ3046 | KE | Drehdurchführung (passive Medienübertragung) als R, Führungssäule und Federn als T. Keine Aktoren genannt. | 旋转接头（被动介质传输）当 R，导柱和弹簧当 T。没有提到执行器。 |
| 117 | 42 | 0804MB8153 | KE | Spreiz- und Abstreifzylinder im O-Ring-Montagegreifer als T=2; das sind Aktoren innerhalb des Greifers (vgl. Z. 116). | O 形圈装配夹爪里的撑开气缸和推脱气缸被算成 T=2；这是夹爪内部执行器（见第 116 行）。 |
| 169 | 65 | 0804EV7706 | KE | Schlitten innerhalb der Endeffektoren werden mitgezählt; ohne sie bliebe RO. | 把末端执行器里的滑台也计入了；不算它们则为 RO。 |
| 107 | 38 | 0804FE3750 | KE | Festo DMM (Linearzylinder) als Drehaktor; T=1 nur aus Benennung und Führungswellen abgeleitet (vgl. Z. 106). | Festo DMM（直线气缸）被当成旋转执行器；T=1 只从名称和导向轴推出（见第 106 行）。 |
| 152 | 58 | 0804KM8175 | RE | Der Servomotor wird als eigene Drehachse gezählt, die Linearachse („ohne Motor“ geliefert) nicht. Wahrscheinlich treibt der Motor die Linearachse an; prüfen. | 伺服电机被当成独立旋转轴，而“不带电机”交付的直线轴不计。电机很可能就是驱动这条直线轴的；需核实。 |
| 22 | 7 | 0804AY8008 | KE | R=1 aus einem „Schwenkgreifer“. Prüfen, ob das Schwenken ein eigener Aktor ist oder zur Greifbewegung gehört. | R=1 来自“摆动夹爪”。需核实摆动是独立执行器，还是属于夹取动作。 |

## 7 Spekulativ oder nur aus Name bzw. Bild abgeleitet（推测性，或仅凭名称/图片推断）

Die Klasse stützt sich auf Benennung, Bildeindruck oder „typischerweise“, nicht auf einen benannten Aktor.

类别依据是名称、图片印象或“通常”，而不是某个具体执行器。

| Zeile | Nr. | SAP | Label | Hinweis | 中文 |
|---|---|---|---|---|---|
| 130 | 48 | 0804FZ8322 | LE | Sagt selbst: keine Bilder, keine weiteren Dokumente; T=1 wird aus „Hubeinheit“ angenommen. | 自己承认没有图片、没有其他文档；T=1 是从“Hubeinheit”名称假设出来的。 |
| 150 | 57 | 0804KY7179 | KE | R=1 aus einer „roten Schwenkplatte mit Drehgelenk“ im Bild, kein Aktor; Z. 149 nennt nur einen DSBC-Zylinder. | R=1 来自图片里“红色摆动板和转轴”，没有执行器；第 149 行只提到一个 DSBC 气缸。 |
| 153 | 58 | 0804KM8175 | KE | Vertikale Achse nur „impliziert durch die Benennung“, Aktor laut eigener Aussage nicht sichtbar. | 竖直轴只是“由名称暗示”，它自己也说看不到执行器。 |
| 243 | 96 | 0804JF2622 | KE | R=1 „Schwenken der Kopfplatte“ ohne Aktor; Z. 242 nennt nur einen Elektrozylinder. | R=1“顶板摆动”没有执行器；第 242 行只提到一个电缸。 |
| 57 | 19 | 0804HX0679 | RO | Zwei weitere Drehachsen an den Auslegerenden als „erkennbar“, ohne Aktor; ergibt R=3 und RO. | 支臂两端另有两条“可见的”旋转轴，没有执行器；由此得 R=3 判 RO。 |
| 183 | 71 | 0804LY4947 | KE | R=1 aus Kupplung, Welle und Revolveranschlag, ohne Drehantrieb. | R=1 从联轴器、轴和转塔挡块推出，没有旋转驱动。 |
| 188 | 74 | 0804GZ3046 | RE | RE nur über die Benennung „Rotationseinheit“. | 仅凭名称“Rotationseinheit”判 RE。 |
| 96 | 33 | 0804KV2157 | KE | R=1 „zur Orientierung des Greifers“ ohne Position oder Bauteil. | R=1“用于夹爪定向”，但没有位置号或零件。 |
| 133 | 49 | 0804KK0664 | KE | Komponenten (Schwenkeinheit, Kurzhubmodul, Portalachse) aus dem „Anwendungsbeispiel“ im PGN-plus-Datenblatt; das ist nicht die BG selbst. | 零件（摆动单元、短行程模块、门架轴）取自 PGN-plus 数据表里的“应用示例”，那不是这个 BG 本身。 |
| 135 | 50 | 0804CW9430 | KE | R=6 „typischerweise“ für den TX60. Ob die Pinole 25/400 eine Prozessachse ist, entscheidet über 6.5; prüfen. | TX60 的 R=6 是“通常如此”。Pinole 25/400 是否为过程轴决定是否适用 6.5；需核实。 |
| 187 | 73 | 3843CE1617 | KE | Eine „Drehachse als beigestelltes Teil“ wird als R=1 gezählt. Prüfen, ob sie zum Umfang der BG gehört. | 把“作为客供件的旋转轴”算作 R=1。需核实它是否属于该 BG 范围。 |
| 165 | 64 | 0804EK1683 | RE | Schnellwechselsystem wird als „Kolbenhubkontrolle (Rundschalttisch-ähnlich)“ mit Drehachse beschrieben; in sich unschlüssig. | 快换系统被描述成带旋转轴的“活塞行程控制（类似分度转台）”；内容本身不通。 |
| 238 | 94 | 0804KF8538 | RO | RO nur über die Benennung „Roboter“; Z. 239 findet in der BOM nur Robotergestell und Anbauteile. BOM prüfen. | 仅凭名称“Roboter”判 RO；第 239 行在 BOM 里只看到机器人底座和附件。需核对 BOM。 |
| 255 | 101 | 0804JW4969 | RO | Wie Z. 238; Z. 256 nennt nur Gestell, Zwischenplatten und Schnellwechselkopf. | 同第 238 行；第 256 行只列出底座、中间板和快换头。 |

## 8 Widersprüchliche Faktenlage innerhalb einer BG（同一 BG 内事实描述矛盾）

Die Begründungen zur selben BG beschreiben unterschiedliche Bauteile oder Achszahlen. Das ist kein Fehler einer einzelnen Zeile, aber ein Hinweis, dass hier die Dokumente selbst (BOM, Zeichnung) entscheiden müssen.

同一 BG 的不同行描述的零件或轴数不一致。这不一定是某一行的错，但说明要直接看 BOM 和图纸来判断。

| Nr. | SAP | Zeilen | Was sich widerspricht | 中文 |
|---|---|---|---|---|
| 9 | 0804GV7647 | 25, 27, 28 | T=1 / T≥2 / T=3 | T=1 / T≥2 / T=3 |
| 23 | 0804FT6844 | 68–71 | eine DGSL-Achse / nur Greifer / T=2 / T=3; Z. 68 nennt den Greifer „nicht Teil der BG“ | 一条 DGSL 轴 / 只有夹爪 / T=2 / T=3；第 68 行说夹爪“不属于该 BG” |
| 10 | 0804EB6690 | 29–31 | Kompaktschlitten als Hilfsfunktion (T=0) bzw. als Hubachse (T=1); Z. 30 übergeht Schwenkeinheit und Schlitten ganz | 紧凑滑台算辅助功能（T=0）还是升降轴（T=1）；第 30 行完全忽略了摆动单元和滑台 |
| 20 | 0804KZ9488 | 60, 62 | nur Schwenkeinheit bzw. zusätzlich zwei Lineareinheiten | 只有摆动单元，还是另有两个直线单元 |
| 29 | 0804LA7293 | 85, 86 | nur Greiferzylinder bzw. LM100 + SRU-plus | 只有夹爪气缸，还是 LM100 + SRU-plus |
| 84 | 0804LS4641 | 215–217 | Antrieb über Synchronscheibe bzw. kein Antrieb vorhanden | 由同步带轮驱动，还是没有驱动 |
| 53 | 0804KE7723 | 141, 142 | zwei parallele MKR-Module als X-Achse: Portal bzw. Ausleger. Zwei parallele Module sprechen eher für (c); Zeichnung prüfen | 两个平行 MKR 模块作 X 轴：门架还是悬臂。两个平行模块更像满足 (c)；需看图纸 |
| 63 | 0804KS8037 | 163, 164 | 2× MKR-065 als beidseitige X-Achse bzw. CKK-110 einseitig | 2× MKR-065 作两侧 X 轴，还是 CKK-110 单侧 |
| 30 | 0804EN7325 | 87, 88 | T=3 bzw. T=2 (Y/Z) | T=3 还是 T=2（Y/Z） |
| 25 | 0804HH8872 | 76, 77 | T=2 bzw. T=3 (MKK-040) | T=2 还是 T=3（MKK-040） |
| 52 | 0804KZ8712 | 138–140 | T=1 bzw. T=2 | T=1 还是 T=2 |
| 61 | 0804LG6553 | 159, 160 | eine einzelne Achse bzw. T≥2 | 单根轴还是 T≥2 |
| 72 | 0804LZ1241 | 184, 185 | ein Servomotor bzw. zwei (0100, 0200) | 一个伺服电机还是两个（0100、0200） |
| 83 | 0804LD6387 | 211–214 | ein Zylinder am Gestell / Gantry-Rahmen / T=2 / statisch | 机架上一个气缸 / Gantry 框架 / T=2 / 静态 |
| 62 | 0804FH4760 | 161, 162 | Stäubli RX160 bzw. Werkzeugwechsler MPS32 | Stäubli RX160 还是换刀装置 MPS32 |
| 64 | 0804EK1683 | 165–167 | Rotationseinheit / FANUC-Roboter / Schnellwechselsystem | 旋转单元 / FANUC 机器人 / 快换系统 |

## 9 Allgemein: Regelbegriffe außerhalb des Codebooks（通用：Codebook 之外的规则用语）

Mehrere Begründungen stammen aus Prompts mit eigenen Regeln („Namens-Veto“, „Prioritätsregel 1/2“, „KEINE TEXTLICHE ERWÄHNUNG = KEINE BEWEGUNG“). Diese Begriffe stehen nicht im Codebook V2. Betroffen sind u. a. die Zeilen 29, 57, 88, 131, 135, 144, 146, 152, 172, 187 und 216. Besonders relevant:

- **Z. 131 (FZ8322, SO):** R=T=0, weil kein Antrieb ausdrücklich genannt ist; daraus SO über Fall A. Das ist eine Prompt-Regel, keine Codebook-Regel.
  （因为文档没明确写驱动就算 R=T=0，再经 Fall A 得 SO；这是 Prompt 规则，不是 Codebook 规则。）
- **Z. 216 (LS4641, GR):** gleiche Logik; der Antrieb über die Synchronscheibe (Z. 215) wird nicht diskutiert.
  （同样逻辑；Z. 215 提到的同步带轮驱动没有被讨论。）

中文：有些推理来自带自定义规则的 Prompt（Namens-Veto、Prioritätsregel 1/2、“没有文字提及就没有运动”），这些概念 Codebook V2 里没有。

## Ohne Auffälligkeit beim ersten Lesen（初读无明显问题）

Die übrigen Begründungen sind in sich schlüssig: Die R/T-Zählung passt zur Tabelle, und bei MA/KE wird der Gantry-Test nachvollziehbar angewendet. Ob die Fakten stimmen, lässt sich nur an BOM und Zeichnung prüfen.

中文：其余推理本身自洽：R/T 计数与矩阵一致，MA/KE 的 Gantry 测试也说得通。事实对不对只能看 BOM 和图纸。
