# Prüfhinweise zu den Begründungen im Review-Template E2/E1

Grundlage: `Review_E2_E1_Template.xlsx` (101 BG, 251 Zeilen). Gelesen wurden nur die sichtbaren Spalten Nr., SAP, Label und Begründung. Abgeglichen wird gegen das Codebook V2 (Abschnitt 3 Zählregeln, Abschnitt 4 Entscheidungsablauf, Abschnitt 6 Grenzfälle).

Die Hinweise betreffen nur die Logik der jeweiligen LLM-Begründung. Sie sind **kein Urteil** darüber, ob das Label passed oder failed ist; das entscheidet das Review anhand der Dokumente. Zeilen ohne Begründung (nur menschlich vergeben, Label-Konfiguration) sind nicht enthalten.

Klassenkürzel: LE, RE, GR, MA, RO, KE, SO (siehe `tools/notiz_klassenkuerzel.md`).

## 1 Begründung widerspricht sich selbst

Die eigene Zählung oder Beschreibung führt nach Codebook zu einer anderen Klasse als der genannten.

| Zeile | Nr. | SAP | Label | Hinweis |
|---|---|---|---|---|
| 190 | 75 | 0804GT5112 | LE | Zählt selbst R=0, T=2 (nach S2 Fall B, also MA/KE), schließt aber auf LE; Orthogonalität wird verwechselt. |
| 227 | 89 | 1800257202 | MA | Stellt selbst R=0, T=0 und „keine Antriebe“ fest, schließt trotzdem auf MA. Nach 6.8 wäre das SO. |
| 180 | 70 | 0804JT7787 | MA | Beschreibt ein statisches Gestell ohne Achsen und nennt es trotzdem Gantry. Nach 6.8 SO. |
| 209 | 82 | 0804KC4801 | KE | Stellt fest: passiv, keine Aktoren, Hauptfunktion keine Handhabung (S1). Wählt dann KE „als Trägerstruktur“; das gibt das Codebook nicht her. |
| 172 | 66 | 0804KU2401 | SO | Nennt einen doppeltwirkenden Pneumatikzylinder, behauptet dann „keine eigenständige Aktorik“; ein ausdrücklicher Schluss auf eine Klasse fehlt. |
| 171 | 66 | 0804KU2401 | KE | R=0, T≥1 ergäbe LE; außerdem wird eine andere BG-Nummer (0804.GN5.690) genannt. |
| 234 | 92 | 0804LL3638 | LE | Listet ein Portalgestell und drei Servoregler, zählt aber nur T=1. Es wird nicht erklärt, welche Achsen die Regler antreiben. |
| 251 | 99 | 0804JR9924 | KE | Zählt R=2, T=0 (nach Tabelle RO) und schließt auf KE; die Achsen sind laut anderen Zeilen manuelle Einstellachsen. |

## 2 R/T-Zählung passt nicht zur Matrix

Die Zählung selbst wird nicht in Frage gestellt, aber der Schritt von R/T zur Klasse folgt nicht der Tabelle in S2.

| Zeile | Nr. | SAP | Label | Hinweis |
|---|---|---|---|---|
| 61 | 20 | 0804KZ9488 | RO | T≥1 und R≥2 ergibt nach Tabelle KE, nicht RO. |
| 44 | 15 | 0804FU6515 | RO | R=1, T=2 ergibt nach Tabelle KE. „Kartesischer Roboter/Portalroboter“ ist keine Codebook-Regel. |
| 200 | 78 | 0804JK3979 | KE | R=0, T=1 ergibt LE; „komplexe Struktur“ ist kein Kriterium. |
| 248 | 98 | 0804LM0799 | KE | R=0, T=1 ergibt LE; „Antrieb + Führung + Steuerung“ macht keine KE. |
| 241 | 95 | 0804MC3545 | KE | R=0, T=1 ergibt LE; „mehrere Subsysteme (Achse + Motor + Struktur)“ ist kein Kriterium. |
| 11 | 3 | 0804KY5559 | KE | Keine R/T-Zählung. KE nur wegen „zwei Funktionsmodulen“ (Greifer + passive Ausgleichseinheit). Greifaktoren zählen nicht, die Ausgleichseinheit ist passiv (vgl. Z. 10). |
| 48 | 16 | 0804KM9359 | KE | KE wegen „Rotation + Greifen“. Greifen zählt nicht (Abschnitt 3), es bleibt R=1, T=0, also RE (vgl. 6.2). |
| 217 | 84 | 0804LS4641 | KE | KE wegen „Rotationsmodul + Greifer“. Gleiches Muster wie Z. 48; außerdem ist die Drehdurchführung (DVR) ein passives Element. |
| 112 | 40 | 0804KU1103 | KE | KE aus „Werkzeugwechsler + Greifer“ ohne R/T-Zählung. Verriegelung und Greifen zählen nicht. |
| 101 | 35 | 0804KV5835 | KE | T=1 plus Greiffunktion wird zu KE gerechnet. Greifen zählt nicht, also LE (6.1). |

## 3 Gantry-Test fehlt oder ist falsch angewendet

Für MA müssen alle drei Kriterien (a) orthogonal, (b) mindestens zwei horizontale Achsen, (c) X-Achse beidseitig geführt erfüllt sein.

| Zeile | Nr. | SAP | Label | Hinweis |
|---|---|---|---|---|
| 50 | 17 | 0804CH8012 | MA | Eine horizontale und eine vertikale Achse, trotzdem „Gantry-Test erfüllt“. Kriterium (b) fehlt, nach 6.6 KE. |
| 27 | 9 | 0804GV7647 | MA | Horizontale Achse mit daran verfahrbarer Vertikalachse als „typische Portalbauweise“. Nach 6.6 KE. |
| 139 | 52 | 0804KZ8712 | MA | Eine horizontale und eine vertikale Spindelachse; (b) nicht erfüllt (6.6). „Gantry axis“ im Festo-Typencode ist nur ein Name. |
| 230 | 90 | 0804BN2123 | MA | Horizontale Achse mit vertikaler Achse auf dem Schlitten; (b) nicht erfüllt (6.6). |
| 16 | 5 | 0804LH5422 | MA | MA allein aus R=0, T≥2. Die Kriterien (a)–(c) werden nicht geprüft. |
| 40 | 14 | 0804CE5532 | MA | MA allein aus R=0, T≥2 („2-Achs-Portal“). (a)–(c) werden nicht geprüft; Z. 39 sieht dieselben Teile als eine vertikale Achse. |
| 70 | 23 | 0804FT6844 | MA | „Entspricht Portalbauweise“ ohne Prüfung von (a)–(c). |
| 76 | 25 | 0804HH8872 | MA | MA aus zwei orthogonalen Achsen, ohne Prüfung von (b) und (c). |
| 191 | 75 | 0804GT5112 | MA | Prüft nur (a) und (c); (b) wird übersprungen. Z. 190 zur selben BG beschreibt eine Horizontal-/Vertikalanordnung. |
| 9 | 2 | 0804FK2694 | KE | Kriterium (c) „nicht eindeutig bestätigt“ wird als NEIN gewertet. Das Codebook verlangt ein NEIN, hier ist eher die Zeichnung zu prüfen. |
| 204 | 80 | 0804LM7661 | KE | Wie Z. 9: (c) „nicht eindeutig bestätigbar, Bilder nicht auswertbar“ wird als NEIN gewertet; zusätzlich wird der Dosierkopf diskutiert, der nicht zählt. |

## 4 Gestell, Halterung oder Profil ohne Aktorik als Achssystem gedeutet

Keine Aktoren, keine Greiffunktion: nach S1 bzw. 6.8 wäre SO naheliegend. Die Achsen werden aus Profilen, Rahmengeometrie oder Bildern abgeleitet.

| Zeile | Nr. | SAP | Label | Hinweis |
|---|---|---|---|---|
| 178 | 69 | 0804KU7061 | MA | Gestell aus Strebenprofilen; „potenzielle“ Freiheitsgrade der Raumstruktur werden als Gantry gewertet. Die BOM enthält laut eigener Aussage keine Antriebe. |
| 208 | 82 | 0804KC4801 | MA | Grundgestell; Profillängen, Leg-Sets und Gussets werden als „Multi-Achs-Führung“ gedeutet. |
| 212 | 83 | 0804LD6387 | MA | Grundgestell; X/Y-Achsen „erkennbar“ aus der 3D-Ansicht, Eckstützen als „beidseitige Führung“. |
| 225 | 88 | 1800257228 | MA | Statischer Rahmen mit R=0, T=0 wird als „Gantry“ definiert. |
| 253 | 100 | 1800257200 | MA | Wie Z. 225. |
| 222 | 87 | AS00215660 | MA | Strebenprofile und „Gelenke“ als Achsen; keine Aktoren. |
| 223 | 87 | AS00215660 | KE | Bedienkasten; zwei „Linearachsen“ aus den CAD-Bildern, keine Aktoren genannt. |
| 232 | 91 | 3843106114 | LE | Einzelnes Strebenprofil (Befestigung für Info-Tafel, vgl. Z. 233) als Lineareinheit; T=1 aus der Profillänge. |
| 78 | 26 | 0804JX8777 | LE | Bedienungstafel; Strebenprofil als „verschiebbare Schiene“, keine Aktoren (vgl. Z. 79). |
| 80 | 27 | 0804LM2565 | LE | Sensorhalterung; „vertikale Linearführung“ ohne Aktor (vgl. Z. 81). |
| 173 | 67 | 0804LH9239 | LE | Bedienpultbefestigung; Strebenprofile als „Linearantrieb“. |
| 174 | 67 | 0804LH9239 | KE | Bedienpultbefestigung; eine Zylinderschraube wird als Hubachse, ein Lagerbock als Schwenkachse gezählt. |
| 193 | 76 | 0804GA4441 | MA | Bedienpultbefestigung; Profile als X/Z-Achsen, die manuelle 0–320°-Drehbarkeit als R. Ergibt nach eigener Zählung R=1, T=2, also nicht MA. |
| 206 | 81 | 0804LW5713 | KE | Haltearm für ein Bedienpanel; R und T aus Bildern ohne Aktor; Hauptfunktion ist keine Handhabung (S1). |
| 93 | 32 | 3842998383 | LE | Passive Rollenbahn (Schwerkraft, vgl. Z. 94); T=1 nur aus der Bezeichnung. 6.8 nennt passive Schienen ausdrücklich. |

## 5 Manuelle Einstellachsen gezählt

Abschnitt 3: manuelle Einstell- und Justageachsen, die im Prozess nicht bewegt werden, zählen nicht.

| Zeile | Nr. | SAP | Label | Hinweis |
|---|---|---|---|---|
| 249 | 99 | 0804JR9924 | RE | „0–320° rotable“ der Gehäusekupplung als R=1; laut Z. 252 manuell justierbar. |
| 250 | 99 | 0804JR9924 | RO | Gehäusekupplung und Winkelstück als Gelenkachsen (R≥2); keine Antriebe. |
| 194 | 76 | 0804GA4441 | KE | Gleiche Gehäusekupplung „0–320° rotable“ als R=1, dazu eine „Hubachse mit Zylinder 9“; laut Z. 195 manuell. |

## 6 Führungen, passive Teile oder Greif-/Endeffektoraktoren als Achse gezählt

Nur Aktoren zählen; Führungen gehören zum Aktor, den sie führen. Aktoren im Greifer zählen nicht.

| Zeile | Nr. | SAP | Label | Hinweis |
|---|---|---|---|---|
| 202 | 79 | 0804AG8297 | KE | Führungsschiene und Führungswagen als eigene horizontale T-Achse; sie führen den Zylinder (vgl. Z. 201). |
| 237 | 93 | 0804EM7937 | KE | Zwei Führungswellen als „rotatorische Aktoren“ (R=1). |
| 189 | 74 | 0804GZ3046 | KE | Drehdurchführung (passive Medienübertragung) als R, Führungssäule und Federn als T. Keine Aktoren genannt. |
| 117 | 42 | 0804MB8153 | KE | Spreiz- und Abstreifzylinder im O-Ring-Montagegreifer als T=2; das sind Aktoren innerhalb des Greifers (vgl. Z. 116). |
| 169 | 65 | 0804EV7706 | KE | Schlitten innerhalb der Endeffektoren werden mitgezählt; ohne sie bliebe RO. |
| 107 | 38 | 0804FE3750 | KE | Festo DMM (Linearzylinder) als Drehaktor; T=1 nur aus Benennung und Führungswellen abgeleitet (vgl. Z. 106). |
| 152 | 58 | 0804KM8175 | RE | Der Servomotor wird als eigene Drehachse gezählt, die Linearachse („ohne Motor“ geliefert) nicht. Wahrscheinlich treibt der Motor die Linearachse an; prüfen. |
| 22 | 7 | 0804AY8008 | KE | R=1 aus einem „Schwenkgreifer“. Prüfen, ob das Schwenken ein eigener Aktor ist oder zur Greifbewegung gehört. |

## 7 Spekulativ oder nur aus Name bzw. Bild abgeleitet

Die Klasse stützt sich auf Benennung, Bildeindruck oder „typischerweise“, nicht auf einen benannten Aktor.

| Zeile | Nr. | SAP | Label | Hinweis |
|---|---|---|---|---|
| 130 | 48 | 0804FZ8322 | LE | Sagt selbst: keine Bilder, keine weiteren Dokumente; T=1 wird aus „Hubeinheit“ angenommen. |
| 150 | 57 | 0804KY7179 | KE | R=1 aus einer „roten Schwenkplatte mit Drehgelenk“ im Bild, kein Aktor; Z. 149 nennt nur einen DSBC-Zylinder. |
| 153 | 58 | 0804KM8175 | KE | Vertikale Achse nur „impliziert durch die Benennung“, Aktor laut eigener Aussage nicht sichtbar. |
| 243 | 96 | 0804JF2622 | KE | R=1 „Schwenken der Kopfplatte“ ohne Aktor; Z. 242 nennt nur einen Elektrozylinder. |
| 57 | 19 | 0804HX0679 | RO | Zwei weitere Drehachsen an den Auslegerenden als „erkennbar“, ohne Aktor; ergibt R=3 und RO. |
| 183 | 71 | 0804LY4947 | KE | R=1 aus Kupplung, Welle und Revolveranschlag, ohne Drehantrieb. |
| 188 | 74 | 0804GZ3046 | RE | RE nur über die Benennung „Rotationseinheit“. |
| 96 | 33 | 0804KV2157 | KE | R=1 „zur Orientierung des Greifers“ ohne Position oder Bauteil. |
| 133 | 49 | 0804KK0664 | KE | Komponenten (Schwenkeinheit, Kurzhubmodul, Portalachse) aus dem „Anwendungsbeispiel“ im PGN-plus-Datenblatt; das ist nicht die BG selbst. |
| 135 | 50 | 0804CW9430 | KE | R=6 „typischerweise“ für den TX60. Ob die Pinole 25/400 eine Prozessachse ist, entscheidet über 6.5; prüfen. |
| 187 | 73 | 3843CE1617 | KE | Eine „Drehachse als beigestelltes Teil“ wird als R=1 gezählt. Prüfen, ob sie zum Umfang der BG gehört. |
| 165 | 64 | 0804EK1683 | RE | Schnellwechselsystem wird als „Kolbenhubkontrolle (Rundschalttisch-ähnlich)“ mit Drehachse beschrieben; in sich unschlüssig. |
| 238 | 94 | 0804KF8538 | RO | RO nur über die Benennung „Roboter“; Z. 239 findet in der BOM nur Robotergestell und Anbauteile. BOM prüfen. |
| 255 | 101 | 0804JW4969 | RO | Wie Z. 238; Z. 256 nennt nur Gestell, Zwischenplatten und Schnellwechselkopf. |

## 8 Widersprüchliche Faktenlage innerhalb einer BG

Die Begründungen zur selben BG beschreiben unterschiedliche Bauteile oder Achszahlen. Das ist kein Fehler einer einzelnen Zeile, aber ein Hinweis, dass hier die Dokumente selbst (BOM, Zeichnung) entscheiden müssen.

| Nr. | SAP | Zeilen | Was sich widerspricht |
|---|---|---|---|
| 9 | 0804GV7647 | 25, 27, 28 | T=1 / T≥2 / T=3 |
| 23 | 0804FT6844 | 68–71 | eine DGSL-Achse / nur Greifer / T=2 / T=3; Z. 68 nennt den Greifer „nicht Teil der BG“ |
| 10 | 0804EB6690 | 29–31 | Kompaktschlitten als Hilfsfunktion (T=0) bzw. als Hubachse (T=1); Z. 30 übergeht Schwenkeinheit und Schlitten ganz |
| 20 | 0804KZ9488 | 60, 62 | nur Schwenkeinheit bzw. zusätzlich zwei Lineareinheiten |
| 29 | 0804LA7293 | 85, 86 | nur Greiferzylinder bzw. LM100 + SRU-plus |
| 84 | 0804LS4641 | 215–217 | Antrieb über Synchronscheibe bzw. kein Antrieb vorhanden |
| 53 | 0804KE7723 | 141, 142 | zwei parallele MKR-Module als X-Achse: Portal bzw. Ausleger. Zwei parallele Module sprechen eher für (c); Zeichnung prüfen |
| 63 | 0804KS8037 | 163, 164 | 2× MKR-065 als beidseitige X-Achse bzw. CKK-110 einseitig |
| 30 | 0804EN7325 | 87, 88 | T=3 bzw. T=2 (Y/Z) |
| 25 | 0804HH8872 | 76, 77 | T=2 bzw. T=3 (MKK-040) |
| 52 | 0804KZ8712 | 138–140 | T=1 bzw. T=2 |
| 61 | 0804LG6553 | 159, 160 | eine einzelne Achse bzw. T≥2 |
| 72 | 0804LZ1241 | 184, 185 | ein Servomotor bzw. zwei (0100, 0200) |
| 83 | 0804LD6387 | 211–214 | ein Zylinder am Gestell / Gantry-Rahmen / T=2 / statisch |
| 62 | 0804FH4760 | 161, 162 | Stäubli RX160 bzw. Werkzeugwechsler MPS32 |
| 64 | 0804EK1683 | 165–167 | Rotationseinheit / FANUC-Roboter / Schnellwechselsystem |

## 9 Allgemein: Regelbegriffe außerhalb des Codebooks

Mehrere Begründungen stammen aus Prompts mit eigenen Regeln („Namens-Veto“, „Prioritätsregel 1/2“, „KEINE TEXTLICHE ERWÄHNUNG = KEINE BEWEGUNG“). Diese Begriffe stehen nicht im Codebook V2. Betroffen sind u. a. die Zeilen 29, 57, 88, 131, 135, 144, 146, 152, 172, 187 und 216. Besonders relevant:

- **Z. 131 (FZ8322, SO):** R=T=0, weil kein Antrieb ausdrücklich genannt ist; daraus SO über Fall A. Das ist eine Prompt-Regel, keine Codebook-Regel.
- **Z. 216 (LS4641, GR):** gleiche Logik; der Antrieb über die Synchronscheibe (Z. 215) wird nicht diskutiert.

## Ohne Auffälligkeit beim ersten Lesen

Die übrigen Begründungen sind in sich schlüssig: Die R/T-Zählung passt zur Tabelle, und bei MA/KE wird der Gantry-Test nachvollziehbar angewendet. Ob die Fakten stimmen, lässt sich nur an BOM und Zeichnung prüfen.
