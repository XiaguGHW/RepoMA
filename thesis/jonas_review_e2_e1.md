# Jonas Review：E2／E1 装配体完整记录（德文原文与中文翻译）

- 来源：`Review_E2_E1_Template.xlsx`，第一张工作表 `BG-Label Template`，Excel 第 6–256 行。
- 范围：101 个装配体、251 条独立 Label；E2 为 47 个装配体／124 条 Label，E1 为 54 个装配体／127 条 Label。
- 顺序：保留原 Excel 顺序；每条 Label 独立保留，并标明真实 Excel 行号。按装配体分节，方便阅读长篇理由。
- 图片：全部从第一张表的 D 列嵌入图片直接提取，保留原始字节和分辨率。251 个图片位置对应 101 张不同图片；同一装配体的各行图片逐字节一致，因此每个装配体展示一次，适用于该节全部 Label。点击图片可查看原图。
- 列的对应：装配体信息保留 B（Nr.）、C（SAP Nr）、S（Teamcenter）、T（Datensatz）、AA（Register (R2)）；各 Label 表保留 E、U、V、W、X；下方逐条以“德文原文｜中文翻译”两列完整保留 F（Begründung）。隐藏列 S–AA 中所有非空内容均收录。
- Review／Anmerkung：可见 G（Review）、H（Anmerkung）以及隐藏 Y（Review）、Z（Anmerkung）在 251 条记录中全部为空；未填入任何复核结果或理由。为方便阅读，不在每条记录重复列出这四个空字段。A 列及 I–R 列没有内容。
- 德文原文按原单元格保留，不缩写、纠错或更改 Label 与理由的对应关系；右侧为逐条完整中文翻译。译文保留原文的计数、限定条件、型号和结论，原文即使存在矛盾也不在翻译时修正；“没有分类理由”等记录亦按原文翻译，不补写推理。`—` 表示原单元格为空。
- 本文件仅整理第一张表，第二张表 `LLM-Reasoning` 不在本次范围内。
- 相关文件：[M 类装配体复核记录](jonas_review_m_regime_bilingual.md) · [E2／E1 理由检查提示](Pruefhinweise_Begruendungen_E2_E1.md)。

## 原表标题与说明

**B2 原文**

Review: Baugruppe × vergebenes Label (Register E2 sowie E1 mit abweichender LLM-Vorhersage, Ground Truth R2)

**B3 原文**

Eine Zeile je Kombination aus Baugruppe und Label (Ground-Truth-Label sowie alle von Menschen oder LLMs vergebenen Klassen). Begründung = vollständige LLM-Begründung für dieses Label.

### 原表全部非空表头（第 5 行）

| Excel 列 | 表头原文 |
|---|---|
| B | Nr. |
| C | SAP Nr |
| D | Screenshot |
| E | Label |
| F | Begründung |
| G | Review  |
| H | Anmerkung |
| S | Teamcenter |
| T | Datensatz |
| U | von Mensch vergeben |
| V | von LLM vergeben |
| W | aus Spalte P/T ergänzt |
| X | Label-Nr. |
| Y | Review  |
| Z | Anmerkung |
| AA | Register (R2) |

## 装配体目录

| Nr.（B） | SAP Nr（C） | Teamcenter（S） | Datensatz（T） | Register (R2)（AA） | Excel 行号 | Label 数 |
|---|---|---|---|---|---|---|
| 1 | [0804JD0275](#bg-0804jd0275) | AS90202403 | 115 BG | E2 | 6–7 | 2 |
| 2 | [0804FK2694](#bg-0804fk2694) | AS90037183 | 115 BG | E2 | 8–9 | 2 |
| 3 | [0804KY5559](#bg-0804ky5559) | AS00221429 | 115 BG | E2 | 10–11 | 2 |
| 4 | [0804KR6993](#bg-0804kr6993) | AS00156452 | 115 BG | E2 | 12–13 | 2 |
| 5 | [0804LH5422](#bg-0804lh5422) | AS00289859 | 115 BG | E2 | 14–17 | 4 |
| 6 | [0804KZ5637](#bg-0804kz5637) | AS00212374 | 115 BG | E2 | 18–19 | 2 |
| 7 | [0804AY8008](#bg-0804ay8008) | AS90102714 | 115 BG | E2 | 20–22 | 3 |
| 8 | [0804DU5323](#bg-0804du5323) | AS90495989/00 | 115 BG | E2 | 23–24 | 2 |
| 9 | [0804GV7647](#bg-0804gv7647) | AS90294354 | 115 BG | E2 | 25–28 | 4 |
| 10 | [0804EB6690](#bg-0804eb6690) | AS90347860 | 115 BG | E2 | 29–31 | 3 |
| 11 | [0804306221](#bg-0804306221) | AS90101734 | 115 BG | E2 | 32–33 | 2 |
| 12 | [0804KZ9209](#bg-0804kz9209) | AS00231833 | 115 BG | E2 | 34–35 | 2 |
| 13 | [0804DN9616](#bg-0804dn9616) | AS90430781 | 115 BG | E2 | 36–38 | 3 |
| 14 | [0804CE5532](#bg-0804ce5532) | AS90000201 | 115 BG | E2 | 39–42 | 4 |
| 15 | [0804FU6515](#bg-0804fu6515) | AS90303031 | 115 BG | E2 | 43–45 | 3 |
| 16 | [0804KM9359](#bg-0804km9359) | AS00139165 | 115 BG | E2 | 46–48 | 3 |
| 17 | [0804CH8012](#bg-0804ch8012) | AS90513297 | 115 BG | E2 | 49–51 | 3 |
| 18 | [0804KB7256](#bg-0804kb7256) | AS00097350 | 115 BG | E2 | 52–54 | 3 |
| 19 | [0804HX0679](#bg-0804hx0679) | AS90052795/01 | 115 BG | E2 | 55–58 | 4 |
| 20 | [0804KZ9488](#bg-0804kz9488) | AS00231836 | 115 BG | E2 | 59–62 | 4 |
| 21 | [0804GY2577](#bg-0804gy2577) | AS90283974 | 115 BG | E2 | 63–65 | 3 |
| 22 | [0804MA9380](#bg-0804ma9380) | AS00397895 | 115 BG | E2 | 66–67 | 2 |
| 23 | [0804FT6844](#bg-0804ft6844) | AS90412772 | 115 BG | E2 | 68–71 | 4 |
| 24 | [0804HL3088](#bg-0804hl3088) | AS90196761 | 115 BG | E2 | 72–74 | 3 |
| 25 | [0804HH8872](#bg-0804hh8872) | AS90105353 | 115 BG | E2 | 75–77 | 3 |
| 26 | [0804JX8777](#bg-0804jx8777) | AS00071851 | 115 BG | E2 | 78–79 | 2 |
| 27 | [0804LM2565](#bg-0804lm2565) | AS00324657 | 115 BG | E2 | 80–81 | 2 |
| 28 | [0804LM8093](#bg-0804lm8093) | AS00324179 | 115 BG | E2 | 82–83 | 2 |
| 29 | [0804LA7293](#bg-0804la7293) | AS00242009 | 115 BG | E2 | 84–86 | 3 |
| 30 | [0804EN7325](#bg-0804en7325) | AS90118452/01 | 115 BG | E2 | 87–89 | 3 |
| 31 | [0804GT0312](#bg-0804gt0312) | AS90082305 | 115 BG | E2 | 90–92 | 3 |
| 32 | [3842998383](#bg-3842998383) | PT00412992 | 115 BG | E2 | 93–94 | 2 |
| 33 | [0804KV2157](#bg-0804kv2157) | AS00190354 | 115 BG | E2 | 95–96 | 2 |
| 34 | [0804BD5654](#bg-0804bd5654) | AS90338060 | 115 BG | E2 | 97–99 | 3 |
| 35 | [0804KV5835](#bg-0804kv5835) | AS00189642 | 70 BG | E2 | 100–101 | 2 |
| 36 | [0804LC5647](#bg-0804lc5647) | AS00253628 | 70 BG | E2 | 102–103 | 2 |
| 37 | [0804358312](#bg-0804358312) | AS90057078 | 70 BG | E2 | 104–105 | 2 |
| 38 | [0804FE3750](#bg-0804fe3750) | AS90229004 | 70 BG | E2 | 106–107 | 2 |
| 39 | [0804LE7880](#bg-0804le7880) | AS00261423 | 70 BG | E2 | 108–109 | 2 |
| 40 | [0804KU1103](#bg-0804ku1103) | AS00184388 | 70 BG | E2 | 110–112 | 3 |
| 41 | [0804KA8953](#bg-0804ka8953) | AS00088214 | 70 BG | E2 | 113–114 | 2 |
| 42 | [0804MB8153](#bg-0804mb8153) | AS00407159 | 70 BG | E2 | 115–118 | 4 |
| 43 | [0804GR4842](#bg-0804gr4842) | AS90210608 | 70 BG | E2 | 119–120 | 2 |
| 44 | [0804AH9298](#bg-0804ah9298) | AS90166730 | 70 BG | E2 | 121–122 | 2 |
| 45 | [0804LY8514](#bg-0804ly8514) | AS00378154 | Label-Konfig. | E2 | 123–124 | 2 |
| 46 | [0804MA7037](#bg-0804ma7037) | AS00391134 | Label-Konfig. | E2 | 125–126 | 2 |
| 47 | [0804EZ0597](#bg-0804ez0597) | AS90254883 | Label-Konfig. | E2 | 127–129 | 3 |
| 48 | [0804FZ8322](#bg-0804fz8322) | AS90418178 | 115 BG | E1 | 130–131 | 2 |
| 49 | [0804KK0664](#bg-0804kk0664) | AS00127924 | 115 BG | E1 | 132–133 | 2 |
| 50 | [0804CW9430](#bg-0804cw9430) | AS90361633 | 115 BG | E1 | 134–135 | 2 |
| 51 | [0804HZ8350](#bg-0804hz8350) | AS90317924 | 115 BG | E1 | 136–137 | 2 |
| 52 | [0804KZ8712](#bg-0804kz8712) | AS00231951 | 115 BG | E1 | 138–140 | 3 |
| 53 | [0804KE7723](#bg-0804ke7723) | AS00115515 | 115 BG | E1 | 141–142 | 2 |
| 54 | [0804JU4254](#bg-0804ju4254) | AS00042552 | 115 BG | E1 | 143–144 | 2 |
| 55 | [0804KT1289](#bg-0804kt1289) | AS00177742 | 115 BG | E1 | 145–146 | 2 |
| 56 | [0804KW1502](#bg-0804kw1502) | AS00198389 | 115 BG | E1 | 147–148 | 2 |
| 57 | [0804KY7179](#bg-0804ky7179) | AS00221603 | 115 BG | E1 | 149–150 | 2 |
| 58 | [0804KM8175](#bg-0804km8175) | AS00145823 | 115 BG | E1 | 151–153 | 3 |
| 59 | [0804KY3585](#bg-0804ky3585) | AS00228511/03 | 115 BG | E1 | 154–156 | 3 |
| 60 | [0804GD6171](#bg-0804gd6171) | AS90191800 | 115 BG | E1 | 157–158 | 2 |
| 61 | [0804LG6553](#bg-0804lg6553) | AS00234620 | 115 BG | E1 | 159–160 | 2 |
| 62 | [0804FH4760](#bg-0804fh4760) | AS90308280/00 | 115 BG | E1 | 161–162 | 2 |
| 63 | [0804KS8037](#bg-0804ks8037) | AS00164441 | 115 BG | E1 | 163–164 | 2 |
| 64 | [0804EK1683](#bg-0804ek1683) | AS90152580/01 | 115 BG | E1 | 165–167 | 3 |
| 65 | [0804EV7706](#bg-0804ev7706) | AS90158200/01 | 115 BG | E1 | 168–169 | 2 |
| 66 | [0804KU2401](#bg-0804ku2401) | AS00177443 | 115 BG | E1 | 170–172 | 3 |
| 67 | [0804LH9239](#bg-0804lh9239) | AS00306708 | 115 BG | E1 | 173–175 | 3 |
| 68 | [0804LB3626](#bg-0804lb3626) | AS00245227 | 115 BG | E1 | 176–177 | 2 |
| 69 | [0804KU7061](#bg-0804ku7061) | AS00199717 | 115 BG | E1 | 178–179 | 2 |
| 70 | [0804JT7787](#bg-0804jt7787) | AS00046110 | 115 BG | E1 | 180–181 | 2 |
| 71 | [0804LY4947](#bg-0804ly4947) | AS00378575 | 115 BG | E1 | 182–183 | 2 |
| 72 | [0804LZ1241](#bg-0804lz1241) | AS00379611 | 115 BG | E1 | 184–185 | 2 |
| 73 | [3843CE1617](#bg-3843ce1617) | AS00277646/01 | 115 BG | E1 | 186–187 | 2 |
| 74 | [0804GZ3046](#bg-0804gz3046) | AS90390673/00 | 115 BG | E1 | 188–189 | 2 |
| 75 | [0804GT5112](#bg-0804gt5112) | AS90282232 | 115 BG | E1 | 190–192 | 3 |
| 76 | [0804GA4441](#bg-0804ga4441) | AS90245290 | 115 BG | E1 | 193–195 | 3 |
| 77 | [0804FT0436](#bg-0804ft0436) | AS90143556 | 115 BG | E1 | 196–198 | 3 |
| 78 | [0804JK3979](#bg-0804jk3979) | AS00010335 | 70 BG | E1 | 199–200 | 2 |
| 79 | [0804AG8297](#bg-0804ag8297) | AS90104129 | 70 BG | E1 | 201–202 | 2 |
| 80 | [0804LM7661](#bg-0804lm7661) | AS00326025 | 70 BG | E1 | 203–205 | 3 |
| 81 | [0804LW5713](#bg-0804lw5713) | AS00366888 | 70 BG | E1 | 206–207 | 2 |
| 82 | [0804KC4801](#bg-0804kc4801) | AS00099579 | 70 BG | E1 | 208–210 | 3 |
| 83 | [0804LD6387](#bg-0804ld6387) | AS00258437 | 70 BG | E1 | 211–214 | 4 |
| 84 | [0804LS4641](#bg-0804ls4641) | AS00129566 | 70 BG | E1 | 215–217 | 3 |
| 85 | [0804LN1286](#bg-0804ln1286) | AS00326573 | 70 BG | E1 | 218–219 | 2 |
| 86 | [0804LN1294](#bg-0804ln1294) | AS00327751 | 70 BG | E1 | 220–221 | 2 |
| 87 | [AS00215660](#bg-as00215660) | AS00215660 | 70 BG | E1 | 222–224 | 3 |
| 88 | [1800257228](#bg-1800257228) | AS90039077 | 70 BG | E1 | 225–226 | 2 |
| 89 | [1800257202](#bg-1800257202) | AS90130333 | 70 BG | E1 | 227–228 | 2 |
| 90 | [0804BN2123](#bg-0804bn2123) | AS90387128 | 70 BG | E1 | 229–231 | 3 |
| 91 | [3843106114](#bg-3843106114) | AS90124618 | 70 BG | E1 | 232–233 | 2 |
| 92 | [0804LL3638](#bg-0804ll3638) | AS00309641 | 70 BG | E1 | 234–235 | 2 |
| 93 | [0804EM7937](#bg-0804em7937) | AS90316069 | 70 BG | E1 | 236–237 | 2 |
| 94 | [0804KF8538](#bg-0804kf8538) | AS00103837 | 70 BG | E1 | 238–239 | 2 |
| 95 | [0804MC3545](#bg-0804mc3545) | AS00400675 | 70 BG | E1 | 240–241 | 2 |
| 96 | [0804JF2622](#bg-0804jf2622) | AX90412617 | 70 BG | E1 | 242–244 | 3 |
| 97 | [0804LN1287](#bg-0804ln1287) | AS00326685 | 70 BG | E1 | 245–246 | 2 |
| 98 | [0804LM0799](#bg-0804lm0799) | AS00323299 | 70 BG | E1 | 247–248 | 2 |
| 99 | [0804JR9924](#bg-0804jr9924) | AS00047619 | 70 BG | E1 | 249–252 | 4 |
| 100 | [1800257200](#bg-1800257200) | AS90074111 | 70 BG | E1 | 253–254 | 2 |
| 101 | [0804JW4969](#bg-0804jw4969) | AS00058246 | 70 BG | E1 | 255–256 | 2 |

<a id="bg-0804jd0275"></a>

## 1. 0804JD0275｜E2

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 1 |
| C | SAP Nr | 0804JD0275 |
| S | Teamcenter | AS90202403 |
| T | Datensatz | 115 BG |
| AA | Register (R2) | E2 |

Excel 第 6–7 行，共 2 条 Label；下图对应本节全部记录。

[![0804JD0275（Excel D6–D7）](figures/jonas_review_e2_e1/0804JD0275.png)](figures/jonas_review_e2_e1/0804JD0275.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 6 | Greifer | ja (9/10) | ja (83/83) | nein | Label 1 |
| 7 | Kombinierte Einheit | ja (1/10) | nein (0/83) | ja | weitere Klasse |

### Excel 第 6 行｜Greifer

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Hauptfunktion der Baugruppe ist das Fassen und Halten eines Werkstücks. Gemäß Stückliste (Pos. 0006) und Datenblatt (PZN-plus) handelt es sich um einen 3-Finger-Zentrischgreifer. Der pneumatische Antrieb für die Greifbewegung ist ein interner Aktor und wird gemäß Regelwerk nicht als Hauptachse gezählt. Es sind keine externen translatorischen oder rotatorischen Achsen vorhanden (R=0, T=0). Dies führt nach dem Entscheidungsablauf (Schritt S3, Fall A) zur Klassifizierung als 'Greifer'. | 该装配体的主要功能是抓取并保持工件。根据物料清单（位置号 0006）和数据表（PZN-plus），它是一个三指同心夹爪。实现夹持运动的气动驱动属于内部执行器，按规则不计为主轴。装配体不存在外部平移轴或旋转轴（R=0，T=0）。因此，按照决策流程（步骤 S3，情形 A），将其归为“夹爪”。 |


### Excel 第 7 行｜Kombinierte Einheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Nur von einem menschlichen Annotator markiert; es liegt keine Begründung vor und die Klasse wurde von keinem LLM vergeben. | 仅由一名人工标注者选中；没有相应理由，也没有任何 LLM 给出该类别。 |


<a id="bg-0804fk2694"></a>

## 2. 0804FK2694｜E2

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 2 |
| C | SAP Nr | 0804FK2694 |
| S | Teamcenter | AS90037183 |
| T | Datensatz | 115 BG |
| AA | Register (R2) | E2 |

Excel 第 8–9 行，共 2 条 Label；下图对应本节全部记录。

[![0804FK2694（Excel D8–D9）](figures/jonas_review_e2_e1/0804FK2694.png)](figures/jonas_review_e2_e1/0804FK2694.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 8 | Multi-Achs-System (Gantry) | ja (9/10) | ja (82/83) | nein | Label 1 |
| 9 | Kombinierte Einheit | ja (1/10) | ja (1/83) | ja | weitere Klasse |

### Excel 第 8 行｜Multi-Achs-System (Gantry)

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besitzt drei translatorische Achsen (T=3) und keine rotatorische Achse (R=0). Sie erfüllt alle drei Kriterien des Gantry-Tests (Abschnitt 4, Schritt S3, Fall B): (a) Die Linearachsen sind orthogonal angeordnet, (b) es gibt mindestens zwei horizontale Achsen (X und Y), und (c) die primäre Horizontalachse (X-Achse) ist beidseitig geführt und gelagert, was eine charakteristische Portal-/Brückenstruktur bildet. Dies wird durch die technischen Zeichnungen und 3D-Ansichten bestätigt. Zudem wird die Baugruppe in der Stückliste und Zeichnung explizit als 'gantry' bzw. 'Portal' bezeichnet. | 该装配体具有三个平移轴（T=3），没有旋转轴（R=0）。它满足龙门判定的全部三个条件（第 4 节，步骤 S3，情形 B）：(a) 直线轴相互正交布置；(b) 至少有两个水平轴（X 和 Y）；(c) 主水平轴（X 轴）采用双侧导向和支承，形成典型的龙门／桥式结构。技术图纸和 3D 视图证实了这一点。此外，物料清单和图纸中还明确将该装配体称为“gantry”或“Portal”（龙门）。 |


### Excel 第 9 行｜Kombinierte Einheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besteht aus mehreren motorisch angetriebenen Linearmodulen (X-, Y- und Z-Achse), was auf eine Handhabungsfunktion hindeutet (S1: JA). Es sind drei translatorische Achsen (T=3) und keine rotatorischen Achsen (R=0) vorhanden. Gemäß der Kinematik-Entscheidungsmatrix (R=0, T&gt;=2) fällt dies unter 'Fall B'. Beim Gantry-Test sind die Kriterien (a) (orthogonale Achsen, kartesischer Arbeitsraum) und (b) (mindestens zwei horizontale Achsen) erfüllt. Das Kriterium (c) 'Die erste horizontale Basisachse (X-Achse) ist beidseitig geführt und gelagert (Portal-/Brückenstruktur)' kann jedoch nicht eindeutig bestätigt werden. Die Dokumente listen eine 'Pick and Place links X-Achse' als einzelnes Modul und verwenden den Begriff 'Portal' explizit nur für die Y- und Z-Achse, nicht für die X-Achse als beidseitig geführte Basis. Da mindestens ein Kriterium des Gantry-Tests (c) nicht erfüllt ist, wird die Baugruppe als 'Kombinierte Einheit' klassifiziert (Regel Fall B, wenn MINDESTENS EIN Kriterium NEIN ist). Dies entspricht auch dem Grenzfall 6.4 für mehrachsige Linearsysteme in Auslegerbauweise. | 该装配体由多个电机驱动的直线模组（X、Y、Z 轴）组成，这表明它具有搬运操作功能（S1：是）。装配体具有三个平移轴（T=3），没有旋转轴（R=0）。根据运动学决策矩阵（R=0，T&gt;=2），它属于“情形 B”。在龙门判定中，条件 (a)（轴相互正交，形成笛卡尔工作空间）和 (b)（至少两个水平轴）均满足。然而，无法明确确认条件 (c)：“第一个水平基轴（X 轴）采用双侧导向和支承（龙门／桥式结构）。”资料将“Pick and Place links X-Achse”（左侧取放机构 X 轴）列为单独模组，且仅在 Y 轴和 Z 轴上明确使用“Portal”一词，并未说明 X 轴是双侧导向的基轴。由于至少一个龙门判定条件（c）不满足，该装配体被归为“组合单元”（情形 B 的规则：至少一个条件为“否”时）。这也符合边界情形 6.4 中关于悬臂式多轴直线系统的规定。 |


<a id="bg-0804ky5559"></a>

## 3. 0804KY5559｜E2

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 3 |
| C | SAP Nr | 0804KY5559 |
| S | Teamcenter | AS00221429 |
| T | Datensatz | 115 BG |
| AA | Register (R2) | E2 |

Excel 第 10–11 行，共 2 条 Label；下图对应本节全部记录。

[![0804KY5559（Excel D10–D11）](figures/jonas_review_e2_e1/0804KY5559.png)](figures/jonas_review_e2_e1/0804KY5559.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 10 | Greifer | ja (9/10) | ja (81/83) | nein | Label 1 |
| 11 | Kombinierte Einheit | ja (1/10) | ja (2/83) | ja | weitere Klasse |

### Excel 第 10 行｜Greifer

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besitzt keine translatorische oder rotatorische Hauptachse (R=0, T=0). Ihre Hauptfunktion ist das Greifen, was durch die zwei verbauten Parallelgreifer (PGN-plus) in der Stückliste und der technischen Zeichnung belegt ist. Die ebenfalls verbaute Ausgleichseinheit (AGE-XY) ist ein passives Element und zählt nicht als Aktor. Gemäß Entscheidungsregel S3 (Fall A) wird eine Handhabungsbaugruppe mit R=0, T=0 und einer Greiffunktion als 'Greifer' klassifiziert. | 该装配体没有平移主轴或旋转主轴（R=0，T=0）。其主要功能是夹持，物料清单和技术图纸中安装的两个平行夹爪（PGN-plus）可证明这一点。同样安装在其中的补偿单元（AGE-XY）是被动元件，不计为执行器。根据决策规则 S3（情形 A），具有夹持功能且 R=0、T=0 的搬运操作装配体被归为“夹爪”。 |


### Excel 第 11 行｜Kombinierte Einheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe integriert ein primäres Greifmodul (Stückliste Pos. 0101: Parallelgreifer PGN-plus) mit einem separaten Modul zur Positions- und Winkellagekorrektur (Stückliste Pos. 0100: Ausgleichseinheit AGE-XY). Die Integration dieser zwei unterschiedlichen Funktionsmodule definiert die Baugruppe als Kombinierte Einheit. | 该装配体将主要夹持模组（物料清单位置号 0101：PGN-plus 平行夹爪）与一个独立的位置及角度姿态校正模组（物料清单位置号 0100：AGE-XY 补偿单元）集成在一起。这两个不同功能模组的集成，使该装配体被定义为组合单元。 |


<a id="bg-0804kr6993"></a>

## 4. 0804KR6993｜E2

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 4 |
| C | SAP Nr | 0804KR6993 |
| S | Teamcenter | AS00156452 |
| T | Datensatz | 115 BG |
| AA | Register (R2) | E2 |

Excel 第 12–13 行，共 2 条 Label；下图对应本节全部记录。

[![0804KR6993（Excel D12–D13）](figures/jonas_review_e2_e1/0804KR6993.png)](figures/jonas_review_e2_e1/0804KR6993.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 12 | Lineareinheit | ja (9/10) | ja (83/83) | nein | Label 1 |
| 13 | Multi-Achs-System (Gantry) | ja (1/10) | nein (0/83) | ja | weitere Klasse |

### Excel 第 12 行｜Lineareinheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe realisiert eine rein translatorische Bewegung entlang einer vertikalen Achse. Der Antrieb erfolgt durch einen einzelnen Pneumatikzylinder (Pos. 100). Es ist keine rotatorische Achse vorhanden. Gemäß der Kinematik-Matrix ergibt sich aus R=0 und T=1 die Klasse 'Lineareinheit'. | 该装配体沿一个竖直轴实现纯平移运动，由单个气缸（位置号 100）驱动，不存在旋转轴。根据运动学矩阵，R=0、T=1 对应“直线单元”类别。 |


### Excel 第 13 行｜Multi-Achs-System (Gantry)

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Nur von einem menschlichen Annotator markiert; es liegt keine Begründung vor und die Klasse wurde von keinem LLM vergeben. | 仅由一名人工标注者选中；没有相应理由，也没有任何 LLM 给出该类别。 |


<a id="bg-0804lh5422"></a>

## 5. 0804LH5422｜E2

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 5 |
| C | SAP Nr | 0804LH5422 |
| S | Teamcenter | AS00289859 |
| T | Datensatz | 115 BG |
| AA | Register (R2) | E2 |

Excel 第 14–17 行，共 4 条 Label；下图对应本节全部记录。

[![0804LH5422（Excel D14–D17）](figures/jonas_review_e2_e1/0804LH5422.png)](figures/jonas_review_e2_e1/0804LH5422.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 14 | Lineareinheit | ja (3/10) | nein (0/83) | ja | weitere Klasse |
| 15 | Greifer | ja (2/10) | nein (0/83) | ja | weitere Klasse |
| 16 | Multi-Achs-System (Gantry) | nein (0/10) | ja (2/83) | ja | weitere Klasse |
| 17 | Kombinierte Einheit | ja (5/10) | ja (81/83) | nein | Label 1 |

### Excel 第 14 行｜Lineareinheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Nur von 3 menschlichen Annotatoren markiert; es liegt keine Begründung vor und die Klasse wurde von keinem LLM vergeben. | 仅由 3 名人工标注者选中；没有相应理由，也没有任何 LLM 给出该类别。 |


### Excel 第 15 行｜Greifer

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Nur von 2 menschlichen Annotatoren markiert; es liegt keine Begründung vor und die Klasse wurde von keinem LLM vergeben. | 仅由 2 名人工标注者选中；没有相应理由，也没有任何 LLM 给出该类别。 |


### Excel 第 16 行｜Multi-Achs-System (Gantry)

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besteht aus zwei translatorischen Achsen (T=2), die durch die in der Stückliste (Pos. 0101, 0102) identifizierten Kompaktschlitten (SMC Serie MXS) realisiert werden, und keiner rotatorischen Achse (R=0). Dies ermöglicht die Positionierung in einem kartesischen Arbeitsraum und erfüllt die Kriterien für ein Gantry (R=0, T&gt;=2). Die Hauptfunktion ist die Handhabung mittels des angebauten Parallelgreifers (SMC Serie MHZ2, Pos. 0100). | 该装配体具有两个平移轴（T=2），由物料清单（位置号 0101、0102）中识别出的紧凑型滑台（SMC MXS 系列）实现，没有旋转轴（R=0）。这种结构能够在笛卡尔工作空间中进行定位，并满足龙门的判定条件（R=0，T&gt;=2）。其主要功能是通过安装在其上的平行夹爪（SMC MHZ2 系列，位置号 0100）执行搬运操作。 |


### Excel 第 17 行｜Kombinierte Einheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besitzt zwei translatorische Achsen (zwei orthogonale Kompaktschlitten der Serie MXS) und keine rotatorische Achse (R=0, T=2). Dies führt zu Fall B des Entscheidungsablaufs. Der Gantry-Test (Schritt S3) schlägt fehl, da Kriterium (c) nicht erfüllt ist: Die horizontale Basisachse ist einseitig an der Vertikalstruktur befestigt und nicht beidseitig geführt (Auslegerbauweise). Gemäß Regel 6.4 wird ein solches mehrachsiges Linearsystem als 'Kombinierte Einheit' klassifiziert. | 该装配体具有两个平移轴（两个相互正交的 MXS 系列紧凑型滑台），没有旋转轴（R=0，T=2），因此进入决策流程的情形 B。龙门判定（步骤 S3）未通过，因为条件 (c) 不满足：水平基轴以单侧方式固定在竖直结构上，并非双侧导向（悬臂式结构）。根据规则 6.4，这种多轴直线系统被归为“组合单元”。 |


<a id="bg-0804kz5637"></a>

## 6. 0804KZ5637｜E2

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 6 |
| C | SAP Nr | 0804KZ5637 |
| S | Teamcenter | AS00212374 |
| T | Datensatz | 115 BG |
| AA | Register (R2) | E2 |

Excel 第 18–19 行，共 2 条 Label；下图对应本节全部记录。

[![0804KZ5637（Excel D18–D19）](figures/jonas_review_e2_e1/0804KZ5637.png)](figures/jonas_review_e2_e1/0804KZ5637.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 18 | Greifer | ja (9/10) | ja (83/83) | nein | Label 1 |
| 19 | Kombinierte Einheit | ja (1/10) | nein (0/83) | ja | weitere Klasse |

### Excel 第 18 行｜Greifer

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besitzt keine translatorische oder rotatorische Hauptachse (R=0, T=0). Gemäß den technischen Zeichnungen (Benennung 'Greifer') und Stücklisten (Pos. 'Greifereinheit', 'Sauggreifer') ist die Hauptfunktion das Greifen und Halten eines Werkstücks. Dies führt nach dem Entscheidungsablauf (Fall A: R=0, T=0 mit Greiffunktion) eindeutig zur Klassifizierung als 'Greifer'. | 该装配体没有平移主轴或旋转主轴（R=0，T=0）。根据技术图纸（名称“Greifer”，即夹爪）和物料清单（条目“Greifereinheit”，即夹爪单元；“Sauggreifer”，即真空吸盘），其主要功能是抓取并保持工件。根据决策流程（情形 A：R=0、T=0，具有夹持功能），它明确被归为“夹爪”。 |


### Excel 第 19 行｜Kombinierte Einheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Nur von einem menschlichen Annotator markiert; es liegt keine Begründung vor und die Klasse wurde von keinem LLM vergeben. | 仅由一名人工标注者选中；没有相应理由，也没有任何 LLM 给出该类别。 |


<a id="bg-0804ay8008"></a>

## 7. 0804AY8008｜E2

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 7 |
| C | SAP Nr | 0804AY8008 |
| S | Teamcenter | AS90102714 |
| T | Datensatz | 115 BG |
| AA | Register (R2) | E2 |

Excel 第 20–22 行，共 3 条 Label；下图对应本节全部记录。

[![0804AY8008（Excel D20–D22）](figures/jonas_review_e2_e1/0804AY8008.png)](figures/jonas_review_e2_e1/0804AY8008.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 20 | Lineareinheit | ja (1/10) | nein (0/83) | ja | weitere Klasse |
| 21 | Multi-Achs-System (Gantry) | ja (3/10) | ja (1/83) | ja | weitere Klasse |
| 22 | Kombinierte Einheit | ja (6/10) | ja (82/83) | nein | Label 1 |

### Excel 第 20 行｜Lineareinheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Nur von einem menschlichen Annotator markiert; es liegt keine Begründung vor und die Klasse wurde von keinem LLM vergeben. | 仅由一名人工标注者选中；没有相应理由，也没有任何 LLM 给出该类别。 |


### Excel 第 21 行｜Multi-Achs-System (Gantry)

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe ist ein kartesisches Mehrachs-Positioniersystem mit mindestens zwei orthogonalen translatorischen Achsen (T &gt;= 2) und keine Rotationsachsen (R = 0). Die technischen Zeichnungen und CAD-Bilder zeigen: (a) Orthogonal angeordnete Linearachsen (X-, Y- und Z-Richtung), die einen kartesischen Arbeitsraum aufspannen; (b) Mindestens zwei horizontal ausgerichtete Achsen (X- und Y-Richtung); (c) Eine beidseitig geführte und gelagerte Portal-/Brückenstruktur (erste horizontale X-Achse mit symmetrischen Führungsschienen und Lagern an beiden Seiten). Die Stückliste und Funktionsbeschreibung belegen pneumatische und elektromechanische Antriebe für die translatorischen Achsen. Der Greifer am Endeffektor ist kein separater Freiheitsgrad, sondern ein Endeffektor an der Z-Achse. Alle drei Gantry-Test-Kriterien sind erfüllt. | 该装配体是一个笛卡尔多轴定位系统，至少具有两个相互正交的平移轴（T &gt;= 2），没有旋转轴（R = 0）。技术图纸和 CAD 图像显示：(a) 直线轴沿 X、Y、Z 方向相互正交布置，形成笛卡尔工作空间；(b) 至少两个轴（X 和 Y 方向）水平布置；(c) 存在采用双侧导向和支承的龙门／桥式结构（第一个水平 X 轴两侧具有对称的导轨和支承）。物料清单和功能说明证实，平移轴采用气动及机电驱动。末端执行器处的夹爪不是独立自由度，而是安装在 Z 轴上的末端执行器。全部三个龙门判定条件均满足。 |


### Excel 第 22 行｜Kombinierte Einheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besitzt eine Rotationsachse (R=1 aus Schwenkgreifer Pos. 102) und zwei translatorische Achsen (T=2 aus Portalmodul Pos. 100 und Kompaktschlitten Pos. 101). Gemäß der Entscheidungsmatrix (R=1, T&gt;=2) wird die Baugruppe als 'Kombinierte Einheit' klassifiziert. | 该装配体具有一个旋转轴（R=1，来自位置号 102 的旋转夹爪）和两个平移轴（T=2，来自位置号 100 的龙门模组和位置号 101 的紧凑型滑台）。根据决策矩阵（R=1，T&gt;=2），该装配体被归为“组合单元”。 |


<a id="bg-0804du5323"></a>

## 8. 0804DU5323｜E2

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 8 |
| C | SAP Nr | 0804DU5323 |
| S | Teamcenter | AS90495989/00 |
| T | Datensatz | 115 BG |
| AA | Register (R2) | E2 |

Excel 第 23–24 行，共 2 条 Label；下图对应本节全部记录。

[![0804DU5323（Excel D23–D24）](figures/jonas_review_e2_e1/0804DU5323.png)](figures/jonas_review_e2_e1/0804DU5323.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 23 | Lineareinheit | ja (1/10) | nein (0/83) | ja | weitere Klasse |
| 24 | Multi-Achs-System (Gantry) | ja (9/10) | ja (83/83) | nein | Label 1 |

### Excel 第 23 行｜Lineareinheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Nur von einem menschlichen Annotator markiert; es liegt keine Begründung vor und die Klasse wurde von keinem LLM vergeben. | 仅由一名人工标注者选中；没有相应理由，也没有任何 LLM 给出该类别。 |


### Excel 第 24 行｜Multi-Achs-System (Gantry)

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besitzt drei translatorische Achsen (T=3, X/Y/Z) und keine rotatorische Achse (R=0). Der Gantry-Test (Abschnitt 4, Schritt S3) ist bestanden: (a) Die Achsen sind orthogonal angeordnet, (b) zwei Achsen (X und Y) sind horizontal ausgerichtet und (c) die Basisachse (X-Achse) ist gemäß technischer Zeichnung und 3D-Bildern beidseitig geführt und gelagert (Portalstruktur). | 该装配体具有三个平移轴（T=3，X/Y/Z），没有旋转轴（R=0）。龙门判定（第 4 节，步骤 S3）通过：(a) 各轴相互正交布置；(b) 两个轴（X 和 Y）水平布置；(c) 根据技术图纸和 3D 图像，基轴（X 轴）采用双侧导向和支承（龙门结构）。 |


<a id="bg-0804gv7647"></a>

## 9. 0804GV7647｜E2

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 9 |
| C | SAP Nr | 0804GV7647 |
| S | Teamcenter | AS90294354 |
| T | Datensatz | 115 BG |
| AA | Register (R2) | E2 |

Excel 第 25–28 行，共 4 条 Label；下图对应本节全部记录。

[![0804GV7647（Excel D25–D28）](figures/jonas_review_e2_e1/0804GV7647.png)](figures/jonas_review_e2_e1/0804GV7647.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 25 | Lineareinheit | ja (2/10) | ja (1/83) | ja | weitere Klasse |
| 26 | Greifer | ja (1/10) | nein (0/83) | ja | weitere Klasse |
| 27 | Multi-Achs-System (Gantry) | ja (1/10) | ja (1/83) | ja | weitere Klasse |
| 28 | Kombinierte Einheit | ja (6/10) | ja (81/83) | nein | Label 1 |

### Excel 第 25 行｜Lineareinheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besitzt eine translatorische Achse (T=1) und keine rotatorische Achse (R=0). Der Greifer (Pos. 100) ist ein Endeffektor und zählt nicht als Hauptachse. Die Hauptfunktion ist Handhabung (linearer Transport). | 该装配体具有一个平移轴（T=1），没有旋转轴（R=0）。夹爪（位置号 100）是末端执行器，不计为主轴。其主要功能是搬运（直线输送）。 |


### Excel 第 26 行｜Greifer

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Nur von einem menschlichen Annotator markiert; es liegt keine Begründung vor und die Klasse wurde von keinem LLM vergeben. | 仅由一名人工标注者选中；没有相应理由，也没有任何 LLM 给出该类别。 |


### Excel 第 27 行｜Multi-Achs-System (Gantry)

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe verfügt über mindestens zwei translatorische Achsen (Stückliste Pos. 114: Linearachse, Pos. 125: Präzisionsmodul) und keine rotatorische Achse (R=0, T&gt;=2). Die Anordnung einer langen Horizontalachse mit einer daran verfahrbaren Vertikalachse, an deren Ende ein Greifer (Pos. 100) montiert ist, entspricht einer typischen Portalbauweise und erfüllt somit den Gantry-Test. | 该装配体至少具有两个平移轴（物料清单位置号 114：直线轴；位置号 125：精密模组），没有旋转轴（R=0，T&gt;=2）。一条较长的水平轴配合可沿其移动的竖直轴，且竖直轴末端安装有夹爪（位置号 100），这种布置符合典型的龙门结构，因此通过龙门判定。 |


### Excel 第 28 行｜Kombinierte Einheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besitzt drei translatorische Achsen (R=0, T=3), die einen kartesischen Arbeitsraum aufspannen. Es handelt sich jedoch nicht um ein Gantry, da die horizontale Basisachse (CKK-110) in Auslegerbauweise (einseitig geführt) und nicht als Portal ausgeführt ist. Gemäß Regel 6.4 für Mehrachssysteme in Auslegerbauweise ist die Klassifizierung 'Kombinierte Einheit' korrekt. | 该装配体具有三个平移轴（R=0，T=3），形成笛卡尔工作空间。但它不是龙门，因为水平基轴（CKK-110）采用悬臂式结构（单侧导向），而非龙门结构。根据规则 6.4 关于悬臂式多轴系统的规定，将其归为“组合单元”是正确的。 |


<a id="bg-0804eb6690"></a>

## 10. 0804EB6690｜E2

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 10 |
| C | SAP Nr | 0804EB6690 |
| S | Teamcenter | AS90347860 |
| T | Datensatz | 115 BG |
| AA | Register (R2) | E2 |

Excel 第 29–31 行，共 3 条 Label；下图对应本节全部记录。

[![0804EB6690（Excel D29–D31）](figures/jonas_review_e2_e1/0804EB6690.png)](figures/jonas_review_e2_e1/0804EB6690.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 29 | Rotationseinheit | ja (5/10) | ja (31/83) | ja | weitere Klasse |
| 30 | Greifer | nein (0/10) | ja (14/83) | ja | weitere Klasse |
| 31 | Kombinierte Einheit | ja (5/10) | ja (38/83) | nein | Label 1 |

### Excel 第 29 行｜Rotationseinheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Schritt 1: Benennung 'Rotationseinheit/Drehmodul' bezeichnet aktive Handhabung, kein Namens-Veto (kein Halter/Gestell). Schritt 2: Hauptaktor ist die Schwenkeinheit SRU-plus 20 (Pos. 0104), ein pneumatischer Schwenkantrieb 90° zum Drehen des Produkts (Ventilfeder) -&gt; R=1. Der Kompaktschlitten (0102, Hub=30) betätigt gemäß Zeichnung die Greiferbewegung/Ausheben und ist untergeordnete Hilfsfunktion; die Winkelgreifer (0105) sind interne Greifmechanik und zählen nicht als T. Somit T=0. Schritt 3: R=1, T=0 ergibt 'Rotationseinheit'. | 步骤 1：名称“Rotationseinheit/Drehmodul”（旋转单元／旋转模组）表示主动的搬运操作，名称不触发否决条件（不是支架／机架）。步骤 2：主要执行器是 SRU-plus 20 摆转单元（位置号 0104），它是一个用于将产品（气门弹簧）旋转 90° 的气动摆转驱动装置，因此 R=1。根据图纸，紧凑型滑台（0102，行程=30）用于驱动夹持运动／顶升，属于次要辅助功能；角向夹爪（0105）属于内部夹持机构，不计入 T。因此 T=0。步骤 3：R=1、T=0 对应“旋转单元”。 |


### Excel 第 30 行｜Greifer

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besitzt keine translatorischen oder rotatorischen Hauptachsen (R=0, T=0). Gemäß Entscheidungsablauf (Fall A) wird bei R=0, T=0 und vorhandener Greiffunktion (hier: explizit als '2-Finger-Radialgreifer' bezeichnet) die Klasse 'Greifer' zugewiesen. Die interne Aktorik zum Öffnen und Schließen der Backen zählt nicht als Hauptachse. | 该装配体没有平移主轴或旋转主轴（R=0，T=0）。根据决策流程（情形 A），当 R=0、T=0 且具有夹持功能时（此处明确称为“双指径向夹爪”），应归为“夹爪”。用于夹爪开合的内部驱动机构不计为主轴。 |


### Excel 第 31 行｜Kombinierte Einheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besitzt eine translatorische Achse (Hub, T=1), realisiert durch den Kompaktschlitten (Pos. 0102), und eine rotatorische Achse (Schwenken, R=1), realisiert durch die Schwenkeinheit (Pos. 0104). Gemäß der Kinematik-Matrix (R=1, T=1) und dem Grenzfalle 6.3 (Hub-Schwenk-Einheit) ist die Klassifizierung eindeutig. | 该装配体具有一个平移轴（升降，T=1），由紧凑型滑台（位置号 0102）实现；还具有一个旋转轴（摆转，R=1），由摆转单元（位置号 0104）实现。根据运动学矩阵（R=1，T=1）和边界情形 6.3（升降摆转单元），其分类是明确的。 |


<a id="bg-0804306221"></a>

## 11. 0804306221｜E2

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 11 |
| C | SAP Nr | 0804306221 |
| S | Teamcenter | AS90101734 |
| T | Datensatz | 115 BG |
| AA | Register (R2) | E2 |

Excel 第 32–33 行，共 2 条 Label；下图对应本节全部记录。

[![0804306221（Excel D32–D33）](figures/jonas_review_e2_e1/0804306221.png)](figures/jonas_review_e2_e1/0804306221.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 32 | Multi-Achs-System (Gantry) | ja (4/10) | ja (57/83) | ja | weitere Klasse |
| 33 | Kombinierte Einheit | ja (6/10) | ja (26/83) | nein | Label 1 |

### Excel 第 32 行｜Multi-Achs-System (Gantry)

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besitzt drei translatorische Achsen (X, Y, Z) und keine rotatorische Achse (R=0, T=3). Dies führt gemäß Entscheidungsmatrix zu Fall B. Der Gantry-Test wird bestanden: (a) Die Achsen sind orthogonal angeordnet, (b) zwei Achsen (X, Y) sind horizontal, und (c) die Basisachse (X-Achse) ist laut technischer Zeichnung und CAD-Modell beidseitig gelagert (Portalstruktur). Alle drei Kriterien sind erfüllt. | 该装配体具有三个平移轴（X、Y、Z），没有旋转轴（R=0，T=3）。根据决策矩阵，这对应情形 B。龙门判定通过：(a) 各轴相互正交布置；(b) 两个轴（X、Y）为水平轴；(c) 根据技术图纸和 CAD 模型，基轴（X 轴）采用双侧支承（龙门结构）。全部三个条件均满足。 |


### Excel 第 33 行｜Kombinierte Einheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Schritt 1: Aktive Handhabung ('Portal', 'gantry'). Schritt 2: Die Stückliste und das Rexroth-Angebot belegen drei translatorische Achsen (2x elektrisch X/Y, 1x pneumatisch Z), somit T=3. Es gibt keine rotatorischen Antriebe, R=0. Schritt 3: R=0, T&gt;=2 führt zu Fall B. Schritt 4: Der Gantry-Test scheitert, da Bedingung (c) 'Beidseitige Portalbauweise' laut Zeichnung nicht erfüllt ist (Ausleger-Bauweise). Daher Klassifizierung als 'Kombinierte Einheit'. | 步骤 1：主动搬运操作（名称“Portal”“gantry”，均指龙门）。步骤 2：物料清单和 Rexroth 报价文件证实，装配体具有三个平移轴（X/Y 两个电动轴、Z 一个气动轴），因此 T=3。没有旋转驱动装置，R=0。步骤 3：R=0、T&gt;=2 对应情形 B。步骤 4：龙门判定未通过，因为根据图纸，条件 (c)“双侧支承的龙门结构”不满足（采用悬臂式结构）。因此归为“组合单元”。 |


<a id="bg-0804kz9209"></a>

## 12. 0804KZ9209｜E2

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 12 |
| C | SAP Nr | 0804KZ9209 |
| S | Teamcenter | AS00231833 |
| T | Datensatz | 115 BG |
| AA | Register (R2) | E2 |

Excel 第 34–35 行，共 2 条 Label；下图对应本节全部记录。

[![0804KZ9209（Excel D34–D35）](figures/jonas_review_e2_e1/0804KZ9209.png)](figures/jonas_review_e2_e1/0804KZ9209.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 34 | Lineareinheit | ja (9/10) | ja (83/83) | nein | Label 1 |
| 35 | Multi-Achs-System (Gantry) | ja (1/10) | nein (0/83) | ja | weitere Klasse |

### Excel 第 34 行｜Lineareinheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe realisiert eine rein translatorische Bewegung entlang einer vertikalen Achse. Anhand der Stückliste (Pos. 0100: 'compressed-air cylinder') und der technischen Zeichnung ('25 Hub max.') wird ein einzelner Pneumatikzylinder als Hauptantrieb identifiziert. Es sind keine rotatorischen Achsen vorhanden. Gemäß der Kinematik-Entscheidungsmatrix ergibt sich aus R=0 und T=1 die Klasse 'Lineareinheit'. | 该装配体沿一个竖直轴实现纯平移运动。根据物料清单（位置号 0100：“compressed-air cylinder”，即气缸）和技术图纸（“25 Hub max.”，即最大行程 25），可识别出单个气缸作为主驱动。装配体没有旋转轴。根据运动学决策矩阵，R=0、T=1 对应“直线单元”类别。 |


### Excel 第 35 行｜Multi-Achs-System (Gantry)

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Nur von einem menschlichen Annotator markiert; es liegt keine Begründung vor und die Klasse wurde von keinem LLM vergeben. | 仅由一名人工标注者选中；没有相应理由，也没有任何 LLM 给出该类别。 |


<a id="bg-0804dn9616"></a>

## 13. 0804DN9616｜E2

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 13 |
| C | SAP Nr | 0804DN9616 |
| S | Teamcenter | AS90430781 |
| T | Datensatz | 115 BG |
| AA | Register (R2) | E2 |

Excel 第 36–38 行，共 3 条 Label；下图对应本节全部记录。

[![0804DN9616（Excel D36–D38）](figures/jonas_review_e2_e1/0804DN9616.png)](figures/jonas_review_e2_e1/0804DN9616.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 36 | Lineareinheit | nein (0/5) | ja (15/83) | ja | weitere Klasse |
| 37 | Multi-Achs-System (Gantry) | ja (4/5) | ja (68/83) | nein | Label 1 |
| 38 | Kombinierte Einheit | ja (1/5) | nein (0/83) | ja | weitere Klasse |

### Excel 第 36 行｜Lineareinheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe ist ein kolbenstangenloser Zylinder mit integrierter Führung. Sie ermöglicht eine Bewegung entlang genau einer translatorischen Achse und besitzt keine rotatorische Achse (R=0, T=1). Die Klassifizierung erfolgt direkt über die Kinematik-Entscheidungsmatrix. | 该装配体是一个带集成导向机构的无杆气缸。它恰好能够沿一个平移轴运动，没有旋转轴（R=0，T=1）。直接根据运动学决策矩阵进行分类。 |


### Excel 第 37 行｜Multi-Achs-System (Gantry)

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besitzt drei translatorische Achsen (T=3, X-Y-Z) und keine rotatorische Achse (R=0). Die Anwendung des Gantry-Tests (Fall B) ist positiv: (a) Die Achsen sind orthogonal und spannen einen kartesischen Arbeitsraum auf. (b) Zwei Achsen (X, Y) sind horizontal ausgerichtet. (c) Die Basisachse (X-Achse) ist gemäß den 3D-Ansichten und Zeichnungen beidseitig als Portalbrücke geführt. Die Klassifizierung wird zudem durch die Benennung 'gantry' und 'Portal' in der Stückliste und im Angebot explizit bestätigt. | 该装配体具有三个平移轴（T=3，X-Y-Z），没有旋转轴（R=0）。龙门判定（情形 B）的结果为通过：(a) 各轴相互正交，形成笛卡尔工作空间；(b) 两个轴（X、Y）水平布置；(c) 根据 3D 视图和图纸，基轴（X 轴）以龙门桥架形式采用双侧导向。此外，物料清单和报价文件中的名称“gantry”和“Portal”（均指龙门）也明确印证了这一分类。 |


### Excel 第 38 行｜Kombinierte Einheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Nur von einem menschlichen Annotator markiert; es liegt keine Begründung vor und die Klasse wurde von keinem LLM vergeben. | 仅由一名人工标注者选中；没有相应理由，也没有任何 LLM 给出该类别。 |


<a id="bg-0804ce5532"></a>

## 14. 0804CE5532｜E2

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 14 |
| C | SAP Nr | 0804CE5532 |
| S | Teamcenter | AS90000201 |
| T | Datensatz | 115 BG |
| AA | Register (R2) | E2 |

Excel 第 39–42 行，共 4 条 Label；下图对应本节全部记录。

[![0804CE5532（Excel D39–D42）](figures/jonas_review_e2_e1/0804CE5532.png)](figures/jonas_review_e2_e1/0804CE5532.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 39 | Lineareinheit | ja (3/10) | ja (5/83) | ja | weitere Klasse |
| 40 | Multi-Achs-System (Gantry) | ja (2/10) | ja (2/83) | ja | weitere Klasse |
| 41 | Kombinierte Einheit | ja (4/10) | ja (76/83) | nein | Label 1 |
| 42 | Keine der verfügbaren Klassen | ja (1/10) | nein (0/83) | ja | weitere Klasse |

### Excel 第 39 行｜Lineareinheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besteht aus einem pneumatischen Schlitzzylinder (Pos. 100, R480.154.424) und einem Kompaktschlitten (Pos. 105, 821.406.380), die eine einzelne translatorische Achse (T=1) für eine vertikale Bewegung bilden. Ein Parallelgreifer (Pos. 106, F03C.F03.329) ist als Endeffektor an dieser Achse montiert. Es sind keine rotatorischen Aktoren vorhanden (R=0). Gemäß den Klassifizierungsregeln (R=0, T=1) und dem Grenzfall 6.1 (Greifer an einer linearen Hubachse montiert, wobei der Greifer ein Endeffektor ist und nicht als Hauptachse zählt) wird die Baugruppe als Lineareinheit klassifiziert. | 该装配体由一个气动开槽式气缸（位置号 100，R480.154.424）和一个紧凑型滑台（位置号 105，821.406.380）组成，两者构成一条用于竖直运动的平移轴（T=1）。平行夹爪（位置号 106，F03C.F03.329）作为末端执行器安装在该轴上。装配体没有旋转执行器（R=0）。根据分类规则（R=0，T=1）以及边界情形 6.1（夹爪安装在直线升降轴上，夹爪属于末端执行器，不计为主轴），该装配体被归为直线单元。 |


### Excel 第 40 行｜Multi-Achs-System (Gantry)

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besteht aus zwei orthogonal angeordneten translatorischen Achsen (T=2) und keiner rotatorischen Achse (R=0). Die Stückliste (Pos. 100: Schlitzzylinder RTC-HD, Pos. 105: Minischlitten MSC) und die technischen Zeichnungen belegen eindeutig den Aufbau als 2-Achs-Portal zur Positionierung eines Greifers (Pos. 106) in einem kartesischen Arbeitsraum. Dies erfüllt den Gantry-Test (R=0, T&gt;=2). | 该装配体具有两个相互正交布置的平移轴（T=2），没有旋转轴（R=0）。物料清单（位置号 100：RTC-HD 开槽式气缸；位置号 105：MSC 微型滑台）和技术图纸明确证实，它采用双轴龙门结构，在笛卡尔工作空间中对夹爪（位置号 106）进行定位。因此满足龙门判定（R=0，T&gt;=2）。 |


### Excel 第 41 行｜Kombinierte Einheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besitzt zwei translatorische Achsen und keine rotatorische Achse (R=0, T=2). Sie erfüllt nicht die Kriterien für ein Gantry (Auslegerbauweise statt Portal), daher wird sie gemäß Fall B und Grenzfall 6.4 als 'Kombinierte Einheit' klassifiziert. | 该装配体具有两个平移轴，没有旋转轴（R=0，T=2）。它不满足龙门的判定条件（采用悬臂式结构，而非龙门结构），因此根据情形 B 和边界情形 6.4 被归为“组合单元”。 |


### Excel 第 42 行｜Keine der verfügbaren Klassen

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Nur von einem menschlichen Annotator markiert; es liegt keine Begründung vor und die Klasse wurde von keinem LLM vergeben. | 仅由一名人工标注者选中；没有相应理由，也没有任何 LLM 给出该类别。 |


<a id="bg-0804fu6515"></a>

## 15. 0804FU6515｜E2

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 15 |
| C | SAP Nr | 0804FU6515 |
| S | Teamcenter | AS90303031 |
| T | Datensatz | 115 BG |
| AA | Register (R2) | E2 |

Excel 第 43–45 行，共 3 条 Label；下图对应本节全部记录。

[![0804FU6515（Excel D43–D45）](figures/jonas_review_e2_e1/0804FU6515.png)](figures/jonas_review_e2_e1/0804FU6515.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 43 | Multi-Achs-System (Gantry) | ja (4/10) | nein (0/83) | ja | weitere Klasse |
| 44 | Roboter | nein (0/10) | ja (1/83) | ja | weitere Klasse |
| 45 | Kombinierte Einheit | ja (6/10) | ja (82/83) | nein | Label 1 |

### Excel 第 43 行｜Multi-Achs-System (Gantry)

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Nur von 4 menschlichen Annotatoren markiert; es liegt keine Begründung vor und die Klasse wurde von keinem LLM vergeben. | 仅由 4 名人工标注者选中；没有相应理由，也没有任何 LLM 给出该类别。 |


### Excel 第 44 行｜Roboter

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe ist ein mehrachsiges System mit zwei translatorischen Achsen (T=2, Pos. 100, 101) und einer rotatorischen Achse (R=1, Pos. 105), das mit einem Greifer (Pos. 114) als Endeffektor ausgestattet ist. Diese Konfiguration entspricht der Definition eines kartesischen Roboters (Portalroboters) für Handhabungsaufgaben. | 该装配体是一个多轴系统，具有两个平移轴（T=2，位置号 100、101）和一个旋转轴（R=1，位置号 105），并配有作为末端执行器的夹爪（位置号 114）。这种配置符合用于搬运任务的笛卡尔机器人（龙门机器人）的定义。 |


### Excel 第 45 行｜Kombinierte Einheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besitzt eine rotatorische Achse (R=1, Pos. 105 Schwenkeinheit) und zwei translatorische Achsen (T=2, Pos. 100 und 101 Linearachsen). Der Greifer (Pos. 114) ist ein Endeffektor und wird nicht gezählt. Gemäß der Kinematik-Entscheidungsmatrix (R=1, T&gt;=2) wird die Baugruppe als Kombinierte Einheit klassifiziert. | 该装配体具有一个旋转轴（R=1，位置号 105：摆转单元）和两个平移轴（T=2，位置号 100 和 101：直线轴）。夹爪（位置号 114）是末端执行器，不计入轴数。根据运动学决策矩阵（R=1，T&gt;=2），该装配体被归为组合单元。 |


<a id="bg-0804km9359"></a>

## 16. 0804KM9359｜E2

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 16 |
| C | SAP Nr | 0804KM9359 |
| S | Teamcenter | AS00139165 |
| T | Datensatz | 115 BG |
| AA | Register (R2) | E2 |

Excel 第 46–48 行，共 3 条 Label；下图对应本节全部记录。

[![0804KM9359（Excel D46–D48）](figures/jonas_review_e2_e1/0804KM9359.png)](figures/jonas_review_e2_e1/0804KM9359.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 46 | Lineareinheit | ja (1/10) | nein (0/83) | ja | weitere Klasse |
| 47 | Rotationseinheit | ja (7/10) | ja (43/83) | nein | Label 1 |
| 48 | Kombinierte Einheit | ja (2/10) | ja (40/83) | ja | weitere Klasse |

### Excel 第 46 行｜Lineareinheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Nur von einem menschlichen Annotator markiert; es liegt keine Begründung vor und die Klasse wurde von keinem LLM vergeben. | 仅由一名人工标注者选中；没有相应理由，也没有任何 LLM 给出该类别。 |


### Excel 第 47 行｜Rotationseinheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besteht aus einer zentralen Schwenkeinheit (SRU-plus 63, Pos. 100, Stufe 5) und einem angebauten Parallelgreifer (PGN-plus-P 160, Pos. 100, Stufe 6). Gemäß den Zählregeln wird die Schwenkeinheit als eine Rotationsachse (R=1) und der Greifer als nicht zu zählender Endeffektor gewertet. Es sind keine translatorischen Hauptachsen vorhanden (T=0). Die Kinematik-Entscheidungsmatrix ergibt für R=1 und T=0 die Klasse 'Rotationseinheit'. | 该装配体由一个中央摆转单元（SRU-plus 63，位置号 100，第 5 层级）和安装在其上的平行夹爪（PGN-plus-P 160，位置号 100，第 6 层级）组成。根据计数规则，摆转单元计为一个旋转轴（R=1），夹爪作为末端执行器不计入轴数。装配体没有平移主轴（T=0）。运动学决策矩阵将 R=1、T=0 对应到“旋转单元”类别。 |


### Excel 第 48 行｜Kombinierte Einheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besteht aus einer rotatorischen Achse und einem Greifsystem. Die Stückliste (0804.KM9.359) weist explizit eine Schwenkeinheit (Pos. 100, F03C.G44.287, SRU-plus) und eine Greifereinheit (Pos. 10) mit einem Parallelgreifer (Pos. 100, 3843.AZ5.593, PGN-plus-P) als Hauptkomponenten aus. Die technischen Zeichnungen (0804KM9359) bestätigen die Montage des Greifers auf der Schwenkeinheit. Diese Kombination von mindestens zwei unterschiedlichen Funktionstypen (Rotation und Greifen) klassifiziert die Baugruppe als Kombinierte Einheit. | 该装配体由一个旋转轴和一个夹持系统组成。物料清单（0804.KM9.359）明确列出，主要部件包括一个摆转单元（位置号 100，F03C.G44.287，SRU-plus），以及一个包含平行夹爪（位置号 100，3843.AZ5.593，PGN-plus-P）的夹爪单元（位置号 10）。技术图纸（0804KM9359）证实，夹爪安装在摆转单元上。至少两种不同功能类型（旋转和夹持）的这种组合，使该装配体被归为组合单元。 |


<a id="bg-0804ch8012"></a>

## 17. 0804CH8012｜E2

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 17 |
| C | SAP Nr | 0804CH8012 |
| S | Teamcenter | AS90513297 |
| T | Datensatz | 115 BG |
| AA | Register (R2) | E2 |

Excel 第 49–51 行，共 3 条 Label；下图对应本节全部记录。

[![0804CH8012（Excel D49–D51）](figures/jonas_review_e2_e1/0804CH8012.png)](figures/jonas_review_e2_e1/0804CH8012.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 49 | Lineareinheit | ja (4/10) | nein (0/83) | ja | weitere Klasse |
| 50 | Multi-Achs-System (Gantry) | nein (0/10) | ja (5/83) | ja | weitere Klasse |
| 51 | Kombinierte Einheit | ja (6/10) | ja (78/83) | nein | Label 1 |

### Excel 第 49 行｜Lineareinheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Nur von 4 menschlichen Annotatoren markiert; es liegt keine Begründung vor und die Klasse wurde von keinem LLM vergeben. | 仅由 4 名人工标注者选中；没有相应理由，也没有任何 LLM 给出该类别。 |


### Excel 第 50 行｜Multi-Achs-System (Gantry)

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besteht aus zwei translatorischen Achsen (R=0, T=2) und erfüllt den Gantry-Test. Die Stückliste (Pos. 105: Schlitteneinheit GSU; Pos. 103: Kompaktschlitten MSC) und die Übersichtszeichnung belegen die orthogonale Anordnung einer horizontalen und einer vertikalen Linearachse, was eine typische Portalbauweise darstellt. Am Ende der Kinematik ist ein Greifer (Pos. 100: PGN-plus) montiert. | 该装配体具有两个平移轴（R=0，T=2），并通过龙门判定。物料清单（位置号 105：GSU 滑台单元；位置号 103：MSC 紧凑型滑台）和总览图证实，一条水平直线轴与一条竖直直线轴相互正交布置，形成典型的龙门结构。运动链末端安装有夹爪（位置号 100：PGN-plus）。 |


### Excel 第 51 行｜Kombinierte Einheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe ist ein Mehrachssystem mit zwei translatorischen Achsen (R=0, T=2). Die Achsen sind orthogonal angeordnet, jedoch ist die Basisachse (Schlitteneinheit GSU) nicht als beidseitig gelagerte Portal-/Brückenstruktur ausgeführt. Der Gantry-Test (Schritt S3, Fall B) ist somit nicht bestanden. Gemäß Grenzfall 6.4 ('Mehrachsiges Linearsystem in Auslegerbauweise') handelt es sich um eine 'Kombinierte Einheit'. | 该装配体是一个具有两个平移轴的多轴系统（R=0，T=2）。各轴相互正交布置，但基轴（GSU 滑台单元）并非采用双侧支承的龙门／桥式结构。因此，龙门判定（步骤 S3，情形 B）未通过。根据边界情形 6.4（“悬臂式多轴直线系统”），它属于“组合单元”。 |


<a id="bg-0804kb7256"></a>

## 18. 0804KB7256｜E2

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 18 |
| C | SAP Nr | 0804KB7256 |
| S | Teamcenter | AS00097350 |
| T | Datensatz | 115 BG |
| AA | Register (R2) | E2 |

Excel 第 52–54 行，共 3 条 Label；下图对应本节全部记录。

[![0804KB7256（Excel D52–D54）](figures/jonas_review_e2_e1/0804KB7256.png)](figures/jonas_review_e2_e1/0804KB7256.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 52 | Rotationseinheit | ja (8/10) | ja (77/83) | nein | Label 1 |
| 53 | Greifer | ja (1/10) | nein (0/83) | ja | weitere Klasse |
| 54 | Kombinierte Einheit | ja (1/10) | ja (6/83) | ja | weitere Klasse |

### Excel 第 52 行｜Rotationseinheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besitzt eine rotatorische Achse (angetrieben durch den Servomotor Pos. 100) und keine translatorische Hauptachse (R=1, T=0). Der montierte Drei-Finger-Greifer (Pos. 108) ist ein Endeffektor und wird gemäß Regelwerk nicht als Hauptachse gezählt. | 该装配体具有一个旋转轴（由位置号 100 的伺服电机驱动），没有平移主轴（R=1，T=0）。安装在其上的三指夹爪（位置号 108）是末端执行器，按规则不计为主轴。 |


### Excel 第 53 行｜Greifer

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Nur von einem menschlichen Annotator markiert; es liegt keine Begründung vor und die Klasse wurde von keinem LLM vergeben. | 仅由一名人工标注者选中；没有相应理由，也没有任何 LLM 给出该类别。 |


### Excel 第 54 行｜Kombinierte Einheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besitzt mindestens eine rotatorische Hauptachse (R&gt;=1, angetrieben durch Servomotor Pos. 001) und eine translatorische Hauptachse für den Vertikalhub (T=1, realisiert durch den Führungszylinder Pos. 100). Gemäß der Kinematik-Entscheidungsmatrix führt die Kombination von rotatorischen und translatorischen Achsen (R&gt;=1, T=1) zur Klassifizierung als 'Kombinierte Einheit'. Dies entspricht dem Anwendungsfall einer Hub-Schwenk-Einheit (Grenzfall 6.3). | 该装配体至少具有一个旋转主轴（R&gt;=1，由位置号 001 的伺服电机驱动），以及一个用于竖直升降的平移主轴（T=1，由位置号 100 的导向气缸实现）。根据运动学决策矩阵，旋转轴与平移轴的组合（R&gt;=1，T=1）使其被归为“组合单元”。这符合升降摆转单元的应用情形（边界情形 6.3）。 |


<a id="bg-0804hx0679"></a>

## 19. 0804HX0679｜E2

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 19 |
| C | SAP Nr | 0804HX0679 |
| S | Teamcenter | AS90052795/01 |
| T | Datensatz | 115 BG |
| AA | Register (R2) | E2 |

Excel 第 55–58 行，共 4 条 Label；下图对应本节全部记录。

[![0804HX0679（Excel D55–D58）](figures/jonas_review_e2_e1/0804HX0679.png)](figures/jonas_review_e2_e1/0804HX0679.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 55 | Rotationseinheit | ja (7/10) | ja (68/83) | nein | Label 1 |
| 56 | Greifer | ja (1/10) | nein (0/83) | ja | weitere Klasse |
| 57 | Roboter | nein (0/10) | ja (1/83) | ja | weitere Klasse |
| 58 | Kombinierte Einheit | ja (2/10) | ja (14/83) | ja | weitere Klasse |

### Excel 第 55 行｜Rotationseinheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besitzt eine zentrale, angetriebene rotatorische Achse zum Schwenken des Arms und keine translatorische Hauptachse (R=1, T=0). Die Aufgabe ist das Drehen oder Takten von Werkstücken zwischen Positionen. | 该装配体具有一个位于中央、带驱动的旋转轴，用于摆转支臂；没有平移主轴（R=1，T=0）。其任务是在不同位置之间旋转工件或对工件进行分度转位。 |


### Excel 第 56 行｜Greifer

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Nur von einem menschlichen Annotator markiert; es liegt keine Begründung vor und die Klasse wurde von keinem LLM vergeben. | 仅由一名人工标注者选中；没有相应理由，也没有任何 LLM 给出该类别。 |


### Excel 第 57 行｜Roboter

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Schritt 1: Die Benennung 'Rotationseinheit' impliziert eine aktive Handhabungsaufgabe, kein Veto. Schritt 2: Die Baugruppe weist eine zentrale rotatorische Achse (R=1) sowie zwei weitere rotatorische Achsen an den Enden der Ausleger auf (R=2), die als primäre Achsen zur Werkstückpositionierung gezählt werden. Somit ergibt sich R &gt;= 2 (konkret R=3). Es sind keine primären translatorischen Achsen erkennbar (T=0). Schritt 3: Die Entscheidungsmatrix (R &gt;= 2, T = 0) führt zur Klassifizierung 'Roboter'. Schritt 4 &amp; 5: Keine anwendbaren Fallunterscheidungen oder Grenzfälle. | 步骤 1：名称“Rotationseinheit”（旋转单元）意味着主动搬运任务，不触发否决条件。步骤 2：该装配体具有一个中央旋转轴（R=1），以及位于悬臂端部的另外两个旋转轴（R=2），这些轴作为用于工件定位的主轴计入。因此得到 R &gt;= 2（具体为 R=3）。没有识别到平移主轴（T=0）。步骤 3：决策矩阵（R &gt;= 2，T = 0）对应“机器人”分类。步骤 4 和 5：没有适用的进一步情形区分或边界情形。 |


### Excel 第 58 行｜Kombinierte Einheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besitzt eine translatorische Achse (vertikaler Hub, T=1) und mindestens eine rotatorische Achse (zwei am Ende montierte Dreheinheiten, R&gt;=1). Gemäß der Entscheidungsmatrix (R&gt;=1, T&gt;=1) und Grenzfall 6.3 (Hub-Schwenk-Einheit) wird die Baugruppe als 'Kombinierte Einheit' klassifiziert. Die Klasse 'Rotationseinheit' (R=1, T=0) ist aufgrund der vorhandenen translatorischen Achse nicht zutreffend. | 该装配体具有一个平移轴（竖直升降，T=1）和至少一个旋转轴（末端安装的两个旋转单元，R&gt;=1）。根据决策矩阵（R&gt;=1，T&gt;=1）和边界情形 6.3（升降摆转单元），该装配体被归为“组合单元”。由于存在平移轴，“旋转单元”（R=1，T=0）类别不适用。 |


<a id="bg-0804kz9488"></a>

## 20. 0804KZ9488｜E2

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 20 |
| C | SAP Nr | 0804KZ9488 |
| S | Teamcenter | AS00231836 |
| T | Datensatz | 115 BG |
| AA | Register (R2) | E2 |

Excel 第 59–62 行，共 4 条 Label；下图对应本节全部记录。

[![0804KZ9488（Excel D59–D62）](figures/jonas_review_e2_e1/0804KZ9488.png)](figures/jonas_review_e2_e1/0804KZ9488.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 59 | Lineareinheit | ja (6/10) | nein (0/83) | ja | weitere Klasse |
| 60 | Rotationseinheit | nein (0/10) | ja (2/83) | ja | weitere Klasse |
| 61 | Roboter | nein (0/10) | ja (1/83) | ja | weitere Klasse |
| 62 | Kombinierte Einheit | ja (4/10) | ja (80/83) | nein | Label 1 |

### Excel 第 59 行｜Lineareinheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Nur von 6 menschlichen Annotatoren markiert; es liegt keine Begründung vor und die Klasse wurde von keinem LLM vergeben. | 仅由 6 名人工标注者选中；没有相应理由，也没有任何 LLM 给出该类别。 |


### Excel 第 60 行｜Rotationseinheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe ist explizit als 'Universalschwenkeinheit' benannt und ihre Hauptfunktion ist das Schwenken/Drehen. Sie besitzt genau eine rotatorische Achse (R=1) und keine translatorischen Achsen (T=0). Gemäß der Kinematik-Entscheidungsmatrix (R=1, T=0) wird diese Konfiguration als 'Rotationseinheit' klassifiziert. Die Datenblätter und technischen Zeichnungen bestätigen die einzelne Rotationsbewegung und das Wirkprinzip (Doppelkolben-Zahnstangen-Ritzel-Prinzip) zur Erzeugung dieser Rotation. | 该装配体明确命名为“Universalschwenkeinheit”（通用摆转单元），其主要功能是摆转／旋转。它恰好具有一个旋转轴（R=1），没有平移轴（T=0）。根据运动学决策矩阵（R=1，T=0），这种配置被归为“旋转单元”。数据表和技术图纸证实，它只执行单一旋转运动，并采用双活塞齿条齿轮原理产生该旋转运动。 |


### Excel 第 61 行｜Roboter

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe ist ein mehrachsiges Handhabungssystem mit einer seriellen Kinematik. Sie besteht aus mindestens einer translatorischen Achse (Linearmodul Pos. 100) und zwei rotatorischen Achsen (Schwenkeinheit Pos. 101 und Greiferdreheinheit Pos. 102), die in der technischen Zeichnung und Stückliste identifiziert wurden. Diese Konfiguration mit mehreren Freiheitsgraden (T&gt;=1, R&gt;=2) zur Positionierung eines Endeffektors (Greifer) entspricht der Definition eines Roboters. | 该装配体是一个采用串联运动学结构的多轴搬运系统。它至少由一个平移轴（位置号 100 的直线模组）和两个旋转轴（位置号 101 的摆转单元、位置号 102 的夹爪旋转单元）组成，这些轴已在技术图纸和物料清单中识别出来。这种用于定位末端执行器（夹爪）的多自由度配置（T&gt;=1，R&gt;=2）符合机器人的定义。 |


### Excel 第 62 行｜Kombinierte Einheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besitzt eine rotatorische Hauptachse (R=1, Schwenkeinheit Pos. 101) und zwei translatorische Hauptachsen (T=2, eine horizontale und eine vertikale Lineareinheit). Gemäß der Kinematik-Entscheidungsmatrix (R=1, T&gt;=2) handelt es sich um eine Kombinierte Einheit. | 该装配体具有一个旋转主轴（R=1，位置号 101 的摆转单元）和两个平移主轴（T=2，分别为一个水平直线单元和一个竖直直线单元）。根据运动学决策矩阵（R=1，T&gt;=2），它属于组合单元。 |


<a id="bg-0804gy2577"></a>

## 21. 0804GY2577｜E2

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 21 |
| C | SAP Nr | 0804GY2577 |
| S | Teamcenter | AS90283974 |
| T | Datensatz | 115 BG |
| AA | Register (R2) | E2 |

Excel 第 63–65 行，共 3 条 Label；下图对应本节全部记录。

[![0804GY2577（Excel D63–D65）](figures/jonas_review_e2_e1/0804GY2577.png)](figures/jonas_review_e2_e1/0804GY2577.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 63 | Lineareinheit | ja (1/10) | nein (0/83) | ja | weitere Klasse |
| 64 | Rotationseinheit | ja (5/10) | ja (2/83) | ja | weitere Klasse |
| 65 | Kombinierte Einheit | ja (4/10) | ja (81/83) | nein | Label 1 |

### Excel 第 63 行｜Lineareinheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Nur von einem menschlichen Annotator markiert; es liegt keine Begründung vor und die Klasse wurde von keinem LLM vergeben. | 仅由一名人工标注者选中；没有相应理由，也没有任何 LLM 给出该类别。 |


### Excel 第 64 行｜Rotationseinheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe ist als Wendevorrichtung/turning unit ausgeführt und dient primär dem Drehen bzw. Wenden eines aufgenommenen Werkstücks um eine definierte Rotationsachse. Erkennbar ist eine zentrale Dreh-/Schwenkachse mit Greif- bzw. Haltefunktion am rotierenden Teil; Greifer- bzw. Klemmbewegungen sind als Endeffektor-/Hilfsfunktionen nicht als zusätzliche Hauptachsen zu zählen. Damit ergibt sich R=1 und T=0, was gemäß Entscheidungsregel eindeutig zur Klasse Rotationseinheit führt. | 该装配体采用翻转装置／翻转单元（Wendevorrichtung/turning unit）的形式，主要用于使已抓取的工件绕一个确定的旋转轴旋转或翻面。可以识别出一个中央旋转／摆转轴，其旋转部分具有夹持或保持功能；夹持或夹紧运动属于末端执行器功能／辅助功能，不应计为额外主轴。因此得到 R=1、T=0，根据决策规则明确对应旋转单元类别。 |


### Excel 第 65 行｜Kombinierte Einheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besitzt eine rotatorische Hauptachse (Schwenkeinheit Pos. 112) und eine translatorische Hauptachse (Pneumatikzylinder Pos. 110). Gemäß der Kinematik-Entscheidungsmatrix ergibt sich aus R=1 und T=1 die Klasse 'Kombinierte Einheit'. Dies entspricht der Funktion einer Hub-Schwenk-Einheit gemäß Grenzfallausschluss 6.3. | 该装配体具有一个旋转主轴（位置号 112 的摆转单元）和一个平移主轴（位置号 110 的气缸）。根据运动学决策矩阵，R=1、T=1 对应“组合单元”类别。这符合边界情形排除规则 6.3 中升降摆转单元的功能。 |


<a id="bg-0804ma9380"></a>

## 22. 0804MA9380｜E2

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 22 |
| C | SAP Nr | 0804MA9380 |
| S | Teamcenter | AS00397895 |
| T | Datensatz | 115 BG |
| AA | Register (R2) | E2 |

Excel 第 66–67 行，共 2 条 Label；下图对应本节全部记录。

[![0804MA9380（Excel D66–D67）](figures/jonas_review_e2_e1/0804MA9380.png)](figures/jonas_review_e2_e1/0804MA9380.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 66 | Lineareinheit | ja (6/7) | ja (83/83) | nein | Label 1 |
| 67 | Keine der verfügbaren Klassen | ja (1/7) | nein (0/83) | ja | weitere Klasse |

### Excel 第 66 行｜Lineareinheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe realisiert eine rein translatorische Hubbewegung. Die zwei Pneumatikzylinder wirken parallel auf eine gemeinsame Führung und zählen gemäß Zählregel als ein einziger translatorischer Aktor (T=1). Es sind keine rotatorischen Achsen vorhanden (R=0). Dies entspricht der Definition einer Lineareinheit. | 该装配体实现纯平移升降运动。两个气缸并联作用于同一个导向机构，根据计数规则，计为单个平移执行器（T=1）。装配体没有旋转轴（R=0）。这符合直线单元的定义。 |


### Excel 第 67 行｜Keine der verfügbaren Klassen

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Nur von einem menschlichen Annotator markiert; es liegt keine Begründung vor und die Klasse wurde von keinem LLM vergeben. | 仅由一名人工标注者选中；没有相应理由，也没有任何 LLM 给出该类别。 |


<a id="bg-0804ft6844"></a>

## 23. 0804FT6844｜E2

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 23 |
| C | SAP Nr | 0804FT6844 |
| S | Teamcenter | AS90412772 |
| T | Datensatz | 115 BG |
| AA | Register (R2) | E2 |

Excel 第 68–71 行，共 4 条 Label；下图对应本节全部记录。

[![0804FT6844（Excel D68–D71）](figures/jonas_review_e2_e1/0804FT6844.png)](figures/jonas_review_e2_e1/0804FT6844.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 68 | Lineareinheit | nein (0/7) | ja (1/83) | ja | weitere Klasse |
| 69 | Greifer | ja (1/7) | ja (10/83) | ja | weitere Klasse |
| 70 | Multi-Achs-System (Gantry) | ja (1/7) | ja (2/83) | ja | weitere Klasse |
| 71 | Kombinierte Einheit | ja (5/7) | ja (70/83) | nein | Label 1 |

### Excel 第 68 行｜Lineareinheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Mini slides DGSL-Baugruppe ist eine pneumatische Lineareinheit mit genau einer translatorischen Bewegungsachse (T=1, R=0). Sie ermöglicht lineare Bewegung und Positionierung entlang einer Richtung durch einen Pneumatikzylinder. Die Stückliste zeigt als Hauptaktor einen integrierten Hubzylinder, der sich axial bewegt. Hilfsfunktionen wie Endpositions-Feinjustage und Schockabsorber sind nicht als separate Achsen zu zählen. Der Endeffektor (optional verbauter Greifer) ist nicht Teil der Baugruppe und daher nicht in der Klassifizierung zu berücksichtigen. Die technischen Zeichnungen und Datenblätter dokumentieren ausschließlich lineare Hub- und Positionierungsbewegungen ohne Rotationskomponenten. Die Baugruppe erfüllt die Definition einer Lineareinheit: linearer Transport und Positionierung entlang genau einer Richtung. | 该 DGSL 微型滑台装配体是一个气动直线单元，恰好具有一个平移运动轴（T=1，R=0）。它通过气缸实现沿一个方向的直线运动和定位。物料清单显示，主要执行器为一个沿轴向运动的集成升降气缸。终端位置微调和缓冲器等辅助功能不应计为独立轴。末端执行器（可选安装的夹爪）不属于该装配体，因此分类时不予考虑。技术图纸和数据表仅记载了直线升降和定位运动，不包含旋转部分。该装配体满足直线单元的定义：恰好沿一个方向进行直线输送和定位。 |


### Excel 第 69 行｜Greifer

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besteht aus einem Parallelgreifer (Pos. 100) mit Greiferbacken (Pos. 1, 2) und hat keine translatorische oder rotatorische Hauptachse (R=0, T=0). Die Hauptfunktion ist das Greifen von Werkstücken, was der Definition eines Greifers entspricht. | 该装配体由一个平行夹爪（位置号 100）及夹爪指（位置号 1、2）组成，没有平移主轴或旋转主轴（R=0，T=0）。其主要功能是夹持工件，符合夹爪的定义。 |


### Excel 第 70 行｜Multi-Achs-System (Gantry)

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe verfügt über zwei translatorische Achsen (T=2), realisiert durch zwei orthogonale Lineareinheiten (Stückliste Pos. 101: Festo DGSL-25-200; Pos. 105: Festo DGSL-20-150), und keine rotatorische Achse (R=0). Die Anordnung der Achsen entspricht einer Portalbauweise zur Positionierung eines Greifers (Stückliste Pos. 100: Schunk PGN-plus) in einem kartesischen Arbeitsraum. Dies erfüllt den Gantry-Test (R=0, T&gt;=2, spezifische Portalbauweise). | 该装配体具有两个平移轴（T=2），由两个相互正交的直线单元实现（物料清单位置号 101：Festo DGSL-25-200；位置号 105：Festo DGSL-20-150），没有旋转轴（R=0）。各轴采用龙门式布置，用于在笛卡尔工作空间中定位夹爪（物料清单位置号 100：Schunk PGN-plus）。这满足龙门判定（R=0，T&gt;=2，采用特定的龙门结构）。 |


### Excel 第 71 行｜Kombinierte Einheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe ist ein kartesisches System mit drei translatorischen Achsen (R=0, T=3). Da die Basisachse in Auslegerbauweise (nicht beidseitig geführt) ausgeführt ist, ist der Gantry-Test (Kriterium c) nicht erfüllt, was gemäß Grenzfall 6.4 zur Klassifizierung 'Kombinierte Einheit' führt. | 该装配体是一个具有三个平移轴的笛卡尔系统（R=0，T=3）。由于基轴采用悬臂式结构（并非双侧导向），不满足龙门判定的条件 (c)，因此根据边界情形 6.4 被归为“组合单元”。 |


<a id="bg-0804hl3088"></a>

## 24. 0804HL3088｜E2

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 24 |
| C | SAP Nr | 0804HL3088 |
| S | Teamcenter | AS90196761 |
| T | Datensatz | 115 BG |
| AA | Register (R2) | E2 |

Excel 第 72–74 行，共 3 条 Label；下图对应本节全部记录。

[![0804HL3088（Excel D72–D74）](figures/jonas_review_e2_e1/0804HL3088.png)](figures/jonas_review_e2_e1/0804HL3088.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 72 | Lineareinheit | ja (1/6) | nein (0/83) | ja | weitere Klasse |
| 73 | Rotationseinheit | ja (4/6) | ja (83/83) | nein | Label 1 |
| 74 | Keine der verfügbaren Klassen | ja (1/6) | nein (0/83) | ja | weitere Klasse |

### Excel 第 72 行｜Lineareinheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Nur von einem menschlichen Annotator markiert; es liegt keine Begründung vor und die Klasse wurde von keinem LLM vergeben. | 仅由一名人工标注者选中；没有相应理由，也没有任何 LLM 给出该类别。 |


### Excel 第 73 行｜Rotationseinheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besitzt eine rotatorische Achse, angetrieben durch einen Servomotor (Pos. 0102), und keine translatorische Achse. Gemäß der Kinematik-Entscheidungsmatrix ergibt sich aus R=1 und T=0 die Klasse 'Rotationseinheit'. Die Benennung in der Stückliste ('rotate unit' / 'Dreheinheit') bestätigt diese Funktion. | 该装配体具有一个由伺服电机（位置号 0102）驱动的旋转轴，没有平移轴。根据运动学决策矩阵，R=1、T=0 对应“旋转单元”类别。物料清单中的名称（“rotate unit”／“Dreheinheit”，即旋转单元）证实了这一功能。 |


### Excel 第 74 行｜Keine der verfügbaren Klassen

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Nur von einem menschlichen Annotator markiert; es liegt keine Begründung vor und die Klasse wurde von keinem LLM vergeben. | 仅由一名人工标注者选中；没有相应理由，也没有任何 LLM 给出该类别。 |


<a id="bg-0804hh8872"></a>

## 25. 0804HH8872｜E2

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 25 |
| C | SAP Nr | 0804HH8872 |
| S | Teamcenter | AS90105353 |
| T | Datensatz | 115 BG |
| AA | Register (R2) | E2 |

Excel 第 75–77 行，共 3 条 Label；下图对应本节全部记录。

[![0804HH8872（Excel D75–D77）](figures/jonas_review_e2_e1/0804HH8872.png)](figures/jonas_review_e2_e1/0804HH8872.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 75 | Lineareinheit | ja (2/7) | nein (0/83) | ja | weitere Klasse |
| 76 | Multi-Achs-System (Gantry) | nein (0/7) | ja (18/83) | ja | weitere Klasse |
| 77 | Kombinierte Einheit | ja (5/7) | ja (65/83) | nein | Label 1 |

### Excel 第 75 行｜Lineareinheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Nur von 2 menschlichen Annotatoren markiert; es liegt keine Begründung vor und die Klasse wurde von keinem LLM vergeben. | 仅由 2 名人工标注者选中；没有相应理由，也没有任何 LLM 给出该类别。 |


### Excel 第 76 行｜Multi-Achs-System (Gantry)

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besteht aus zwei orthogonal angeordneten Linearachsen (CKK-145 und CKK-110 gemäß Stückliste Pos. 0100 und 0104), die einen kartesischen 2D-Arbeitsraum aufspannen. Dies entspricht der kinematischen Definition eines Gantrys mit R=0 und T=2 in spezifischer Portalbauweise. | 该装配体由两个相互正交布置的直线轴组成（根据物料清单位置号 0100 和 0104，分别为 CKK-145 和 CKK-110），形成一个二维笛卡尔工作空间。这符合采用特定龙门结构、R=0、T=2 的龙门系统的运动学定义。 |


### Excel 第 77 行｜Kombinierte Einheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe ist ein mehrachsiges Linearsystem (R=0, T=3), das aus drei orthogonal angeordneten Linearachsen (CKK-145, CKK-110, MKK-040) besteht. Sie erfüllt nicht das Gantry-Kriterium (c), da die Basisachse als einzelnes Modul in Auslegerbauweise ausgeführt und nicht beidseitig geführt ist. Gemäß Entscheidungsablauf (Fall B) und Grenzfall 6.4 wird sie daher als 'Kombinierte Einheit' klassifiziert. | 该装配体是一个多轴直线系统（R=0，T=3），由三个相互正交布置的直线轴（CKK-145、CKK-110、MKK-040）组成。它不满足龙门条件 (c)，因为基轴作为单个模组采用悬臂式结构，并非双侧导向。因此，根据决策流程（情形 B）和边界情形 6.4，将其归为“组合单元”。 |


<a id="bg-0804jx8777"></a>

## 26. 0804JX8777｜E2

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 26 |
| C | SAP Nr | 0804JX8777 |
| S | Teamcenter | AS00071851 |
| T | Datensatz | 115 BG |
| AA | Register (R2) | E2 |

Excel 第 78–79 行，共 2 条 Label；下图对应本节全部记录。

[![0804JX8777（Excel D78–D79）](figures/jonas_review_e2_e1/0804JX8777.png)](figures/jonas_review_e2_e1/0804JX8777.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 78 | Lineareinheit | ja (1/6) | ja (1/83) | ja | weitere Klasse |
| 79 | Keine der verfügbaren Klassen | ja (5/6) | ja (82/83) | nein | Label 1 |

### Excel 第 78 行｜Lineareinheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe ist eine Bedienungstafel (Control Panel Unit) mit einer integrierten Linearführung. Aus den CAD-Renderings (Seiten 1-4) ist erkennbar, dass die Baugruppe ein Strebenprofil (45x45 mm Aluminiumprofil, Pos. 0002) mit einer horizontal verschiebbaren Schiene aufweist. Die technische Zeichnung (Seite 1 des Zeichnungsdokuments) zeigt die Montage auf einer Linearachse mit Führungsrollen. Die Stückliste enthält charakteristische Komponenten einer Lineareinheit: Strebenprofil (3842.990.518), Adapterplatte (1840.058.164), Abdeckkappe (3842.548.753) und Winkel/Gussets (3842.537.862). Die Baugruppe besitzt eine translatorische Achse (T=1) entlang der Profilachse und keine rotatorischen Achsen (R=0). Dies entspricht der Definition einer Lineareinheit: eine mechanische Baugruppe mit einer oder mehreren translatorischen Achsen zur Positionierung oder Führung. | 该装配体是一个带集成直线导向机构的操作面板单元（Control Panel Unit）。从 CAD 渲染图（第 1–4 页）可以看出，它具有一根支撑型材（45x45 mm 铝型材，位置号 0002）和一条可水平移动的滑轨。技术图纸（图纸文件第 1 页）显示，该装配体安装在带导向滚轮的直线轴上。物料清单包含直线单元的典型部件：支撑型材（3842.990.518）、转接板（1840.058.164）、端盖（3842.548.753）以及角件／角撑（3842.537.862）。装配体沿型材轴线具有一个平移轴（T=1），没有旋转轴（R=0）。这符合直线单元的定义：具有一个或多个平移轴、用于定位或导向的机械装配体。 |


### Excel 第 79 行｜Keine der verfügbaren Klassen

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe ist in der Stückliste und auf der Zeichnung als "control panel / Bedienungstafel" bezeichnet. Ihre Hauptfunktion ist die Bereitstellung einer Mensch-Maschine-Schnittstelle und nicht eine Handhabungsaufgabe wie Greifen, Bewegen oder Positionieren von Werkstücken. Die Stückliste enthält ausschließlich statische Struktur- und Befestigungselemente (Profil, Platten, Winkel) und keine Aktoren. Gemäß Entscheidungsablauf S1 wird die Baugruppe als "Keine der verfügbaren Klassen" klassifiziert, da ihre Hauptfunktion keine Handhabungsfunktion ist. | 该装配体在物料清单和图纸中被称为“control panel / Bedienungstafel”（操作面板）。其主要功能是提供人机界面，而非抓取、移动或定位工件等搬运任务。物料清单仅包含静态结构件和紧固件（型材、板件、角件），没有执行器。根据决策流程 S1，由于其主要功能不是搬运操作功能，该装配体被归为“不属于任何可用类别”。 |


<a id="bg-0804lm2565"></a>

## 27. 0804LM2565｜E2

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 27 |
| C | SAP Nr | 0804LM2565 |
| S | Teamcenter | AS00324657 |
| T | Datensatz | 115 BG |
| AA | Register (R2) | E2 |

Excel 第 80–81 行，共 2 条 Label；下图对应本节全部记录。

[![0804LM2565（Excel D80–D81）](figures/jonas_review_e2_e1/0804LM2565.png)](figures/jonas_review_e2_e1/0804LM2565.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 80 | Lineareinheit | ja (1/6) | ja (1/83) | ja | weitere Klasse |
| 81 | Keine der verfügbaren Klassen | ja (5/6) | ja (82/83) | nein | Label 1 |

### Excel 第 80 行｜Lineareinheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besteht aus einem Strut-Profil (strut profile) als Grundstruktur mit zwei Sensor-Assemblies, die an verschiedenen Positionen entlang des Profils montiert sind. Die technische Zeichnung zeigt eine vertikale Linearführung (Positionen 100 und 101) mit Sensoren (Position 1 und 2), die translatorische Bewegungen entlang einer Achse ermöglichen. Die Stückliste dokumentiert Sensor-Halter, Adapter-Platten und Befestigungselemente, die typisch für eine Lineareinheit mit Sensorfunktion sind. Es gibt keine rotatorischen Achsen (R=0) und eine primäre translatorische Achse (T=1). Die Baugruppe dient der linearen Positionierung und Erfassung mit Reflexionslicht-Sensoren. | 该装配体以支撑型材（strut profile）为基础结构，两个传感器组件安装在型材沿线的不同位置。技术图纸显示，竖直直线导向机构（位置号 100 和 101）配有传感器（位置号 1 和 2），能够沿一个轴进行平移运动。物料清单记载了传感器支架、转接板和紧固件，这些是带传感功能的直线单元的典型部件。装配体没有旋转轴（R=0），具有一个主要平移轴（T=1）。该装配体用于直线定位，并通过反射式光电传感器进行检测。 |


### Excel 第 81 行｜Keine der verfügbaren Klassen

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe ist eine statische Halterung für einen Sensor ('reflecting light sensor'), wie aus der Stückliste und der Zeichnungsbenennung ('SENSOR') hervorgeht. Sie besitzt keine Aktoren, die einen Hauptbewegungsablauf ermöglichen (R=0, T=0). Gemäß Schritt S1 des Entscheidungsablaufs ist die Hauptfunktion keine Bewegungs- oder Greiffunktion im Sinne der Handhabungstechnik. Dies führt direkt zur Klassifizierung 'Keine der verfügbaren Klassen'. | 根据物料清单和图纸名称（“SENSOR”，即传感器），该装配体是一个用于传感器（“reflecting light sensor”，即反射式光电传感器）的静态支架。它没有能够实现主要运动过程的执行器（R=0，T=0）。根据决策流程的步骤 S1，其主要功能不属于搬运技术意义上的运动或夹持功能，因此直接归为“不属于任何可用类别”。 |


<a id="bg-0804lm8093"></a>

## 28. 0804LM8093｜E2

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 28 |
| C | SAP Nr | 0804LM8093 |
| S | Teamcenter | AS00324179 |
| T | Datensatz | 115 BG |
| AA | Register (R2) | E2 |

Excel 第 82–83 行，共 2 条 Label；下图对应本节全部记录。

[![0804LM8093（Excel D82–D83）](figures/jonas_review_e2_e1/0804LM8093.png)](figures/jonas_review_e2_e1/0804LM8093.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 82 | Rotationseinheit | ja (5/6) | ja (83/83) | nein | Label 1 |
| 83 | Keine der verfügbaren Klassen | ja (1/6) | nein (0/83) | ja | weitere Klasse |

### Excel 第 82 行｜Rotationseinheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besitzt gemäß Stückliste (Pos. 0100 Servomotor, Pos. 0101 Drehscheibe) und technischer Zeichnung genau eine rotatorische Achse und keine translatorische Achse (R=1, T=0). Die Hauptfunktion ist das Drehen um eine Achse. | 根据物料清单（位置号 0100：伺服电机；位置号 0101：转盘）和技术图纸，该装配体恰好具有一个旋转轴，没有平移轴（R=1，T=0）。其主要功能是绕一个轴旋转。 |


### Excel 第 83 行｜Keine der verfügbaren Klassen

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Nur von einem menschlichen Annotator markiert; es liegt keine Begründung vor und die Klasse wurde von keinem LLM vergeben. | 仅由一名人工标注者选中；没有相应理由，也没有任何 LLM 给出该类别。 |


<a id="bg-0804la7293"></a>

## 29. 0804LA7293｜E2

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 29 |
| C | SAP Nr | 0804LA7293 |
| S | Teamcenter | AS00242009 |
| T | Datensatz | 115 BG |
| AA | Register (R2) | E2 |

Excel 第 84–86 行，共 3 条 Label；下图对应本节全部记录。

[![0804LA7293（Excel D84–D86）](figures/jonas_review_e2_e1/0804LA7293.png)](figures/jonas_review_e2_e1/0804LA7293.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 84 | Lineareinheit | ja (2/7) | nein (0/83) | ja | weitere Klasse |
| 85 | Greifer | ja (2/7) | ja (2/83) | ja | weitere Klasse |
| 86 | Kombinierte Einheit | ja (3/7) | ja (81/83) | nein | Label 1 |

### Excel 第 84 行｜Lineareinheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Nur von 2 menschlichen Annotatoren markiert; es liegt keine Begründung vor und die Klasse wurde von keinem LLM vergeben. | 仅由 2 名人工标注者选中；没有相应理由，也没有任何 LLM 给出该类别。 |


### Excel 第 85 行｜Greifer

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe ist als 'handling unit' (Handlingseinheit) bezeichnet, was auf eine Handhabungsfunktion hindeutet. Die technischen Zeichnungen zeigen deutlich zwei Greifvorrichtungen mit Greifbacken, die jeweils von einem Pneumatikzylinder angetrieben werden. Es sind keine weiteren unabhängigen translatorischen oder rotatorischen Achsen für die Hauptbewegung der Gesamteinheit erkennbar. Die Pneumatikzylinder dienen ausschließlich der Schließbewegung der Greifbacken und zählen gemäß Abschnitt 3 der Regeln nicht als separate Aktoren für die Bestimmung der Freiheitsgrade der Gesamteinheit. Somit hat die Baugruppe R=0 und T=0, erfüllt aber die Bedingung einer funktionalen Greifvorrichtung (Greifbacken). | 该装配体被称为“handling unit”（搬运单元），表明其具有搬运操作功能。技术图纸清楚地显示出两个带夹爪指的夹持装置，分别由一个气缸驱动。没有识别到其他用于整个单元主要运动的独立平移轴或旋转轴。气缸仅用于使夹爪指闭合，根据规则第 3 节，在确定整个单元的自由度时，不将其计为独立执行器。因此，该装配体的 R=0、T=0，但满足存在有效夹持装置（夹爪指）的条件。 |


### Excel 第 86 行｜Kombinierte Einheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besitzt eine translatorische Hauptachse (Linearmodul SCHUNK LM100, T=1) und eine rotatorische Hauptachse (Schwenkeinheit SCHUNK SRU-plus 20, R=1). Gemäß der Kinematik-Entscheidungsmatrix (R=1, T=1) und der expliziten Abgrenzungsregel 6.3 für eine Hub-Schwenk-Einheit wird die Baugruppe als 'Kombinierte Einheit' klassifiziert. | 该装配体具有一个平移主轴（SCHUNK LM100 直线模组，T=1）和一个旋转主轴（SCHUNK SRU-plus 20 摆转单元，R=1）。根据运动学决策矩阵（R=1，T=1）以及针对升降摆转单元的明确界定规则 6.3，该装配体被归为“组合单元”。 |


<a id="bg-0804en7325"></a>

## 30. 0804EN7325｜E2

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 30 |
| C | SAP Nr | 0804EN7325 |
| S | Teamcenter | AS90118452/01 |
| T | Datensatz | 115 BG |
| AA | Register (R2) | E2 |

Excel 第 87–89 行，共 3 条 Label；下图对应本节全部记录。

[![0804EN7325（Excel D87–D89）](figures/jonas_review_e2_e1/0804EN7325.png)](figures/jonas_review_e2_e1/0804EN7325.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 87 | Multi-Achs-System (Gantry) | ja (4/7) | ja (75/83) | ja | weitere Klasse |
| 88 | Kombinierte Einheit | ja (2/7) | ja (8/83) | nein | Label 1 |
| 89 | Keine der verfügbaren Klassen | ja (1/7) | nein (0/83) | ja | weitere Klasse |

### Excel 第 87 行｜Multi-Achs-System (Gantry)

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besitzt drei translatorische Achsen (T=3) und keine rotatorische Achse (R=0). Sie erfüllt alle drei Kriterien des Gantry-Tests: (a) Die Achsen sind orthogonal angeordnet und spannen einen kartesischen Arbeitsraum auf. (b) Es sind zwei horizontale Achsen (X und Y) vorhanden. (c) Die primäre horizontale Basisachse (X-Achse) ist als beidseitig geführte Portal-/Brückenstruktur ausgeführt, was in den Zeichnungen und CAD-Bildern klar ersichtlich ist. Die Stückliste bestätigt mit der Benennung 'gantry / Portal' und den verbauten Linearachsen (Pos. 0100, 0101) diese Analyse. | 该装配体具有三个平移轴（T=3），没有旋转轴（R=0）。它满足龙门判定的全部三个条件：(a) 各轴相互正交布置，形成笛卡尔工作空间；(b) 存在两个水平轴（X 和 Y）；(c) 主要水平基轴（X 轴）采用双侧导向的龙门／桥式结构，图纸和 CAD 图像对此有清楚显示。物料清单中的名称“gantry / Portal”（龙门）以及安装的直线轴（位置号 0100、0101）证实了这一分析。 |


### Excel 第 88 行｜Kombinierte Einheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Schritt 1: Aktive Handhabung (Benennung 'Gantry'/'Portal'). Kein Namens-Veto. Schritt 2: Die Stückliste weist zwei elektrisch angetriebene Linearachsen (Pos. 0100, 0101) aus (T=2). Keine Rotationsachsen (R=0). Schritt 3: R=0, T&gt;=2 führt zu Fall B. Schritt 4: Der Gantry-Test schlägt fehl, da die Bedingungen 'Zwei Horizontalachsen X/Y' (hier Y/Z-System) und 'Beidseitige Portalbauweise' nicht erfüllt sind. Das Ergebnis ist 'Kombinierte Einheit'. | 步骤 1：主动搬运操作（名称“Gantry”／“Portal”，均指龙门），名称不触发否决条件。步骤 2：物料清单列出两个电动直线轴（位置号 0100、0101），因此 T=2。没有旋转轴（R=0）。步骤 3：R=0、T&gt;=2 对应情形 B。步骤 4：龙门判定未通过，因为“两个水平轴 X/Y”（此处为 Y/Z 系统）和“双侧支承的龙门结构”这两个条件均不满足。结果为“组合单元”。 |


### Excel 第 89 行｜Keine der verfügbaren Klassen

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Nur von einem menschlichen Annotator markiert; es liegt keine Begründung vor und die Klasse wurde von keinem LLM vergeben. | 仅由一名人工标注者选中；没有相应理由，也没有任何 LLM 给出该类别。 |


<a id="bg-0804gt0312"></a>

## 31. 0804GT0312｜E2

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 31 |
| C | SAP Nr | 0804GT0312 |
| S | Teamcenter | AS90082305 |
| T | Datensatz | 115 BG |
| AA | Register (R2) | E2 |

Excel 第 90–92 行，共 3 条 Label；下图对应本节全部记录。

[![0804GT0312（Excel D90–D92）](figures/jonas_review_e2_e1/0804GT0312.png)](figures/jonas_review_e2_e1/0804GT0312.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 90 | Lineareinheit | ja (2/6) | ja (18/83) | ja | weitere Klasse |
| 91 | Multi-Achs-System (Gantry) | nein (0/6) | ja (33/83) | ja | weitere Klasse |
| 92 | Kombinierte Einheit | ja (4/6) | ja (32/83) | nein | Label 1 |

### Excel 第 90 行｜Lineareinheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Analyse der technischen Zeichnung und der Stückliste zeigt eine Baugruppe, die aus einer einzigen Linearachse (Pos. 0011) besteht, welche von einem Servomotor (Pos. 0104) angetrieben wird. Dies realisiert genau eine translatorische Bewegungsachse (Z-Hub). Gemäß den Zählregeln ergibt sich somit eine Kinematik von R=0 und T=1, was laut Entscheidungsmatrix direkt zur Klasse 'Lineareinheit' führt. | 对技术图纸和物料清单的分析表明，该装配体由单条直线轴（位置号 0011）组成，由伺服电机（位置号 0104）驱动。这恰好实现一个平移运动轴（Z 向升降）。根据计数规则，其运动学配置为 R=0、T=1，按照决策矩阵直接对应“直线单元”类别。 |


### Excel 第 91 行｜Multi-Achs-System (Gantry)

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besitzt keine rotatorische Achse (R=0) und drei translatorische Achsen (T=3). Sie erfüllt alle drei Kriterien des Gantry-Tests (Abschnitt 4, S3): (a) die Achsen sind orthogonal angeordnet, (b) es gibt mindestens zwei Horizontalachsen und (c) die Basisachse ist als beidseitig geführte Portal-/Brückenstruktur ausgeführt, was in den CAD-Bildern und der Zeichnung 0804.GT0.312 klar ersichtlich ist. Die Benennung in der Stückliste als 'gantry axle / Portalachse' bestätigt diese Einordnung. | 该装配体没有旋转轴（R=0），具有三个平移轴（T=3）。它满足龙门判定的全部三个条件（第 4 节，S3）：(a) 各轴相互正交布置；(b) 至少有两个水平轴；(c) 基轴采用双侧导向的龙门／桥式结构，CAD 图像和图纸 0804.GT0.312 对此有清楚显示。物料清单中的名称“gantry axle / Portalachse”（龙门轴）也证实了这一分类。 |


### Excel 第 92 行｜Kombinierte Einheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe ist ein Mehrachssystem mit zwei translatorischen Achsen (R=0, T=2). Der Gantry-Test (Fall B) schlägt fehl, da nicht mindestens zwei Achsen horizontal ausgerichtet sind (Kriterium b nicht erfüllt). Gemäß Regelwerk wird die Baugruppe daher als 'Kombinierte Einheit' klassifiziert. | 该装配体是一个具有两个平移轴的多轴系统（R=0，T=2）。龙门判定（情形 B）未通过，因为水平布置的轴不足两个（不满足条件 b）。因此，根据规则，该装配体被归为“组合单元”。 |


<a id="bg-3842998383"></a>

## 32. 3842998383｜E2

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 32 |
| C | SAP Nr | 3842998383 |
| S | Teamcenter | PT00412992 |
| T | Datensatz | 115 BG |
| AA | Register (R2) | E2 |

Excel 第 93–94 行，共 2 条 Label；下图对应本节全部记录。

[![3842998383（Excel D93–D94）](figures/jonas_review_e2_e1/3842998383.png)](figures/jonas_review_e2_e1/3842998383.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 93 | Lineareinheit | ja (2/5) | ja (14/83) | ja | weitere Klasse |
| 94 | Keine der verfügbaren Klassen | ja (3/5) | ja (69/83) | nein | Label 1 |

### Excel 第 93 行｜Lineareinheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe ist eine Förderbahn (Rollenbahn), deren einzige Funktion die Ermöglichung einer translatorischen Bewegung ist (T=1, R=0). Dies wird durch die Bezeichnung 'Roller Conveyor' / 'Rollenbahn' in der technischen Zeichnung (3842998383) und den Datenblättern eindeutig bestätigt. | 该装配体是一条输送线（滚筒输送线），其唯一功能是实现平移运动（T=1，R=0）。技术图纸（3842998383）和数据表中的名称“Roller Conveyor”／“Rollenbahn”（滚筒输送线）明确证实了这一点。 |


### Excel 第 94 行｜Keine der verfügbaren Klassen

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe ist eine passive Förderbahn (Rollenbahn), die laut Datenblatt für den schwerkraftbasierten Transport (FIFO-Prinzip mit Gefälle) ausgelegt ist. Sie besitzt keine eigenen Aktoren zur Bewegungserzeugung. Gemäß den Zählregeln für Freiheitsgrade ergibt sich daher R=0 und T=0. Der Entscheidungsablauf führt zu Fall A (R=0, T=0). Da die Baugruppe keine Greiffunktion aufweist, sondern Rollen zum Fördern, lautet die korrekte Klassifizierung 'Keine der verfügbaren Klassen'. | 该装配体是一条被动输送线（滚筒输送线）。根据数据表，它为重力输送而设计（采用带坡度的先进先出原则）。它没有用于产生运动的自有执行器。因此，根据自由度计数规则，得到 R=0、T=0。决策流程进入情形 A（R=0，T=0）。由于该装配体不具备夹持功能，而是利用滚筒进行输送，正确分类为“不属于任何可用类别”。 |


<a id="bg-0804kv2157"></a>

## 33. 0804KV2157｜E2

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 33 |
| C | SAP Nr | 0804KV2157 |
| S | Teamcenter | AS00190354 |
| T | Datensatz | 115 BG |
| AA | Register (R2) | E2 |

Excel 第 95–96 行，共 2 条 Label；下图对应本节全部记录。

[![0804KV2157（Excel D95–D96）](figures/jonas_review_e2_e1/0804KV2157.png)](figures/jonas_review_e2_e1/0804KV2157.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 95 | Multi-Achs-System (Gantry) | ja (1/4) | ja (1/83) | ja | weitere Klasse |
| 96 | Kombinierte Einheit | ja (3/4) | ja (82/83) | nein | Label 1 |

### Excel 第 95 行｜Multi-Achs-System (Gantry)

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besitzt drei translatorische Achsen und keine rotatorische Hauptachse (R=0, T=3). Die Kriterien des Gantry-Tests (kartesische Anordnung, zwei Horizontalachsen, beidseitig geführte Basisachse) sind gemäß technischer Zeichnung erfüllt. | 该装配体具有三个平移轴，没有旋转主轴（R=0，T=3）。根据技术图纸，龙门判定的条件（笛卡尔布置、两个水平轴、双侧导向的基轴）均满足。 |


### Excel 第 96 行｜Kombinierte Einheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besitzt drei translatorische Achsen (T=3) und eine rotatorische Achse (R=1) zur Orientierung des Greifers. Gemäß der Entscheidungsmatrix (R=1, T&gt;=2) wird die Baugruppe als Kombinierte Einheit klassifiziert. | 该装配体具有三个平移轴（T=3），以及一个用于调整夹爪姿态的旋转轴（R=1）。根据决策矩阵（R=1，T&gt;=2），该装配体被归为组合单元。 |


<a id="bg-0804bd5654"></a>

## 34. 0804BD5654｜E2

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 34 |
| C | SAP Nr | 0804BD5654 |
| S | Teamcenter | AS90338060 |
| T | Datensatz | 115 BG |
| AA | Register (R2) | E2 |

Excel 第 97–99 行，共 3 条 Label；下图对应本节全部记录。

[![0804BD5654（Excel D97–D99）](figures/jonas_review_e2_e1/0804BD5654.png)](figures/jonas_review_e2_e1/0804BD5654.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 97 | Rotationseinheit | ja (1/5) | nein (0/83) | ja | weitere Klasse |
| 98 | Kombinierte Einheit | ja (3/5) | ja (83/83) | nein | Label 1 |
| 99 | Keine der verfügbaren Klassen | ja (1/5) | nein (0/83) | ja | weitere Klasse |

### Excel 第 97 行｜Rotationseinheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Nur von einem menschlichen Annotator markiert; es liegt keine Begründung vor und die Klasse wurde von keinem LLM vergeben. | 仅由一名人工标注者选中；没有相应理由，也没有任何 LLM 给出该类别。 |


### Excel 第 98 行｜Kombinierte Einheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besteht aus einem translatorischen Aktor (Kompaktschlitten, Pos. 140, T=1) und einem rotatorischen Aktor (Schwenkeinheit, Pos. 100, R=1). Der Winkelgreifer (Pos. 115) ist ein Endeffektor und wird gemäß Regelwerk nicht als Hauptachse gezählt. Gemäß der Kinematik-Entscheidungsmatrix (R=1, T=1) und dem Grenzfallausschluss 6.3 (Hub-Schwenk-Einheit) wird die Baugruppe eindeutig als 'Kombinierte Einheit' klassifiziert. | 该装配体由一个平移执行器（紧凑型滑台，位置号 140，T=1）和一个旋转执行器（摆转单元，位置号 100，R=1）组成。角向夹爪（位置号 115）是末端执行器，按规则不计为主轴。根据运动学决策矩阵（R=1，T=1）及边界情形排除规则 6.3（升降摆转单元），该装配体明确被归为“组合单元”。 |


### Excel 第 99 行｜Keine der verfügbaren Klassen

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Nur von einem menschlichen Annotator markiert; es liegt keine Begründung vor und die Klasse wurde von keinem LLM vergeben. | 仅由一名人工标注者选中；没有相应理由，也没有任何 LLM 给出该类别。 |


<a id="bg-0804kv5835"></a>

## 35. 0804KV5835｜E2

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 35 |
| C | SAP Nr | 0804KV5835 |
| S | Teamcenter | AS00189642 |
| T | Datensatz | 70 BG |
| AA | Register (R2) | E2 |

Excel 第 100–101 行，共 2 条 Label；下图对应本节全部记录。

[![0804KV5835（Excel D100–D101）](figures/jonas_review_e2_e1/0804KV5835.png)](figures/jonas_review_e2_e1/0804KV5835.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 100 | Lineareinheit | ja (2/5) | ja (80/83) | nein | Label 1 |
| 101 | Kombinierte Einheit | ja (3/5) | ja (3/83) | ja | weitere Klasse |

### Excel 第 100 行｜Lineareinheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe realisiert eine einzelne, translatorische Hauptbewegung (Hub). Angetrieben durch einen Servomotor (Pos. 100) und umgesetzt über eine Kugelgewindespindel (Pos. 113), ergibt sich eine Kinematik mit R=0 (keine Rotationsachsen) und T=1 (eine Translationsachse). Dies entspricht exakt der Definition einer Lineareinheit. | 该装配体实现单一的主要平移运动（升降）。它由伺服电机（位置号 100）驱动，并通过滚珠丝杠（位置号 113）实现运动，因此其运动学配置为 R=0（没有旋转轴）、T=1（一个平移轴）。这完全符合直线单元的定义。 |


### Excel 第 101 行｜Kombinierte Einheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe, als 'lifting unit' (Hubeinheit) bezeichnet, verfügt über eine primäre translatorische Achse (T=1) für die vertikale Bewegung. Diese Achse wird durch einen Servomotor (Bosch Rexroth MS2N), ein Planetengetriebe (Wittenstein), eine Kugelgewindespindel (THK) und lineare Führungsschienen (HIWIN HGR35RH) realisiert. Zusätzlich ist ein integrierter, aktiver Greifmechanismus vorhanden, der in den 3D-CAD-Bildern sichtbar ist und dessen Aktuierung durch Komponenten wie Riemenscheiben und Riemen in der Stückliste (BOM) angedeutet wird. Die Kombination aus einer linearen Positionierungsfunktion und einer aktiven Greiffunktion macht die Baugruppe zu einer 'Kombinierten Einheit' und nicht nur zu einer reinen 'Lineareinheit' oder einem 'Greifer'. | 该装配体名为“lifting unit”（升降单元），具有一个用于竖直运动的主要平移轴（T=1）。该轴由伺服电机（Bosch Rexroth MS2N）、行星减速器（Wittenstein）、滚珠丝杠（THK）和直线导轨（HIWIN HGR35RH）共同实现。此外，还存在一个集成的主动夹持机构，在 3D CAD 图像中可见；物料清单（BOM）中的带轮和传动带等部件也暗示了其驱动方式。直线定位功能与主动夹持功能的组合，使该装配体成为“组合单元”，而不仅是单纯的“直线单元”或“夹爪”。 |


<a id="bg-0804lc5647"></a>

## 36. 0804LC5647｜E2

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 36 |
| C | SAP Nr | 0804LC5647 |
| S | Teamcenter | AS00253628 |
| T | Datensatz | 70 BG |
| AA | Register (R2) | E2 |

Excel 第 102–103 行，共 2 条 Label；下图对应本节全部记录。

[![0804LC5647（Excel D102–D103）](figures/jonas_review_e2_e1/0804LC5647.png)](figures/jonas_review_e2_e1/0804LC5647.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 102 | Rotationseinheit | ja (1/5) | nein (0/83) | ja | weitere Klasse |
| 103 | Kombinierte Einheit | ja (4/5) | ja (83/83) | nein | Label 1 |

### Excel 第 102 行｜Rotationseinheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Nur von einem menschlichen Annotator markiert; es liegt keine Begründung vor und die Klasse wurde von keinem LLM vergeben. | 仅由一名人工标注者选中；没有相应理由，也没有任何 LLM 给出该类别。 |


### Excel 第 103 行｜Kombinierte Einheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe ist eine 'Hub-Dreheinheit'. Die Analyse der Stückliste und der 3D-Modelle zeigt eine translatorische Hauptachse (Hub mittels Kugelgewindespindel, T=1) und eine rotatorische Hauptachse (Drehung mittels Servomotor, R=1). Gemäß der Kinematik-Entscheidungsmatrix (R=1, T=1) und der Abgrenzungsregel 6.3 (Hub-Schwenk-Einheit) wird die Baugruppe eindeutig als 'Kombinierte Einheit' klassifiziert. | 该装配体是一个“升降旋转单元”。对物料清单和 3D 模型的分析显示，它具有一个平移主轴（通过滚珠丝杠实现升降，T=1）和一个旋转主轴（通过伺服电机实现旋转，R=1）。根据运动学决策矩阵（R=1，T=1）和界定规则 6.3（升降摆转单元），该装配体明确被归为“组合单元”。 |


<a id="bg-0804358312"></a>

## 37. 0804358312｜E2

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 37 |
| C | SAP Nr | 0804358312 |
| S | Teamcenter | AS90057078 |
| T | Datensatz | 70 BG |
| AA | Register (R2) | E2 |

Excel 第 104–105 行，共 2 条 Label；下图对应本节全部记录。

[![0804358312（Excel D104–D105）](figures/jonas_review_e2_e1/0804358312.png)](figures/jonas_review_e2_e1/0804358312.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 104 | Lineareinheit | ja (3/5) | ja (17/83) | ja | weitere Klasse |
| 105 | Keine der verfügbaren Klassen | ja (2/5) | ja (66/83) | nein | Label 1 |

### Excel 第 104 行｜Lineareinheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besitzt eine translatorische Achse (T=1) und keine rotatorische Achse (R=0). Der an der bewegten Platte montierte Sensor wird als Endeffektor betrachtet und beeinflusst gemäß Regel 3 und 6.1 nicht die Klassifizierung der Bewegungsachse. | 该装配体具有一个平移轴（T=1），没有旋转轴（R=0）。安装在运动板上的传感器被视为末端执行器，根据规则 3 和 6.1，不影响运动轴的分类。 |


### Excel 第 105 行｜Keine der verfügbaren Klassen

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Hauptfunktion der Baugruppe ist laut Benennung 'SENSOR'. Dies ist eine Prüf- bzw. Erfassungsfunktion und keine Bewegungs- oder Greiffunktion im Sinne der Handhabungstechnik, was gemäß Schritt S1 zur direkten Klassifizierung führt. Zudem besitzt die Baugruppe keine angetriebenen Achsen (R=0, T=0) und keine Greifvorrichtung, was die Klassifizierung nach Regel S3 (Fall A) ebenfalls bestätigt. | 根据名称“SENSOR”（传感器），该装配体的主要功能是检测或信息采集，而非搬运技术意义上的运动或夹持功能，因此根据步骤 S1 直接得出分类。此外，该装配体没有带驱动的轴（R=0，T=0），也没有夹持装置，根据规则 S3（情形 A）同样可以确认这一分类。 |


<a id="bg-0804fe3750"></a>

## 38. 0804FE3750｜E2

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 38 |
| C | SAP Nr | 0804FE3750 |
| S | Teamcenter | AS90229004 |
| T | Datensatz | 70 BG |
| AA | Register (R2) | E2 |

Excel 第 106–107 行，共 2 条 Label；下图对应本节全部记录。

[![0804FE3750（Excel D106–D107）](figures/jonas_review_e2_e1/0804FE3750.png)](figures/jonas_review_e2_e1/0804FE3750.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 106 | Lineareinheit | ja (3/5) | ja (71/83) | nein | Label 1 |
| 107 | Kombinierte Einheit | ja (2/5) | ja (12/83) | ja | weitere Klasse |

### Excel 第 106 行｜Lineareinheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe wird als 'Hubeinheit' bezeichnet und realisiert eine rein translatorische Bewegung entlang einer vertikalen Achse. Angetrieben wird diese Bewegung durch einen einzelnen Pneumatikzylinder (Pos. 106, Festo DMM). Gemäß den Zählregeln ergibt sich somit ein Freiheitsgrad von R=0 und T=1. Dies entspricht laut der Kinematik-Entscheidungsmatrix der Klasse 'Lineareinheit'. | 该装配体名为“Hubeinheit”（升降单元），沿一个竖直轴实现纯平移运动。该运动由单个气缸（位置号 106，Festo DMM）驱动。根据计数规则，得到旋转和平移自由度计数 R=0、T=1。按照运动学决策矩阵，这对应“直线单元”类别。 |


### Excel 第 107 行｜Kombinierte Einheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe realisiert eine Hub- und eine Schwenkbewegung. Die Stückliste weist einen Pneumatikzylinder (Pos. 106, Typ Festo DMM) als Aktor für die Rotation (R=1) der Welle (Pos. 107) aus. Die Benennung 'Hubeinheit' und die Führung der Gesamtbaugruppe auf zwei Wellen implizieren eine translatorische Hauptachse (T=1). Gemäß der Matrix (R=1, T=1) und der Definition einer Hub-Schwenk-Einheit (Grenzfall 6.3) ist die Klassifizierung eindeutig. | 该装配体实现升降运动和摆转运动。物料清单将一个气缸（位置号 106，型号 Festo DMM）列为驱动轴（位置号 107）旋转的执行器（R=1）。名称“Hubeinheit”（升降单元）以及整个装配体通过两根轴进行导向的结构，暗示其具有一个平移主轴（T=1）。根据矩阵（R=1，T=1）和升降摆转单元的定义（边界情形 6.3），其分类是明确的。 |


<a id="bg-0804le7880"></a>

## 39. 0804LE7880｜E2

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 39 |
| C | SAP Nr | 0804LE7880 |
| S | Teamcenter | AS00261423 |
| T | Datensatz | 70 BG |
| AA | Register (R2) | E2 |

Excel 第 108–109 行，共 2 条 Label；下图对应本节全部记录。

[![0804LE7880（Excel D108–D109）](figures/jonas_review_e2_e1/0804LE7880.png)](figures/jonas_review_e2_e1/0804LE7880.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 108 | Multi-Achs-System (Gantry) | ja (4/5) | ja (83/83) | nein | Label 1 |
| 109 | Kombinierte Einheit | ja (1/5) | nein (0/83) | ja | weitere Klasse |

### Excel 第 108 行｜Multi-Achs-System (Gantry)

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besitzt drei orthogonale, translatorische Achsen (R=0, T=3) und keine rotatorische Achse. Der Gantry-Test (Fall B) ist bestanden: (a) Die Achsen sind orthogonal (X-Y-Z), (b) zwei Achsen (X, Y) sind horizontal ausgerichtet, und (c) die Basisachse ist als beidseitig geführte Portal-/Brückenstruktur ausgeführt, was durch die Zeichnungen und die Stücklistenposition 'Portalgestell' (0804LF2409) bestätigt wird. | 该装配体具有三个相互正交的平移轴（R=0，T=3），没有旋转轴。龙门判定（情形 B）通过：(a) 各轴相互正交（X-Y-Z）；(b) 两个轴（X、Y）水平布置；(c) 基轴采用双侧导向的龙门／桥式结构，图纸及物料清单中的“Portalgestell”（龙门机架，0804LF2409）条目证实了这一点。 |


### Excel 第 109 行｜Kombinierte Einheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Nur von einem menschlichen Annotator markiert; es liegt keine Begründung vor und die Klasse wurde von keinem LLM vergeben. | 仅由一名人工标注者选中；没有相应理由，也没有任何 LLM 给出该类别。 |


<a id="bg-0804ku1103"></a>

## 40. 0804KU1103｜E2

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 40 |
| C | SAP Nr | 0804KU1103 |
| S | Teamcenter | AS00184388 |
| T | Datensatz | 70 BG |
| AA | Register (R2) | E2 |

Excel 第 110–112 行，共 3 条 Label；下图对应本节全部记录。

[![0804KU1103（Excel D110–D112）](figures/jonas_review_e2_e1/0804KU1103.png)](figures/jonas_review_e2_e1/0804KU1103.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 110 | Lineareinheit | ja (1/5) | nein (0/83) | ja | weitere Klasse |
| 111 | Greifer | ja (3/5) | ja (81/83) | nein | Label 1 |
| 112 | Kombinierte Einheit | ja (1/5) | ja (2/83) | ja | weitere Klasse |

### Excel 第 110 行｜Lineareinheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Nur von einem menschlichen Annotator markiert; es liegt keine Begründung vor und die Klasse wurde von keinem LLM vergeben. | 仅由一名人工标注者选中；没有相应理由，也没有任何 LLM 给出该类别。 |


### Excel 第 111 行｜Greifer

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Hauptfunktion der Baugruppe ist das Greifen. Sie besitzt keine eigenen translatorischen oder rotatorischen Hauptachsen (R=0, T=0). Der interne Antrieb der Greifbacken wird gemäß Regelwerk nicht als Hauptachse gezählt. Gemäß Entscheidungsablauf (Schritt S3, Fall A: R=0, T=0 mit Greiffunktion) ist die Klassifizierung eindeutig 'Greifer'. | 该装配体的主要功能是夹持。它没有自有的平移主轴或旋转主轴（R=0，T=0）。夹爪指的内部驱动按规则不计为主轴。根据决策流程（步骤 S3，情形 A：R=0、T=0 且具有夹持功能），分类明确为“夹爪”。 |


### Excel 第 112 行｜Kombinierte Einheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe (0804.KU1.103 Greifereinheit) setzt sich ausweislich der Stückliste und der CAD-Renderings aus mehreren funktional unterschiedlichen Modulen zusammen: einem Schnellwechseladapter (0804.KU0.943) mit Stäubli-Werkzeugwechsler MPS 010 (3843AZ2886, rotatorische Verriegelung über 4. Roboterachse) und einem Greifermodul (0804.KU1.106) mit integriertem SCHUNK 2-Finger-Parallelgreifer KGG 60 (3843AZ5045, translatorische Backenbewegung). Es liegen somit eine translatorische Greifbewegung (Greifer) sowie ein Werkzeugwechselmodul kombiniert in einer Einheit vor. Da mehrere eigenständige Funktionsmodule (Werkzeugwechsler + Greifer mit kundenspezifischen Backen/Fingern) zu einer Gesamtbaugruppe integriert sind, handelt es sich um eine kombinierte Einheit und nicht um einen reinen Greifer. | 根据物料清单和 CAD 渲染图，该装配体（0804.KU1.103 夹爪单元）由多个功能不同的模组组成：一个带 Stäubli MPS 010 工具快换装置的快换转接器（0804.KU0.943；工具快换装置编号 3843AZ2886，通过机器人第 4 轴进行旋转锁紧），以及一个带集成 SCHUNK KGG 60 双指平行夹爪的夹持模组（0804.KU1.106；夹爪编号 3843AZ5045，夹爪指进行平移运动）。因此，该单元将平移夹持运动（夹爪）与工具更换模组组合在一起。由于多个独立功能模组（工具快换装置＋配有定制夹爪指／夹指的夹爪）集成为一个整体装配体，它属于组合单元，而非单纯的夹爪。 |


<a id="bg-0804ka8953"></a>

## 41. 0804KA8953｜E2

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 41 |
| C | SAP Nr | 0804KA8953 |
| S | Teamcenter | AS00088214 |
| T | Datensatz | 70 BG |
| AA | Register (R2) | E2 |

Excel 第 113–114 行，共 2 条 Label；下图对应本节全部记录。

[![0804KA8953（Excel D113–D114）](figures/jonas_review_e2_e1/0804KA8953.png)](figures/jonas_review_e2_e1/0804KA8953.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 113 | Rotationseinheit | ja (4/5) | ja (81/83) | nein | Label 1 |
| 114 | Kombinierte Einheit | ja (1/5) | ja (2/83) | ja | weitere Klasse |

### Excel 第 113 行｜Rotationseinheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besitzt einen rotatorischen Aktor (Servomotor Pos. 0100) und keine translatorischen Aktoren (R=1, T=0). Die Hauptfunktion, wie aus dem Namen 'Rotationseinheit' und dem Aufbau mit Motor, Getriebe und Riemenantrieb ersichtlich ist, ist das Drehen um eine definierte Achse. | 该装配体具有一个旋转执行器（位置号 0100 的伺服电机），没有平移执行器（R=1，T=0）。根据名称“Rotationseinheit”（旋转单元）以及由电机、减速器和带传动组成的结构可知，其主要功能是绕一个确定的轴旋转。 |


### Excel 第 114 行｜Kombinierte Einheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besitzt eine rotatorische Hauptachse (R=1, Drehen der gesamten oberen Einheit) und eine translatorische Hauptachse (T=1, vertikaler Hub durch Aktor Pos. 101). Gemäß der Kinematik-Entscheidungsmatrix (R=1, T=1) und der Definition einer Hub-Schwenk-Einheit (Grenzfall 6.3) wird die Baugruppe als Kombinierte Einheit klassifiziert. | 该装配体具有一个旋转主轴（R=1，使整个上部单元旋转）和一个平移主轴（T=1，由位置号 101 的执行器实现竖直升降）。根据运动学决策矩阵（R=1，T=1）和升降摆转单元的定义（边界情形 6.3），该装配体被归为组合单元。 |


<a id="bg-0804mb8153"></a>

## 42. 0804MB8153｜E2

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 42 |
| C | SAP Nr | 0804MB8153 |
| S | Teamcenter | AS00407159 |
| T | Datensatz | 70 BG |
| AA | Register (R2) | E2 |

Excel 第 115–118 行，共 4 条 Label；下图对应本节全部记录。

[![0804MB8153（Excel D115–D118）](figures/jonas_review_e2_e1/0804MB8153.png)](figures/jonas_review_e2_e1/0804MB8153.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 115 | Rotationseinheit | ja (2/5) | nein (0/83) | ja | weitere Klasse |
| 116 | Greifer | ja (2/5) | ja (79/83) | nein | Label 1 |
| 117 | Kombinierte Einheit | nein (0/5) | ja (4/83) | ja | weitere Klasse |
| 118 | Keine der verfügbaren Klassen | ja (1/5) | nein (0/83) | ja | weitere Klasse |

### Excel 第 115 行｜Rotationseinheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Nur von 2 menschlichen Annotatoren markiert; es liegt keine Begründung vor und die Klasse wurde von keinem LLM vergeben. | 仅由 2 名人工标注者选中；没有相应理由，也没有任何 LLM 给出该类别。 |


### Excel 第 116 行｜Greifer

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe ist ein O-Ring-Montagegreifer. Die Hauptfunktion ist das Greifen und Montieren eines Werkstücks. Die internen pneumatischen Antriebe für die Spreiz- und Abstreifbewegung werden gemäß Regelwerk (Abschnitt 3, 'Interne Aktoren' und 'Hilfsfunktionen') nicht als Hauptachsen gezählt. Somit ergibt sich R=0 und T=0. Da eine Greiffunktion vorliegt, wird die Baugruppe nach Fall A der Entscheidungsmatrix als 'Greifer' klassifiziert. | 该装配体是一个 O 形圈装配夹爪，主要功能是抓取并装配工件。根据规则（第 3 节，“内部执行器”和“辅助功能”），用于撑开及推脱运动的内部气动驱动不计为主轴，因此得到 R=0、T=0。由于存在夹持功能，按照决策矩阵的情形 A，该装配体被归为“夹爪”。 |


### Excel 第 117 行｜Kombinierte Einheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe ist ein O-Ring-Montagegreifer, dessen Hauptfunktion das Handhaben (Aufnehmen, Spreizen, Positionieren und Abstreifen) von O-Ringen ist. Sie besitzt zwei unabhängige, translatorische Achsen (T=2, R=0): eine für die Spreizbacken und eine für den Abstreifer, angetrieben durch zwei separate Pneumatikzylinder. Gemäß der Kinematik-Entscheidungsmatrix (R=0, T&gt;=2) führt dies zu 'Fall B'. Der Gantry-Test wird nicht bestanden, da die Achsen nicht orthogonal zueinander angeordnet sind, keine horizontalen Achsen vorhanden sind und somit keine Portal-/Brückenstruktur vorliegt. Daher wird die Baugruppe als 'Kombinierte Einheit' klassifiziert, da sie ein Mehrachssystem mit T&gt;=1 und R+T&gt;=2 (0+2=2) ist und keine Portalbauweise aufweist. | 该装配体是一个 O 形圈装配夹爪，主要功能是操作 O 形圈（拾取、撑开、定位和推脱）。它具有两个独立的平移轴（T=2，R=0）：一个用于撑开夹爪，另一个用于推脱器，分别由两个独立气缸驱动。根据运动学决策矩阵（R=0，T&gt;=2），进入“情形 B”。由于各轴并非相互正交布置，没有水平轴，因此也不存在龙门／桥式结构，龙门判定未通过。所以，该装配体被归为“组合单元”，因为它是一个满足 T&gt;=1 且 R+T&gt;=2（0+2=2）、又不具备龙门结构的多轴系统。 |


### Excel 第 118 行｜Keine der verfügbaren Klassen

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Nur von einem menschlichen Annotator markiert; es liegt keine Begründung vor und die Klasse wurde von keinem LLM vergeben. | 仅由一名人工标注者选中；没有相应理由，也没有任何 LLM 给出该类别。 |


<a id="bg-0804gr4842"></a>

## 43. 0804GR4842｜E2

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 43 |
| C | SAP Nr | 0804GR4842 |
| S | Teamcenter | AS90210608 |
| T | Datensatz | 70 BG |
| AA | Register (R2) | E2 |

Excel 第 119–120 行，共 2 条 Label；下图对应本节全部记录。

[![0804GR4842（Excel D119–D120）](figures/jonas_review_e2_e1/0804GR4842.png)](figures/jonas_review_e2_e1/0804GR4842.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 119 | Lineareinheit | ja (2/5) | ja (1/83) | ja | weitere Klasse |
| 120 | Greifer | ja (3/5) | ja (82/83) | nein | Label 1 |

### Excel 第 119 行｜Lineareinheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besteht aus einem 3-Finger-Greifer, der über einen Schnellwechseladapter an einer linearen Hubachse montiert ist. Der Greifer selbst ist als Endeffektor zu betrachten und seine internen Aktoren werden gemäß den Regeln nicht für die Bestimmung der Freiheitsgrade der Gesamteinheit gezählt. Die Baugruppe verfügt über genau eine translatorische Achse (T=1) für die vertikale Bewegung des zentralen Schafts und der oberen Platte, die durch Linearlager geführt wird. Es sind keine rotatorischen Achsen (R=0) vorhanden. Dies entspricht der Definition einer Lineareinheit (R=0, T=1) und dem Grenzfall 6.1 ('Greifer an einer linearen Hubachse montiert'). | 该装配体由一个三指夹爪组成，夹爪通过快换转接器安装在直线升降轴上。夹爪本身应视为末端执行器，根据规则，在确定整个单元的自由度时不计入其内部执行器。该装配体恰好具有一个平移轴（T=1），用于使中央轴和上部板件沿竖直方向运动，并通过直线轴承导向。它没有旋转轴（R=0）。这符合直线单元的定义（R=0，T=1）以及边界情形 6.1（“夹爪安装在直线升降轴上”）。 |


### Excel 第 120 行｜Greifer

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besitzt keine rotatorische und keine translatorische Hauptachse (R=0, T=0). Die Hauptfunktion ist das Greifen, was durch die Kernkomponente, einen 'Drei-Finger-Greifer' (PZN-plus), realisiert wird. Gemäß Entscheidungsablauf S3 (Fall A) führt dies bei Vorhandensein einer Greifvorrichtung zur Klassifizierung als 'Greifer'. | 该装配体没有旋转主轴，也没有平移主轴（R=0，T=0）。其主要功能是夹持，由核心部件“三指夹爪”（PZN-plus）实现。根据决策流程 S3（情形 A），当存在夹持装置时，应归为“夹爪”。 |


<a id="bg-0804ah9298"></a>

## 44. 0804AH9298｜E2

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 44 |
| C | SAP Nr | 0804AH9298 |
| S | Teamcenter | AS90166730 |
| T | Datensatz | 70 BG |
| AA | Register (R2) | E2 |

Excel 第 121–122 行，共 2 条 Label；下图对应本节全部记录。

[![0804AH9298（Excel D121–D122）](figures/jonas_review_e2_e1/0804AH9298.png)](figures/jonas_review_e2_e1/0804AH9298.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 121 | Rotationseinheit | ja (1/5) | nein (0/83) | ja | weitere Klasse |
| 122 | Kombinierte Einheit | ja (4/5) | ja (83/83) | nein | Label 1 |

### Excel 第 121 行｜Rotationseinheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Nur von einem menschlichen Annotator markiert; es liegt keine Begründung vor und die Klasse wurde von keinem LLM vergeben. | 仅由一名人工标注者选中；没有相应理由，也没有任何 LLM 给出该类别。 |


### Excel 第 122 行｜Kombinierte Einheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe, bezeichnet als 'Hub-Dreheinheit', besteht aus einer translatorischen Hauptachse (Pos. 0100: Kompaktschlitten, T=1) und einer rotatorischen Hauptachse (Pos. 0101: Schwenkeinheit, R=1). Die angebauten Winkelgreifer (Pos. 0106) sind Endeffektoren und werden gemäß Regelwerk nicht für die Klassifizierung der Hauptkinematik gezählt. Die Kinematik mit R=1 und T=1 führt laut Entscheidungsmatrix und Grenzfall 6.3 (Hub-Schwenk-Einheit) eindeutig zur Klassifizierung als 'Kombinierte Einheit'. | 该装配体名为“Hub-Dreheinheit”（升降旋转单元），由一个平移主轴（位置号 0100：紧凑型滑台，T=1）和一个旋转主轴（位置号 0101：摆转单元，R=1）组成。安装在其上的角向夹爪（位置号 0106）是末端执行器，根据规则，在对主要运动机构进行分类时不计入。按照决策矩阵和边界情形 6.3（升降摆转单元），R=1、T=1 的运动学配置明确对应“组合单元”。 |


<a id="bg-0804ly8514"></a>

## 45. 0804LY8514｜E2

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 45 |
| C | SAP Nr | 0804LY8514 |
| S | Teamcenter | AS00378154 |
| T | Datensatz | Label-Konfig. |
| AA | Register (R2) | E2 |

Excel 第 123–124 行，共 2 条 Label；下图对应本节全部记录。

[![0804LY8514（Excel D123–D124）](figures/jonas_review_e2_e1/0804LY8514.png)](figures/jonas_review_e2_e1/0804LY8514.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 123 | Rotationseinheit | ja (5/6) | – | nein | Label 1 |
| 124 | Roboter | ja (1/6) | – | ja | weitere Klasse |

### Excel 第 123 行｜Rotationseinheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Baugruppe aus der Label-Konfiguration: nur menschliche Annotation vorhanden, keine LLM-Klassifikation und daher keine Begründung. | 来自标签配置的装配体：仅有人工标注，没有 LLM 分类，因此也没有分类理由。 |


### Excel 第 124 行｜Roboter

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Baugruppe aus der Label-Konfiguration: nur menschliche Annotation vorhanden, keine LLM-Klassifikation und daher keine Begründung. | 来自标签配置的装配体：仅有人工标注，没有 LLM 分类，因此也没有分类理由。 |


<a id="bg-0804ma7037"></a>

## 46. 0804MA7037｜E2

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 46 |
| C | SAP Nr | 0804MA7037 |
| S | Teamcenter | AS00391134 |
| T | Datensatz | Label-Konfig. |
| AA | Register (R2) | E2 |

Excel 第 125–126 行，共 2 条 Label；下图对应本节全部记录。

[![0804MA7037（Excel D125–D126）](figures/jonas_review_e2_e1/0804MA7037.png)](figures/jonas_review_e2_e1/0804MA7037.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 125 | Greifer | ja (1/7) | – | ja | weitere Klasse |
| 126 | Keine der verfügbaren Klassen | ja (6/7) | – | nein | Label 1 |

### Excel 第 125 行｜Greifer

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Baugruppe aus der Label-Konfiguration: nur menschliche Annotation vorhanden, keine LLM-Klassifikation und daher keine Begründung. | 来自标签配置的装配体：仅有人工标注，没有 LLM 分类，因此也没有分类理由。 |


### Excel 第 126 行｜Keine der verfügbaren Klassen

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Baugruppe aus der Label-Konfiguration: nur menschliche Annotation vorhanden, keine LLM-Klassifikation und daher keine Begründung. | 来自标签配置的装配体：仅有人工标注，没有 LLM 分类，因此也没有分类理由。 |


<a id="bg-0804ez0597"></a>

## 47. 0804EZ0597｜E2

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 47 |
| C | SAP Nr | 0804EZ0597 |
| S | Teamcenter | AS90254883 |
| T | Datensatz | Label-Konfig. |
| AA | Register (R2) | E2 |

Excel 第 127–129 行，共 3 条 Label；下图对应本节全部记录。

[![0804EZ0597（Excel D127–D129）](figures/jonas_review_e2_e1/0804EZ0597.png)](figures/jonas_review_e2_e1/0804EZ0597.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 127 | Lineareinheit | ja (1/7) | – | ja | weitere Klasse |
| 128 | Multi-Achs-System (Gantry) | ja (1/7) | – | ja | weitere Klasse |
| 129 | Kombinierte Einheit | ja (5/7) | – | nein | Label 1 |

### Excel 第 127 行｜Lineareinheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Baugruppe aus der Label-Konfiguration: nur menschliche Annotation vorhanden, keine LLM-Klassifikation und daher keine Begründung. | 来自标签配置的装配体：仅有人工标注，没有 LLM 分类，因此也没有分类理由。 |


### Excel 第 128 行｜Multi-Achs-System (Gantry)

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Baugruppe aus der Label-Konfiguration: nur menschliche Annotation vorhanden, keine LLM-Klassifikation und daher keine Begründung. | 来自标签配置的装配体：仅有人工标注，没有 LLM 分类，因此也没有分类理由。 |


### Excel 第 129 行｜Kombinierte Einheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Baugruppe aus der Label-Konfiguration: nur menschliche Annotation vorhanden, keine LLM-Klassifikation und daher keine Begründung. | 来自标签配置的装配体：仅有人工标注，没有 LLM 分类，因此也没有分类理由。 |


<a id="bg-0804fz8322"></a>

## 48. 0804FZ8322｜E1

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 48 |
| C | SAP Nr | 0804FZ8322 |
| S | Teamcenter | AS90418178 |
| T | Datensatz | 115 BG |
| AA | Register (R2) | E1 |

Excel 第 130–131 行，共 2 条 Label；下图对应本节全部记录。

[![0804FZ8322（Excel D130–D131）](figures/jonas_review_e2_e1/0804FZ8322.png)](figures/jonas_review_e2_e1/0804FZ8322.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 130 | Lineareinheit | ja (5/5) | ja (77/83) | nein | Label 1 |
| 131 | Keine der verfügbaren Klassen | nein (0/5) | ja (6/83) | ja | weitere Klasse |

### Excel 第 130 行｜Lineareinheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Benennung 'Hubeinheit' (Lifting Unit) impliziert eine primäre Bewegung entlang einer einzigen translatorischen Achse (Hub). Ohne visuelle Informationen oder weitere Dokumente, die auf zusätzliche Achsen hindeuten, wird von einer Kinematik mit R=0 und T=1 ausgegangen. Gemäß der Entscheidungsmatrix führt dies direkt zur Klassifizierung als 'Lineareinheit'. | 名称“Hubeinheit”（Lifting Unit，升降单元）暗示其主要运动沿单一平移轴进行（升降）。在没有视觉信息或其他文件表明存在额外轴的情况下，假定运动学配置为 R=0、T=1。根据决策矩阵，这直接对应“直线单元”分类。 |


### Excel 第 131 行｜Keine der verfügbaren Klassen

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Schritt 1: Die Benennung 'Hubeinheit' (Lifting Unit) impliziert eine aktive Handhabungsaufgabe, daher greift Prioritätsregel 1 nicht. Schritt 2: Gemäß der Regel 'KEINE TEXTLICHE ERWÄHNUNG = KEINE BEWEGUNG' dürfen Achsen nur gezählt werden, wenn aktive Antriebselemente (wie 'Motor', 'Antrieb', 'Zylinder') explizit in den Dokumenten genannt sind. Die Benennung 'Hubeinheit' beschreibt die Funktion, nennt aber kein explizites Antriebselement. Daher werden R=0 und T=0 gezählt. Schritt 3: Die Entscheidungsmatrix für R=0, T=0 führt zu Fall A. Schritt 4: Bei Fall A (R=0, T=0) wird geprüft, ob eine aktive Greiffunktion vorliegt. Die 'Hubeinheit' impliziert keine Greiffunktion. Daher wird die Baugruppe als 'Keine der verfügbaren Klassen' eingestuft. | 步骤 1：名称“Hubeinheit”（Lifting Unit，升降单元）暗示其执行主动搬运任务，因此优先规则 1 不适用。步骤 2：根据“文字未提及＝没有运动”的规则，只有在文件中明确提到主动驱动元件（如“电机”“驱动装置”“气缸／液压缸”）时，才允许计入相应轴。名称“升降单元”描述了功能，但没有明确指出驱动元件。因此计为 R=0、T=0。步骤 3：决策矩阵在 R=0、T=0 时进入情形 A。步骤 4：在情形 A（R=0，T=0）中，检查是否存在主动夹持功能。“升降单元”并不暗示夹持功能。因此，该装配体被归为“不属于任何可用类别”。 |


<a id="bg-0804kk0664"></a>

## 49. 0804KK0664｜E1

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 49 |
| C | SAP Nr | 0804KK0664 |
| S | Teamcenter | AS00127924 |
| T | Datensatz | 115 BG |
| AA | Register (R2) | E1 |

Excel 第 132–133 行，共 2 条 Label；下图对应本节全部记录。

[![0804KK0664（Excel D132–D133）](figures/jonas_review_e2_e1/0804KK0664.png)](figures/jonas_review_e2_e1/0804KK0664.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 132 | Greifer | ja (5/5) | ja (80/83) | nein | Label 1 |
| 133 | Kombinierte Einheit | nein (0/5) | ja (3/83) | ja | weitere Klasse |

### Excel 第 132 行｜Greifer

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besitzt keine externen translatorischen oder rotatorischen Hauptachsen (R=0, T=0), ihre Hauptfunktion ist jedoch das Greifen von Werkstücken mittels eines integrierten 2-Finger-Parallelgreifers (PGN-plus). Gemäß Entscheidungsablauf (Fall A) führt dies zur Klassifizierung als Greifer. | 该装配体没有外部平移主轴或旋转主轴（R=0，T=0），但其主要功能是通过集成的双指平行夹爪（PGN-plus）夹持工件。根据决策流程（情形 A），应归为夹爪。 |


### Excel 第 133 行｜Kombinierte Einheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe, dargestellt als 'Anwendungsbeispiel' auf Seite 1 des PGN-plus BOSCH Dokuments und bestätigt durch die technische Zeichnung 0804KK0664.pdf, besteht aus mehreren Hauptkomponenten: einem 2-Finger-Parallelgreifer (Endeffektor), einer Schwenkeinheit (1 rotatorische Achse, R=1) und zwei linearen Achsen (Kurzhubmodul und Portalachse, 2 translatorische Achsen, T=2). Gemäß Abschnitt 3 des Codebooks werden interne Aktoren des Greifers nicht als Hauptachsen gezählt. Die Gesamtkinematik der Baugruppe umfasst somit R=1 und T=2. Nach der Kinematik-Entscheidungsmatrix (Abschnitt 4, Schritt S2) führt die Kombination R=1 und T&gt;=2 zur Klassifizierung 'Kombinierte Einheit'. Dies entspricht der Definition einer 'Kombinierten Einheit' in Abschnitt 5, die für Aufgabenbezogenes Handhaben mit heterogener/kombinierter Kinematik (T&gt;=1 und R+T&gt;=2) vorgesehen ist. | 该装配体在 PGN-plus BOSCH 文件第 1 页中被展示为“应用示例”，并得到技术图纸 0804KK0664.pdf 的证实。它由多个主要部件组成：一个双指平行夹爪（末端执行器）、一个摆转单元（1 个旋转轴，R=1）以及两个直线轴（短行程模组和龙门轴，2 个平移轴，T=2）。根据 Codebook 第 3 节，夹爪的内部执行器不计为主轴。因此，该装配体整体运动学配置为 R=1、T=2。根据运动学决策矩阵（第 4 节，步骤 S2），R=1、T&gt;=2 的组合对应“组合单元”分类。这符合第 5 节中“组合单元”的定义，即用于采用异构／组合运动学结构完成特定搬运任务的单元（T&gt;=1 且 R+T&gt;=2）。 |


<a id="bg-0804cw9430"></a>

## 50. 0804CW9430｜E1

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 50 |
| C | SAP Nr | 0804CW9430 |
| S | Teamcenter | AS90361633 |
| T | Datensatz | 115 BG |
| AA | Register (R2) | E1 |

Excel 第 134–135 行，共 2 条 Label；下图对应本节全部记录。

[![0804CW9430（Excel D134–D135）](figures/jonas_review_e2_e1/0804CW9430.png)](figures/jonas_review_e2_e1/0804CW9430.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 134 | Roboter | ja (5/5) | ja (82/83) | nein | Label 1 |
| 135 | Kombinierte Einheit | nein (0/5) | ja (1/83) | ja | weitere Klasse |

### Excel 第 134 行｜Roboter

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe ist ein Gelenkarmroboter (Stückliste Pos. 0100: Stäubli TX60), der über mindestens zwei rotatorische Gelenkachsen verfügt (R&gt;=2) und keine translatorische Hauptachse besitzt (T=0). | 该装配体是一台关节臂机器人（物料清单位置号 0100：Stäubli TX60），至少具有两个旋转关节轴（R&gt;=2），没有平移主轴（T=0）。 |


### Excel 第 135 行｜Kombinierte Einheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Schritt 1: Die Benennung 'robot unit'/'Robotereinheit' deutet auf eine aktive Handhabungsaufgabe hin, der Namens-Veto-Filter greift nicht. Schritt 2: Die Stückliste und das Stäubli-Angebot identifizieren einen 'Roboter' (Stäubli TX60CS8C), der typischerweise 6 rotatorische Achsen (R=6) besitzt. Zusätzlich ist eine 'Pinole 25/400 mm' mit 'Hub=400 mm' als translatorische Achse (T=1) dokumentiert. Interne Greiferbewegungen werden nicht gezählt. Schritt 3: Die Kombination R=6 und T=1 führt gemäß Entscheidungsmatrix zu 'Kombinierte Einheit'. | 步骤 1：名称“robot unit”／“Robotereinheit”（机器人单元）表明其执行主动搬运任务，名称否决筛选规则不适用。步骤 2：物料清单和 Stäubli 报价文件识别出一台“机器人”（Stäubli TX60CS8C），它通常具有 6 个旋转轴（R=6）。此外，文件还记载了一个“25/400 mm 伸缩套筒（Pinole）”，其“行程=400 mm”，作为一个平移轴（T=1）。内部夹持运动不计入轴数。步骤 3：根据决策矩阵，R=6、T=1 的组合对应“组合单元”。 |


<a id="bg-0804hz8350"></a>

## 51. 0804HZ8350｜E1

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 51 |
| C | SAP Nr | 0804HZ8350 |
| S | Teamcenter | AS90317924 |
| T | Datensatz | 115 BG |
| AA | Register (R2) | E1 |

Excel 第 136–137 行，共 2 条 Label；下图对应本节全部记录。

[![0804HZ8350（Excel D136–D137）](figures/jonas_review_e2_e1/0804HZ8350.png)](figures/jonas_review_e2_e1/0804HZ8350.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 136 | Multi-Achs-System (Gantry) | ja (5/5) | ja (55/83) | nein | Label 1 |
| 137 | Kombinierte Einheit | nein (0/5) | ja (28/83) | ja | weitere Klasse |

### Excel 第 136 行｜Multi-Achs-System (Gantry)

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besitzt drei unabhängige translatorische Achsen (R=0, T=3), wie aus der Stückliste (Pos. 0100: 'Mehrachssystem', 'X-Y-Z-Achse') und den technischen Zeichnungen hervorgeht. Dies führt gemäß Entscheidungsmatrix zu Fall B. Die Baugruppe erfüllt alle drei Kriterien des Gantry-Tests: (a) Die Achsen sind orthogonal angeordnet und spannen einen kartesischen Arbeitsraum auf. (b) Es sind mindestens zwei Achsen horizontal ausgerichtet. (c) Die visuelle Analyse der CAD-Bilder und Zeichnungen bestätigt eine Portal-/Brückenstruktur, bei der die Querachse beidseitig auf den parallelen Basisachsen geführt und gelagert ist. | 根据物料清单（位置号 0100：“Mehrachssystem”，即多轴系统；“X-Y-Z-Achse”，即 X-Y-Z 轴）和技术图纸，该装配体具有三个独立平移轴（R=0，T=3）。根据决策矩阵，这对应情形 B。该装配体满足龙门判定的全部三个条件：(a) 各轴相互正交布置，形成笛卡尔工作空间；(b) 至少有两个轴水平布置；(c) 对 CAD 图像和图纸的视觉分析证实，存在龙门／桥式结构，横向轴在平行基轴上采用双侧导向和支承。 |


### Excel 第 137 行｜Kombinierte Einheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besitzt drei unabhängige translatorische Achsen (R=0, T=3). Der Gantry-Test (Abschnitt 4, Schritt S3, Fall B) ist nicht bestanden, da die Basisachse in Auslegerbauweise ausgeführt ist und nicht als beidseitig geführte Portal-/Brückenstruktur (Kriterium c nicht erfüllt). Gemäß Abgrenzungsregel 6.4 wird ein solches mehrachsiges Linearsystem als 'Kombinierte Einheit' klassifiziert. | 该装配体具有三个独立平移轴（R=0，T=3）。龙门判定（第 4 节，步骤 S3，情形 B）未通过，因为基轴采用悬臂式结构，而非双侧导向的龙门／桥式结构（不满足条件 c）。根据界定规则 6.4，这种多轴直线系统被归为“组合单元”。 |


<a id="bg-0804kz8712"></a>

## 52. 0804KZ8712｜E1

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 52 |
| C | SAP Nr | 0804KZ8712 |
| S | Teamcenter | AS00231951 |
| T | Datensatz | 115 BG |
| AA | Register (R2) | E1 |

Excel 第 138–140 行，共 3 条 Label；下图对应本节全部记录。

[![0804KZ8712（Excel D138–D140）](figures/jonas_review_e2_e1/0804KZ8712.png)](figures/jonas_review_e2_e1/0804KZ8712.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 138 | Lineareinheit | ja (5/5) | ja (67/83) | nein | Label 1 |
| 139 | Multi-Achs-System (Gantry) | nein (0/5) | ja (1/83) | ja | weitere Klasse |
| 140 | Kombinierte Einheit | nein (0/5) | ja (15/83) | ja | weitere Klasse |

### Excel 第 138 行｜Lineareinheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe realisiert eine rein translatorische Bewegung entlang einer Achse zum Anheben und Absenken einer Last. Gemäß der Zählregel für Aktoren ergibt sich ein Freiheitsgrad von T=1 (eine Spindelachse) und R=0. Dies führt nach der Entscheidungsmatrix eindeutig zur Klassifizierung als Lineareinheit. | 该装配体沿一个轴实现纯平移运动，用于升起和放下载荷。根据执行器计数规则，得到自由度计数 T=1（一条丝杠轴）、R=0。按照决策矩阵，这明确对应直线单元分类。 |


### Excel 第 139 行｜Multi-Achs-System (Gantry)

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besteht aus zwei orthogonal angeordneten Lineareinheiten (Festo ELGC-BS Spindelachsen), einer horizontalen und einer vertikalen. Dies ist durch die Stückliste (Position 10 und 50 als 'SPINDELACHSE') und die technische Zeichnung (0804.KX4.725) klar ersichtlich, die eine horizontale Achse mit einer vertikal montierten Achse zeigt. Die Festo-Datenblätter beschreiben die ELGC-BS als 'Electromechanical linear axis' und erwähnen 'Gantry axis' im Typencode. Die vertikale Achse wird als 'lifter' oder 'Ausheber' bezeichnet, was ihre Funktion als Z-Achse in einem Positioniersystem unterstreicht. Die Kombination von zwei translatorischen Achsen (R=0, T=2) in orthogonaler Anordnung zur Positionierung von Lasten ist die definierende Eigenschaft eines Gantry-Systems. | 该装配体由两个相互正交布置的直线单元（Festo ELGC-BS 丝杠轴）组成，一个水平布置，另一个竖直布置。物料清单（位置号 10 和 50，名称均为“SPINDELACHSE”，即丝杠轴）以及技术图纸（0804.KX4.725）对此显示清楚，图纸中一条竖直安装的轴与一条水平轴相连接。Festo 数据表将 ELGC-BS 描述为“Electromechanical linear axis”（机电直线轴），并在型号编码中提到“Gantry axis”（龙门轴）。竖直轴被称为“lifter”或“Ausheber”（顶升装置），突出了其在定位系统中作为 Z 轴的功能。两个平移轴（R=0，T=2）以相互正交的方式组合，用于载荷定位，这正是龙门系统的定义性特征。 |


### Excel 第 140 行｜Kombinierte Einheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Schritt 1: Benennung 'Lifter'/'Ausheber' ist eine aktive Funktion, kein Veto. Schritt 2: Die Stückliste und das Angebot belegen zwei aktive, translatorische Spindelachsen (ELGC-BS-KF-45, ELGC-BS-KF-60) mit zugehörigen Motoren (T=2). Keine Rotationsachsen vorhanden (R=0). Schritt 3: R=0, T&gt;=2 führt zu Fall B. Schritt 4: Der Gantry-Test scheitert, da es sich um einen vertikalen Aufbau handelt und keine beidseitige Portalbauweise vorliegt. Ergebnis ist 'Kombinierte Einheit'. | 步骤 1：名称“Lifter”／“Ausheber”（顶升装置）表示主动功能，不触发否决条件。步骤 2：物料清单和报价文件证实，装配体具有两条配备相应电机的主动平移丝杠轴（ELGC-BS-KF-45、ELGC-BS-KF-60），因此 T=2。没有旋转轴（R=0）。步骤 3：R=0、T&gt;=2 对应情形 B。步骤 4：龙门判定未通过，因为这是竖直布置的结构，不具备双侧支承的龙门结构。结果为“组合单元”。 |


<a id="bg-0804ke7723"></a>

## 53. 0804KE7723｜E1

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 53 |
| C | SAP Nr | 0804KE7723 |
| S | Teamcenter | AS00115515 |
| T | Datensatz | 115 BG |
| AA | Register (R2) | E1 |

Excel 第 141–142 行，共 2 条 Label；下图对应本节全部记录。

[![0804KE7723（Excel D141–D142）](figures/jonas_review_e2_e1/0804KE7723.png)](figures/jonas_review_e2_e1/0804KE7723.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 141 | Multi-Achs-System (Gantry) | ja (7/7) | ja (68/83) | nein | Label 1 |
| 142 | Kombinierte Einheit | nein (0/7) | ja (15/83) | ja | weitere Klasse |

### Excel 第 141 行｜Multi-Achs-System (Gantry)

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besitzt drei translatorische Achsen (T=3) und keine rotatorische Achse (R=0). Sie erfüllt alle drei Kriterien des Gantry-Tests gemäß Abschnitt 4, Schritt S3: (a) Die Linearachsen sind orthogonal angeordnet, (b) zwei Achsen (X und Y) sind horizontal ausgerichtet und (c) die Basisachse (X-Achse) ist als Portal/Brücke beidseitig geführt und gelagert. | 该装配体具有三个平移轴（T=3），没有旋转轴（R=0）。它满足第 4 节步骤 S3 中龙门判定的全部三个条件：(a) 直线轴相互正交布置；(b) 两个轴（X 和 Y）水平布置；(c) 基轴（X 轴）以龙门／桥架形式采用双侧导向和支承。 |


### Excel 第 142 行｜Kombinierte Einheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Das Achssystem besteht aus einem Mehrachssystem (Bosch Rexroth) mit mehreren angetriebenen translatorischen Achsen: X-Achse (zwei parallele Linearmodule MKR-110-NN-3, synchron als eine Achse = T=1), eine Y-Achse (CompactModul CKK-145 mit 1850 mm Hub) und eine Z-Achse (CompactModul CKK-145 mit 170 mm Hub, vertikal über Kreuzplatte). Somit R=0, T=3. Der Gantry-Test wird jedoch nicht bestanden: Zwar sind die Achsen orthogonal (a) und es liegen horizontale Achsen vor, aber die tragende X-Achse ist als Auslegerbauweise mit Sonderverbindungswinkel (L=2964 mm) ausgeführt und nicht als beidseitig geführte Portal-/Brückenstruktur (Kriterium c nicht erfüllt). Nach Regel 6.4 (mehrachsiges Linearsystem in Auslegerbauweise) und Fall B (mind. ein Gantry-Kriterium NEIN) erfolgt die Einordnung als Kombinierte Einheit. | 该轴系统由一个 Bosch Rexroth 多轴系统构成，包含多个带驱动的平移轴：X 轴（两条平行的 MKR-110-NN-3 直线模组同步运动，计为一个轴，即 T=1）、一条 Y 轴（行程 1850 mm 的 CKK-145 紧凑型模组）和一条 Z 轴（行程 170 mm 的 CKK-145 紧凑型模组，通过十字连接板竖直布置）。因此 R=0、T=3。但龙门判定未通过：尽管各轴相互正交（a），且存在水平轴，承载用的 X 轴却采用带特殊连接角件（L=2964 mm）的悬臂式结构，而非双侧导向的龙门／桥式结构（不满足条件 c）。根据规则 6.4（悬臂式多轴直线系统）和情形 B（至少一个龙门条件为“否”），将其归为组合单元。 |


<a id="bg-0804ju4254"></a>

## 54. 0804JU4254｜E1

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 54 |
| C | SAP Nr | 0804JU4254 |
| S | Teamcenter | AS00042552 |
| T | Datensatz | 115 BG |
| AA | Register (R2) | E1 |

Excel 第 143–144 行，共 2 条 Label；下图对应本节全部记录。

[![0804JU4254（Excel D143–D144）](figures/jonas_review_e2_e1/0804JU4254.png)](figures/jonas_review_e2_e1/0804JU4254.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 143 | Rotationseinheit | ja (5/5) | ja (80/83) | nein | Label 1 |
| 144 | Kombinierte Einheit | nein (0/5) | ja (3/83) | ja | weitere Klasse |

### Excel 第 143 行｜Rotationseinheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besitzt einen rotatorischen Hauptantrieb (Schwenkantrieb, Pos. 0100) und keine translatorische Hauptachse (R=1, T=0). Der verbaute Stopperzylinder (Pos. 0105) dient als Hilfsfunktion (Arretierung) und wird gemäß Regelwerk nicht als Freiheitsgrad gezählt. | 该装配体具有一个旋转主驱动（摆转驱动装置，位置号 0100），没有平移主轴（R=1，T=0）。安装在其中的阻挡气缸（位置号 0105）用于辅助功能（锁止），按规则不计为自由度。 |


### Excel 第 144 行｜Kombinierte Einheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Schritt 1: Die Benennung 'rotation unit' deutet auf eine aktive Handhabungsaufgabe hin, Prioritätsregel 1 greift nicht. Schritt 2: Die Stückliste enthält einen 'Schwenkantrieb' (Festo DRRD) als rotatorischen Aktor (R=1) und einen 'Pn-Zylinder' (Festo DFSP) als translatorischen Aktor (T=1). Schritt 3: Gemäß Entscheidungsmatrix führt R=1 und T=1 zur Klasse 'Kombinierte Einheit'. Schritt 5: Dies entspricht dem Grenzfall 6.3 (Hub-Schwenk-Einheit). | 步骤 1：名称“rotation unit”（旋转单元）表明其执行主动搬运任务，优先规则 1 不适用。步骤 2：物料清单包含一个作为旋转执行器的“摆转驱动装置”（Festo DRRD，R=1），以及一个作为平移执行器的“气缸”（Festo DFSP，T=1）。步骤 3：根据决策矩阵，R=1、T=1 对应“组合单元”类别。步骤 5：这符合边界情形 6.3（升降摆转单元）。 |


<a id="bg-0804kt1289"></a>

## 55. 0804KT1289｜E1

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 55 |
| C | SAP Nr | 0804KT1289 |
| S | Teamcenter | AS00177742 |
| T | Datensatz | 115 BG |
| AA | Register (R2) | E1 |

Excel 第 145–146 行，共 2 条 Label；下图对应本节全部记录。

[![0804KT1289（Excel D145–D146）](figures/jonas_review_e2_e1/0804KT1289.png)](figures/jonas_review_e2_e1/0804KT1289.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 145 | Lineareinheit | ja (5/5) | ja (77/83) | nein | Label 1 |
| 146 | Kombinierte Einheit | nein (0/5) | ja (6/83) | ja | weitere Klasse |

### Excel 第 145 行｜Lineareinheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besitzt eine translatorische Achse und keine rotatorische Achse (R=0, T=1). Ihre Hauptfunktion ist, wie aus der Benennung 'Hubeinheit' und der technischen Zeichnung ersichtlich, eine lineare Hubbewegung. | 该装配体具有一个平移轴，没有旋转轴（R=0，T=1）。根据名称“Hubeinheit”（升降单元）和技术图纸可知，其主要功能是直线升降运动。 |


### Excel 第 146 行｜Kombinierte Einheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Schritt 1: Die Benennung 'Hubeinheit' beschreibt eine aktive Funktion, kein Namens-Veto. Schritt 2: Die Stückliste enthält ein 'Hubgeraet' (T=1) und eine 'Positioniereinheit' (R=1), die durch einen der dokumentierten Servomotoren angetrieben wird. Achsenzählung ist R=1, T=1. Schritt 3: Die Matrix ergibt bei R=1, T=1 'Kombinierte Einheit'. Schritt 5: Dies entspricht dem Grenzfall 6.3 (Hub-Schwenk-Einheit). | 步骤 1：名称“Hubeinheit”（升降单元）描述了主动功能，名称不触发否决条件。步骤 2：物料清单包含一个“升降装置”（T=1）和一个“定位单元”（R=1），后者由文件中记载的某一台伺服电机驱动。轴数计为 R=1、T=1。步骤 3：矩阵在 R=1、T=1 时给出“组合单元”。步骤 5：这符合边界情形 6.3（升降摆转单元）。 |


<a id="bg-0804kw1502"></a>

## 56. 0804KW1502｜E1

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 56 |
| C | SAP Nr | 0804KW1502 |
| S | Teamcenter | AS00198389 |
| T | Datensatz | 115 BG |
| AA | Register (R2) | E1 |

Excel 第 147–148 行，共 2 条 Label；下图对应本节全部记录。

[![0804KW1502（Excel D147–D148）](figures/jonas_review_e2_e1/0804KW1502.png)](figures/jonas_review_e2_e1/0804KW1502.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 147 | Lineareinheit | ja (5/5) | ja (82/83) | nein | Label 1 |
| 148 | Kombinierte Einheit | nein (0/5) | ja (1/83) | ja | weitere Klasse |

### Excel 第 147 行｜Lineareinheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe realisiert eine rein translatorische Bewegung entlang einer vertikalen Achse (T=1) und verfügt über keine rotatorischen Freiheitsgrade (R=0). Die Hauptfunktion ist der lineare Hub, angetrieben durch einen Zylinder und geführt über zwei Wellen. Gemäß der Kinematik-Entscheidungsmatrix (R=0, T=1) und der Klassendefinition handelt es sich eindeutig um eine Lineareinheit. Die Benennung 'Hubeinrichtung' / 'Lifting Device' bestätigt diese Funktion. | 该装配体沿一个竖直轴实现纯平移运动（T=1），没有旋转自由度（R=0）。其主要功能是直线升降，由一个缸驱动，并通过两根轴进行导向。根据运动学决策矩阵（R=0，T=1）和类别定义，它明确属于直线单元。名称“Hubeinrichtung”／“Lifting Device”（升降装置）证实了这一功能。 |


### Excel 第 148 行｜Kombinierte Einheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe ist eine Hubvorrichtung (Lifting Device) mit kombinierter Kinematik. Aus der technischen Zeichnung und dem 3D-Rendering ist erkennbar, dass die Vorrichtung sowohl translatorische als auch rotatorische Bewegungen ausführt: (1) Eine vertikale translatorische Achse (T=1) für die Hubbewegung entlang der Z-Achse, erkennbar an der zentralen Säule und den Führungselementen (Komponenten 1, 2, 3, 6); (2) Eine rotatorische Achse (R=1) zum Schwenken/Drehen des Werkstückträgers oder der Greifeinheit um die vertikale Achse, erkennbar an der Drehplattform mit Antriebselementen (Komponenten 101, 102, 105, 205, 206). Die Baugruppe erfüllt nicht die Gantry-Kriterien (keine kartesische Multi-Achsen-Portalbauweise mit T&gt;=2), sondern kombiniert lineare Hubbewegung mit Rotationsfunktion zur Positionierung und Ausrichtung von Werkstücken innerhalb eines Prozesses. Dies entspricht der Definition einer Kombinierten Einheit (R=1, T=1). | 该装配体是一个采用组合运动学结构的升降装置（Lifting Device）。从技术图纸和 3D 渲染图中可以看出，该装置既执行平移运动，也执行旋转运动：(1) 一条用于沿 Z 轴升降的竖直平移轴（T=1），可通过中央立柱和导向元件（部件 1、2、3、6）识别；(2) 一条用于使工件载具或夹持单元绕竖直轴摆转／旋转的旋转轴（R=1），可通过带驱动元件的旋转平台（部件 101、102、105、205、206）识别。该装配体不满足龙门条件（并非 T&gt;=2 的笛卡尔多轴龙门结构），而是将直线升降运动与旋转功能相结合，用于工艺过程中的工件定位和姿态调整。这符合组合单元的定义（R=1，T=1）。 |


<a id="bg-0804ky7179"></a>

## 57. 0804KY7179｜E1

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 57 |
| C | SAP Nr | 0804KY7179 |
| S | Teamcenter | AS00221603 |
| T | Datensatz | 115 BG |
| AA | Register (R2) | E1 |

Excel 第 149–150 行，共 2 条 Label；下图对应本节全部记录。

[![0804KY7179（Excel D149–D150）](figures/jonas_review_e2_e1/0804KY7179.png)](figures/jonas_review_e2_e1/0804KY7179.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 149 | Lineareinheit | ja (5/5) | ja (80/83) | nein | Label 1 |
| 150 | Kombinierte Einheit | nein (0/5) | ja (3/83) | ja | weitere Klasse |

### Excel 第 149 行｜Lineareinheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe realisiert eine rein translatorische Bewegung entlang einer Achse. Gemäß Stückliste (Pos. 0100) und Datenblatt ist ein einzelner Pneumatikzylinder (Festo DSBC) als Aktor verbaut. Die Kinematik entspricht somit R=0 und T=1. | 该装配体沿一个轴实现纯平移运动。根据物料清单（位置号 0100）和数据表，其中安装了单个气缸（Festo DSBC）作为执行器。因此，其运动学配置为 R=0、T=1。 |


### Excel 第 150 行｜Kombinierte Einheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe ist ein Hubgerät (Lifter) mit folgender Kinematik: (1) Eine vertikale Translationsachse (Z-Achse) durch zwei synchron arbeitende Pneumatikzylinder (zählt als T=1); (2) Eine rotatorische Schwenkachse (R=1) im oberen Bereich, erkennbar an der roten Schwenkplatte mit Drehgelenk für Orientierungsbewegungen. Dies ergibt R=1, T=1, was gemäß der Entscheidungsmatrix (Abschnitt 4, Zeile R=1, Spalte T=1) auf 'Kombinierte Einheit' führt. Die Baugruppe entspricht dem Grenzfall 6.3 (Hub-Schwenk-Einheit) und handhabt Werkstücke durch kombinierte Hub- und Orientierungsbewegungen. | 该装配体是一个升降装置（Lifter），其运动学结构如下：(1) 两个同步工作的气缸实现一条竖直平移轴（Z 轴），计为 T=1；(2) 上部有一条旋转摆转轴（R=1），可通过带旋转关节的红色摆转板识别，用于姿态调整运动。因此得到 R=1、T=1，根据决策矩阵（第 4 节，R=1 行、T=1 列）对应“组合单元”。该装配体符合边界情形 6.3（升降摆转单元），通过组合的升降和姿态调整运动来操作工件。 |


<a id="bg-0804km8175"></a>

## 58. 0804KM8175｜E1

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 58 |
| C | SAP Nr | 0804KM8175 |
| S | Teamcenter | AS00145823 |
| T | Datensatz | 115 BG |
| AA | Register (R2) | E1 |

Excel 第 151–153 行，共 3 条 Label；下图对应本节全部记录。

[![0804KM8175（Excel D151–D153）](figures/jonas_review_e2_e1/0804KM8175.png)](figures/jonas_review_e2_e1/0804KM8175.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 151 | Lineareinheit | ja (5/5) | ja (81/83) | nein | Label 1 |
| 152 | Rotationseinheit | nein (0/5) | ja (1/83) | ja | weitere Klasse |
| 153 | Kombinierte Einheit | nein (0/5) | ja (1/83) | ja | weitere Klasse |

### Excel 第 151 行｜Lineareinheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Analyse der Stückliste (Pos. 0100 'Linearachse') und der technischen Zeichnung zeigt eine einzelne, vertikal ausgerichtete translatorische Achse. Es sind keine rotatorischen Achsen verbaut. Die Zählung der Freiheitsgrade ergibt somit R=0 und T=1. Gemäß der Kinematik-Entscheidungsmatrix wird die Baugruppe als 'Lineareinheit' klassifiziert. | 对物料清单（位置号 0100：“Linearachse”，即直线轴）和技术图纸的分析显示，装配体只有一条竖直布置的平移轴，没有安装旋转轴。因此，自由度计数为 R=0、T=1。根据运动学决策矩阵，该装配体被归为“直线单元”。 |


### Excel 第 152 行｜Rotationseinheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Schritt 1: Die Benennung 'Hubeinrichtung' deutet auf eine aktive Handhabungsaufgabe hin. Schritt 2: Ein Servomotor (0101) ist als aktive rotatorische Achse (R=1) vorhanden. Die 'Linearachse' (0100) ist explizit als 'ohne Motor' beschrieben und zählt gemäß Prioritätsregel 2 nicht als aktive translatorische Achse (T=0). Schritt 3: Die Kombination R=1, T=0 ergibt 'Rotationseinheit'. | 步骤 1：名称“Hubeinrichtung”（升降装置）表明其执行主动搬运任务。步骤 2：存在一台伺服电机（0101），作为主动旋转轴（R=1）。“直线轴”（0100）被明确描述为“不带电机”，根据优先规则 2，不计为主动平移轴（T=0）。步骤 3：R=1、T=0 的组合对应“旋转单元”。 |


### Excel 第 153 行｜Kombinierte Einheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besteht aus mindestens zwei translatorischen Achsen (T=2) und keiner rotatorischen Achse (R=0). Eine Achse ist horizontal (klar sichtbar und angetrieben), die zweite Achse ist vertikal (impliziert durch die Benennung 'Hubvorrichtung' / 'Lifting Device', auch wenn der Aktor visuell nicht explizit dargestellt ist). Die Hauptfunktion ist eine Handhabungsfunktion. Gemäß der Kinematik-Entscheidungsmatrix (R=0, T&gt;=2) führt dies zu 'Fall B'. Der Gantry-Test wird nicht bestanden, da nicht mindestens zwei Achsen horizontal ausgerichtet sind (nur eine X-Achse, eine Z-Achse) und die erste horizontale Basisachse nicht beidseitig geführt ist (keine Portalstruktur). Daher wird die Baugruppe als 'Kombinierte Einheit' klassifiziert. | 该装配体至少具有两个平移轴（T=2），没有旋转轴（R=0）。其中一个轴水平布置（清楚可见且带驱动），第二个轴竖直布置（名称“Hubvorrichtung”／“Lifting Device”，即升降装置，暗示了这一点，尽管图像中未明确显示其执行器）。其主要功能是搬运操作功能。根据运动学决策矩阵（R=0，T&gt;=2），进入“情形 B”。龙门判定未通过，因为水平布置的轴不足两个（只有一条 X 轴和一条 Z 轴），且第一个水平基轴并非双侧导向（没有龙门结构）。因此，该装配体被归为“组合单元”。 |


<a id="bg-0804ky3585"></a>

## 59. 0804KY3585｜E1

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 59 |
| C | SAP Nr | 0804KY3585 |
| S | Teamcenter | AS00228511/03 |
| T | Datensatz | 115 BG |
| AA | Register (R2) | E1 |

Excel 第 154–156 行，共 3 条 Label；下图对应本节全部记录。

[![0804KY3585（Excel D154–D156）](figures/jonas_review_e2_e1/0804KY3585.png)](figures/jonas_review_e2_e1/0804KY3585.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 154 | Lineareinheit | nein (0/5) | ja (3/83) | ja | weitere Klasse |
| 155 | Multi-Achs-System (Gantry) | ja (5/5) | ja (66/83) | nein | Label 1 |
| 156 | Kombinierte Einheit | nein (0/5) | ja (14/83) | ja | weitere Klasse |

### Excel 第 154 行｜Lineareinheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Analyse der Stücklisten (0804.KX3.877) zeigt als Hauptkomponente eine 'Linearachse' (Pos. 0100) von Bosch Rexroth, angetrieben von einem 'Motor' (Pos. 0114) von Siemens. Dies belegt eindeutig eine einzige translatorische Bewegungsachse. Es gibt keine Hinweise auf rotatorische Achsen oder Greiffunktionen. Gemäß der Entscheidungsmatrix ergibt sich bei R=0 und T=1 die Klasse 'Lineareinheit'. | 对物料清单（0804.KX3.877）的分析显示，主要部件是一条 Bosch Rexroth“直线轴”（位置号 0100），由 Siemens“电机”（位置号 0114）驱动。这明确证明只有一个平移运动轴。没有证据表明存在旋转轴或夹持功能。根据决策矩阵，R=0、T=1 对应“直线单元”类别。 |


### Excel 第 155 行｜Multi-Achs-System (Gantry)

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besitzt drei translatorische Achsen (R=0, T=3), die orthogonal zueinander angeordnet sind. Sie erfüllt alle Kriterien des Gantry-Tests: (a) Die Achsen spannen einen kartesischen Arbeitsraum auf (Benennung 'Achssystem X-Y-Z'), (b) es gibt zwei horizontale Achsen (X und Y), und (c) die primäre Basisachse (X-Achse) ist gemäß CAD-Bild und Zeichnung beidseitig gelagert und bildet eine Portal-/Brückenstruktur. | 该装配体具有三个相互正交布置的平移轴（R=0，T=3）。它满足龙门判定的全部条件：(a) 各轴形成笛卡尔工作空间（名称为“Achssystem X-Y-Z”，即 X-Y-Z 轴系统）；(b) 存在两个水平轴（X 和 Y）；(c) 根据 CAD 图像和图纸，主要基轴（X 轴）采用双侧支承，构成龙门／桥式结构。 |


### Excel 第 156 行｜Kombinierte Einheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Dokumentation umfasst zwei einzelne Linearachsen: eine als 'Z-Achse' bezeichnete Baugruppe (0804.KX3.877) mit einer Bosch Rexroth Linearachse (R030.559.187, CKK-280-NN-1) inkl. Siemens-Servomotor (1FK7064) und Energiekette, sowie eine als 'Y-Achse' bezeichnete Baugruppe (0804.KX6.886). Damit liegen mindestens zwei orthogonal angeordnete, motorisch angetriebene Translationsachsen vor (R=0, T&gt;=2). Da es sich um ein Mehrachs-System in Auslegerbauweise (Cantilever, Pos. 0008) und nicht um eine beidseitig geführte Portal-/Brückenstruktur handelt, ist der Gantry-Test (Kriterium c) nicht erfüllt -&gt; Kombinierte Einheit. | 资料中包含两条独立直线轴：一个名为“Z 轴”的装配体（0804.KX3.877），包含 Bosch Rexroth 直线轴（R030.559.187，CKK-280-NN-1）、Siemens 伺服电机（1FK7064）和拖链；另一个是名为“Y 轴”的装配体（0804.KX6.886）。因此，至少存在两条相互正交布置、电机驱动的平移轴（R=0，T&gt;=2）。由于这是一个悬臂式多轴系统（Cantilever，位置号 0008），而非双侧导向的龙门／桥式结构，不满足龙门判定的条件 (c)，因此归为组合单元。 |


<a id="bg-0804gd6171"></a>

## 60. 0804GD6171｜E1

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 60 |
| C | SAP Nr | 0804GD6171 |
| S | Teamcenter | AS90191800 |
| T | Datensatz | 115 BG |
| AA | Register (R2) | E1 |

Excel 第 157–158 行，共 2 条 Label；下图对应本节全部记录。

[![0804GD6171（Excel D157–D158）](figures/jonas_review_e2_e1/0804GD6171.png)](figures/jonas_review_e2_e1/0804GD6171.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 157 | Roboter | ja (5/5) | ja (67/83) | nein | Label 1 |
| 158 | Keine der verfügbaren Klassen | nein (0/5) | ja (16/83) | ja | weitere Klasse |

### Excel 第 157 行｜Roboter

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe ist ein KUKA Gelenkarmroboter (Stückliste Pos. 0100, Typ KR10R900-2) mit mindestens zwei rotatorischen Hauptachsen und keiner translatorischen Hauptachse (R&gt;=2, T=0). Der montierte Greifer (Pos. 0002) ist ein Endeffektor und wird gemäß Regelwerk nicht für die Zählung der Hauptachsen berücksichtigt. | 该装配体是一台 KUKA 关节臂机器人（物料清单位置号 0100，型号 KR10R900-2），至少具有两个旋转主轴，没有平移主轴（R&gt;=2，T=0）。安装在其上的夹爪（位置号 0002）是末端执行器，根据规则，不计入主轴数量。 |


### Excel 第 158 行｜Keine der verfügbaren Klassen

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe ist ein Werkzeugwechselsystem. Ihre Hauptfunktion ist das Koppeln und Entkoppeln eines Werkzeugs, nicht eine primäre Bewegungs- oder Greiffunktion. Die interne Aktorik (Verriegelungskolben) dient als Hilfsfunktion zur Klemmung und zählt gemäß Regelwerk nicht als Hauptachse (R=0, T=0). Da keine funktionale Greifvorrichtung vorhanden ist, wird die Baugruppe nach dem Entscheidungsablauf (Fall A, S3) als 'Keine der verfügbaren Klassen' eingestuft. | 该装配体是一个工具快换系统。其主要功能是连接和脱开工具，而非主要的运动或夹持功能。内部驱动机构（锁紧活塞）用于夹紧这一辅助功能，根据规则不计为主轴（R=0，T=0）。由于不存在有效的夹持装置，按照决策流程（情形 A，S3），该装配体被归为“不属于任何可用类别”。 |


<a id="bg-0804lg6553"></a>

## 61. 0804LG6553｜E1

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 61 |
| C | SAP Nr | 0804LG6553 |
| S | Teamcenter | AS00234620 |
| T | Datensatz | 115 BG |
| AA | Register (R2) | E1 |

Excel 第 159–160 行，共 2 条 Label；下图对应本节全部记录。

[![0804LG6553（Excel D159–D160）](figures/jonas_review_e2_e1/0804LG6553.png)](figures/jonas_review_e2_e1/0804LG6553.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 159 | Lineareinheit | nein (0/7) | ja (9/83) | ja | weitere Klasse |
| 160 | Multi-Achs-System (Gantry) | ja (7/7) | ja (74/83) | nein | Label 1 |

### Excel 第 159 行｜Lineareinheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe ist als 'Gantry Axle' / 'Portalachse' benannt und besteht aus einer einzelnen linearen Achse (Achse 0804.LG6.615) mit Schlitten und Wegsensoren. Es gibt keine rotatorische Achse (R=0) und genau eine translatorische Achse (T=1). Die Hauptfunktion ist der lineare Transport oder die Positionierung entlang einer Richtung. Der Greifer oder Endeffektor ist nicht Teil dieser Baugruppe, sondern wird später montiert. Daher handelt es sich um eine Lineareinheit. | 该装配体名为“Gantry Axle”／“Portalachse”（龙门轴），由一条配有滑台和位移传感器的独立直线轴（轴编号 0804.LG6.615）组成。它没有旋转轴（R=0），恰好具有一个平移轴（T=1）。其主要功能是沿一个方向进行直线输送或定位。夹爪或末端执行器不属于该装配体，而是在之后安装。因此，它属于直线单元。 |


### Excel 第 160 行｜Multi-Achs-System (Gantry)

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besitzt keine rotatorischen Achsen (R=0) und mindestens zwei translatorische Achsen (T&gt;=2). Sie erfüllt alle drei Kriterien des Gantry-Tests: (a) die Linearachsen sind orthogonal angeordnet, (b) es sind zwei horizontale Achsen (X/Y) vorhanden und (c) die Basisachse ist als beidseitig gelagerte Portal-/Brückenstruktur ausgeführt, wie in der technischen Zeichnung und dem CAD-Bild ersichtlich. | 该装配体没有旋转轴（R=0），至少具有两个平移轴（T&gt;=2）。它满足龙门判定的全部三个条件：(a) 直线轴相互正交布置；(b) 存在两个水平轴（X/Y）；(c) 基轴采用双侧支承的龙门／桥式结构，技术图纸和 CAD 图像对此有所显示。 |


<a id="bg-0804fh4760"></a>

## 62. 0804FH4760｜E1

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 62 |
| C | SAP Nr | 0804FH4760 |
| S | Teamcenter | AS90308280/00 |
| T | Datensatz | 115 BG |
| AA | Register (R2) | E1 |

Excel 第 161–162 行，共 2 条 Label；下图对应本节全部记录。

[![0804FH4760（Excel D161–D162）](figures/jonas_review_e2_e1/0804FH4760.png)](figures/jonas_review_e2_e1/0804FH4760.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 161 | Roboter | ja (7/7) | ja (80/83) | nein | Label 1 |
| 162 | Keine der verfügbaren Klassen | nein (0/7) | ja (3/83) | ja | weitere Klasse |

### Excel 第 161 行｜Roboter

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe ist ein Gelenkarmroboter mit mindestens zwei rotatorischen Achsen (R&gt;=2) und keinen translatorischen Hauptachsen (T=0). Die Stückliste (Pos. 0100) und die Datenblätter identifizieren die Baugruppe explizit als Stäubli Roboter vom Typ RX160. Gemäß der Kinematik-Entscheidungsmatrix fällt diese Konfiguration eindeutig in die Klasse 'Roboter'. | 该装配体是一台关节臂机器人，至少具有两个旋转轴（R&gt;=2），没有平移主轴（T=0）。物料清单（位置号 0100）和数据表明确将其识别为 Stäubli RX160 型机器人。根据运动学决策矩阵，这种配置明确属于“机器人”类别。 |


### Excel 第 162 行｜Keine der verfügbaren Klassen

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Dokumente beschreiben ein Roboterwerkzeugwechselsystem MPS32 (bestehend aus Roboterseite mit Verriegelungseinheit und Werkzeugseite mit Grundplatte, Medien- und Steuerstrom-Durchführungen). Die Hauptfunktion dieser Baugruppe ist das automatische Ankuppeln/Verriegeln und Wechseln von Werkzeugen sowie das Durchführen von Medien und Signalen - also eine Verriegelungs- bzw. Kupplungsfunktion, keine Handhabungs-, Bewegungs- oder Greiffunktion im Sinne der Definition. Es existiert keine eigene Hauptbewegungsachse (R=0, T=0) und keine funktionale Greifvorrichtung zur Werkstückaufnahme. Die Verriegelung erfolgt lediglich als interne Hilfsfunktion. Gemäß Schritt S1 ist die Hauptfunktion keine Handhabung, daher 'Keine der verfügbaren Klassen'. | 文件描述的是一个 MPS32 机器人工具快换系统，由带锁紧单元的机器人侧部分，以及带基板、介质和控制电流通道的工具侧部分组成。该装配体的主要功能是自动连接／锁紧和更换工具，以及传递介质和信号，也就是锁紧或连接功能，而非定义意义上的搬运操作、运动或夹持功能。它没有自有的主运动轴（R=0，T=0），也没有用于抓取工件的有效夹持装置。锁紧仅作为内部辅助功能。根据步骤 S1，其主要功能不是搬运操作，因此归为“不属于任何可用类别”。 |


<a id="bg-0804ks8037"></a>

## 63. 0804KS8037｜E1

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 63 |
| C | SAP Nr | 0804KS8037 |
| S | Teamcenter | AS00164441 |
| T | Datensatz | 115 BG |
| AA | Register (R2) | E1 |

Excel 第 163–164 行，共 2 条 Label；下图对应本节全部记录。

[![0804KS8037（Excel D163–D164）](figures/jonas_review_e2_e1/0804KS8037.png)](figures/jonas_review_e2_e1/0804KS8037.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 163 | Multi-Achs-System (Gantry) | ja (7/7) | ja (82/83) | nein | Label 1 |
| 164 | Kombinierte Einheit | nein (0/7) | ja (1/83) | ja | weitere Klasse |

### Excel 第 163 行｜Multi-Achs-System (Gantry)

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besitzt mindestens zwei translatorische Achsen und keine rotatorische Achse (R=0, T&gt;=2). Der Gantry-Test (Abschnitt 4, S3) ist bestanden: Die Achsen sind kartesisch angeordnet und die Basisachse ist als beidseitig geführtes Portal ausgeführt, was durch die technischen Zeichnungen und die Stückliste (zwei parallele Linearmodule für die X-Achse) bestätigt wird. | 该装配体至少具有两个平移轴，没有旋转轴（R=0，T&gt;=2）。龙门判定（第 4 节，S3）通过：各轴采用笛卡尔布置，基轴采用双侧导向的龙门结构，技术图纸及物料清单（X 轴由两条平行直线模组组成）证实了这一点。 |


### Excel 第 164 行｜Kombinierte Einheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe ist ein Mehrachssystem (Position 0100: 'multi-axial system / X-Y axis; completely installed', HT: CKK-110-NN-1 + 2x MKR-065-NN-3). Es liegen also mindestens zwei orthogonale Linearachsen vor (R=0, T&gt;=2) -&gt; Fall B, Gantry-Test. Die Basisachse ist ein einzelnes CKK-110 Compact-Module, das einseitig (nicht als beidseitig geführte Portal-/Brückenstruktur) auf einem Gestell montiert ist (Auslegerbauweise, siehe Zeichnung mit auskragender Z/Y-Achse). Kriterium (c) des Gantry-Tests (beidseitige Führung der X-Basisachse) ist NICHT erfüllt. Gemäß Abschnitt 6.4 (mehrachsiges Linearsystem in Auslegerbauweise, nicht beidseitig geführt) erfolgt die Zuordnung zu 'Kombinierte Einheit'. | 该装配体是一个多轴系统（位置号 0100：“multi-axial system / X-Y axis; completely installed”，即完整安装的多轴系统／X-Y 轴；HT：CKK-110-NN-1 + 2x MKR-065-NN-3）。因此，至少存在两个相互正交的直线轴（R=0，T&gt;=2），进入情形 B，执行龙门判定。基轴为单个 CKK-110 紧凑型模组，以单侧方式安装在机架上，并非双侧导向的龙门／桥式结构（悬臂式结构，见带悬伸 Z/Y 轴的图纸）。龙门判定条件 (c)（X 基轴双侧导向）不满足。根据第 6.4 节（悬臂式多轴直线系统，非双侧导向），将其归为“组合单元”。 |


<a id="bg-0804ek1683"></a>

## 64. 0804EK1683｜E1

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 64 |
| C | SAP Nr | 0804EK1683 |
| S | Teamcenter | AS90152580/01 |
| T | Datensatz | 115 BG |
| AA | Register (R2) | E1 |

Excel 第 165–167 行，共 3 条 Label；下图对应本节全部记录。

[![0804EK1683（Excel D165–D167）](figures/jonas_review_e2_e1/0804EK1683.png)](figures/jonas_review_e2_e1/0804EK1683.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 165 | Rotationseinheit | nein (0/7) | ja (1/83) | ja | weitere Klasse |
| 166 | Roboter | ja (7/7) | ja (68/83) | nein | Label 1 |
| 167 | Keine der verfügbaren Klassen | nein (0/7) | ja (14/83) | ja | weitere Klasse |

### Excel 第 165 行｜Rotationseinheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die SWS 011 ist ein Schnellwechselsystem, das primär eine rotatorische Funktion erfüllt. Basierend auf den bereitgestellten Dokumenten handelt es sich um eine Kolbenhubkontrolle (Rundschalttisch-ähnliche Baugruppe) mit einer zentralen Rotationsachse. Die Baugruppe besitzt genau eine rotatorische Achse (R=1) und keine translatorischen Achsen (T=0). Es handelt sich um ein Taktsystem zum Drehen und Positionieren von Werkzeugen oder Werkstücken um eine definierte Rotationsachse. Dies entspricht der Definition einer Rotationseinheit gemäß Abschnitt 5 des Codebuches: 'Drehen, Schwenken, Takten oder Orientieren um genau eine definierte Rotationsachse.' | SWS 011 是一个主要实现旋转功能的快换系统。根据提供的文件，它是一个具有中央旋转轴的活塞行程监测装置（类似旋转分度台的装配体）。该装配体恰好具有一个旋转轴（R=1），没有平移轴（T=0）。这是一个用于使工具或工件绕确定的旋转轴旋转并定位的分度系统。这符合 Codebook 第 5 节对旋转单元的定义：“绕恰好一个确定的旋转轴进行旋转、摆转、分度或姿态调整。” |


### Excel 第 166 行｜Roboter

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe ist ein Gelenkarmroboter (FANUC LRM-200iD/7L), der ausweislich der technischen Zeichnung und der Stückliste über mindestens zwei rotatorische Gelenkachsen und keine translatorischen Hauptachsen verfügt (R&gt;=2, T=0). Die Hauptfunktion ist die universelle Handhabung. | 该装配体是一台关节臂机器人（FANUC LRM-200iD/7L）。根据技术图纸和物料清单，它至少具有两个旋转关节轴，没有平移主轴（R&gt;=2，T=0）。其主要功能是通用搬运操作。 |


### Excel 第 167 行｜Keine der verfügbaren Klassen

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe ist ein Schnellwechselsystem (SWS). Die Hauptfunktion ist das Koppeln und Entkoppeln von Werkzeugen, nicht die Handhabung eines Werkstücks. Die interne, pneumatische Verriegelungsbewegung ist eine Hilfsfunktion (ähnlich einer Klemmung) und zählt gemäß Regelwerk nicht als Hauptachse. Somit sind die Freiheitsgrade R=0 und T=0. Da keine Greiffunktion (z.B. Greifbacken) vorhanden ist, führt die Analyse nach Schritt S3 (Fall A) zur Klassifizierung 'Keine der verfügbaren Klassen'. | 该装配体是一个快换系统（SWS）。其主要功能是连接和脱开工具，而非操作工件。内部气动锁紧运动属于辅助功能（类似夹紧），根据规则不计为主轴。因此，自由度计数为 R=0、T=0。由于不存在夹持功能（例如夹爪指），根据步骤 S3（情形 A）进行分析后，归为“不属于任何可用类别”。 |


<a id="bg-0804ev7706"></a>

## 65. 0804EV7706｜E1

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 65 |
| C | SAP Nr | 0804EV7706 |
| S | Teamcenter | AS90158200/01 |
| T | Datensatz | 115 BG |
| AA | Register (R2) | E1 |

Excel 第 168–169 行，共 2 条 Label；下图对应本节全部记录。

[![0804EV7706（Excel D168–D169）](figures/jonas_review_e2_e1/0804EV7706.png)](figures/jonas_review_e2_e1/0804EV7706.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 168 | Roboter | ja (7/7) | ja (82/83) | nein | Label 1 |
| 169 | Kombinierte Einheit | nein (0/7) | ja (1/83) | ja | weitere Klasse |

### Excel 第 168 行｜Roboter

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe ist ein Knickarmroboter (KUKA, Pos. 104), der über mindestens zwei rotatorische Hauptachsen und keine translatorische Achse verfügt (R&gt;=2, T=0). Gemäß der Kinematik-Entscheidungsmatrix (Abschnitt 4, S2) führt dies zur Klassifizierung als 'Roboter'. Der montierte Greifer ist ein Endeffektor und wird gemäß Regelwerk nicht für die Zählung der Hauptachsen berücksichtigt. | 该装配体是一台关节臂机器人（KUKA，位置号 104），至少具有两个旋转主轴，没有平移轴（R&gt;=2，T=0）。根据运动学决策矩阵（第 4 节，S2），应归为“机器人”。安装在其上的夹爪是末端执行器，根据规则，不计入主轴数量。 |


### Excel 第 169 行｜Kombinierte Einheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Hauptkomponente ist ein KUKA-Knickarmroboter (Pos. 104, 3843.AV5.881), der über mindestens zwei rotatorische Gelenkachsen verfügt (R&gt;=2). Zusätzlich sind mehrere Pick-and-Place-Endeffektoren mit pneumatischen Kompaktschlitten (R412.019.211, Hub=20) und Vakuumgreifern (Vakuumpumpe LEMAX90X14S, Filter, Gleitschuhe/Sauger) verbaut. Ein Standard-Knickarmroboter allein wäre 'Roboter' (R&gt;=2, T=0). Da die Baugruppe jedoch als integrierte Einheit einen Roboter mit zusätzlichen translatorischen Greifachsen und Vakuum-Greiffunktionen (Pick-and-Place-Untergruppen) kombiniert und eine heterogene, kombinierte Kinematik zur Handhabung/Umsetzung von Werkstücken darstellt, fällt die Gesamtbaugruppe unter die Definition der Kombinierten Einheit (T&gt;=1 und R+T&gt;=2, Mehrachs-Umsetzer). Die reine Roboterkinematik wird durch die aufgesetzten Greif-/Hubfunktionen der Endeffektoren zu einem kombinierten Handhabungssystem erweitert. | 主要部件是一台 KUKA 关节臂机器人（位置号 104，3843.AV5.881），至少具有两个旋转关节轴（R&gt;=2）。此外，还安装了多个取放末端执行器，配有气动紧凑型滑台（R412.019.211，行程=20）和真空夹持装置（LEMAX90X14S 真空泵、过滤器、滑靴／吸盘）。仅有标准关节臂机器人时，应属于“机器人”（R&gt;=2，T=0）。但该装配体作为一个集成单元，将机器人与额外的平移夹持轴和真空夹持功能（取放子装配体）相结合，形成用于工件操作／移载的异构组合运动学结构，因此整个装配体符合组合单元的定义（T&gt;=1 且 R+T&gt;=2，多轴移载装置）。末端执行器附加的夹持／升降功能，将单纯的机器人运动学结构扩展为一个组合搬运系统。 |


<a id="bg-0804ku2401"></a>

## 66. 0804KU2401｜E1

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 66 |
| C | SAP Nr | 0804KU2401 |
| S | Teamcenter | AS00177443 |
| T | Datensatz | 115 BG |
| AA | Register (R2) | E1 |

Excel 第 170–172 行，共 3 条 Label；下图对应本节全部记录。

[![0804KU2401（Excel D170–D172）](figures/jonas_review_e2_e1/0804KU2401.png)](figures/jonas_review_e2_e1/0804KU2401.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 170 | Lineareinheit | ja (7/7) | ja (80/83) | nein | Label 1 |
| 171 | Kombinierte Einheit | nein (0/7) | ja (1/83) | ja | weitere Klasse |
| 172 | Keine der verfügbaren Klassen | nein (0/7) | ja (2/83) | ja | weitere Klasse |

### Excel 第 170 行｜Lineareinheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besitzt eine translatorische Achse, angetrieben durch einen Pneumatikzylinder (Pos. 100, R422001085), und keine rotatorische Achse (R=0, T=1). Die Funktion ist ein reiner vertikaler Hub, wie durch die Benennung 'Hubeinrichtung' und die technische Zeichnung bestätigt wird. | 该装配体具有一个由气缸（位置号 100，R422001085）驱动的平移轴，没有旋转轴（R=0，T=1）。其功能是纯竖直升降，名称“Hubeinrichtung”（升降装置）和技术图纸证实了这一点。 |


### Excel 第 171 行｜Kombinierte Einheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe 0804.GN5.690 'Hub-/Positioniereinheit' (Lifting Device) ist eine pneumatische Einheit, die Bewegungen in mindestens zwei Freiheitsgraden ermöglicht. Basierend auf der Stückliste und der technischen Dokumentation sind folgende Hauptkomponenten vorhanden: (1) Ein pneumatischer Doppelwirkerzylinder (Kompaktzylinder Serie CCI oder ähnlich) als Antriebselement für vertikale Bewegung (T=1), (2) Eine Hubplatte (Bauteil 0100) für die Lasttragung, (3) Befestigungselemente und eine Abdeckung. Die Funktion ist das Heben und Positionieren von Werkstücken. Die Kinematik zeigt R=0 (keine Drehachse) und T≥1 (translatorische Bewegung in Z-Richtung). Die Baugruppe erfüllt nicht die Kriterien eines reinen Gantry-Systems (kein kartesisches XY-System mit T≥2 und Portalbauweise), sondern stellt eine spezialisierte Hub- und Positioniereinheit dar, die Heben/Senken mit Positionierungsfunktion kombiniert. Dies entspricht der Definition einer Kombinierten Einheit mit kombinierter Kinematik zur Aufnahme und Positionierung von Werkstücken. | 装配体 0804.GN5.690“升降／定位单元”（Lifting Device）是一个至少能够实现两个自由度运动的气动单元。根据物料清单和技术资料，存在以下主要部件：(1) 一个作为竖直运动驱动元件的气动双作用缸（CCI 系列紧凑型气缸或类似型号，T=1）；(2) 一块用于承载的升降板（部件 0100）；(3) 紧固件和一个防护罩。其功能是升降和定位工件。运动学配置显示 R=0（没有旋转轴）、T≥1（沿 Z 方向平移）。该装配体不满足纯龙门系统的条件（并非采用龙门结构且 T≥2 的笛卡尔 XY 系统），而是一个将升降与定位功能相结合的专用升降定位单元。这符合组合单元的定义，即采用组合运动学结构来承接和定位工件。 |


### Excel 第 172 行｜Keine der verfügbaren Klassen

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Schritt 1: Die offizielle Benennung 'Hubeinrichtung'/'Lifting Device' ist eine Grenzsituation, jedoch bezeichnet die Kernkomponente (Pos. 001 'Hub-/Positioniereinheit' 0804.GN5.690) mit dem verbauten doppeltwirkenden Pneumatikzylinder (Aventics CCI, D=32) eine aktive translatorische Handhabungsfunktion. ABER: Die Baugruppe enthält primär statische Trägerelemente (Hubplatte/lift plate, Befestigungssatz/fastening parts kit, Abdeckung/cover). Da 'Hubeinrichtung' als Träger-/Aufnahmefunktion für eine externe Hub-/Positioniereinheit fungiert (HUPOS eco-L Zubehörsatz mit Hubplatte, Befestigung, Abdeckung) und keine eigenständige aktive Aktorik als Hauptbaugruppe dokumentiert ist, greift der Namens-Charakter der Befestigung/Aufnahme. Die dominierenden dokumentierten Positionen sind statische Halte-/Befestigungsteile. | 步骤 1：正式名称“Hubeinrichtung”／“Lifting Device”（升降装置）属于边界情形，但核心部件（位置号 001：“升降／定位单元”0804.GN5.690）配有双作用气缸（Aventics CCI，D=32），表明其具有主动的平移搬运功能。但是：该装配体主要包含静态承载元件（升降板／lift plate、紧固件套件／fastening parts kit、防护罩／cover）。由于这里的“升降装置”承担的是外部升降／定位单元的承载／安装功能（HUPOS eco-L 附件套件，包含升降板、紧固件和防护罩），且未记载其作为主装配体具有独立的主动驱动机构，因此适用名称所体现的紧固／承载属性。文件中占主导的条目是静态支承／紧固部件。 |


<a id="bg-0804lh9239"></a>

## 67. 0804LH9239｜E1

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 67 |
| C | SAP Nr | 0804LH9239 |
| S | Teamcenter | AS00306708 |
| T | Datensatz | 115 BG |
| AA | Register (R2) | E1 |

Excel 第 173–175 行，共 3 条 Label；下图对应本节全部记录。

[![0804LH9239（Excel D173–D175）](figures/jonas_review_e2_e1/0804LH9239.png)](figures/jonas_review_e2_e1/0804LH9239.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 173 | Lineareinheit | nein (0/7) | ja (4/83) | ja | weitere Klasse |
| 174 | Kombinierte Einheit | nein (0/7) | ja (1/83) | ja | weitere Klasse |
| 175 | Keine der verfügbaren Klassen | ja (7/7) | ja (78/83) | nein | Label 1 |

### Excel 第 173 行｜Lineareinheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe ist eine Steuertafel-Befestigungsvorrichtung (control panel fixing) mit einer einzigen translatorischen Bewegungsachse. Gemäß der technischen Zeichnung und den CAD-Renderings verfügt die Baugruppe über einen horizontal ausgerichteten Linearantrieb (Strut Profile 0101 und 0102 mit Längen 462 mm und 300 mm), der eine lineare Verfahrbewegung in einer Richtung ermöglicht. Die Stückliste enthält Lagerbock (0100), Strebenprofil-Komponenten und Befestigungselemente, aber keine rotatorischen Aktoren. Es gibt keine Greiffunktion und keine mehreren orthogonalen Achsen. Die Kinematik entspricht R=0 (keine Rotation) und T=1 (eine Translationsachse), was eindeutig der Definition einer Lineareinheit entspricht: linearer Transport oder Positionierung entlang genau einer Richtung. | 该装配体是一个操作面板固定装置（control panel fixing），具有单一平移运动轴。根据技术图纸和 CAD 渲染图，它具有一个水平布置的直线驱动机构（支撑型材 0101 和 0102，长度分别为 462 mm 和 300 mm），能够沿一个方向进行直线移动。物料清单包含支承座（0100）、支撑型材部件和紧固件，但没有旋转执行器。它不具备夹持功能，也不存在多个相互正交的轴。其运动学配置为 R=0（没有旋转）、T=1（一个平移轴），明确符合直线单元的定义：恰好沿一个方向进行直线输送或定位。 |


### Excel 第 174 行｜Kombinierte Einheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe 'Bedienpultbefestigung' (control panel fixing) ist eine mechanische Halterung/Befestigungsvorrichtung für ein Bedienfeld. Analyse der Stückliste zeigt: (1) Vertikale Hubbewegung über Zylinderschraube (Item 200, T=1), (2) Horizontale Schwenkbewegung über Lagerbock-Pedestal (Item 100, R=1), (3) Horizontale Linearführung über Strebenprofil und Führungselemente (T=1). Die Kinematik kombiniert mindestens eine Rotationsachse (Schwenk-Pedestal) und mindestens zwei Translationsachsen (vertikaler Hub + horizontale Verschiebung). Dies ergibt R=1, T≥2. Laut Entscheidungsmatrix (Abschnitt 4) führt die Kombination R=1, T≥2 zur Klasse 'Kombinierte Einheit'. Die Baugruppe ist nicht als beidseitig geführte Portal-/Brückenstruktur ausgeführt (keine Gantry-Kriterien erfüllt), sondern als Auslegerbauweise mit Schwenk- und Hubfunktionalität für die Positionierung eines Bedienfeldes im Arbeitsraum. | 装配体“Bedienpultbefestigung”（control panel fixing，操作面板固定装置）是一个用于操作面板的机械支架／固定装置。对物料清单的分析显示：(1) 通过圆柱头螺钉（条目 200）实现竖直升降运动（T=1）；(2) 通过支承座（条目 100）实现水平摆转运动（R=1）；(3) 通过支撑型材和导向元件实现水平直线导向（T=1）。该运动学结构将至少一个旋转轴（摆转支座）与至少两个平移轴（竖直升降＋水平移动）组合起来。因此得到 R=1、T≥2。根据决策矩阵（第 4 节），R=1、T≥2 的组合对应“组合单元”类别。该装配体并非双侧导向的龙门／桥式结构（未满足龙门条件），而是采用悬臂式结构，并具有摆转和升降功能，用于在工作空间内定位操作面板。 |


### Excel 第 175 行｜Keine der verfügbaren Klassen

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe ist eine passive, manuell verstellbare Halterung für ein Bedienpult. Aus den CAD-Bildern, der Zeichnung und der Stückliste geht hervor, dass keine Aktoren (Motoren, Zylinder) verbaut sind. Die Gelenke dienen der manuellen Justage. Gemäß Codebook werden manuelle Einstellachsen nicht gezählt (R=0, T=0). Die Hauptfunktion ist die statische Befestigung und Positionierung eines HMI, keine Handhabungsaufgabe im Sinne einer automatisierten Werkstückmanipulation. Gemäß Schritt S1 des Entscheidungsablaufs wird die Baugruppe daher dieser Klasse zugeordnet. | 该装配体是一个用于操作面板、可手动调节的被动支架。CAD 图像、图纸和物料清单表明，其中没有安装执行器（电机、缸）。关节用于手动调整。根据 Codebook，手动调节轴不计入轴数（R=0，T=0）。其主要功能是静态固定和定位人机界面（HMI），并非自动操纵工件意义上的搬运任务。因此，根据决策流程步骤 S1，将该装配体归入这一类别。 |


<a id="bg-0804lb3626"></a>

## 68. 0804LB3626｜E1

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 68 |
| C | SAP Nr | 0804LB3626 |
| S | Teamcenter | AS00245227 |
| T | Datensatz | 115 BG |
| AA | Register (R2) | E1 |

Excel 第 176–177 行，共 2 条 Label；下图对应本节全部记录。

[![0804LB3626（Excel D176–D177）](figures/jonas_review_e2_e1/0804LB3626.png)](figures/jonas_review_e2_e1/0804LB3626.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 176 | Lineareinheit | ja (7/7) | ja (80/83) | nein | Label 1 |
| 177 | Kombinierte Einheit | nein (0/7) | ja (3/83) | ja | weitere Klasse |

### Excel 第 176 行｜Lineareinheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besitzt eine translatorische Achse (T=1), die durch einen Pneumatikzylinder (Pos. 100) angetrieben und durch zwei Linearführungen (Pos. 0004) geführt wird. Es ist keine rotatorische Achse (R=0) vorhanden. Die Hauptfunktion ist, wie aus der Benennung 'Lifter' hervorgeht, ein linearer Hub. | 该装配体具有一个平移轴（T=1），由气缸（位置号 100）驱动，并通过两条直线导轨（位置号 0004）导向。它没有旋转轴（R=0）。根据名称“Lifter”（顶升装置），其主要功能是直线升降。 |


### Excel 第 177 行｜Kombinierte Einheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besitzt zwei unabhängige, translatorische Achsen (R=0, T=2): eine horizontale Verfahrachse (Pos. 4, Lineareinheit) und eine vertikale Hubachse (Pos. 100, Pneumatikzylinder). Gemäß Entscheidungsmatrix (Fall B) ist der Gantry-Test anzuwenden. Dieser schlägt fehl, da nur eine Achse horizontal ausgerichtet ist (Kriterium b nicht erfüllt) und die Konstruktion als Ausleger und nicht als Portal ausgeführt ist (Kriterium c nicht erfüllt). Gemäß Regel 6.4 wird ein mehrachsiges Linearsystem in Auslegerbauweise als 'Kombinierte Einheit' klassifiziert. | 该装配体具有两个独立平移轴（R=0，T=2）：一个水平移动轴（位置号 4，直线单元）和一个竖直升降轴（位置号 100，气缸）。根据决策矩阵（情形 B），应执行龙门判定。判定未通过，因为只有一个轴水平布置（不满足条件 b），且结构采用悬臂形式而非龙门形式（不满足条件 c）。根据规则 6.4，悬臂式多轴直线系统被归为“组合单元”。 |


<a id="bg-0804ku7061"></a>

## 69. 0804KU7061｜E1

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 69 |
| C | SAP Nr | 0804KU7061 |
| S | Teamcenter | AS00199717 |
| T | Datensatz | 115 BG |
| AA | Register (R2) | E1 |

Excel 第 178–179 行，共 2 条 Label；下图对应本节全部记录。

[![0804KU7061（Excel D178–D179）](figures/jonas_review_e2_e1/0804KU7061.png)](figures/jonas_review_e2_e1/0804KU7061.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 178 | Multi-Achs-System (Gantry) | nein (0/7) | ja (1/83) | ja | weitere Klasse |
| 179 | Keine der verfügbaren Klassen | ja (7/7) | ja (82/83) | nein | Label 1 |

### Excel 第 178 行｜Multi-Achs-System (Gantry)

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe ist ein Gestell (supporting frame) mit einer räumlichen Struktur aus Aluminiumprofilen (Strebenprofilen). Basierend auf den 3D-CAD-Renderings und der technischen Zeichnung zeigt die Baugruppe folgende charakteristische Merkmale: (1) Ein dreidimensionales Rahmensystem mit vier vertikalen Stützen und horizontalen Querverbindungen, (2) mehrere translatorische Achsen (X, Y, Z-Richtung möglich durch die Raumstruktur), (3) keine rotatorischen Achsen (R=0), (4) eine Basis-Rahmenstruktur mit Gelenkfüßen (hinged feet) zur Positionierung. Die Stückliste enthält ausschließlich Strukturkomponenten (Strebenprofil, Bolzenverbinder, Abdeckungen, Gelenkfüße) ohne Antriebe, Zylinder oder Greifer. Die Geometrie und Konstruktion entsprechen einem Portal-/Gantry-Rahmen, der als Grundstruktur für mehrachsige Bewegungssysteme dient. Dies ist typisch für eine Gantry-Klassifizierung: ein statisches Rahmensystem mit potenziellen translatorischen Freiheitsgraden in mehreren Achsen. | 该装配体是一个由铝型材（支撑型材）构成空间结构的机架（supporting frame）。根据 3D CAD 渲染图和技术图纸，该装配体显示出以下典型特征：(1) 具有四根竖直支柱和水平横向连接件的三维框架系统；(2) 多个平移轴（空间结构使 X、Y、Z 方向成为可能）；(3) 没有旋转轴（R=0）；(4) 带有用于定位的铰接支脚（hinged feet）的基础框架结构。物料清单仅包含结构部件（支撑型材、螺栓连接件、盖板、铰接支脚），不含驱动装置、缸或夹爪。其几何形状和结构符合龙门／Gantry 框架，作为多轴运动系统的基础结构。这是龙门分类的典型情况：一个在多个轴方向具有潜在平移自由度的静态框架系统。 |


### Excel 第 179 行｜Keine der verfügbaren Klassen

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe ist ein statisches Gestell, das ausschließlich aus Aluminiumprofilen, Verbindungselementen und Füßen besteht. Die Stückliste und die Zeichnungen weisen keinerlei Aktoren, Führungen oder andere bewegliche Komponenten auf. Somit besitzt die Baugruppe keine Freiheitsgrade (R=0, T=0) und ihre Hauptfunktion ist nicht die Handhabung, sondern das Tragen anderer Komponenten. Gemäß Schritt S1 des Entscheidungsablaufs fällt sie daher in diese Kategorie. | 该装配体是一个静态机架，仅由铝型材、连接件和支脚组成。物料清单和图纸均未显示任何执行器、导向机构或其他可动部件。因此，该装配体没有自由度（R=0，T=0），其主要功能并非搬运操作，而是支承其他部件。所以，根据决策流程步骤 S1，它属于这一类别。 |


<a id="bg-0804jt7787"></a>

## 70. 0804JT7787｜E1

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 70 |
| C | SAP Nr | 0804JT7787 |
| S | Teamcenter | AS00046110 |
| T | Datensatz | 115 BG |
| AA | Register (R2) | E1 |

Excel 第 180–181 行，共 2 条 Label；下图对应本节全部记录。

[![0804JT7787（Excel D180–D181）](figures/jonas_review_e2_e1/0804JT7787.png)](figures/jonas_review_e2_e1/0804JT7787.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 180 | Multi-Achs-System (Gantry) | nein (0/7) | ja (1/83) | ja | weitere Klasse |
| 181 | Keine der verfügbaren Klassen | ja (7/7) | ja (82/83) | nein | Label 1 |

### Excel 第 180 行｜Multi-Achs-System (Gantry)

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe ist ein Gestell/Rahmen (supporting frame) aus Aluminiumprofilen von Bosch Rexroth. Die Stückliste zeigt mehrere Strebenprofil-Komponenten (strut profiles) in verschiedenen Abmessungen (45x90, 45x45) mit Längen von bis zu 2.533,5 mm, die mittels Bolzenverbinder (bolt connectors) verbunden sind. Die 3D-CAD-Renderings und technische Zeichnung zeigen eine rechteckige Rahmenstruktur mit vier vertikalen Stützen und horizontalen Querverbindungen. Dies ist eine statische, nicht-bewegliche Strukturkomponente ohne translatorische oder rotatorische Achsen. Eine Gantry ist eine Portalrahmen-Struktur, die typischerweise als Trägerkonstruktion für bewegliche Systeme dient. Diese Baugruppe stellt das Grundgerüst dar und erfüllt diese Definition als stationäre Rahmenkonstruktion. | 该装配体是一个由 Bosch Rexroth 铝型材组成的机架／框架（supporting frame）。物料清单显示，多个不同截面尺寸（45x90、45x45）的支撑型材部件（strut profiles）通过螺栓连接件（bolt connectors）连接，长度最大为 2.533,5 mm（即 2533.5 mm）。3D CAD 渲染图和技术图纸显示，一个矩形框架结构具有四根竖直支柱和水平横向连接件。这是一个静态、不可运动的结构部件，没有平移轴或旋转轴。龙门（Gantry）是一种通常作为可动系统承载结构的门式框架。该装配体构成基础骨架，作为固定式框架结构满足这一定义。 |


### Excel 第 181 行｜Keine der verfügbaren Klassen

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe ist ein statisches Gestell ('supporting frame') aus Aluminiumprofilen und Verbindungselementen, wie die Stückliste und die Zeichnung belegen. Sie besitzt keine Aktoren (R=0, T=0) und keine Greifvorrichtung. Die Hauptfunktion ist das Tragen anderer Komponenten und nicht die Handhabungstechnik. Gemäß Regel S1 wird die Baugruppe daher als 'Keine der verfügbaren Klassen' klassifiziert. | 根据物料清单和图纸，该装配体是一个由铝型材和连接件组成的静态机架（supporting frame）。它没有执行器（R=0，T=0），也没有夹持装置。其主要功能是支承其他部件，而非执行搬运技术中的操作。因此，根据规则 S1，将该装配体归为“不属于任何可用类别”。 |


<a id="bg-0804ly4947"></a>

## 71. 0804LY4947｜E1

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 71 |
| C | SAP Nr | 0804LY4947 |
| S | Teamcenter | AS00378575 |
| T | Datensatz | 115 BG |
| AA | Register (R2) | E1 |

Excel 第 182–183 行，共 2 条 Label；下图对应本节全部记录。

[![0804LY4947（Excel D182–D183）](figures/jonas_review_e2_e1/0804LY4947.png)](figures/jonas_review_e2_e1/0804LY4947.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 182 | Lineareinheit | ja (7/7) | ja (82/83) | nein | Label 1 |
| 183 | Kombinierte Einheit | nein (0/7) | ja (1/83) | ja | weitere Klasse |

### Excel 第 182 行｜Lineareinheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe realisiert eine rein translatorische Bewegung entlang einer Achse (vertikaler Hub), angetrieben durch einen Pneumatikzylinder. Es sind keine rotatorischen Hauptachsen vorhanden (R=0, T=1). | 该装配体由气缸驱动，沿一个轴实现纯平移运动（竖直升降）。它没有旋转主轴（R=0，T=1）。 |


### Excel 第 183 行｜Kombinierte Einheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe 'Lifting Unit' (Hubeinheit) besitzt eine kombinierte Kinematik mit mindestens einer translatorischen Achse (vertikale Bewegung durch Zylinder DSBC-32-150) und einer rotatorischen Achse (Drehbewegung um die vertikale Achse, erkennbar durch die Flexible Coupling, den Shaft und die Turret-Stop-Komponenten). Die Stückliste zeigt: 1 Zylinder, 1 Flexible Coupling, 1 Shaft, 1 Turret Stop, 2 lineare Führungen (C-MAKC1412M/L) und 2 Proximity Switches. Die 3D-CAD-Renderings zeigen eine Plattform mit mehreren Positionen (unterschiedliche Ansichten deuten auf Rotationsfähigkeit hin) und vertikale Führungsschienen. Dies entspricht dem Kinematik-Profil R=1, T=1 einer Kombinierten Einheit, die Werkstücke positioniert, ausrichtet und wendet. Die Baugruppe ist keine reine Lineareinheit (T=1 allein) und keine reine Rotationseinheit (R=1 allein), sondern kombiniert beide Bewegungsarten. | 装配体“Lifting Unit”（升降单元）采用组合运动学结构，至少具有一个平移轴（通过 DSBC-32-150 气缸实现竖直运动）和一个旋转轴（绕竖直轴旋转，可通过柔性联轴器、轴和转塔止挡部件识别）。物料清单显示：1 个气缸、1 个柔性联轴器、1 根轴、1 个转塔止挡、2 个直线导向机构（C-MAKC1412M/L）和 2 个接近开关。3D CAD 渲染图显示一个具有多个位置的平台（不同视图暗示其具备旋转能力）及竖直导轨。这符合用于工件定位、姿态调整和翻转的组合单元的运动学配置 R=1、T=1。该装配体并非单纯的直线单元（仅 T=1），也不是单纯的旋转单元（仅 R=1），而是将两种运动方式结合起来。 |


<a id="bg-0804lz1241"></a>

## 72. 0804LZ1241｜E1

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 72 |
| C | SAP Nr | 0804LZ1241 |
| S | Teamcenter | AS00379611 |
| T | Datensatz | 115 BG |
| AA | Register (R2) | E1 |

Excel 第 184–185 行，共 2 条 Label；下图对应本节全部记录。

[![0804LZ1241（Excel D184–D185）](figures/jonas_review_e2_e1/0804LZ1241.png)](figures/jonas_review_e2_e1/0804LZ1241.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 184 | Rotationseinheit | ja (6/6) | ja (80/83) | nein | Label 1 |
| 185 | Kombinierte Einheit | nein (0/6) | ja (3/83) | ja | weitere Klasse |

### Excel 第 184 行｜Rotationseinheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besitzt genau eine rotatorische Hauptachse (R=1), die durch den Servomotor (Pos. 0100) in Kombination mit dem Winkelgetriebe (Pos. 0101) realisiert wird, und keine translatorische Achse (T=0). | 该装配体恰好具有一个旋转主轴（R=1），由伺服电机（位置号 0100）与直角减速器（位置号 0101）共同实现，没有平移轴（T=0）。 |


### Excel 第 185 行｜Kombinierte Einheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besteht aus einer Basis, die eine rotatorische Bewegung ermöglicht (R=1, angetrieben durch Servomotor 0100 und Planetengetriebe 0101), und einer darauf montierten Einheit, die eine translatorische Bewegung ausführt (T=1, angetrieben durch Servomotor 0200 und Planetengetriebe 0201). Gemäß Abschnitt 3 des Codebooks zählen wir einen Aktor für die Rotation und einen Aktor für die Translation. Die Kinematik-Entscheidungsmatrix (Abschnitt 4, Schritt S2) weist bei R=1 und T=1 die Klasse 'Kombinierte Einheit' zu. Dies wird durch die Klassendefinition (Abschnitt 5) und den Grenzfall 6.3 ('Hub-Schwenk-Einheit mit Greifer -&gt; R=1, T=1 -&gt; Kombinierte Einheit') bestätigt, da die vorliegende Baugruppe eine solche Hub-Schwenk-Kinematik darstellt. | 该装配体由一个能够旋转的基座（R=1，由伺服电机 0100 和行星减速器 0101 驱动），以及安装在基座上、执行平移运动的单元（T=1，由伺服电机 0200 和行星减速器 0201 驱动）组成。根据 Codebook 第 3 节，分别计入一个旋转执行器和一个平移执行器。运动学决策矩阵（第 4 节，步骤 S2）在 R=1、T=1 时给出“组合单元”类别。类别定义（第 5 节）和边界情形 6.3（“带夹爪的升降摆转单元 → R=1、T=1 → 组合单元”）也证实了这一点，因为当前装配体正是这种升降摆转运动学结构。 |


<a id="bg-3843ce1617"></a>

## 73. 3843CE1617｜E1

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 73 |
| C | SAP Nr | 3843CE1617 |
| S | Teamcenter | AS00277646/01 |
| T | Datensatz | 115 BG |
| AA | Register (R2) | E1 |

Excel 第 186–187 行，共 2 条 Label；下图对应本节全部记录。

[![3843CE1617（Excel D186–D187）](figures/jonas_review_e2_e1/3843CE1617.png)](figures/jonas_review_e2_e1/3843CE1617.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 186 | Multi-Achs-System (Gantry) | ja (6/6) | ja (74/83) | nein | Label 1 |
| 187 | Kombinierte Einheit | nein (0/6) | ja (9/83) | ja | weitere Klasse |

### Excel 第 186 行｜Multi-Achs-System (Gantry)

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besitzt ausschließlich translatorische Achsen (R=0, T&gt;=2) und erfüllt alle Kriterien des Gantry-Tests: (a) die Achsen sind orthogonal angeordnet, (b) es gibt mindestens zwei Horizontalachsen (X, Y), (c) die Basisachse (X) ist beidseitig als Portal geführt. Die Dokumente (Zeichnung, Angebot, Montageanleitung) bezeichnen die Baugruppe explizit als 'Gantry' bzw. 'Portalachssystem'. | 该装配体只有平移轴（R=0，T&gt;=2），并满足龙门判定的全部条件：(a) 各轴相互正交布置；(b) 至少有两个水平轴（X、Y）；(c) 基轴（X）以龙门形式采用双侧导向。文件（图纸、报价文件和装配说明）明确将该装配体称为“Gantry”（龙门）或“Portalachssystem”（龙门轴系统）。 |


### Excel 第 187 行｜Kombinierte Einheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Schritt 1: Die Benennung 'Multi Portalachssystem' beschreibt eine aktive Handhabungsfunktion, daher kein Veto nach Prioritätsregel 1. Schritt 2: Die Dokumentation (Angebot) belegt explizit mehrere translatorische Achsen (X, Y, Z) durch Antriebe wie 'Linearmotor' und 'Spindelachse mit Servomotor' (T&gt;=2). Zusätzlich wird für das Handlingsystem eine 'Drehachse' als beigestelltes Teil spezifiziert, was als rotatorische Hauptachse zählt (R=1). Schritt 3: Die Kombination von R=1 und T&gt;=2 führt gemäß der Entscheidungsmatrix direkt zur Klassifizierung 'Kombinierte Einheit'. | 步骤 1：名称“Multi Portalachssystem”（多轴龙门系统）描述了主动搬运操作功能，因此不触发优先规则 1 的否决条件。步骤 2：资料（报价文件）通过“直线电机”和“带伺服电机的丝杠轴”等驱动装置，明确证实存在多个平移轴（X、Y、Z，T&gt;=2）。此外，该搬运系统还将一条“旋转轴”列为配供部件，计为旋转主轴（R=1）。步骤 3：根据决策矩阵，R=1、T&gt;=2 的组合直接对应“组合单元”分类。 |


<a id="bg-0804gz3046"></a>

## 74. 0804GZ3046｜E1

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 74 |
| C | SAP Nr | 0804GZ3046 |
| S | Teamcenter | AS90390673/00 |
| T | Datensatz | 115 BG |
| AA | Register (R2) | E1 |

Excel 第 188–189 行，共 2 条 Label；下图对应本节全部记录。

[![0804GZ3046（Excel D188–D189）](figures/jonas_review_e2_e1/0804GZ3046.png)](figures/jonas_review_e2_e1/0804GZ3046.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 188 | Rotationseinheit | ja (6/6) | ja (82/83) | nein | Label 1 |
| 189 | Kombinierte Einheit | nein (0/6) | ja (1/83) | ja | weitere Klasse |

### Excel 第 188 行｜Rotationseinheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besitzt eine rotatorische Achse und keine translatorische Achse (R=1, T=0). Die Benennung 'Rotationseinheit' in der technischen Zeichnung bestätigt diese Klassifizierung. | 该装配体具有一个旋转轴，没有平移轴（R=1，T=0）。技术图纸中的名称“Rotationseinheit”（旋转单元）证实了这一分类。 |


### Excel 第 189 行｜Kombinierte Einheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe (Level 0 'rotation unit') gliedert sich in eine 'rotary feedthrough' mit 'rotary transmission lead-thru' und pneumatischen 2x3/2-Wegeventilen (rotatorische Achse, R=1) sowie eine 'swivel fixture' mit 'GUIDE PILLAR', 'FLANGE', pressure springs und pneumatischen Ventilen, die eine translatorische Hub-/Schwenkbewegung ausführt. Zusätzlich ist eine 'clamp.device' mit '2-Finger-radial gripper' (GRIPPER ARM) als Endeffektor verbaut, der als Endeffektor nicht als Hauptachse zählt. Die Kombination aus einer rotatorischen Hauptachse (Drehdurchführung/Schwenken, R=1) und einer translatorischen Achse (swivel fixture mit Führungssäule und Federn, T=1) ergibt R+T&gt;=2 mit heterogener Kinematik. Dies entspricht einer Hub-Schwenk-Einheit (vgl. Grenzfall 6.3). | 该装配体（第 0 层级“rotation unit”，即旋转单元）分为以下部分：一个带“rotary transmission lead-thru”（旋转传动贯通装置）和两个气动二位三通阀（2x3/2）的“rotary feedthrough”（旋转贯通单元，旋转轴 R=1）；以及一个带“GUIDE PILLAR”（导柱）、“FLANGE”（法兰）、压缩弹簧和气动阀的“swivel fixture”（摆转夹具），用于执行平移升降／摆转运动。此外，还安装了一个带“2-Finger-radial gripper”（双指径向夹爪，GRIPPER ARM，夹爪臂）的“clamp.device”（夹紧装置）作为末端执行器，不计为主轴。一个旋转主轴（旋转贯通／摆转，R=1）与一个平移轴（带导柱和弹簧的摆转夹具，T=1）的组合，构成 R+T&gt;=2 的异构运动学结构。这符合升降摆转单元的情形（参见边界情形 6.3）。 |


<a id="bg-0804gt5112"></a>

## 75. 0804GT5112｜E1

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 75 |
| C | SAP Nr | 0804GT5112 |
| S | Teamcenter | AS90282232 |
| T | Datensatz | 115 BG |
| AA | Register (R2) | E1 |

Excel 第 190–192 行，共 3 条 Label；下图对应本节全部记录。

[![0804GT5112（Excel D190–D192）](figures/jonas_review_e2_e1/0804GT5112.png)](figures/jonas_review_e2_e1/0804GT5112.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 190 | Lineareinheit | nein (0/4) | ja (12/83) | ja | weitere Klasse |
| 191 | Multi-Achs-System (Gantry) | nein (0/4) | ja (26/83) | ja | weitere Klasse |
| 192 | Kombinierte Einheit | ja (4/4) | ja (45/83) | nein | Label 1 |

### Excel 第 190 行｜Lineareinheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe 'Handlingseinheit' (Gantry axle) besteht aus einer Lineareinheit (Pos. 6) und einem Kompaktschlitten (Pos. 1), die zwei unabhängige translatorische Achsen (X und Z) bereitstellen. Es sind keine rotatorischen Achsen vorhanden (R=0, T=2). Der Gantry-Test (Schritt S3, Fall B) schlägt fehl, da die Achsen nicht orthogonal zueinander angeordnet sind (Z-Achse ist vertikal, X-Achse horizontal, aber die Basisachse ist nicht beidseitig geführt) und die Baugruppe als 'Portalachse' bezeichnet wird, jedoch keine beidseitig geführte Portalstruktur aufweist. Daher handelt es sich um eine 'Kombinierte Einheit' gemäß der Entscheidungsmatrix (R=0, T&gt;=2, Gantry-Test nicht bestanden). | 装配体“Handlingseinheit”（搬运单元，Gantry axle，龙门轴）由一个直线单元（位置号 6）和一个紧凑型滑台（位置号 1）组成，提供两个独立平移轴（X 和 Z）。装配体没有旋转轴（R=0，T=2）。龙门判定（步骤 S3，情形 B）未通过，因为各轴并非相互正交布置（Z 轴竖直、X 轴水平，但基轴并非双侧导向），且该装配体虽被称为“龙门轴”，却不具备双侧导向的龙门结构。因此，根据决策矩阵（R=0，T&gt;=2，龙门判定未通过），它属于“组合单元”。 |


### Excel 第 191 行｜Multi-Achs-System (Gantry)

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe verfügt über zwei translatorische Achsen (R=0, T=2). Gemäß Schritt S3, Fall B, wird der Gantry-Test angewendet. Die Kriterien (a) für einen kartesischen Arbeitsraum und (c) für eine beidseitig geführte Portalstruktur sind laut technischer Zeichnung und Benennung ('gantry axle Portalachse') eindeutig erfüllt. Die Portalbauweise ist das bestimmende Merkmal der Baugruppe. | 该装配体具有两个平移轴（R=0，T=2）。根据步骤 S3、情形 B，应执行龙门判定。根据技术图纸和名称（“gantry axle Portalachse”，即龙门轴），条件 (a) 笛卡尔工作空间和条件 (c) 双侧导向的龙门结构明确满足。龙门结构是该装配体的决定性特征。 |


### Excel 第 192 行｜Kombinierte Einheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besitzt zwei translatorische Achsen und keine rotatorische Achse (R=0, T=2). Sie erfüllt nicht die Kriterien für ein Gantry, da die horizontale Basisachse einseitig geführt ist (Auslegerbauweise) und somit Kriterium (c) des Gantry-Tests nicht erfüllt ist. Gemäß Grenzfall 6.4 wird ein solches Mehrachssystem als 'Kombinierte Einheit' klassifiziert. | 该装配体具有两个平移轴，没有旋转轴（R=0，T=2）。它不满足龙门的判定条件，因为水平基轴采用单侧导向（悬臂式结构），因此不满足龙门判定条件 (c)。根据边界情形 6.4，这种多轴系统被归为“组合单元”。 |


<a id="bg-0804ga4441"></a>

## 76. 0804GA4441｜E1

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 76 |
| C | SAP Nr | 0804GA4441 |
| S | Teamcenter | AS90245290 |
| T | Datensatz | 115 BG |
| AA | Register (R2) | E1 |

Excel 第 193–195 行，共 3 条 Label；下图对应本节全部记录。

[![0804GA4441（Excel D193–D195）](figures/jonas_review_e2_e1/0804GA4441.png)](figures/jonas_review_e2_e1/0804GA4441.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 193 | Multi-Achs-System (Gantry) | nein (0/5) | ja (1/83) | ja | weitere Klasse |
| 194 | Kombinierte Einheit | nein (0/5) | ja (3/83) | ja | weitere Klasse |
| 195 | Keine der verfügbaren Klassen | ja (5/5) | ja (79/83) | nein | Label 1 |

### Excel 第 193 行｜Multi-Achs-System (Gantry)

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe 'Control Panel / Steuertafel' (0804GA4441) ist eine Befestigungseinheit für ein Bedienfeld. Basierend auf der technischen Zeichnung und den 3D-CAD-Renderings zeigt die Baugruppe folgende charakteristische Merkmale: (1) Ein vertikales Profil-Trägersystem (Elemente 0901, 0101) mit einer Länge von ca. 580 mm bzw. 300 mm, das eine translatorische Bewegung in Z-Richtung ermöglicht. (2) Ein horizontales Ausleger-/Arm-Element (Element 4, 6) mit Winkelstuecken (0102) und Gehaeusekupplung (0104), das eine translatorische Bewegung in X-Richtung ermöglicht. (3) Eine Montageeinheit (0100) mit 0-320° Rotationsfähigkeit. (4) Die Stückliste enthält Profile, Winkelstücke und Kupplungen, typisch für ein kartesisches Koordinatensystem. Die Kinematik zeigt T=2 (zwei translatorische Achsen: vertikal und horizontal) und R=1 (eine rotatorische Achse: 0-320° Rotation der Montageeinheit). Dies entspricht dem Klassifizierungsmerkmal einer Gantry-Einheit, die mehrere orthogonale Achsen mit Rotationsfähigkeit kombiniert. | 装配体“Control Panel / Steuertafel”（操作面板，0804GA4441）是一个用于操作面板的固定单元。根据技术图纸和 3D CAD 渲染图，它具有以下典型特征：(1) 一个竖直型材支承系统（元件 0901、0101），长度分别约为 580 mm 和 300 mm，能够实现 Z 方向平移运动；(2) 一个水平悬臂／支臂元件（元件 4、6），带有角件（0102）和壳体连接器（0104），能够实现 X 方向平移运动；(3) 一个具有 0–320° 旋转能力的安装单元（0100）；(4) 物料清单包含型材、角件和连接器，这些是笛卡尔坐标系统的典型部件。其运动学配置为 T=2（两个平移轴：竖直和水平）、R=1（一个旋转轴：安装单元的 0–320° 旋转）。这符合将多个正交轴与旋转能力相结合的龙门单元的分类特征。 |


### Excel 第 194 行｜Kombinierte Einheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe 'Control Panel Fixing' (Steuertafel-Befestigung) ist eine Montagevorrichtung zur Befestigung eines Bedienelements. Analyse der Kinematik: (1) Die Stückliste zeigt ein Profil-System (0101, 0901) mit Längen von 300 mm und 580 mm, ein Winkelstueck (0102) und eine Gehäusekupplung (0104) mit der Eigenschaft '0-320deg rotable'. (2) Die technische Zeichnung zeigt eine vertikale Linearachse (Z-Richtung, Hubachse mit Zylinder 9) und eine rotatorische Schwenkachse (Rotation um horizontale Achse durch die Gehäusekupplung 0104, gekennzeichnet als '0-320deg rotable'). (3) Freiheitsgrade: T=1 (vertikale Translation), R=1 (Schwenkbewegung). (4) Nach der Entscheidungsmatrix (Abschnitt 4, Schritt S2): R=1, T=1 → Kombinierte Einheit. Dies entspricht einer Hub-Schwenk-Einheit (vgl. Grenzfall 6.3), die eine Steuertafel positioniert und orientiert. Die Baugruppe ermöglicht sowohl vertikale Verfahrbewegung als auch Schwenkbewegung zur Anpassung der Bedienelementposition und -orientierung. | 装配体“Control Panel Fixing”（操作面板固定装置）是一个用于固定操作元件的安装装置。运动学分析：(1) 物料清单显示，一个型材系统（0101、0901）的长度分别为 300 mm 和 580 mm，另有一个角件（0102）以及一个具有“0-320deg rotable”（可旋转 0–320°）特性的壳体连接器（0104）；(2) 技术图纸显示一条竖直直线轴（Z 方向，配有缸 9 的升降轴）和一条旋转摆转轴（通过壳体连接器 0104 绕水平轴旋转，标注为“0-320deg rotable”）；(3) 自由度：T=1（竖直平移）、R=1（摆转运动）；(4) 根据决策矩阵（第 4 节，步骤 S2），R=1、T=1 → 组合单元。这符合用于定位和调整操作面板姿态的升降摆转单元（参见边界情形 6.3）。该装配体既能竖直移动，也能摆转，以调整操作元件的位置和姿态。 |


### Excel 第 195 行｜Keine der verfügbaren Klassen

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe ist eine statische Halterung für ein Bedienpult ('control panel fixing'). Sie führt keine Handhabungsaufgabe im Sinne der Definitionen aus und besitzt keine angetriebenen Achsen (R=0, T=0). Die in der Stückliste (Pos. 0100, 0104) erwähnte Drehbarkeit ('rotable') bezieht sich auf manuelle Einstellmöglichkeiten, die gemäß Regelwerk (Abschnitt 3) nicht als Aktoren gezählt werden. Gemäß Schritt S1 des Entscheidungsablaufs ist die Hauptfunktion keine Handhabung, was zur Klassifizierung 'Keine der verfügbaren Klassen' führt. | 该装配体是一个用于操作面板的静态支架（control panel fixing）。它不执行定义意义上的搬运任务，也没有带驱动的轴（R=0，T=0）。物料清单（位置号 0100、0104）提到的可旋转性（“rotable”）是指手动调节能力，根据规则（第 3 节）不计为执行器。根据决策流程步骤 S1，其主要功能不是搬运操作，因此归为“不属于任何可用类别”。 |


<a id="bg-0804ft0436"></a>

## 77. 0804FT0436｜E1

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 77 |
| C | SAP Nr | 0804FT0436 |
| S | Teamcenter | AS90143556 |
| T | Datensatz | 115 BG |
| AA | Register (R2) | E1 |

Excel 第 196–198 行，共 3 条 Label；下图对应本节全部记录。

[![0804FT0436（Excel D196–D198）](figures/jonas_review_e2_e1/0804FT0436.png)](figures/jonas_review_e2_e1/0804FT0436.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 196 | Lineareinheit | ja (7/7) | ja (59/83) | nein | Label 1 |
| 197 | Greifer | nein (0/7) | ja (2/83) | ja | weitere Klasse |
| 198 | Kombinierte Einheit | nein (0/7) | ja (22/83) | ja | weitere Klasse |

### Excel 第 196 行｜Lineareinheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besitzt eine translatorische Achse (Pos. 7, Linearachse) und keine rotatorische Achse (R=0, T=1). Der montierte Greifer (Pos. 102) ist ein Endeffektor und wird gemäß Regelwerk (Abschnitt 3 und Grenzfall 6.1) nicht als Hauptachse gezählt. | 该装配体具有一个平移轴（位置号 7，直线轴），没有旋转轴（R=0，T=1）。安装在其上的夹爪（位置号 102）是末端执行器，根据规则（第 3 节和边界情形 6.1），不计为主轴。 |


### Excel 第 197 行｜Greifer

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Schritt 1: Die Benennung 'Drei-FingerGreifer' und 'Greiferbeschreibung' sowie die Funktionsbeschreibung weisen eindeutig auf eine aktive Handhabungsaufgabe (Greifen) hin. Prioritätsregel 1 greift nicht. Schritt 2: Die pneumatische Betätigung dient ausschließlich der internen Greifbewegung der Backen. Gemäß den Zählregeln für Aktoren werden interne Greifbewegungen nicht als R- oder T-Achsen gezählt (R=0, T=0). Schritt 3 &amp; 4: R=0, T=0 mit aktiver Greiffunktion führt zur Klassifizierung 'Greifer'. | 步骤 1：名称“Drei-FingerGreifer”（三指夹爪）、“Greiferbeschreibung”（夹爪说明）及功能描述，明确表明其执行主动搬运任务（夹持）。优先规则 1 不适用。步骤 2：气动驱动仅用于夹爪指的内部夹持运动。根据执行器计数规则，内部夹持运动不计为 R 轴或 T 轴（R=0，T=0）。步骤 3 和 4：R=0、T=0 且具有主动夹持功能，对应“夹爪”分类。 |


### Excel 第 198 行｜Kombinierte Einheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besitzt eine primäre rotatorische Achse (Schwenkeinheit, Pos. 110) und eine primäre translatorische Achse (Lineareinheit, Pos. 6). Gemäß der Kinematik-Entscheidungsmatrix führt die Kombination von R=1 und T=1 zur Klassifizierung als 'Kombinierte Einheit'. Der am Ende montierte Greifer (Pos. 7) ist ein Endeffektor und wird gemäß den Regeln nicht als Hauptachse gezählt. | 该装配体具有一个主要旋转轴（摆转单元，位置号 110）和一个主要平移轴（直线单元，位置号 6）。根据运动学决策矩阵，R=1、T=1 的组合对应“组合单元”分类。安装在末端的夹爪（位置号 7）是末端执行器，按规则不计为主轴。 |


<a id="bg-0804jk3979"></a>

## 78. 0804JK3979｜E1

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 78 |
| C | SAP Nr | 0804JK3979 |
| S | Teamcenter | AS00010335 |
| T | Datensatz | 70 BG |
| AA | Register (R2) | E1 |

Excel 第 199–200 行，共 2 条 Label；下图对应本节全部记录。

[![0804JK3979（Excel D199–D200）](figures/jonas_review_e2_e1/0804JK3979.png)](figures/jonas_review_e2_e1/0804JK3979.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 199 | Lineareinheit | ja (10/10) | ja (82/83) | nein | Label 1 |
| 200 | Kombinierte Einheit | nein (0/10) | ja (1/83) | ja | weitere Klasse |

### Excel 第 199 行｜Lineareinheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besitzt eine translatorische Achse (pneumatischer Hub, angetrieben durch Zylinder R422001114) und keine rotatorische Achse (R=0, T=1). Die Funktion ist gemäß Benennung 'Hubeinheit' / 'lifting unit' ein linearer Transport. | 该装配体具有一个平移轴（气动升降，由气缸 R422001114 驱动），没有旋转轴（R=0，T=1）。根据名称“Hubeinheit”／“lifting unit”（升降单元），其功能是直线输送。 |


### Excel 第 200 行｜Kombinierte Einheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe 'Hubeinheit' (lifting unit, 0804.JK3.979) ist eine kombinierte Einheit, die mehrere kinematische Funktionen vereint: (1) Eine vertikale translatorische Achse (Hubachse) realisiert durch einen Zylinder (R422001114, CCI-DA-025-0125) mit 125 mm Hub, (2) eine Führungsstruktur mit vier Führungssäulen (PSFJ12-400) für präzise vertikale Führung, (3) eine Hubplatte als Schnittstelle für externe Lasten. Die Stückliste zeigt die Integration von Hubplattformen (0804.JY3.118), Abdeckungen und Positionierelementen. Die 3D-Renderings und technischen Zeichnungen (0804.JK3.979) dokumentieren eine Struktur mit einer dominanten vertikalen Verfahrwegsachse (T=1) ohne rotatorische Komponenten (R=0). Es handelt sich nicht um eine einfache Lineareinheit (da eine komplexe, mehrkomponentige Struktur mit integrierter Plattform vorliegt), sondern um eine spezialisierte Kombinationsbaugruppe aus pneumatischem Zylinder, Führungssäulen und Positiplate, die primär zum Heben und Positionieren von Lasten dient. | 装配体“Hubeinheit”（lifting unit，升降单元，0804.JK3.979）是一个集成多种运动学功能的组合单元：(1) 一条竖直平移轴（升降轴），由行程 125 mm 的气缸（R422001114，CCI-DA-025-0125）实现；(2) 一个带四根导柱（PSFJ12-400）、用于精确竖直导向的结构；(3) 一块作为外部载荷接口的升降板。物料清单显示，装配体集成了升降平台（0804.JY3.118）、防护罩和定位元件。3D 渲染图和技术图纸（0804.JK3.979）记载的结构以竖直移动轴为主（T=1），没有旋转部件（R=0）。它并非简单的直线单元（因为存在带集成平台的复杂多部件结构），而是由气缸、导柱和 Positiplate 定位板构成的专用组合装配体，主要用于升降和定位载荷。 |


<a id="bg-0804ag8297"></a>

## 79. 0804AG8297｜E1

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 79 |
| C | SAP Nr | 0804AG8297 |
| S | Teamcenter | AS90104129 |
| T | Datensatz | 70 BG |
| AA | Register (R2) | E1 |

Excel 第 201–202 行，共 2 条 Label；下图对应本节全部记录。

[![0804AG8297（Excel D201–D202）](figures/jonas_review_e2_e1/0804AG8297.png)](figures/jonas_review_e2_e1/0804AG8297.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 201 | Lineareinheit | ja (7/7) | ja (81/83) | nein | Label 1 |
| 202 | Kombinierte Einheit | nein (0/7) | ja (2/83) | ja | weitere Klasse |

### Excel 第 201 行｜Lineareinheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besitzt eine translatorische Achse, die durch einen Pneumatikzylinder (Pos. 0100) realisiert und über eine Linearführung (Pos. 0105, 0106) geführt wird. Es ist keine rotatorische Achse vorhanden (R=0, T=1). | 该装配体具有一个平移轴，由气缸（位置号 0100）实现，并通过直线导向机构（位置号 0105、0106）导向。它没有旋转轴（R=0，T=1）。 |


### Excel 第 202 行｜Kombinierte Einheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe 'Hubeinheit' (lifting unit) ist eine kombinierte mechanische Einheit mit mehreren kinematischen Achsen und Funktionen. Gemäß der Stückliste und den technischen Zeichnungen (0804.AG8.297) sind folgende Hauptkomponenten vorhanden: (1) Ein pneumatischer Zylinder (0100: Pn-Zylinder TRB, D=40, H=320, doppeltwirkend) als primärer Antrieb mit translatorischer Achse (T=1); (2) Eine Linearführungsschiene (0105: R1605 BG=25 Klasse H, 1840.099.116) mit Führungswagen (0106: R165321320) für eine translatorische Achse in horizontaler Richtung (T=1); (3) Zusätzliche strukturelle Komponenten (Platten, Rippen, Leisten) und Befestigungselemente, die eine Greifbacken-ähnliche Struktur mit einer gekrümmten Halterung (0014: Aufnahmeplatte) bilden. Die 3D-CAD-Renderings zeigen eine vertikal angeordnete Zylinder-Antriebsachse und eine horizontal angeordnete Linearführungsachse, was auf mindestens zwei unabhängige translatorische Achsen hindeutet (R=0, T≥2). Die Gesamtkonstruktion kombiniert Zylinder, Linearführungen und eine Greifer-ähnliche Spannvorrichtung, was die Klassifizierung als 'Kombinierte Einheit' rechtfertigt. | 装配体“Hubeinheit”（lifting unit，升降单元）是一个具有多个运动学轴和功能的组合机械单元。根据物料清单和技术图纸（0804.AG8.297），存在以下主要部件：(1) 一个气缸（0100：TRB 气缸，D=40，H=320，双作用），作为主要驱动，具有一个平移轴（T=1）；(2) 一条直线导轨（0105：R1605，BG=25，H 级，1840.099.116）和滑块（0106：R165321320），用于水平方向的一个平移轴（T=1）；(3) 额外的结构部件（板件、加强筋、条板）和紧固件，组成一个带弯曲支架、类似夹爪指的结构（0014：承接板）。3D CAD 渲染图显示一条竖直布置的气缸驱动轴和一条水平布置的直线导向轴，表明至少存在两个独立平移轴（R=0，T≥2）。整个结构将气缸、直线导向机构和类似夹爪的夹紧装置组合在一起，因此支持归为“组合单元”。 |


<a id="bg-0804lm7661"></a>

## 80. 0804LM7661｜E1

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 80 |
| C | SAP Nr | 0804LM7661 |
| S | Teamcenter | AS00326025 |
| T | Datensatz | 70 BG |
| AA | Register (R2) | E1 |

Excel 第 203–205 行，共 3 条 Label；下图对应本节全部记录。

[![0804LM7661（Excel D203–D205）](figures/jonas_review_e2_e1/0804LM7661.png)](figures/jonas_review_e2_e1/0804LM7661.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 203 | Multi-Achs-System (Gantry) | ja (5/5) | ja (73/83) | nein | Label 1 |
| 204 | Kombinierte Einheit | nein (0/5) | ja (2/83) | ja | weitere Klasse |
| 205 | Keine der verfügbaren Klassen | nein (0/5) | ja (8/83) | ja | weitere Klasse |

### Excel 第 203 行｜Multi-Achs-System (Gantry)

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besitzt drei translatorische Achsen (R=0, T=3), die orthogonal zueinander angeordnet sind. Dies führt zu Fall B (R=0, T&gt;=2) in der Entscheidungsmatrix. Der Gantry-Test wird bestanden: (a) Die Achsen spannen einen kartesischen Arbeitsraum auf, (b) zwei Achsen sind horizontal ausgerichtet, und (c) die primäre Horizontalachse ist beidseitig geführt und gelagert, was eine Portal-/Brückenstruktur bildet. Dies wird durch die visuelle Analyse der Zeichnung und die Benennung von Position 7 als 'PORTALGESTELL' / 'GANTRY FRAME' in der Stückliste bestätigt. | 该装配体具有三个相互正交布置的平移轴（R=0，T=3）。这对应决策矩阵中的情形 B（R=0，T&gt;=2）。龙门判定通过：(a) 各轴形成笛卡尔工作空间；(b) 两个轴水平布置；(c) 主要水平轴采用双侧导向和支承，形成龙门／桥式结构。对图纸的视觉分析，以及物料清单中位置号 7 的名称“PORTALGESTELL”／“GANTRY FRAME”（龙门机架），证实了这一点。 |


### Excel 第 204 行｜Kombinierte Einheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe ('Portalachse'/'gantry axle') enthält 4 Servoregler (Pos. 0002-0004: 2+1+1 = 4 Servoantriebe), ein Portalgestell und einen Dosierkopf (Dispensing head) als Endeffektor. Die vier Servoantriebe treiben mehrere Linearachsen an (R=0, T&gt;=2). Der Gantry-Test wird jedoch nicht vollständig bestanden: Der montierte Dosierkopf deutet darauf hin, dass die Hauptfunktion im Dosieren liegt, doch die mehrachsige Positionierkinematik bestimmt die Baugruppe. Da die Portal-/Brückenstruktur mit beidseitig geführter X-Achse anhand der vorliegenden Dokumente (nur 'Portalgestell' genannt, Bilder nicht auswertbar) nicht eindeutig als vollständig kartesisches, beidseitig geführtes Gantry bestätigt werden kann und mehrere unabhängige Linearachsen (T&gt;=2) vorliegen, erfolgt die Einordnung als Kombinierte Einheit (Fall B, Gantry-Test nicht sicher bestanden). | 该装配体（“Portalachse”／“gantry axle”，即龙门轴）包含 4 个伺服控制器（位置号 0002–0004：2+1+1 = 4 个伺服驱动装置）、一个龙门机架，以及作为末端执行器的点胶／定量供料头（Dispensing head）。四个伺服驱动装置驱动多个直线轴（R=0，T&gt;=2）。然而，龙门判定并未完全通过：安装的点胶／定量供料头表明，主要功能在于定量供料，但多轴定位运动学结构决定了该装配体的特征。由于依据现有文件（只提到“龙门机架”，图像无法评估），无法明确确认带双侧导向 X 轴的龙门／桥式结构是否为完整的笛卡尔双侧导向龙门，且存在多个独立直线轴（T&gt;=2），因此归为组合单元（情形 B，无法确认龙门判定通过）。 |


### Excel 第 205 行｜Keine der verfügbaren Klassen

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Hauptfunktion der Baugruppe ist 'Dosieren', ersichtlich am verbauten 'Dosierkopf' (BOM 0804.LM7.661, Pos. 0008). Gemäß Codebook (Abschnitt 5) ist 'Dosieren' keine Handhabungsfunktion. Der Entscheidungsablauf (Schritt S1) führt daher direkt zur Klassifizierung 'Keine der verfügbaren Klassen', obwohl die Kinematik (R=0, T=3) und der Aufbau einem Gantry entsprechen. | 该装配体的主要功能是“定量供料”，可从安装的“点胶／定量供料头”看出（BOM 0804.LM7.661，位置号 0008）。根据 Codebook（第 5 节），“定量供料”不属于搬运操作功能。因此，决策流程（步骤 S1）直接得出“不属于任何可用类别”的分类，尽管其运动学配置（R=0，T=3）和结构符合龙门系统。 |


<a id="bg-0804lw5713"></a>

## 81. 0804LW5713｜E1

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 81 |
| C | SAP Nr | 0804LW5713 |
| S | Teamcenter | AS00366888 |
| T | Datensatz | 70 BG |
| AA | Register (R2) | E1 |

Excel 第 206–207 行，共 2 条 Label；下图对应本节全部记录。

[![0804LW5713（Excel D206–D207）](figures/jonas_review_e2_e1/0804LW5713.png)](figures/jonas_review_e2_e1/0804LW5713.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 206 | Kombinierte Einheit | nein (0/5) | ja (14/83) | ja | weitere Klasse |
| 207 | Keine der verfügbaren Klassen | ja (5/5) | ja (69/83) | nein | Label 1 |

### Excel 第 206 行｜Kombinierte Einheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe 0804.LW5.713 (Bedienungstafel/control box) besteht aus einer horizontal ausgerichteten linearen Basis-Schiene mit integrierten Kontrollelementen und einem artikulierten Arm mit Schwenkgelenk. Analyse der Kinematik: (1) Die horizontal ausgerichtete Schiene ermöglicht eine translatorische Bewegung (T=1) entlang der Längsachse. (2) Der Schwenkarm zeigt eine rotatorische Komponente um ein Gelenk (R=1), um die Displayeinheit und die Steuerelemente zu orientieren. Gemäß der Entscheidungsmatrix mit R=1 und T=1 resultiert dies in einer Kombinierten Einheit. Die Baugruppe dient der Positionierung und Orientierung einer Bedienungseinheit (Control Panel mit Display und Kontrolltasten) in einem flexiblen räumlichen Arrangement. Das System verfügt nicht über die erforderliche beidseitig geführte Portal-/Brückenstruktur für eine Gantry-Klassifikation und ist kinematisch zu heterogen für eine reine Lineareinheit oder Rotationseinheit. | 装配体 0804.LW5.713（Bedienungstafel/control box，操作面板／控制箱）由一条带集成控制元件的水平直线基轨，以及一根带摆转关节的关节臂组成。运动学分析：(1) 水平布置的轨道允许沿纵轴进行平移运动（T=1）；(2) 摆臂具有绕关节旋转的部分（R=1），用于调整显示单元和控制元件的姿态。根据决策矩阵，R=1、T=1 对应组合单元。该装配体用于在灵活的空间布置中定位操作单元（带显示屏和控制按钮的操作面板）并调整其姿态。该系统不具备龙门分类所要求的双侧导向龙门／桥式结构，且其运动学结构具有较强异构性，不宜归为单纯的直线单元或旋转单元。 |


### Excel 第 207 行｜Keine der verfügbaren Klassen

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Hauptfunktion der Baugruppe ist die Bereitstellung einer Bedienschnittstelle (Bedienungskasten / control box). Dies ist keine Bewegungs- oder Greiffunktion im Sinne der Handhabungstechnik. Gemäß Schritt S1 des Entscheidungsablaufs erfolgt die Zuordnung zu 'Keine der verfügbaren Klassen'. Der Haltearm dient lediglich der manuellen, ergonomischen Positionierung und besitzt keine automatisierten Aktoren (R=0, T=0). | 该装配体的主要功能是提供操作界面（Bedienungskasten / control box，操作箱／控制箱）。这不属于搬运技术意义上的运动或夹持功能。根据决策流程步骤 S1，应归为“不属于任何可用类别”。支承臂仅用于符合人体工程学的手动定位，不具有自动执行器（R=0，T=0）。 |


<a id="bg-0804kc4801"></a>

## 82. 0804KC4801｜E1

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 82 |
| C | SAP Nr | 0804KC4801 |
| S | Teamcenter | AS00099579 |
| T | Datensatz | 70 BG |
| AA | Register (R2) | E1 |

Excel 第 208–210 行，共 3 条 Label；下图对应本节全部记录。

[![0804KC4801（Excel D208–D210）](figures/jonas_review_e2_e1/0804KC4801.png)](figures/jonas_review_e2_e1/0804KC4801.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 208 | Multi-Achs-System (Gantry) | nein (0/5) | ja (1/83) | ja | weitere Klasse |
| 209 | Kombinierte Einheit | nein (0/5) | ja (1/83) | ja | weitere Klasse |
| 210 | Keine der verfügbaren Klassen | ja (5/5) | ja (81/83) | nein | Label 1 |

### Excel 第 208 行｜Multi-Achs-System (Gantry)

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe 0804.KC4.801 'base frame / GRUNDGESTELL' ist ein Gantry-System. Dies wird durch folgende Erkennungsmerkmale bestätigt: (1) Die 3D-CAD-Renderings zeigen ein großflächiges Portal-/Rahmengestell mit vertikalen Stützen und horizontalen Traversen. (2) Die Stücklisten enthalten mehrere längliche Strebenprolfile (Strut Profiles 3842.990.520, 3842.990.518, 3842.990.517) mit Längen zwischen 70 und 1.287 mm, die typisch für ein Multi-Achs-Führungssystem sind. (3) Die technische Zeichnung (0804.KC4.801) zeigt eine dreidimensionale Rahmenstruktur mit mehreren horizontalen und vertikalen Achsen. (4) Die Baugruppe enthält zwei untergeordnete Leg-Sets (0804.KC4.794 und 0804.KC4.316), die als vertikale Führungsmodule fungieren. (5) Die Montage zahlreicher Gussets und End Connectors (3842.523.561, 3842.520.802) sowie Fundamentwinkel (3842.146.815) deutet auf ein robustes, säulengestütztes Mehrfach-Achsen-Gestell hin. (6) Die Kinematik ist rein translatorisch (T≥2, R=0), ohne rotatorische Achsen. Dies entspricht der Definition eines Gantry-Systems als koordinierte Multi-Achs-Linearführung. | 装配体 0804.KC4.801“base frame / GRUNDGESTELL”（基础机架）是一个龙门系统。以下识别特征证实了这一点：(1) 3D CAD 渲染图显示一个具有竖直支柱和水平横梁的大型龙门／框架式机架；(2) 物料清单包含多个长条形支撑型材（Strut Profiles 3842.990.520、3842.990.518、3842.990.517），长度在 70 至 1.287 mm（即 1287 mm）之间，是多轴导向系统的典型部件；(3) 技术图纸（0804.KC4.801）显示一个具有多个水平轴和竖直轴的三维框架结构；(4) 装配体包含两套下级支腿组件（0804.KC4.794 和 0804.KC4.316），充当竖直导向模组；(5) 安装的大量角撑和端部连接件（3842.523.561、3842.520.802）以及地基角件（3842.146.815），表明这是一个坚固、由立柱支承的多轴机架；(6) 运动学结构为纯平移（T≥2，R=0），没有旋转轴。这符合将龙门系统定义为协调工作的多轴直线导向系统的表述。 |


### Excel 第 209 行｜Kombinierte Einheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe 'base frame' (Gestell/Grundgestell) ist ein Strukturelement, das multiple Achsen und Aktoren aufnimmt. Basierend auf der Stückliste und technischen Zeichnung enthält die Baugruppe mehrere Strut-Profile (Strebenprofil) in verschiedenen Orientierungen (Items 0103-0115), die ein kartesisches Rahmensystem bilden. Die technische Zeichnung zeigt eine Portal-ähnliche Struktur mit vertikalen und horizontalen Profilelementen sowie mehrere Zylinder (angedeutet durch die BOM-Referenzen). Allerdings ist die 'base frame' selbst ein passives Strukturelement ohne eigenständige Aktoren und Bewegungsachsen. Sie dient als Träger und Grundlage für andere Handhabungssysteme (z.B. Lineareinheiten, Greifer, Zylinder, die auf diesem Gestell montiert werden). Da die Hauptfunktion der Baugruppe 'base frame' nicht in einer aktiven Handhabung, Bewegung oder Greiffunktion liegt, sondern in der strukturellen Unterstützung und Führung anderer Komponenten, erfüllt sie die Kriterien der Klassifizierungsregeln nicht eindeutig. Unter Anwendung von Schritt S1 (Prüfung der Hauptfunktion) ist die Primärfunktion keine direkte Bewegungs- oder Greiffunktion im Sinne der Handhabungstechnik, sondern eine konstruktive Träger- und Rahmenfunktion. Allerdings wird die Baugruppe als Basis für kombinierte Handhabungssysteme verwendet, weshalb die Klassifikation als 'Kombinierte Einheit' (als Trägerstruktur für heterogene Kinematik) am treffendsten ist. | 装配体“base frame”（机架／基础机架）是一个容纳多个轴和执行器的结构元件。根据物料清单和技术图纸，该装配体包含多个不同朝向的支撑型材（条目 0103–0115），构成笛卡尔框架系统。技术图纸显示一种类似龙门的结构，带有竖直和水平型材元件，以及多个缸（由 BOM 引用信息暗示）。然而，“base frame”本身是一个被动结构元件，没有独立执行器或运动轴。它作为其他搬运系统的载体和基础，例如安装在该机架上的直线单元、夹爪和缸。由于装配体“base frame”的主要功能并非主动搬运、运动或夹持，而是为其他部件提供结构支承和导向，因此它并不明确满足分类规则的条件。应用步骤 S1（检查主要功能）时，其主要功能不是搬运技术意义上的直接运动或夹持功能，而是结构上的承载和框架功能。不过，该装配体被用作组合搬运系统的基础，因此将其归为“组合单元”（作为异构运动学结构的承载结构）最为贴切。 |


### Excel 第 210 行｜Keine der verfügbaren Klassen

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe ist ein statischer Gestellunterbau ('base frame'), der ausschließlich aus Strukturprofilen, Verbindern und Füßen besteht (siehe Stückliste 0804.KC4.801). Es sind keine Aktoren für eine Bewegungs- oder Greiffunktion verbaut (R=0, T=0). Die Hauptfunktion ist das Tragen von Komponenten, nicht die Handhabung. Gemäß Schritt S1 des Entscheidungsablaufs wird die Baugruppe daher als 'Keine der verfügbaren Klassen' klassifiziert. | 该装配体是一个静态机架底座（base frame），仅由结构型材、连接件和支脚组成（见物料清单 0804.KC4.801）。其中没有安装用于运动或夹持功能的执行器（R=0，T=0）。其主要功能是支承部件，而非搬运操作。因此，根据决策流程步骤 S1，该装配体被归为“不属于任何可用类别”。 |


<a id="bg-0804ld6387"></a>

## 83. 0804LD6387｜E1

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 83 |
| C | SAP Nr | 0804LD6387 |
| S | Teamcenter | AS00258437 |
| T | Datensatz | 70 BG |
| AA | Register (R2) | E1 |

Excel 第 211–214 行，共 4 条 Label；下图对应本节全部记录。

[![0804LD6387（Excel D211–D214）](figures/jonas_review_e2_e1/0804LD6387.png)](figures/jonas_review_e2_e1/0804LD6387.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 211 | Lineareinheit | nein (0/5) | ja (1/83) | ja | weitere Klasse |
| 212 | Multi-Achs-System (Gantry) | nein (0/5) | ja (6/83) | ja | weitere Klasse |
| 213 | Kombinierte Einheit | nein (0/5) | ja (12/83) | ja | weitere Klasse |
| 214 | Keine der verfügbaren Klassen | ja (5/5) | ja (64/83) | nein | Label 1 |

### Excel 第 211 行｜Lineareinheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besteht aus einem Grundgestell, an dem ein einzelner pneumatischer Zylinder montiert ist. Dieser Zylinder ermöglicht eine translatorische Bewegung entlang genau einer Achse (T=1). Es sind keine rotatorischen Achsen (R=0) oder weitere unabhängige translatorische Achsen vorhanden. Gemäß der Kinematik-Entscheidungsmatrix (R=0, T=1) wird die Baugruppe als 'Lineareinheit' klassifiziert, da ihre Hauptfunktion eine lineare Bewegung oder Positionierung ist. | 该装配体由一个基础机架和安装在其上的单个气缸组成。该气缸使其恰好能够沿一个轴进行平移运动（T=1）。装配体没有旋转轴（R=0），也没有其他独立平移轴。根据运动学决策矩阵（R=0，T=1），由于主要功能是直线运动或定位，该装配体被归为“直线单元”。 |


### Excel 第 212 行｜Multi-Achs-System (Gantry)

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe ist ein Grundgestell (base frame) mit einer kartesischen Portal-/Brückenkonstruktion. Analyse der Freiheitsgrade: R=0 (keine rotatorischen Achsen), T≥2 (mindestens X- und Y-Translationsachsen erkennbar aus der 3D-CAD-Visualisierung und technischen Zeichnung). Der Gantry-Test wird erfüllt: (a) Die Linearachsen sind orthogonal zueinander angeordnet und spannen einen kartesischen Arbeitsraum auf. (b) Mindestens zwei horizontale Achsen sind vorhanden (X- und Y-Richtung). (c) Die Struktur zeigt eine beidseitig geführte und gelagerte Portal-/Brückenkonstruktion mit vertikalen Stützen (Strebenprofil 3842990520, 45x45 Profile) an den vier Ecken und horizontalen Trägern, die eine klassische Gantry-Geometrie bilden. Die Stückliste (BOM) dokumentiert die Strut-Profile (Strebenprofil), die als Führungs- und Lagerelement dienen. Diese Baugruppe dient der Positionierung und dem Transport in einem frei adressierbaren kartesischen Arbeitsraum. | 该装配体是一个采用笛卡尔龙门／桥式结构的基础机架（base frame）。自由度分析：R=0（没有旋转轴）；T≥2（从 3D CAD 可视化图和技术图纸中至少可识别出 X、Y 平移轴）。龙门判定满足：(a) 直线轴相互正交布置，形成笛卡尔工作空间；(b) 至少存在两个水平轴（X 和 Y 方向）；(c) 结构采用双侧导向和支承的龙门／桥式形式，四个角设有竖直支柱（支撑型材 3842990520，45x45 型材），并配有水平承载梁，构成典型龙门几何形状。物料清单（BOM）记载了作为导向和支承元件的支撑型材（Strut-Profile）。该装配体用于在可自由指定目标位置的笛卡尔工作空间中进行定位和输送。 |


### Excel 第 213 行｜Kombinierte Einheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besitzt zwei translatorische Achsen (T=2) und keine rotatorischen Achsen (R=0). Die Hauptfunktion ist eine Bewegungs- und Positionierungsfunktion. Gemäß der Kinematik-Entscheidungsmatrix (R=0, T&gt;=2) führt dies zu 'Fall B'. Der Gantry-Test für Fall B wird nicht bestanden, da nicht mindestens zwei Achsen horizontal ausgerichtet sind (nur eine X-Achse, eine Z-Achse) und die horizontalen Achsen nicht beidseitig geführt sind (keine Portal-/Brückenstruktur). Daher wird die Baugruppe als 'Kombinierte Einheit' klassifiziert, da es sich um ein Mehrachssystem ohne Portalbauweise handelt. | 该装配体具有两个平移轴（T=2），没有旋转轴（R=0）。其主要功能是运动和定位。根据运动学决策矩阵（R=0，T&gt;=2），进入“情形 B”。情形 B 的龙门判定未通过，因为水平布置的轴不足两个（只有一条 X 轴和一条 Z 轴），且水平轴并非双侧导向（没有龙门／桥式结构）。因此，由于它是一个不具备龙门结构的多轴系统，该装配体被归为“组合单元”。 |


### Excel 第 214 行｜Keine der verfügbaren Klassen

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe ist ein statisches 'Grundgestell' ohne angetriebene Achsen (R=0, T=0). Die Hauptfunktion ist, wie aus der Benennung und den Stücklisten ersichtlich, nicht die Handhabung, sondern die Bereitstellung einer Struktur. Gemäß Regel S1 wird die Baugruppe daher als 'Keine der verfügbaren Klassen' klassifiziert. | 该装配体是一个静态“基础机架”，没有带驱动的轴（R=0，T=0）。根据名称和物料清单可知，其主要功能不是搬运操作，而是提供结构。因此，根据规则 S1，该装配体被归为“不属于任何可用类别”。 |


<a id="bg-0804ls4641"></a>

## 84. 0804LS4641｜E1

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 84 |
| C | SAP Nr | 0804LS4641 |
| S | Teamcenter | AS00129566 |
| T | Datensatz | 70 BG |
| AA | Register (R2) | E1 |

Excel 第 215–217 行，共 3 条 Label；下图对应本节全部记录。

[![0804LS4641（Excel D215–D217）](figures/jonas_review_e2_e1/0804LS4641.png)](figures/jonas_review_e2_e1/0804LS4641.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 215 | Rotationseinheit | ja (5/5) | ja (62/83) | nein | Label 1 |
| 216 | Greifer | nein (0/5) | ja (1/83) | ja | weitere Klasse |
| 217 | Kombinierte Einheit | nein (0/5) | ja (20/83) | ja | weitere Klasse |

### Excel 第 215 行｜Rotationseinheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besitzt eine rotatorische Achse (R=1), die über eine Synchronscheibe (Pos. 037) angetrieben wird, und keine translatorische Achse (T=0). Der montierte Drei-Finger-Greifer (Pos. 0121) ist ein Endeffektor und wird gemäß Regelwerk nicht als Hauptachse gezählt. Die Klassifizierung ergibt sich direkt aus der Kinematik-Entscheidungsmatrix (R=1, T=0). | 该装配体具有一个通过同步带轮（位置号 037）驱动的旋转轴（R=1），没有平移轴（T=0）。安装在其上的三指夹爪（位置号 0121）是末端执行器，按规则不计为主轴。分类直接由运动学决策矩阵（R=1，T=0）得出。 |


### Excel 第 216 行｜Greifer

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Schritt 1: Die Benennung 'rotation unit' / 'Rotationseinheit' fällt nicht unter den Namens-Veto-Filter. Eine aktive Handhabungsaufgabe liegt vor. Schritt 2: In den Dokumenten ist kein explizites aktives Antriebselement (Motor, Zylinder) für eine rotatorische (R) oder translatorische (T) Bewegung der gesamten Baugruppe aufgeführt. Die 'Drehdurchfuehrung' (Drehverteiler) ist ein passives Element zur Medienübertragung während einer Rotation, nicht der Antrieb selbst. Daher R=0, T=0. Schritt 3: Die Matrix führt bei R=0, T=0 zu Fall A. Schritt 4: Im Fall A ist eine aktive Greiffunktion durch den 'Drei-Finger-Greifer' (Item 0121) vorhanden, was zur Klassifizierung 'Greifer' führt. | 步骤 1：名称“rotation unit”／“Rotationseinheit”（旋转单元）不属于名称否决筛选的范围，存在主动搬运任务。步骤 2：文件中未列出用于使整个装配体进行旋转（R）或平移（T）运动的明确主动驱动元件（电机、缸）。“Drehdurchfuehrung”（旋转接头／旋转分配器）是用于旋转过程中传递介质的被动元件，并非驱动装置本身。因此 R=0、T=0。步骤 3：矩阵在 R=0、T=0 时进入情形 A。步骤 4：在情形 A 中，“三指夹爪”（条目 0121）提供主动夹持功能，因此归为“夹爪”。 |


### Excel 第 217 行｜Kombinierte Einheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe integriert zwei unterschiedliche Funktionsmodule: Eine Rotationseinheit (Stücklistenposition 0100: 'rotary transm lead-thru', Zimmer DVR4014) zur Erzeugung der rotatorischen Hauptbewegung (R=1) und einen Greifer (Stücklistenposition 0121: 'three-finger gripper', Schunk PZB-plus 80) als Endeffektor. Die Kombination aus einer Rotationsachse und einer Greiffunktion in einer Baugruppe klassifiziert diese als Kombinierte Einheit. | 该装配体集成了两个不同的功能模组：一个用于产生主要旋转运动（R=1）的旋转单元（物料清单位置号 0100：“rotary transm lead-thru”，即旋转传动贯通装置，Zimmer DVR4014），以及一个作为末端执行器的夹爪（物料清单位置号 0121：“three-finger gripper”，即三指夹爪，Schunk PZB-plus 80）。旋转轴和夹持功能在同一装配体中的组合，使其被归为组合单元。 |


<a id="bg-0804ln1286"></a>

## 85. 0804LN1286｜E1

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 85 |
| C | SAP Nr | 0804LN1286 |
| S | Teamcenter | AS00326573 |
| T | Datensatz | 70 BG |
| AA | Register (R2) | E1 |

Excel 第 218–219 行，共 2 条 Label；下图对应本节全部记录。

[![0804LN1286（Excel D218–D219）](figures/jonas_review_e2_e1/0804LN1286.png)](figures/jonas_review_e2_e1/0804LN1286.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 218 | Greifer | ja (5/5) | ja (82/83) | nein | Label 1 |
| 219 | Keine der verfügbaren Klassen | nein (0/5) | ja (1/83) | ja | weitere Klasse |

### Excel 第 218 行｜Greifer

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Hauptfunktion der Baugruppe ist das Greifen von Werkstücken, was durch die Benennung 'Greifer' in der Stückliste und Zeichnung sowie die Anordnung der Spannfinger bestätigt wird. Gemäß den Zählregeln (Abschnitt 3) werden interne Aktoren für die Greifbewegung nicht als Freiheitsgrade der Gesamteinheit gezählt, weshalb R=0 und T=0 anzusetzen sind. Der Entscheidungsablauf (Abschnitt 4, Schritt S3, Fall A) führt bei R=0, T=0 und vorhandener Greiffunktion eindeutig zur Klassifizierung 'Greifer'. | 该装配体的主要功能是夹持工件，物料清单和图纸中的名称“Greifer”（夹爪）以及夹持指的布置证实了这一点。根据计数规则（第 3 节），用于夹持运动的内部执行器不计入整个单元的自由度，因此应取 R=0、T=0。决策流程（第 4 节，步骤 S3，情形 A）在 R=0、T=0 且存在夹持功能时，明确得出“夹爪”分类。 |


### Excel 第 219 行｜Keine der verfügbaren Klassen

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die vorliegende Baugruppe (0804.LN1.286) besteht aus Verbindungsplatten und einem Schnellwechseladapter für Greifbacken (BSWS-System). Es sind keine Aktoren (Zylinder, Motoren) vorhanden, die eine primäre translatorische oder rotatorische Bewegung der Baugruppe selbst ermöglichen würden (R=0, T=0). Die Hauptfunktion der Baugruppe ist nicht das direkte Fassen, Halten oder Bewegen von Werkstücken, sondern das Bereitstellen einer mechanischen Schnittstelle für den schnellen Wechsel von Greifbacken. Gemäß Schritt S1 des Entscheidungsablaufs ist die Hauptfunktion keine Bewegungs- oder Greiffunktion im Sinne der Handhabungstechnik, da die Baugruppe in ihrem vorliegenden Zustand keine funktionale Greifvorrichtung (z. B. Greifbacken, Greiffinger) besitzt, die direkten Werkstückkontakt herstellen könnte. Sie ist ein Zubehör oder eine Komponente für einen Greifer, aber kein Greifer im Sinne der Definition. | 当前装配体（0804.LN1.286）由连接板和用于夹爪指的快换转接器（BSWS 系统）组成。它没有能够使装配体自身产生主要平移或旋转运动的执行器（缸、电机），因此 R=0、T=0。该装配体的主要功能并非直接抓取、保持或移动工件，而是提供一个用于快速更换夹爪指的机械接口。根据决策流程步骤 S1，其主要功能不是搬运技术意义上的运动或夹持功能，因为该装配体在当前状态下不具备能够与工件直接接触的有效夹持装置（如夹爪指、夹指）。它是夹爪的附件或部件，但不属于定义意义上的夹爪。 |


<a id="bg-0804ln1294"></a>

## 86. 0804LN1294｜E1

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 86 |
| C | SAP Nr | 0804LN1294 |
| S | Teamcenter | AS00327751 |
| T | Datensatz | 70 BG |
| AA | Register (R2) | E1 |

Excel 第 220–221 行，共 2 条 Label；下图对应本节全部记录。

[![0804LN1294（Excel D220–D221）](figures/jonas_review_e2_e1/0804LN1294.png)](figures/jonas_review_e2_e1/0804LN1294.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 220 | Greifer | ja (5/5) | ja (80/83) | nein | Label 1 |
| 221 | Keine der verfügbaren Klassen | nein (0/5) | ja (3/83) | ja | weitere Klasse |

### Excel 第 220 行｜Greifer

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besitzt keine rotatorischen und keine translatorischen Hauptachsen (R=0, T=0), hat aber eine Greiffunktion zum Halten eines Werkstücks. Gemäß Entscheidungsablauf S3 (Fall A) wird sie als 'Greifer' klassifiziert. | 该装配体没有旋转主轴，也没有平移主轴（R=0，T=0），但具有保持工件的夹持功能。根据决策流程 S3（情形 A），将其归为“夹爪”。 |


### Excel 第 221 行｜Keine der verfügbaren Klassen

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Hauptfunktion der Baugruppe ist ein 'Backenschnellwechselsystem' (quick change adapter) für Greiferbacken. Dieses System ermöglicht den schnellen und manuellen Austausch von Greiferbacken, besitzt jedoch selbst keine Aktoren für eine Bewegungs- oder Greiffunktion (R=0, T=0). Gemäß Schritt S1 des Entscheidungsablaufs ist die Hauptfunktion keine Bewegungs- oder Greiffunktion im Sinne der Handhabungstechnik. Auch im Fall A (R=0, T=0) besitzt die Baugruppe selbst keine funktionale Greifvorrichtung, sondern dient als Schnittstelle für solche. Daher wird die Baugruppe als 'Keine der verfügbaren Klassen' eingestuft. | 该装配体的主要功能是作为夹爪指的“Backenschnellwechselsystem”（夹爪指快换系统，quick change adapter）。该系统允许快速、手动更换夹爪指，但自身没有用于运动或夹持功能的执行器（R=0，T=0）。根据决策流程步骤 S1，其主要功能不是搬运技术意义上的运动或夹持功能。即使在情形 A（R=0，T=0）中，该装配体自身也不具备有效的夹持装置，而只是为这种装置提供接口。因此，将该装配体归为“不属于任何可用类别”。 |


<a id="bg-as00215660"></a>

## 87. AS00215660｜E1

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 87 |
| C | SAP Nr | AS00215660 |
| S | Teamcenter | AS00215660 |
| T | Datensatz | 70 BG |
| AA | Register (R2) | E1 |

Excel 第 222–224 行，共 3 条 Label；下图对应本节全部记录。

[![AS00215660（Excel D222–D224）](figures/jonas_review_e2_e1/AS00215660.png)](figures/jonas_review_e2_e1/AS00215660.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 222 | Multi-Achs-System (Gantry) | nein (0/5) | ja (1/83) | ja | weitere Klasse |
| 223 | Kombinierte Einheit | nein (0/5) | ja (10/83) | ja | weitere Klasse |
| 224 | Keine der verfügbaren Klassen | ja (5/5) | ja (72/83) | nein | Label 1 |

### Excel 第 222 行｜Multi-Achs-System (Gantry)

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe ist ein kartesisches Positioniersystem (Gantry) mit mehreren translatorischen Achsen. Die Stückliste zeigt vier Strebenprofil-Komponenten (strut profiles), die ein rahmenartiges Führungssystem bilden. Die 3D-CAD-Renderings zeigen deutlich: (1) zwei parallele horizontale Linearachsen (oben und unten), (2) eine vertikale Linearachse (Stütze/Strebe in der Mitte), (3) gelenkige Verbindungen (Gelenke) zwischen den Komponenten zur kinematischen Flexibilität. Die Baugruppe verfügt über ein Bedienungskasten-Interface (control box) mit mehrteiliger Bodenplatte und einer Stützenstruktur. Dies ist typisch für ein XY- oder XYZ-Gantry-System mit einseitiger oder beidseitiger Führung. Es gibt keine rotatorischen Achsen (R=0), sondern ausschließlich translatorische Bewegungen (T≥2). Die Baugruppe ist kein einfaches Greifer- oder Robotersystem, sondern ein strukturiertes mehrachsiges Handhabungssystem. | 该装配体是一个具有多个平移轴的笛卡尔定位系统（龙门）。物料清单显示，四个支撑型材部件（strut profiles）构成一个框架式导向系统。3D CAD 渲染图清楚显示：(1) 两条相互平行的水平直线轴（上方和下方）；(2) 一条竖直直线轴（中间的支柱／支撑杆）；(3) 部件之间采用铰接连接（关节），以提供运动学灵活性。该装配体具有一个操作箱接口（control box），带多件式底板和支撑结构。这是单侧或双侧导向的 XY 或 XYZ 龙门系统的典型形式。它没有旋转轴（R=0），只有平移运动（T≥2）。该装配体并非简单的夹爪或机器人系统，而是一个结构化的多轴搬运系统。 |


### Excel 第 223 行｜Kombinierte Einheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe ist ein Bedienungskasten (Control Box) mit integrierter Handhabungsfunktion. Basierend auf den CAD-Bildern und der technischen Dokumentation zeigt die Baugruppe folgende Charakteristika: (1) Ein vertikales Strebenprofil-Gerüst mit zwei horizontalen Linearachsen (eine obere und eine untere Achse), die orthogonal zueinander angeordnet sind. (2) Die obere Achse ermöglicht eine Translation in eine Richtung (z. B. X-Richtung), die untere Achse eine Translation in eine andere Richtung (z. B. Y-Richtung). Dies ergibt T=2 (zwei unabhängige Translationsachsen). (3) Es gibt keine erkennbare rotatorische Achse (R=0). (4) Die Struktur ist NICHT als klassisches Gantry-System mit beidseitig geführter Portal-/Brückenstruktur ausgelegt: Die erste horizontale Achse ist nicht beidseitig gelagert, sondern einseitig am Strebenprofil montiert (Auslegerbauweise). Dies verstößt gegen Gantry-Kriterium (c). (5) Die Baugruppe dient der Positionierung eines Bedienungskastens (Kontrollelement) mit zwei unabhängigen linearen Verfahrwegen, ohne die charakteristische Portal-Bauweise eines klassischen Gantry. Gemäß Abschnitt 6.4 des Codebooks: 'Mehrachsiges Linearsystem in Auslegerbauweise (nicht beidseitig geführt) -&gt; Kombinierte Einheit.' Die Kinematik R=0, T=2 mit fehlender Portalbauweise entspricht dieser Definition. | 该装配体是一个带集成搬运功能的操作箱（Control Box）。根据 CAD 图像和技术资料，它具有以下特征：(1) 一个竖直支撑型材框架，带有两条相互正交布置的水平直线轴（上轴和下轴）；(2) 上轴允许沿一个方向（如 X 方向）平移，下轴允许沿另一个方向（如 Y 方向）平移。因此得到 T=2（两个独立平移轴）；(3) 没有识别到旋转轴（R=0）；(4) 该结构并非采用双侧导向龙门／桥式结构的典型龙门系统：第一个水平轴并非双侧支承，而是以单侧方式安装在支撑型材上（悬臂式结构），不满足龙门条件 (c)；(5) 该装配体通过两条独立直线移动路径对操作箱（控制元件）进行定位，但不具备典型龙门系统特有的门式结构。根据 Codebook 第 6.4 节：“悬臂式多轴直线系统（非双侧导向）→ 组合单元。”缺少龙门结构、R=0、T=2 的运动学配置符合这一定义。 |


### Excel 第 224 行｜Keine der verfügbaren Klassen

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Hauptfunktion der Baugruppe ist das statische Halten eines Bedienkastens ('control box'). Es liegt keine Handhabungsfunktion im Sinne des Regelwerks vor (Schritt S1). Die Stückliste und die 3D-Ansichten zeigen keine Aktoren für eine automatisierte Bewegung, es handelt sich um eine rein statische Halterung (R=0, T=0). | 该装配体的主要功能是静态支承操作箱（control box），不具有规则意义上的搬运操作功能（步骤 S1）。物料清单和 3D 视图均未显示用于自动运动的执行器，它是一个纯静态支架（R=0，T=0）。 |


<a id="bg-1800257228"></a>

## 88. 1800257228｜E1

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 88 |
| C | SAP Nr | 1800257228 |
| S | Teamcenter | AS90039077 |
| T | Datensatz | 70 BG |
| AA | Register (R2) | E1 |

Excel 第 225–226 行，共 2 条 Label；下图对应本节全部记录。

[![1800257228（Excel D225–D226）](figures/jonas_review_e2_e1/1800257228.png)](figures/jonas_review_e2_e1/1800257228.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 225 | Multi-Achs-System (Gantry) | nein (0/5) | ja (1/83) | ja | weitere Klasse |
| 226 | Keine der verfügbaren Klassen | ja (5/5) | ja (82/83) | nein | Label 1 |

### Excel 第 225 行｜Multi-Achs-System (Gantry)

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe ist ein Gestellunterbau (Supporting Frame / Gestell) aus Bosch Rexroth Aluminiumprofilen (45x90, 45x180, 45x270, 90x90), der eine starre, nicht-bewegliche Rahmenstruktur bildet. Die 3D-CAD-Renderings zeigen ein rechteckiges Rahmensystem mit vier vertikalen Stützen und horizontalen Querträgern, das typisch für eine Gantry-Struktur ist. Die Stückliste enthält ausschließlich statische Komponenten: Strebenprofil (Stützen), Winkelverbinder und Gelenkfüße – keine Linear-Aktoren, keine Zylinder und keine beweglichen Achsen. Die Kinematik ist R=0 (keine Rotation) und T=0 (keine Translation der Struktur selbst), da es sich um ein feststehendes Grundgerüst handelt. Eine Gantry ist per Definition ein ortsfestes, strukturelles Rahmensystem, das als Träger für eine später anzubauende Handhabungstechnik dient. Diese Baugruppe erfüllt genau diese Funktion. | 该装配体是一个由 Bosch Rexroth 铝型材（45x90、45x180、45x270、90x90）组成的机架底座（Supporting Frame / Gestell），构成刚性、不可运动的框架结构。3D CAD 渲染图显示，一个矩形框架系统具有四根竖直支柱和水平横梁，是龙门结构的典型形式。物料清单仅包含静态部件：支撑型材（支柱）、角连接件和铰接支脚，没有直线执行器、缸或可动轴。由于这是一个固定的基础框架，其运动学配置为 R=0（没有旋转）、T=0（结构自身没有平移）。根据定义，龙门是一个固定的结构框架系统，作为之后安装的搬运设备的载体。该装配体恰好实现这一功能。 |


### Excel 第 226 行｜Keine der verfügbaren Klassen

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe ist ein statisches Gestell ('supporting frame' / 'Gestellunterbau'), dessen Hauptfunktion das Tragen von Komponenten ist. Es sind keine Aktoren für eine translatorische oder rotatorische Bewegung verbaut (R=0, T=0) und es ist keine Greiffunktion vorhanden. Gemäß Schritt S1 des Entscheidungsablaufs handelt es sich nicht um eine Handhabungsfunktion. | 该装配体是一个静态机架（“supporting frame”／“Gestellunterbau”，即支承框架／机架底座），主要功能是支承部件。其中没有安装用于平移或旋转运动的执行器（R=0，T=0），也没有夹持功能。根据决策流程步骤 S1，这不属于搬运操作功能。 |


<a id="bg-1800257202"></a>

## 89. 1800257202｜E1

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 89 |
| C | SAP Nr | 1800257202 |
| S | Teamcenter | AS90130333 |
| T | Datensatz | 70 BG |
| AA | Register (R2) | E1 |

Excel 第 227–228 行，共 2 条 Label；下图对应本节全部记录。

[![1800257202（Excel D227–D228）](figures/jonas_review_e2_e1/1800257202.png)](figures/jonas_review_e2_e1/1800257202.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 227 | Multi-Achs-System (Gantry) | nein (0/5) | ja (1/83) | ja | weitere Klasse |
| 228 | Keine der verfügbaren Klassen | ja (5/5) | ja (82/83) | nein | Label 1 |

### Excel 第 227 行｜Multi-Achs-System (Gantry)

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe ist ein iLogic Standard Top Frame 45x45 (Gestellaufbau/Gestellunterbau), das aus vier vertikalen Strebenprofilen (45x45L M12/M12) besteht, die durch horizontale Profile miteinander verbunden sind. Die CAD-Renderings zeigen eine starre, rahmenartige Struktur mit rechteckiger Grundform, bei der vier Ecken über Adapterplatten und kubische Verbinder miteinander verankert sind. Das Bauraum-Konzept folgt einer XYZ-Achsen-Anordnung mit beidseitig geführter Struktur (vertikale Streben, horizontale Querbalken). Es handelt sich um eine starre, nicht-kinematische Strukturkomponente ohne Antriebe oder bewegliche Elemente. Gemäß den Klassifizierungskriterien ist dies eine rahmenförmige Konstruktion mit T=0 (keine translatorischen Achsen) und R=0 (keine rotatorischen Achsen), da sie als statischer Gestell-/Rahmenbau konzipiert ist. Die Baugruppe dient als strukturelle Basis-Rahmenwerk und erfüllt damit die Definition einer Gantry als starre, rahmengebundene Struktureinheit. | 该装配体是一个 iLogic Standard Top Frame 45x45（机架上部结构／机架底座），由四根竖直支撑型材（45x45L M12/M12）组成，并通过水平型材相互连接。CAD 渲染图显示，一个刚性的框架结构具有矩形基本形状，四个角通过转接板和立方连接件相互固定。其空间布置遵循 XYZ 轴排列，并采用双侧导向结构（竖直支撑杆、水平横梁）。它是一个刚性、非运动学结构部件，没有驱动装置或可动元件。根据分类条件，由于它被设计为静态机架／框架结构，应视为 T=0（没有平移轴）、R=0（没有旋转轴）的框架式结构。该装配体充当结构性基础框架，因此满足将龙门定义为刚性框架式结构单元的表述。 |


### Excel 第 228 行｜Keine der verfügbaren Klassen

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe ist ein statischer Gestellaufbau ohne jegliche Aktoren für eine translatorische oder rotatorische Bewegung (R=0, T=0). Die Hauptfunktion ist eine reine Tragfunktion und keine Handhabungsaufgabe. Da auch keine Greiffunktion vorhanden ist, wird die Baugruppe gemäß Schritt S1 und S3 (Fall A) des Entscheidungsablaufs eingestuft. | 该装配体是一个静态机架上部结构，没有任何用于平移或旋转运动的执行器（R=0，T=0）。其主要功能是纯承载功能，而非搬运任务。由于也不存在夹持功能，按照决策流程步骤 S1 和 S3（情形 A）对该装配体进行分类。 |


<a id="bg-0804bn2123"></a>

## 90. 0804BN2123｜E1

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 90 |
| C | SAP Nr | 0804BN2123 |
| S | Teamcenter | AS90387128 |
| T | Datensatz | 70 BG |
| AA | Register (R2) | E1 |

Excel 第 229–231 行，共 3 条 Label；下图对应本节全部记录。

[![0804BN2123（Excel D229–D231）](figures/jonas_review_e2_e1/0804BN2123.png)](figures/jonas_review_e2_e1/0804BN2123.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 229 | Lineareinheit | ja (5/5) | ja (61/83) | nein | Label 1 |
| 230 | Multi-Achs-System (Gantry) | nein (0/5) | ja (11/83) | ja | weitere Klasse |
| 231 | Kombinierte Einheit | nein (0/5) | ja (11/83) | ja | weitere Klasse |

### Excel 第 229 行｜Lineareinheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besitzt eine translatorische Achse (Stücklistenposition 0110: 'Linearachse') und keine rotatorische Achse (R=0, T=1). Die Funktion als 'Hubeinheit' bestätigt die rein translatorische Bewegung entlang einer Achse. | 该装配体具有一个平移轴（物料清单位置号 0110：“Linearachse”，即直线轴），没有旋转轴（R=0，T=1）。“升降单元”的功能证实，其运动是沿一个轴进行的纯平移运动。 |


### Excel 第 230 行｜Multi-Achs-System (Gantry)

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besteht aus mindestens zwei translatorischen Achsen (T&gt;=2) ohne rotatorische Achsen (R=0). Die 3D-CAD-Bilder und die technische Zeichnung zeigen eine horizontale Linearachse, auf deren Schlitten eine vertikale Linearachse montiert ist. Die Stückliste bestätigt die Existenz einer 'Linearachse' (Pos. 0110) mit einem Hub von 1064mm, und die Gesamtbaugruppe wird als 'Hubeinheit' bezeichnet, was die vertikale Bewegung unterstreicht. Diese Anordnung ermöglicht die Positionierung in einem kartesischen Arbeitsraum und erfüllt somit die Kriterien für eine Gantry-Einheit. | 该装配体至少具有两个平移轴（T&gt;=2），没有旋转轴（R=0）。3D CAD 图像和技术图纸显示，一条竖直直线轴安装在水平直线轴的滑台上。物料清单证实存在一条行程为 1064 mm 的“直线轴”（位置号 0110），且整个装配体被称为“Hubeinheit”（升降单元），突出了竖直运动功能。这种布置允许在笛卡尔工作空间中进行定位，因此满足龙门单元的判定条件。 |


### Excel 第 231 行｜Kombinierte Einheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besitzt zwei orthogonale, translatorische Achsen (R=0, T=2). Gemäß Entscheidungsmatrix (Fall B) ist der Gantry-Test durchzuführen. Dieser schlägt fehl, da die horizontale Basisachse nicht beidseitig geführt ist (Auslegerbauweise) und nur eine der beiden Achsen horizontal ausgerichtet ist. Gemäß Grenzfall 6.4 wird ein solches mehrachsiges Linearsystem als 'Kombinierte Einheit' klassifiziert. | 该装配体具有两个相互正交的平移轴（R=0，T=2）。根据决策矩阵（情形 B），应执行龙门判定。判定未通过，因为水平基轴并非双侧导向（悬臂式结构），且两个轴中只有一个水平布置。根据边界情形 6.4，这种多轴直线系统被归为“组合单元”。 |


<a id="bg-3843106114"></a>

## 91. 3843106114｜E1

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 91 |
| C | SAP Nr | 3843106114 |
| S | Teamcenter | AS90124618 |
| T | Datensatz | 70 BG |
| AA | Register (R2) | E1 |

Excel 第 232–233 行，共 2 条 Label；下图对应本节全部记录。

[![3843106114（Excel D232–D233）](figures/jonas_review_e2_e1/3843106114.png)](figures/jonas_review_e2_e1/3843106114.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 232 | Lineareinheit | nein (0/5) | ja (1/83) | ja | weitere Klasse |
| 233 | Keine der verfügbaren Klassen | ja (5/5) | ja (82/83) | nein | Label 1 |

### Excel 第 232 行｜Lineareinheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe ist ein Strebenprofil (strut profile) mit der Artikelnummer 3842990520 und den Abmessungen 45x45 mm. Es handelt sich um ein Aluminium-Strukturelement, das als Grundkomponente einer Lineareinheit fungiert. Das Profil verfügt über T-Nuten (Nut = 10 mm) zur Aufnahme von Befestigungselementen und Zubehör. Die technischen Zeichnungen zeigen einen länglichen Bauraum mit linearer Ausrichtung (L = 30-5600 mm), was auf eine translatorische Achse hindeutet (T=1). Es gibt keine rotatorischen Achsen (R=0). Das Element wird durch Winkelverbinder (angle/Winkel 3842523561) mit Zentriernase befestigt. Die Stückliste und die Zeichnungen bestätigen, dass dies ein modulares Linearführungselement ohne eigenes Antriebssystem darstellt, das als Strukturträger für lineare Bewegungen dient. | 该装配体是一根支撑型材（strut profile），货号 3842990520，尺寸为 45x45 mm。它是一个作为直线单元基础部件的铝制结构元件。型材具有用于安装紧固件和附件的 T 形槽（槽宽=10 mm）。技术图纸显示一个沿直线方向延伸的长条形占用空间（L = 30–5600 mm），表明存在一个平移轴（T=1）。它没有旋转轴（R=0）。该元件通过带定位凸台的角连接件（angle/Winkel 3842523561）固定。物料清单和图纸证实，这是一个没有自身驱动系统的模块化直线导向元件，作为直线运动的结构载体。 |


### Excel 第 233 行｜Keine der verfügbaren Klassen

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besteht aus einem Strebenprofil und zwei Winkeln und dient laut Stückliste und Zeichnung als 'Befestigung fuer Info-Tafel'. Es handelt sich um eine rein statische, strukturelle Komponente ohne jegliche Aktoren (R=0, T=0) und ohne eine Greiffunktion. Die Hauptfunktion ist somit keine Handhabungsaufgabe. Gemäß Schritt S1 des Entscheidungsablaufs wird die Klasse 'Keine der verfügbaren Klassen' zugeordnet. | 该装配体由一根支撑型材和两个角件组成，根据物料清单和图纸，用作“Befestigung fuer Info-Tafel”（信息看板固定装置）。它是一个纯静态结构部件，没有任何执行器（R=0，T=0），也没有夹持功能。因此，其主要功能不是搬运任务。根据决策流程步骤 S1，归为“不属于任何可用类别”。 |


<a id="bg-0804ll3638"></a>

## 92. 0804LL3638｜E1

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 92 |
| C | SAP Nr | 0804LL3638 |
| S | Teamcenter | AS00309641 |
| T | Datensatz | 70 BG |
| AA | Register (R2) | E1 |

Excel 第 234–235 行，共 2 条 Label；下图对应本节全部记录。

[![0804LL3638（Excel D234–D235）](figures/jonas_review_e2_e1/0804LL3638.png)](figures/jonas_review_e2_e1/0804LL3638.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 234 | Lineareinheit | nein (0/5) | ja (1/83) | ja | weitere Klasse |
| 235 | Multi-Achs-System (Gantry) | ja (5/5) | ja (82/83) | nein | Label 1 |

### Excel 第 234 行｜Lineareinheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe 0804LL3638 (PORTALMODUL / gantry module) ist eine Portalachse mit einer einzelnen Linearachse. Gemäß Stückliste und technischer Dokumentation enthält die Baugruppe: 1× Portalgestell (0804LL3623), mehrere Servoregler (0804LL3610, 0804LL3611, 0804LL3612) als Antriebselektronik, Anschlagleisten, Feineinstellungsvorrichtung und Stützkomponenten. Die primäre Funktion ist die translatorische Bewegung entlang einer einzelnen Achse (R=0, T=1). Es handelt sich um eine einseitig verfahrbare Linearachse in Auslegerbauweise (nicht um ein komplettes Gantry-System mit orthogonalen X-Y-Z-Achsen und beidseitiger Portalführung). Die Baugruppe realisiert linearen Transport / Positionierung entlang genau einer Richtung und erfüllt damit die Definition einer Lineareinheit nach Abschnitt 5 des Codebook. | 装配体 0804LL3638（PORTALMODUL / gantry module，龙门模组）是一条带有单一直线轴的龙门轴。根据物料清单和技术资料，该装配体包含：1 个龙门机架（0804LL3623）、多个作为驱动电子装置的伺服控制器（0804LL3610、0804LL3611、0804LL3612）、止挡条、微调装置和支承部件。其主要功能是沿单一轴进行平移运动（R=0，T=1）。这是一个采用悬臂式结构、可在单侧移动的直线轴，而非具有正交 X-Y-Z 轴和双侧龙门导向的完整龙门系统。该装配体恰好沿一个方向实现直线输送／定位，因此满足 Codebook 第 5 节中直线单元的定义。 |


### Excel 第 235 行｜Multi-Achs-System (Gantry)

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besitzt mehrere translatorische Achsen (T&gt;=2) und keine rotatorische Achse (R=0). Sie erfüllt alle drei Kriterien des Gantry-Tests (Abschnitt 4, S3, Fall B): (a) orthogonale Anordnung der Achsen, (b) zwei Horizontalachsen (X/Y), und (c) eine beidseitig geführte Basisachse in Portalbauweise, was durch die Zeichnungen und die Benennung 'Portalgestell' bestätigt wird. | 该装配体具有多个平移轴（T&gt;=2），没有旋转轴（R=0）。它满足龙门判定的全部三个条件（第 4 节，S3，情形 B）：(a) 各轴相互正交布置；(b) 两个水平轴（X/Y）；(c) 采用龙门结构、双侧导向的基轴，图纸及名称“Portalgestell”（龙门机架）证实了这一点。 |


<a id="bg-0804em7937"></a>

## 93. 0804EM7937｜E1

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 93 |
| C | SAP Nr | 0804EM7937 |
| S | Teamcenter | AS90316069 |
| T | Datensatz | 70 BG |
| AA | Register (R2) | E1 |

Excel 第 236–237 行，共 2 条 Label；下图对应本节全部记录。

[![0804EM7937（Excel D236–D237）](figures/jonas_review_e2_e1/0804EM7937.png)](figures/jonas_review_e2_e1/0804EM7937.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 236 | Lineareinheit | ja (5/5) | ja (69/83) | nein | Label 1 |
| 237 | Kombinierte Einheit | nein (0/5) | ja (14/83) | ja | weitere Klasse |

### Excel 第 236 行｜Lineareinheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe realisiert eine rein translatorische Bewegung entlang einer Achse. Gemäß Stückliste (Pos. 100: Pn-Zylinder 3843AD6975) und technischer Zeichnung wird die Hubbewegung durch einen einzelnen Pneumatikzylinder erzeugt. Die Führung erfolgt über zwei passive Wellen (Pos. 108). Es existiert keine rotatorische Achse. Somit ergibt sich die Zählung der Freiheitsgrade zu R=0 und T=1, was gemäß der Kinematik-Entscheidungsmatrix eindeutig als 'Lineareinheit' klassifiziert wird. | 该装配体沿一个轴实现纯平移运动。根据物料清单（位置号 100：气缸 3843AD6975）和技术图纸，升降运动由单个气缸产生，并通过两根被动轴（位置号 108）导向。装配体不存在旋转轴。因此，自由度计数为 R=0、T=1，根据运动学决策矩阵，明确归为“直线单元”。 |


### Excel 第 237 行｜Kombinierte Einheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe ist eine Hubeinheit (lifting unit) mit folgenden Charakteristiken: (1) Hauptaktor: 1 pneumatischer Zylinder (DNC-80-300-PPV-A-KP) mit translatorischer Bewegung entlang der vertikalen Z-Achse (T=1). (2) Zusätzliche Aktoren: 2 Stahlwellen (Position 0108, 0006) als Führungselemente, die eine rotatorische Funktion ermöglichen (R=1). (3) Kinematik: Die Baugruppe kombiniert eine translatorische Hubfunktion (Z-Achse durch den Pneumatikzylinder) mit rotatorischen Führungselementen (Wellen für Positionierungszwecke). (4) Nach der Entscheidungsmatrix (R=1, T=1) ergibt sich ein Fall mit kombinierter Kinematik. (5) Die Stückliste zeigt keine Portalbauweise mit beidseitiger Führung nach Gantry-Kriterium. Die Baugruppe ist ein aufgabenbezogenes Handhabe- und Positionierungssystem für vertikale Bewegungen mit zusätzlichen Orientierungsfunktionen, typisch für eine Hub-Schwenk- oder Multi-Achsen-Umsetzeinheit. | 该装配体是一个升降单元（lifting unit），具有以下特征：(1) 主要执行器：1 个气缸（DNC-80-300-PPV-A-KP），沿竖直 Z 轴进行平移运动（T=1）；(2) 额外执行器：2 根作为导向元件的钢轴（位置号 0108、0006），能够实现旋转功能（R=1）；(3) 运动学结构：该装配体将平移升降功能（气缸实现的 Z 轴）与旋转导向元件（用于定位的轴）相结合；(4) 根据决策矩阵（R=1，T=1），属于组合运动学结构的情形；(5) 物料清单未显示符合龙门条件的双侧导向龙门结构。该装配体是一个面向特定任务的搬运定位系统，用于竖直运动并具有额外的姿态调整功能，是升降摆转单元或多轴移载单元的典型形式。 |


<a id="bg-0804kf8538"></a>

## 94. 0804KF8538｜E1

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 94 |
| C | SAP Nr | 0804KF8538 |
| S | Teamcenter | AS00103837 |
| T | Datensatz | 70 BG |
| AA | Register (R2) | E1 |

Excel 第 238–239 行，共 2 条 Label；下图对应本节全部记录。

[![0804KF8538（Excel D238–D239）](figures/jonas_review_e2_e1/0804KF8538.png)](figures/jonas_review_e2_e1/0804KF8538.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 238 | Roboter | ja (5/5) | ja (74/83) | nein | Label 1 |
| 239 | Keine der verfügbaren Klassen | nein (0/5) | ja (9/83) | ja | weitere Klasse |

### Excel 第 238 行｜Roboter

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe ist ein Gelenkarmroboter mit mindestens zwei rotatorischen Hauptachsen (R&gt;=2) und keiner translatorischen Hauptachse (T=0). Dies wird durch die CAD-Bilder, die technische Zeichnung und die Benennung 'Roboter' in der Stückliste eindeutig belegt. | 该装配体是一台关节臂机器人，至少具有两个旋转主轴（R&gt;=2），没有平移主轴（T=0）。CAD 图像、技术图纸以及物料清单中的名称“Roboter”（机器人）明确证实了这一点。 |


### Excel 第 239 行｜Keine der verfügbaren Klassen

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Trotz der Benennung 'Roboter' enthält die Stückliste ausschließlich passive Strukturbauteile: Robotergestell, Platten, Zentrierhülsen, Klemmen, Kabelschutzschläuche, Schlauchhalter, Schlauchverschraubungen, Trennschalter sowie Normteile (Zylinderstifte/Schrauben). Es sind keinerlei Aktoren (Motoren, Zylinder, Antriebe, Gelenkachsen) verbaut, die eine eigenständige Bewegungs- oder Greiffunktion realisieren (R=0, T=0). Da zudem keine funktionale Greifvorrichtung (Greifbacken, Finger, Sauger) vorhanden ist (Fall A -&gt; NEIN), erfüllt die Baugruppe keine Handhabungs-Hauptfunktion. Es handelt sich um ein reines Gestell/Grundstruktur mit Medienführung. | 尽管名称为“Roboter”（机器人），物料清单却仅包含被动结构件：机器人机架、板件、定位套筒、夹箍、电缆保护软管、软管支架、软管接头、隔离开关以及标准件（圆柱销／螺钉）。其中未安装任何能够实现独立运动或夹持功能的执行器（电机、缸、驱动装置、关节轴），因此 R=0、T=0。此外，也不存在有效的夹持装置（夹爪指、夹指、吸盘；情形 A → 否），所以该装配体不具备搬运主功能。它只是一个带介质引导／布设的机架／基础结构。 |


<a id="bg-0804mc3545"></a>

## 95. 0804MC3545｜E1

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 95 |
| C | SAP Nr | 0804MC3545 |
| S | Teamcenter | AS00400675 |
| T | Datensatz | 70 BG |
| AA | Register (R2) | E1 |

Excel 第 240–241 行，共 2 条 Label；下图对应本节全部记录。

[![0804MC3545（Excel D240–D241）](figures/jonas_review_e2_e1/0804MC3545.png)](figures/jonas_review_e2_e1/0804MC3545.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 240 | Lineareinheit | ja (5/5) | ja (81/83) | nein | Label 1 |
| 241 | Kombinierte Einheit | nein (0/5) | ja (2/83) | ja | weitere Klasse |

### Excel 第 240 行｜Lineareinheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe, bezeichnet als 'Hubeinrichtung', besteht aus einem Linearmodul (Pos. 100) und einem Servomotor (Pos. 101). Dies realisiert genau eine translatorische Hauptbewegungsachse. Gemäß der Kinematik-Entscheidungsmatrix (R=0, T=1) wird die Baugruppe als Lineareinheit klassifiziert. | 该装配体名为“Hubeinrichtung”（升降装置），由一个直线模组（位置号 100）和一台伺服电机（位置号 101）组成，恰好实现一个主要平移运动轴。根据运动学决策矩阵（R=0，T=1），该装配体被归为直线单元。 |


### Excel 第 241 行｜Kombinierte Einheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe ist eine Hubeinrichtung (lifting device), die eine SMS-080-Linearachse (R02681H004) mit einem Servomotor (R988162950) und einem Riemenvorgelege (R02680B005) kombiniert. Sie verfügt über eine translatorische Achse (vertikale Bewegung mit Verfahrweg smax=200mm, T=1) und keinen rotatorischen Freiheitsgrad primär für die Funktion (R=0). Das System besteht aus mehreren integrierten Komponenten: dem schraubengetriebenen SMS-Modul als Hauptantrieb, dem Servomotor als Antriebsquelle, Strukturelementen (Haltearm, Blech, Grundplatte) und einer Lastplattform. Dies entspricht der Definition einer kombinierten Einheit, die mehrere funktionale Subsysteme (Linearachse + Motor + Strukturelemente) zu einer einzigen Baugruppe integriert. | 该装配体是一个升降装置（lifting device），将一条 SMS-080 直线轴（R02681H004）与伺服电机（R988162950）和带传动机构（R02680B005）相结合。它具有一个平移轴（竖直运动，行程 smax=200 mm，T=1），没有服务于主要功能的旋转自由度（R=0）。该系统由多个集成部件组成：作为主驱动的丝杠驱动 SMS 模组、作为动力源的伺服电机、结构元件（支承臂、钣金件、基板）以及承载平台。这符合组合单元的定义，即将多个功能子系统（直线轴＋电机＋结构元件）集成为单一装配体。 |


<a id="bg-0804jf2622"></a>

## 96. 0804JF2622｜E1

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 96 |
| C | SAP Nr | 0804JF2622 |
| S | Teamcenter | AX90412617 |
| T | Datensatz | 70 BG |
| AA | Register (R2) | E1 |

Excel 第 242–244 行，共 3 条 Label；下图对应本节全部记录。

[![0804JF2622（Excel D242–D244）](figures/jonas_review_e2_e1/0804JF2622.png)](figures/jonas_review_e2_e1/0804JF2622.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 242 | Lineareinheit | ja (5/5) | ja (79/83) | nein | Label 1 |
| 243 | Kombinierte Einheit | nein (0/5) | ja (3/83) | ja | weitere Klasse |
| 244 | Keine der verfügbaren Klassen | nein (0/5) | ja (1/83) | ja | weitere Klasse |

### Excel 第 242 行｜Lineareinheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe wird durch einen einzelnen Elektrozylinder (Stückliste 0804.JF2.622, Pos. 0108) angetrieben und führt eine rein lineare Hubbewegung aus. Sie besitzt somit eine translatorische Achse und keine rotatorische Achse (R=0, T=1). | 该装配体由单个电动缸（物料清单 0804.JF2.622，位置号 0108）驱动，执行纯直线升降运动。因此，它具有一个平移轴，没有旋转轴（R=0，T=1）。 |


### Excel 第 243 行｜Kombinierte Einheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besitzt eine primäre translatorische Achse (vertikaler Hub, T=1) und eine primäre rotatorische Achse (Schwenken der Kopfplatte, R=1). Gemäß der Kinematik-Entscheidungsmatrix fällt dies in die Kategorie R=1, T=1, was zur Klassifizierung 'Kombinierte Einheit' führt. Dies entspricht dem typischen Aufbau einer Hub-Schwenk-Einheit gemäß Grenzfall 6.3. | 该装配体具有一个主要平移轴（竖直升降，T=1）和一个主要旋转轴（使顶部板件摆转，R=1）。根据运动学决策矩阵，它属于 R=1、T=1 的情形，因此归为“组合单元”。这符合边界情形 6.3 中升降摆转单元的典型结构。 |


### Excel 第 244 行｜Keine der verfügbaren Klassen

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe 'Hubeinheit' (0804.JF2.622) ist Teil einer Tox-Pressen-Anwendung (11-20kN Tox-Presse). Die Kinematik besteht aus genau einer translatorischen Achse (Elektrozylinder EMC-080 mit Kugelgewindetrieb, Verfahrweg 380 mm, geführt über zwei Führungswellen mit Linearkugellagern) – also R=0, T=1. Entscheidend ist jedoch die Hauptfunktion: Die Einheit dient dem Fügen/Pressen (TOX-Pressverbindung) mit integrierter Kraftmesstechnik (Messvorrichtung Kistler 9341B, Kraftsensor, Kraftpaket-Tabellen, Fügekräfte). Dies ist eine Bearbeitungs-/Fügefunktion (Pressen), keine Handhabungsfunktion. Gemäß Entscheidungsregel fallen Baugruppen mit Primärfunktion Fügen/Pressen in 'Keine der verfügbaren Klassen', obwohl die Kinematik formal einer Lineareinheit entspräche. | 装配体“Hubeinheit”（升降单元，0804.JF2.622）是 TOX 压机应用的一部分（11–20 kN TOX 压机）。其运动学结构恰好具有一个平移轴（带滚珠丝杠传动的 EMC-080 电动缸，行程 380 mm，通过两根带直线球轴承的导向轴进行导向），即 R=0、T=1。但起决定作用的是主要功能：该单元用于连接／压合（TOX 压铆连接），并集成了力测量技术（Kistler 9341B 测量装置、力传感器、Kraftpaket 表格、连接力）。这属于加工／连接功能（压合），并非搬运操作功能。根据决策规则，主要功能为连接／压合的装配体应归为“不属于任何可用类别”，尽管其运动学形式与直线单元相符。 |


<a id="bg-0804ln1287"></a>

## 97. 0804LN1287｜E1

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 97 |
| C | SAP Nr | 0804LN1287 |
| S | Teamcenter | AS00326685 |
| T | Datensatz | 70 BG |
| AA | Register (R2) | E1 |

Excel 第 245–246 行，共 2 条 Label；下图对应本节全部记录。

[![0804LN1287（Excel D245–D246）](figures/jonas_review_e2_e1/0804LN1287.png)](figures/jonas_review_e2_e1/0804LN1287.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 245 | Greifer | ja (5/5) | ja (77/83) | nein | Label 1 |
| 246 | Keine der verfügbaren Klassen | nein (0/5) | ja (6/83) | ja | weitere Klasse |

### Excel 第 245 行｜Greifer

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe ist ein passives Klemmelement, dessen Hauptfunktion das Halten eines Werkstücks ist. Sie besitzt keine eigenen translatorischen oder rotatorischen Hauptachsen (R=0, T=0). Gemäß dem Entscheidungsablauf (Schritt S3, Fall A) führt dies bei Vorhandensein einer Greiffunktion zur Klassifizierung als 'Greifer'. Die Stückliste und die Zeichnung bezeichnen die Baugruppe explizit als 'Greifer'. | 该装配体是一个被动夹紧元件，主要功能是保持工件。它没有自有的平移主轴或旋转主轴（R=0，T=0）。根据决策流程（步骤 S3，情形 A），在存在夹持功能时，应归为“夹爪”。物料清单和图纸明确将该装配体称为“Greifer”（夹爪）。 |


### Excel 第 246 行｜Keine der verfügbaren Klassen

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe ist ein 'Backenschnellwechselsystem' (BSWS), das als Zubehör für Greifer dient. Ihre Hauptfunktion ist es, einen schnellen und manuellen Wechsel von Greiferbacken zu ermöglichen. Dies ist eine unterstützende Funktion für die Handhabung (Rüsten/Anpassung), aber keine primäre Bewegungs- oder Greiffunktion im Sinne der Handhabungstechnik. Die Baugruppe selbst besitzt keine Aktoren und führt keine unabhängigen translatorischen (T=0) oder rotatorischen (R=0) Bewegungen aus. Gemäß Schritt S1 des Entscheidungsablaufs ist die Hauptfunktion keine Bewegungs- oder Greiffunktion, daher wird 'Keine der verfügbaren Klassen' zugeordnet. | 该装配体是一个作为夹爪附件的“Backenschnellwechselsystem”（BSWS，夹爪指快换系统）。其主要功能是允许快速、手动更换夹爪指。这属于对搬运操作的支持功能（准备／调整），而非搬运技术意义上的主要运动或夹持功能。该装配体自身没有执行器，不执行独立平移运动（T=0）或旋转运动（R=0）。根据决策流程步骤 S1，其主要功能不是运动或夹持功能，因此归为“不属于任何可用类别”。 |


<a id="bg-0804lm0799"></a>

## 98. 0804LM0799｜E1

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 98 |
| C | SAP Nr | 0804LM0799 |
| S | Teamcenter | AS00323299 |
| T | Datensatz | 70 BG |
| AA | Register (R2) | E1 |

Excel 第 247–248 行，共 2 条 Label；下图对应本节全部记录。

[![0804LM0799（Excel D247–D248）](figures/jonas_review_e2_e1/0804LM0799.png)](figures/jonas_review_e2_e1/0804LM0799.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 247 | Lineareinheit | ja (5/5) | ja (81/83) | nein | Label 1 |
| 248 | Kombinierte Einheit | nein (0/5) | ja (2/83) | ja | weitere Klasse |

### Excel 第 247 行｜Lineareinheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe besitzt eine translatorische Achse, die durch einen Pneumatikzylinder (Pos. 102, Festo DSBC-63-50-PPVA-N3) realisiert wird, und keine rotatorische Achse (R=0, T=1). Die Hauptfunktion ist das lineare Heben und Senken, was der Definition einer Lineareinheit entspricht. | 该装配体具有一个由气缸（位置号 102，Festo DSBC-63-50-PPVA-N3）实现的平移轴，没有旋转轴（R=0，T=1）。其主要功能是直线升降，符合直线单元的定义。 |


### Excel 第 248 行｜Kombinierte Einheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe 'Hubeinheit' (lifting unit, 0804.LM0.799) ist eine kombinierte mechanische Baugruppe mit mehreren Funktionskomponenten: (1) Ein pneumatischer Zylinder DSBC-63-50-PPVA-N3 (Pos. 0102) als Antriebselement mit translatorischer Achse (T=1), (2) vier Linear-Rollenlager LHMCW25 (Pos. 0105) zur Führung in translatorischer Richtung, (3) zwei Schockabsorber (Pos. 0106) zur Energiedämpfung, (4) Zylinderschalter (Pos. 0101) zur Positionserkennung, (5) Sperrventil und Drosselrückschlagventil (Pos. 0103, 0104) für pneumatische Steuerung, sowie (6) strukturelle Komponenten (Platten, Blöcke, Schäfte) und Befestigungselemente. Die Baugruppe weist eine vertikal ausgerichtete translatorische Bewegungsachse auf (Hubzylinder bewegt sich vertikal, gestützt durch linear gelagerte Schächte). Es ist keine Rotationsachse vorhanden (R=0, T=1). Die Kombination aus Antrieb, Führung, Steuerung und strukturellen Elementen zur Realisierung einer vertikalen Hubbewegung entspricht der Definition einer 'Kombinierten Einheit', nicht einer reinen 'Lineareinheit' (die nur die Führung darstellt). | 装配体“Hubeinheit”（lifting unit，升降单元，0804.LM0.799）是一个包含多个功能部件的组合机械装配体：(1) 气缸 DSBC-63-50-PPVA-N3（位置号 0102），作为具有平移轴（T=1）的驱动元件；(2) 四个 LHMCW25 直线滚子轴承（位置号 0105），用于平移方向导向；(3) 两个缓冲器（位置号 0106），用于耗散能量；(4) 气缸开关（位置号 0101），用于位置检测；(5) 截止阀和单向节流阀（位置号 0103、0104），用于气动控制；(6) 结构部件（板件、块件、轴）和紧固件。该装配体具有一条竖直平移运动轴（升降气缸竖直运动，通过采用直线轴承支承的轴提供支撑）。它没有旋转轴（R=0，T=1）。将驱动、导向、控制和结构元件组合以实现竖直升降运动，符合“组合单元”的定义，而非单纯的“直线单元”（后者仅提供导向）。 |


<a id="bg-0804jr9924"></a>

## 99. 0804JR9924｜E1

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 99 |
| C | SAP Nr | 0804JR9924 |
| S | Teamcenter | AS00047619 |
| T | Datensatz | 70 BG |
| AA | Register (R2) | E1 |

Excel 第 249–252 行，共 4 条 Label；下图对应本节全部记录。

[![0804JR9924（Excel D249–D252）](figures/jonas_review_e2_e1/0804JR9924.png)](figures/jonas_review_e2_e1/0804JR9924.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 249 | Rotationseinheit | nein (0/5) | ja (2/83) | ja | weitere Klasse |
| 250 | Roboter | nein (0/5) | ja (4/83) | ja | weitere Klasse |
| 251 | Kombinierte Einheit | nein (0/5) | ja (10/83) | ja | weitere Klasse |
| 252 | Keine der verfügbaren Klassen | ja (5/5) | ja (67/83) | nein | Label 1 |

### Excel 第 249 行｜Rotationseinheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe dient der Befestigung einer Bedienungstafel und ermöglicht deren Schwenken oder Drehen. Die Stückliste und die technische Zeichnung weisen für die 'Gehaeusekupplung' (Pos. 100) und den 'Einbausatz' (Pos. 102) die Eigenschaft '0-320deg rotable' aus. Dies definiert eine einzelne, funktionale Rotationsachse (R=1). Es sind keine translatorischen Bewegungen (T=0) vorgesehen. Die Hauptfunktion ist somit das Orientieren der Bedienungstafel, was der Definition einer Rotationseinheit (Drehen, Schwenken, Takten oder Orientieren um genau eine definierte Rotationsachse) entspricht. | 该装配体用于固定操作面板，并允许其摆转或旋转。物料清单和技术图纸为“Gehaeusekupplung”（壳体连接器，位置号 100）和“Einbausatz”（安装套件，位置号 102）标出了“0-320deg rotable”（可旋转 0–320°）的特性。这定义了一个独立、具有实际功能的旋转轴（R=1）。没有设计平移运动（T=0）。因此，其主要功能是调整操作面板的姿态，符合旋转单元的定义（绕恰好一个确定的旋转轴进行旋转、摆转、分度或姿态调整）。 |


### Excel 第 250 行｜Roboter

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe dient der Positionierung eines Bedienpults mittels eines Gelenkarms. Sie besitzt mindestens zwei unabhängige rotatorische Gelenkachsen (R&gt;=2) durch die 'Gehäusekupplung' und das 'Winkelstueck', die in den technischen Zeichnungen und Datenblättern als Schwenk-/Drehgelenke identifiziert wurden. Es sind keine translatorischen Achsen (T=0) vorhanden. Gemäß der Kinematik-Entscheidungsmatrix (R&gt;=2, T=0) wird die Baugruppe als 'Roboter' klassifiziert, da sie die Definition von mindestens zwei rotatorischen Gelenkachsen erfüllt. | 该装配体用于通过关节臂定位操作面板。技术图纸和数据表将“壳体连接器”和“角件”识别为摆转／旋转关节，因此它至少具有两个独立的旋转关节轴（R&gt;=2）。装配体没有平移轴（T=0）。根据运动学决策矩阵（R&gt;=2，T=0），由于满足至少两个旋转关节轴的定义，该装配体被归为“机器人”。 |


### Excel 第 251 行｜Kombinierte Einheit

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe ist ein Aufhängesystem (Suspension Arm) zur Positionierung einer Bedienungstafel (control box). Sie verfügt über mindestens zwei rotatorische Achsen (R=2, T=0), wie durch die '0-320deg rotable' Eigenschaft der 'case coupling' (100) und des 'mounting kit' (102) in der Stückliste und den Katalogseiten belegt. Diese kombinierte Kinematik dient dem Ausrichten und Positionieren des Bedienpults. Es handelt sich nicht um einen Roboter, da die Bewegungen nicht 'frei programmierbar' sind, sondern manuell eingestellt und fixiert werden. Es ist auch keine reine Rotationseinheit (R=1) oder Lineareinheit (T=1). | 该装配体是一个用于定位操作面板（control box）的悬臂系统（Suspension Arm）。物料清单和产品目录页面中，“case coupling”（壳体连接器，100）和“mounting kit”（安装套件，102）的“0-320deg rotable”（可旋转 0–320°）特性证实，它至少具有两个旋转轴（R=2，T=0）。这种组合运动学结构用于对操作面板进行对准和定位。它不属于机器人，因为运动并非“可自由编程”，而是通过手动调节和固定。它也不是单纯的旋转单元（R=1）或直线单元（T=1）。 |


### Excel 第 252 行｜Keine der verfügbaren Klassen

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Hauptfunktion der Baugruppe ist die Befestigung und manuelle Positionierung eines Bedienterminals (Bedienpultbefestigung). Dies stellt keine Handhabungsaufgabe im Sinne des Codebooks dar. Gemäß Entscheidungsablauf (Schritt S1) führt dies direkt zur Klassifizierung. Zudem sind keine angetriebenen Aktoren vorhanden (R=0, T=0), da die in der Stückliste und den Datenblättern spezifizierten Drehgelenke manuell justierbar sind und laut Abschnitt 3 nicht als Freiheitsgrade gezählt werden. | 该装配体的主要功能是固定和手动定位操作终端（操作面板固定装置），这不属于 Codebook 意义上的搬运任务。根据决策流程（步骤 S1），可直接得出分类。此外，它没有带驱动的执行器（R=0，T=0），因为物料清单和数据表中规定的旋转关节均通过手动调节，根据第 3 节不计为自由度。 |


<a id="bg-1800257200"></a>

## 100. 1800257200｜E1

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 100 |
| C | SAP Nr | 1800257200 |
| S | Teamcenter | AS90074111 |
| T | Datensatz | 70 BG |
| AA | Register (R2) | E1 |

Excel 第 253–254 行，共 2 条 Label；下图对应本节全部记录。

[![1800257200（Excel D253–D254）](figures/jonas_review_e2_e1/1800257200.png)](figures/jonas_review_e2_e1/1800257200.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 253 | Multi-Achs-System (Gantry) | nein (0/5) | ja (1/83) | ja | weitere Klasse |
| 254 | Keine der verfügbaren Klassen | ja (5/5) | ja (82/83) | nein | Label 1 |

### Excel 第 253 行｜Multi-Achs-System (Gantry)

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe 1800.257.200 ist ein iLogic standard close frame 90x90, das aus vier Strebenprofilen (Strut Profiles) mit den Abmessungen 90x90, 45x90 und 45x45 besteht, die über Winkel und Verbinder zu einem rechteckigen Rahmen montiert sind. Die Stückliste zeigt vier vertikale Streben (Items 100-102) und vier horizontale Verstrebungen (Items 103-105), die über acht Winkelverbinder (Items 106-108) und vier kubische Verbinder (Item 111) verbunden sind. Die CAD-Renderings zeigen eine starre, dreidimensionale Rahmenstruktur mit vier Füßen, die als Maschinengestell dient. Dies entspricht der Definition eines Gantry-Systems: eine feststehende, strukturelle Einheit ohne translatorische oder rotatorische Bewegungsachsen (R=0, T=0), die als Trägerrahmen oder Maschinenunterbau fungiert. Eine Lineareinheit wäre eine bewegliche, achsenbasierte Einheit, was hier nicht zutrifft. | 装配体 1800.257.200 是一个 iLogic standard close frame 90x90（标准封闭框架），由四根尺寸为 90x90、45x90 和 45x45 的支撑型材（Strut Profiles）组成，通过角件和连接件装配成矩形框架。物料清单显示，四根竖直支撑杆（条目 100–102）和四根水平撑杆（条目 103–105）通过八个角连接件（条目 106–108）和四个立方连接件（条目 111）相连。CAD 渲染图显示，一个带四个支脚的刚性三维框架结构用作机器机架。这符合龙门系统的定义：没有平移或旋转运动轴（R=0，T=0）的固定结构单元，作为承载框架或机器底座。直线单元应是一个可运动、基于轴的单元，而这里并非如此。 |


### Excel 第 254 行｜Keine der verfügbaren Klassen

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe ist ein statisches Maschinengestell ('Gestellunterbau'), dessen Hauptfunktion die strukturelle Aufnahme anderer Komponenten ist. Sie besitzt keine Aktoren für Bewegungs- oder Greiffunktionen (R=0, T=0). Gemäß Regel S1 (Hauptfunktion ist keine Handhabung) wird die Baugruppe als 'Keine der verfügbaren Klassen' klassifiziert. | 该装配体是一个静态机器机架（“Gestellunterbau”，即机架底座），主要功能是从结构上承载其他部件。它没有用于运动或夹持功能的执行器（R=0，T=0）。根据规则 S1（主要功能不是搬运操作），该装配体被归为“不属于任何可用类别”。 |


<a id="bg-0804jw4969"></a>

## 101. 0804JW4969｜E1

| Excel 列 | 字段 | 原始内容 |
|---|---|---|
| B | Nr. | 101 |
| C | SAP Nr | 0804JW4969 |
| S | Teamcenter | AS00058246 |
| T | Datensatz | 70 BG |
| AA | Register (R2) | E1 |

Excel 第 255–256 行，共 2 条 Label；下图对应本节全部记录。

[![0804JW4969（Excel D255–D256）](figures/jonas_review_e2_e1/0804JW4969.png)](figures/jonas_review_e2_e1/0804JW4969.png)

| Excel 行号 | Label（E） | von Mensch vergeben（U） | von LLM vergeben（V） | aus Spalte P/T ergänzt（W） | Label-Nr.（X） |
|---|---|---|---|---|---|
| 255 | Roboter | ja (5/5) | ja (68/83) | nein | Label 1 |
| 256 | Keine der verfügbaren Klassen | nein (0/5) | ja (15/83) | ja | weitere Klasse |

### Excel 第 255 行｜Roboter

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Baugruppe ist ein Gelenkarmroboter mit mindestens zwei rotatorischen Achsen (R&gt;=2) und keinen translatorischen Hauptachsen (T=0). Die Hauptfunktion ist die universelle Handhabung und Positionierung, was gemäß der Kinematik-Entscheidungsmatrix eindeutig zur Klasse 'Roboter' führt. | 该装配体是一台关节臂机器人，至少具有两个旋转轴（R&gt;=2），没有平移主轴（T=0）。其主要功能是通用搬运操作和定位，根据运动学决策矩阵明确对应“机器人”类别。 |


### Excel 第 256 行｜Keine der verfügbaren Klassen

| Begründung 德文原文（F 列） | Begründung 中文翻译 |
|---|---|
| Die Stückliste enthält ausschließlich passive Strukturbauteile: ein Robotergestell (Roboteraufstellgestell/Sockel), zwei Zwischenplatten, eine pneumatische Stütze sowie einen Schnellwechselkopf (SWK-020) mit Kabelstecker und Befestigungsschrauben/Stiften. Es sind KEINE eigenen Antriebsaktoren vorhanden, die eine translatorische oder rotatorische Hauptbewegung der Baugruppe erzeugen (R=0, T=0). Die Baugruppe stellt lediglich das Aufstellgestell bzw. die mechanisch-pneumatische Schnittstelle (Werkzeugwechseladapter, No-Touch-Locking) für einen Roboter bereit, besitzt aber selbst keine funktionale Greifvorrichtung (der SWK ist nur die Wechselkopf-Hälfte, kein Greifer). Damit erfüllt die Einheit keine eigenständige Handhabungs- oder Greiffunktion im Sinne der Kinematikklassen und fällt gemäß Fall A (R=0, T=0, ohne Greiffunktion) in 'Keine der verfügbaren Klassen'. Die Benennung 'Roboter' bezieht sich auf das Gesamtumfeld/die Roboterstation, nicht auf eine Gelenkarmkinematik mit R&gt;=2 innerhalb dieser Baugruppe. | 物料清单仅包含被动结构件：一个机器人机架（机器人安装架／底座）、两块中间板、一个气动支撑件，以及一个带电缆插头和紧固螺钉／销钉的快换头（SWK-020）。其中没有自有的驱动执行器来产生装配体的主要平移或旋转运动（R=0，T=0）。该装配体仅为机器人提供安装机架或机械气动接口（工具快换转接器、No-Touch-Locking，无接触锁紧），自身不具备有效的夹持装置（SWK 只是快换头的一半，并非夹爪）。因此，该单元不具备运动学类别意义上的独立搬运操作或夹持功能，根据情形 A（R=0，T=0，没有夹持功能）归为“不属于任何可用类别”。名称“Roboter”（机器人）指的是整体应用环境／机器人工作站，而非该装配体内部具有 R&gt;=2 的关节臂运动学结构。 |

## 核对结果

- 中文翻译覆盖全部 251 条 Begründung，与德文逐条并列；已核对 R/T 数值与比较符号、位置号、型号、图纸编号及原文中的否定和限定条件。
- 已逐项核对第一张表所有非空单元格，覆盖标题、说明、列名及 251 条记录中的全部原始字段；没有遗漏隐藏列内容。
- 已按 Excel 图片的实际锚定行和 D 列位置建立对应关系，251 行均有图片；同一装配体所有图片哈希相同，101 张导出图片与 Excel 内嵌文件的原始字节一致。
- 已核对目录、装配体编号、SAP／Teamcenter、数据集、E1／E2、Label、理由、标注次数及补充标记的逐行对应；Excel 行号连续为 6–256。
- 这里核对的是“与上传 Excel 的对应及完整性”，不代表对原有分类或模型理由作出正确性判断。
