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

## Gruppe 3 – offen (Reasoning fehlt noch)
0804CM8667, 0804MB8153, 0804FE3750, 0804JL5526, 0804JR9924, 0804EU0861.
