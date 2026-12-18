# Fehlerursachen der 19 neuen Fehler-BG unter R3 (ohne alte Kategorie) – Stand 18.12.2026

Quelle: 05_Ergebnisse_R3\Fehler_Ursachen_R3.xlsx (BG_Liste, Reasoning). Alte Kategorien: thesis/fehler_ursachen_alt.csv.

## Gruppe 1 – nur sporadisch (Vorschlag: keine Einzelursache, „sporadisch“, vgl. 5.5)
0804CH8012, 0804CW9430, 0804GR4842, 0804KU2401 (Flash 1/10); 0804JU4254 (Flash 2/10);
0804JF2622, 0804KA8953, 0804KC4801, 0804LL3638 (nur ein Einzellauf Bild/Text falsch).

## Gruppe 2 – systematisch
| BG | R3 | Vorhersage | Beobachtung im Reasoning | Vorschlag |
|---|---|---|---|---|
| 0804358312 | Keine der verfügbaren Klassen | Lineareinheit (Flash 9/10, Pro 3/10, Flash-Bild) | Eine translatorische Achse bewegt einen Sensor; Modelle werten das als lineare Positionierung (R=0, T=1), Sensor als Endeffektor. Achszählung an sich stimmig, aber Hauptfunktion (kein Handhaben?) nicht erkannt | offen: Hauptfunktion falsch beurteilt → „Other“ oder neue Kategorie? (Begründung von R3 klären) |
| 0804LR0554 | Kombinierte Einheit | Lineareinheit (DeepSeek, GPT, Haiku 10/10; Flash 6/10; alle Einzelläufe) | Name „Hubeinheit“, Zeichnung „linear unit“; zweiter Servomotor mit Dreheinrichtung/Drehdurchführung wird als Hilfsfunktion abgetan (R=0) | Actuator miscounting (Drehachse übersehen), Name verstärkt |
| 0804MB2849 | Kombinierte Einheit | Lineareinheit (DeepSeek, GPT, Haiku 10/10; Flash 1/10; Einzelläufe) | Elektrozylinder (Hub) als Hauptachse; pneumatischer Minischlitten (kurzer Hub) als Neben-/Klemmfunktion ignoriert oder (Haiku) als synchron in derselben Richtung gezählt; Greifer mit horizontaler Verstellung bzw. Vakuumsauger nach Grenzfall 6.1 als Endeffektor | Actuator miscounting (zweite Achse bzw. Greiffunktion nicht gezählt) – welche R3 meint, klären |
| TC:AS00215660 | Keine der verfügbaren Klassen | Kombinierte Einheit (Haiku 9/10, Haiku Bild) | „Bedienungskasten mit Trägersystem“: Strebenprofil-Gestell und Gelenke als zwei orthogonale Linearachsen gedeutet (T=2), Gantry-Test verneint → KE | Actuator miscounting (passive Gestell-/Gelenkteile als Achsen gezählt), gleiches Muster wie 0804GA4441, 0804LW5713, 0804FT0436 |

## Gruppe 3 – ausgewertet 18.12.
| BG | R3 | Vorhersage | Beobachtung im Reasoning | Vorschlag |
|---|---|---|---|---|
| 0804CM8667 | mehrdeutig (RE / KE) | Lineareinheit (Flash 4/10) | Name „Rotationseinheit“, Stückliste mit Hubeinheit und Kompaktzylindern → T=1; Drehachse nach „Prioritätsregel 2“ nicht gezählt, weil kein Antrieb ausdrücklich genannt | Actuator miscounting (Drehachse nicht gezählt) |
| 0804EU0861 | mehrdeutig (Roboter / KE) | Keine der verfügbaren Klassen (nur GPT Text, 1×) | Stückliste enthält nur Konsole/Schweißteil für den Roboter und Schrauben → statische Adapterbaugruppe | Incomplete or inconsistent documentation |
| 0804FE3750 | Lineareinheit | Kombinierte Einheit (Pro 4/10, Opus Bild) | Pneumatikzylinder für Hub; gelagerte Welle (Schrägkugel-/Axiallager, Ausgleichskupplung) als Drehachse gedeutet → Hub-Schwenk-Einheit (Grenzfall 6.3) | Actuator miscounting (passive Lagerung als Achse) |
| 0804JL5526 | Lineareinheit | Keine der verfügbaren Klassen (Haiku 10/10, Haiku Bild, GPT 2/10) | Benennung „Sensor“/PowerMeter → Namens-Veto (Prioritätsregel 1) bzw. Hauptfunktion Messen; Kompaktschlitten gesehen, aber nicht maßgeblich | Name veto misapplied → „Other“ (wie 0804FZ8322) |
| 0804JR9924 | Keine der verfügbaren Klassen | Kombinierte Einheit (Haiku 9/10), Roboter (Flash 2/10, Flash Bild), Rotationseinheit (Flash) | Bedienpultbefestigung mit drehbarer Gehäusekupplung/Winkelstück (0–320°) als Dreh-/Gelenkachsen gezählt | Actuator miscounting (passive Teile), wie GA4441, FT0436, AS00215660 |
| 0804MB8153 | Greifer | Kombinierte Einheit (Flash 4/10) | O-Ring-Montagegreifer: Spreizbacken und Abstreifer mit je einem Zylinder als zwei Hauptachsen (T=2) gezählt | Actuator miscounting (Greifer-interne Bewegungen als Achsen) |

## Achtung: mögliche Inkonsistenz in R3
0804358312 (R3: Keine der verfügbaren Klassen) und 0804JL5526 (R3: Lineareinheit) sind beide ein Sensor auf einer Lineareinheit/einem Schlitten. Die Modelle machen bei beiden den jeweils anderen Fehler. → Unterschied klären (oder eine der beiden als mehrdeutig führen).

## Zwischenstand Kategorien (77 Fehler-BG)
Actuator miscounting 29 + 7 = 36; Information overload 12; Gantry test misapplied 10; Incomplete or inconsistent documentation 5 + 1 = 6; Other 2 + 1 = 3; sporadisch 9; offen 1 (0804358312).
