# Bosch Assembly Assistant – Benutzerhandbuch

Stand: 1. Januar 2027

## Was das Programm macht

Der Bosch Assembly Assistant klassifiziert Baugruppen (BG) mit Sprachmodellen von Bosch Farm nach festen Klassifikationsregeln. Er läuft nur auf deinem Rechner unter `http://127.0.0.1:8765`; nur Text und Bilder, die an das gewählte Farm-Modell gehen, verlassen ihn.

## Installation und Start

Du brauchst Windows, Python 3.10 oder neuer (Anaconda geht auch), einen Bosch-Farm-Subscription-Key und auf einem Bosch-Rechner den RB Local Proxy Manager.

**Einmalige Einrichtung**

1. `Bosch_Assembly_Assistant.zip` in einen normalen Ordner entpacken, zum Beispiel `Dokumente\Bosch_Assembly_Assistant`. Nicht in Downloads und nicht in einen temporären oder mit OneDrive synchronisierten Ordner entpacken (dort startet das Programm eventuell nicht), und das Programm nicht direkt aus dem ZIP-Fenster starten. Danach sieht der Ordner so aus:

   - `Bosch_Assembly_Assistant.bat`: startet das Programm. Nur diese Datei doppelklicken.
   - Ordner `program`: alle Programmdateien. Nicht umbenennen und neben der .bat-Datei lassen.
2. Die Datei `.env` im Ordner `program` mit VS Code (oder einem anderen Texteditor) öffnen, deinen Key hinter `BOSCH_FARM_SUBSCRIPTION_KEY=` eintragen und speichern. Die Zeile sieht dann so aus:

   ```
   BOSCH_FARM_SUBSCRIPTION_KEY=dein-key
   ```
3. **RB Local Proxy Manager öffnen (Bosch-Rechner), auf Execute klicken und laufen lassen.** Ohne ihn lehnt der Bosch-Proxy das Programm ab (Fehler 407).
4. `Bosch_Assembly_Assistant.bat` doppelklicken. Findet sich kein passendes Python, mit **Y** antworten: das Fenster legt im Ordner `program` eine eigene Python-Umgebung an und installiert die Pakete einmalig.

**Tägliche Nutzung**

1. RB Local Proxy Manager öffnen, auf Execute klicken und laufen lassen; dann `Bosch_Assembly_Assistant.bat` doppelklicken.
2. Das schwarze Befehlsfenster offen lassen (es öffnet sich mit der .bat-Datei und zeigt das Protokoll des Programms): Schließen beendet das Programm. Das Programm beendet sich außerdem selbst etwa 30 Sekunden, nachdem sein letzter Tab geschlossen wurde. Tabs anderer Webseiten zählen nicht, und solange eine Anfrage oder ein Batch-Lauf noch arbeitet, beendet es sich nie.

**Tipps**

- Für ein Desktop-Symbol: Rechtsklick auf `Bosch_Assembly_Assistant.bat` → *Senden an* → *Desktop (Verknüpfung erstellen)*.
- **Wo deine Daten liegen:** Einstellungen, Regeln, Chats und Referenzlabels liegen im Ordner `program\AI_Bot_State`. Wer das Programm weitergibt, löscht dort vorher diesen Ordner, `outputs` und den Key in `.env`.
- **Preise:** Die Kosten unter Token & Kosten beruhen auf den Preisen mit Stand \[Tag\]. Dezember 2026. Zum Aktualisieren:
  1. Im Browser die Docupedia-Seite Pricing - Bosch Model Farm öffnen: \[URL\]
  2. Strg+S drücken und als Dateityp „Webseite, nur HTML“ wählen.
  3. Die gespeicherte .html-Datei in den Ordner `program` legen und die alte Pricing-.html ersetzen. Ab dem nächsten Start verwendet das Programm die neuen Preise.
- **Modellmenü:** Das Menü bringt eine eingebaute Modellliste mit. Liegt eine gespeicherte Model-Endpoint-Reference-Seite im Ordner `program`, werden Modelle, die auf der Seite neu sind, automatisch ins Menü aufgenommen. Die Zeile *Modellliste* unter Token & Kosten zeigt, welche Seite verwendet wird, ihr Datum und wie viele Modelle ergänzt wurden. Zum Aktualisieren:
  1. Im Browser die Docupedia-Seite Model Endpoint Reference öffnen: \[URL\]
  2. Strg+S drücken und als Dateityp „Webseite, nur HTML“ wählen.
  3. Die gespeicherte .html-Datei in den Ordner `program` legen, die alte Model-Endpoint-Reference-.html ersetzen und das Programm neu starten.

## Chat: eine BG klassifizieren

<img src="images/de-01-chat.png" alt="Chatfenster" width="600">

*① Wechsel zwischen Chat und Batch & Auswertung · ② Klassifikationsregeln und Zu klassifizierende Unterlagen (Verwalten) · ③ Ein Modell / Mehrere Modelle, aktuelles Modell, Verbindung testen (nach jedem Start einmal klicken; grüner Punkt = Bosch Farm seit diesem Start erreichbar) · ④ Eingabefeld, Senden und Stoppen · ⑤ Chat exportieren · ⑥ Farbschema und Sprache · ⑦ Scanstatus der Unterlagen → Ansehen: Seiten je Datei, welche gelesen wurden und warum; Alle Seiten lesen liest den Rest eines langen PDFs · ⑧ Token & Kosten → Ansehen: Token und geschätzte Kosten der letzten Anfrage und des ganzen Chats · ⑨ Klassifikation starten (später: Erneut klassifizieren)*

Die Reihenfolge der Schritte 1 und 2 ist egal. Normale Fragen brauchen keine Regeln, eine Klassifikation braucht gesperrte Regeln.

**1. Klassifikationsregeln (einmalig)**

1. Karte *Klassifikationsregeln* → **Verwalten**; das vorgeschlagene *Modell für die Regelanalyse* lassen (①).
2. **Auswählen** klicken und die Regeldatei wählen (PDF, DOCX oder TXT) (②), dann **Klassifikationsregeln vorbereiten** (③) klicken.
3. Die vorbereiteten Regeln prüfen, dann **Klassifikationsregeln bestätigen und sperren** klicken. Sie gelten für spätere Chats, bis du eine andere Datei wählst.

<img src="images/de-02-rules.png" alt="Klassifikationsregeln" width="600">

*① Modell, das die Regeln vorbereitet · ② Regeldatei und Auswählen · ③ Klassifikationsregeln vorbereiten*

**2. Zu klassifizierende Unterlagen**

1. Karte *Zu klassifizierende Unterlagen* → **Verwalten** → **Ordner** (der BG-Ordner) oder **Datei** (eine einzelne Datei).
2. Im Dateibaum die benötigten Dateien anhaken und **Ausgewählte Materialien bestätigen** klicken.
3. Dabei wird noch nichts gesendet: das Bestätigen liest die Dateien nur auf deinem Rechner. Danach schließt sich das Fenster von selbst; der Scanbericht öffnet sich nur, wenn eine Datei nicht gelesen werden konnte.

<img src="images/de-03-materials.png" alt="Zu klassifizierende Unterlagen" width="600">

*① Pfad und die Schaltflächen Ordner / Datei · ② Dateien oder BG-Ordner anhaken · ③ Ausgewählte Materialien bestätigen*

**3. Fragen**

1. Unten das Modell wählen (*Aktuelles Modell*). **Verbindung testen** prüft es.
2. **Klassifikation starten** (⑨) klicken oder eine Frage eingeben und **Senden** klicken (Enter sendet, Umschalt+Enter beginnt eine neue Zeile). Während das Programm arbeitet, wird Senden zum roten **Stoppen**, das die Anfrage abbricht.
3. Die erste Klassifikationsfrage lässt jede Unterlage einmal vom Modell lesen (das dauert am längsten); spätere Fragen nutzen diese Zusammenfassung.

**Mehrere Modelle nebeneinander:** **Mehrere Modelle** klicken. Das aktuelle Modell wird automatisch übernommen; **+ Modell hinzufügen** fügt weitere hinzu, insgesamt bis zu vier, × entfernt eines. Jede Frage geht dann an alle gewählten Modelle, und ihre Antworten stehen nebeneinander.

<img src="images/de-04-several-models.png" alt="Mehrere Modelle" width="600">

*① Mehrere Modelle · ② Gewählte Modelle (× entfernt eines) · ③ + Modell hinzufügen*

**Gut zu wissen**

- Der Chat heißt wie die BG; nach der ersten Klassifikation kommt die Klasse dazu, zum Beispiel *BG\_1001 · Rotationseinheit*.
- Ergebnisse bleiben im Chat, auch wenn du die Seite neu lädst oder das Programm neu startest. Auch eine laufende Anfrage läuft weiter, wenn du die Seite neu lädst. Wählst du einen anderen Ordner, beginnt ein neuer Chat; der alte bleibt in der Liste links.
- Ein Ergebnis mit dem Hinweis *Nach alten Regeln* entstand vor einer Regeländerung: **Erneut klassifizieren** klicken.
- Die Schaltfläche oben rechts an einer Antwort kopiert sie.

## Batch & Auswertung

### 1. Batch-Klassifikation: viele BG anhand einer Excel-Liste klassifizieren, in einem oder mehreren Läufen

1. **Excel-Vorlage herunterladen** (①) klicken und je BG eine Zeile ausfüllen; die zwei grauen Beispielzeilen löschen. Das zweite Blatt der Vorlage erklärt jede Spalte; die Spalte Ground Truth dient nur als Referenzlabel und wird nie an das Modell gesendet.
2. Unter **Liste der zu klassifizierenden Baugruppen (Excel)** (②) die ausgefüllte Vorlage wählen, dann **Verwendeter Dateityp** (③), das **Modell** (④) und die **Regeldatei** (⑤) wählen. Nach der Wahl liest das gewählte Modell die Regeldatei und ermittelt ihre Klassen (ein Kreisel zeigt das an). Danach öffnet sich ein Fenster mit Regeln und Klassen: prüfen, bei Bedarf ändern und **Sperren und verwenden** klicken. **Ansehen / bearbeiten** (⑧) öffnet das Fenster erneut.
3. Für einen ersten Test **Max. Zeilen** auf 5 setzen, die übrigen Zahlen auf den Standardwerten lassen und **Starten** (⑦) klicken. Ohne gesperrte Klassen startet der Lauf nicht. Fehlt etwas, zeigt eine Liste alle Probleme auf einmal, und die Felder werden rot. Fortschritt und Protokoll erscheinen darunter, der Fortschritt auch in der oberen Leiste, während du im Chat arbeitest; eine BG ohne Antwort wird automatisch erneut gesendet (Standard 2 Runden); **Stoppen** beendet den Lauf nach den laufenden Anfragen. Ohne anderen Ausgabeordner landen die Ergebnisdateien in `outputs` im Programmordner.

Ein Klick auf ⓘ neben einem Feldnamen zeigt eine kurze Erklärung.

<img src="images/de-05-batch-form.png" alt="Formular der Batch-Klassifikation" width="600">

*① Excel-Vorlage herunterladen · ② Liste der zu klassifizierenden Baugruppen (Excel) · ③ Verwendeter Dateityp: nur diese Dateiart jedes BG-Ordners wird gesendet; das Programm wandelt keine Dateien um. Bei Nur Text erscheint das Feld Textordner: ausgefüllt wird je BG die .txt mit ihrer SAP-Nummer verwendet, leer die .txt-Dateien im jeweiligen BG-Ordner · ④ Modell · ⑤ Regeldatei: ein Prompt (.txt) oder ein Codebook · ⑥ Läufe (je eine Ergebnisdatei) · ⑦ Starten · ⑧ Ansehen / bearbeiten: Regeln und Klassen prüfen, ändern und sperren; unter der Regeldatei steht, wie viele Klassen es gibt und ob sie gesperrt sind. Bringt die Regeldatei ihr eigenes Antwortformat mit (wie P3), wird sie unverändert gesendet und die Klassen dienen nur zur Prüfung der Antworten*

**Regelvorschau und Sperren**

Nach der Wahl der Regeldatei öffnet sich das Fenster *Regelvorschau und Sperren* (**Ansehen / bearbeiten** neben der Regeldatei öffnet es erneut). Es zeigt alles, was das Modell mit jeder BG-Anfrage erhält:

- **Regeltext**: genau der Text, den das Modell erhält; er lässt sich bearbeiten. Die automatische Nummerierung von Word wird ausgeschrieben; PDF-Seiten beginnen mit `--- Seite N ---`.
- **Bilder**: Text in Bildern liest die mitgelieferte OCR und fügt ihn markiert an der Stelle des Bildes ein. Für ein Bild ohne Text, etwa ein Ablaufdiagramm, **Bild vom Modell beschreiben lassen** klicken: das oben gewählte Modell schreibt es als Textregeln; bitte prüfen.
- **Als neue Version speichern**: Änderungen, OCR-Text und Bildbeschreibungen werden erst gesendet, wenn der Text als Version gespeichert ist. Versionen liegen in `program\AI_Bot_State\rule_versions`; die Originaldatei wird nie geändert.
- **Sperren und verwenden**: sperrt die Klassen und schließt das Fenster. Um gesperrte Klassen zu ändern, das Fenster erneut öffnen und in das graue Klassenfeld klicken. Mit ungespeicherten Änderungen geht das nicht.
- Wird die Originaldatei nach dem Sperren geändert, hält **Starten** an und liest die Datei neu: erneut prüfen und sperren.
- Neben jeder Ergebnisdatei liegt eine `.rules.json`, die den verwendeten Regeltext nennt.

<img src="images/de-06-rule-window.png" alt="Regelvorschau und Sperren" width="600">

*Regelvorschau und Sperren: links, was das Modell erhält, rechts die Klassen, die Prüfung der Umwandlung und die Bilder*

**Ergebnisdateien**

Nach dem Lauf steht jede Ergebnisdatei mit ihrem Zustand in der Liste:

- *✓ vollständig* — jede Zeile hat eine Antwort.
- *⚠ n von m Zeilen ohne Antwort* — **Fehlende Zeilen nachholen** klicken: nur diese Zeilen werden erneut gesendet und in dieselbe Datei geschrieben.
- *⚠ n ohne Eingabedateien oder zu groß* — Nachholen hilft nicht; die unter der Datei genannten BG-Ordner prüfen.

**Ergebnis öffnen** neben einer Datei öffnet sie in Excel.

**Diese Dateien auswerten** öffnet die Auswertung mit diesen Dateien. Nach einem Neustart ist die Liste leer: **Frühere Ergebnisdatei nachholen** aufklappen, die Datei wählen, prüfen, dass Liste, Regeldatei und Modell wie in jenem Lauf sind, und **Starten** klicken.

<img src="images/de-07-batch-results.png" alt="Ergebnisdateien nach einem gestoppten Lauf" width="600">

*① Hinweis: Zeilen ohne Antwort · ② Fehlende Zeilen nachholen · ③ Diese Dateien auswerten · ④ Frühere Ergebnisdatei nachholen · ⑤ Ergebnis öffnen*

### 2. Referenzlabels: richtige Klassen (Ground Truth) festlegen, bearbeiten und speichern

Jedes Speichern ergibt eine neue Version; eine gespeicherte Version ändert sich nie, so nennt jede Auswertung genau die Labels, die sie verwendet hat. Deine ursprüngliche Excel-Datei wird nie verändert.

**1. Importieren**

- **Aus der Klassifikationsliste:** Enthält die in *Batch-Klassifikation* gewählte Excel ausgefüllte Ground-Truth-Zellen, zeigt der Tab *Referenzlabels* direkt unter der Überschrift *Die Liste … enthält Referenzlabels*. **Als Referenzlabels importieren** klicken.
- **Aus einer anderen Datei:** *Referenzlabels importieren (Ground Truth)* → **Datei wählen** (Excel oder .md) → optional einen Versionsnamen (leer = aus dem Dateinamen, lange Namen werden gekürzt) → **Importieren**.

Die Excel braucht die Spalten SAP-Nummer (oder Teamcenter) und Ground Truth; *Weitere zulässige Ground Truth* ist optional. Die Spaltennamen müssen genau so lauten, weil das Programm die Spalten über ihre Namen findet.

<img src="images/de-08-labels-import.png" alt="Referenzlabels importieren" width="600">

*① Import aus der Klassifikationsliste · ② Import aus einer Datei: Pfad, Datei wählen, Name, Importieren*

**2. Prüfen und bearbeiten**

*Verwendete Version* wählt die Version, die in der Tabelle darunter steht. Die Zeile darunter zählt die BG: ausgewertet, mehrdeutig, nicht ausgewertet, ohne Label.

In der Tabelle *Bearbeiten*:

- **Referenzlabel** — die richtige Klasse (Auswahlliste).
- **Weitere zulässige Labels** — eine Klasse anklicken, um sie zusätzlich als richtig zuzulassen (blau = zulässig). Eine BG mit mehr als einer zulässigen Klasse gilt als *mehrdeutig*.
- **Nicht auswerten** — eine angehakte Zeile fehlt in der Genauigkeit und in allen Statistiken, zum Beispiel eine BG, mit der die Regeln entwickelt wurden.
- Suche und Filter (*Alle*, *Mehrdeutig*, *Geändert (ungespeichert)*, *Nicht ausgewertet*, *Ohne Label*) helfen bei langen Listen.

**3. Als neue Version speichern**

Änderungen werden immer als neue Version gespeichert: das Namensfeld schlägt schon einen Namen vor (R1 → `R1_v2`, dann `R1_v3`); bei Bedarf ändern, eine Notiz für das Änderungsprotokoll schreiben und **Als neue Version speichern** klicken. Die ursprüngliche Version bleibt unverändert. **Änderungen verwerfen** verwirft die ungespeicherten Änderungen.

<img src="images/de-09-labels-edit.png" alt="Referenzlabels bearbeiten" width="600">

*① Verwendete Version · ② Referenzlabel · ③ Weitere zulässige Labels · ④ Nicht auswerten · ⑤ Name der neuen Version und Als neue Version speichern*

**Als Markdown speichern** / **Als Excel speichern** exportieren die verwendete Version mit ihrem Änderungsprotokoll; **Löschen** entfernt eine Version (zweimal klicken zum Bestätigen).

### 3. Auswertung: Ergebnisse mit den Referenzlabels vergleichen – Genauigkeit, Konfidenzintervalle, Konfusionsmatrix

Sie rechnet genau wie die Thesis-Auswertung.

**1. Auswählen, was ausgewertet wird**

1. **Referenzlabels** — die Version, mit der verglichen wird. Daneben stehen die Datei, aus der sie stammt, und die Zahl ihrer Änderungen. Gibt es noch keine, führt eine Schaltfläche zum Import.
2. **Ergebnisdateien oder Ordner** — **Ordner hinzufügen…** (alle .xlsx darin werden gelesen) oder **Dateien hinzufügen…** (mit Strg oder Umschalt mehrere auf einmal wählen); ein Pfad lässt sich auch in das Feld einfügen und mit Enter hinzufügen. × entfernt einen Eintrag. In *Batch-Klassifikation* füllt **Diese Dateien auswerten** die Liste mit genau den Ergebnisdateien dieses Laufs. Direkt über den Reiter Auswertung oder nach einem Neustart ist die Liste leer: die Dateien selbst hinzufügen. Achtung: Ordner hinzufügen… liest alle .xlsx im Ordner, auch ältere Ergebnisse; um nur diesen Lauf auszuwerten, Diese Dateien auswerten verwenden oder nur die Dateien dieses Laufs hinzufügen.
3. **Dateien prüfen** (optional) zeigt, welche Gruppen und Datensätze das Programm gefunden hat.

**2. Optionen** (die Standardwerte passen meistens)

| Option | Bedeutung |
| --- | --- |
| Abkürzungen | Klassenkürzel in der Abbildung: EN (MAS RU RO GR LU CU NC) oder DE (LE RE GR MA RO KE SO); der Text der Abbildung folgt dieser Sprache |
| Matrix | Zahlen in der Konfusionsmatrix: *Mittel je Lauf*, *Summe über Läufe*, *beide* oder *keine* |
| Statistik | *automatisch*: Genauigkeit je Lauf, dann Mittel über die Läufe (wie in der Thesis); *je BG*, wenn Datensätze unterschiedlich viele Läufe haben |
| Konfidenzintervall je Datensatz ziehen | Nur wichtig, wenn die Ergebnisse verschiedene BG-Mengen abdecken (zum Beispiel 115 und 70); ⓘ erklärt es |
| Läufe gruppieren nach | Läufe mit gleichem Modell, gleicher Regeldatei und gleichem Eingabemodus werden zusammen ausgewertet; *Ordner* anhaken, um auch nach Ordnern zu trennen |

Ein **Datensatz** ist eine Menge von Ergebnisdateien mit denselben BG. Ergebnisse mehrerer Datensätze ergeben eine Zeile *alle Datensätze* und dazu eine Zeile je Datensatz.

<img src="images/de-10-evaluation-form.png" alt="Formular der Auswertung" width="600">

*① Referenzlabels und ihre Quelldatei · ② Ergebnisdateien oder Ordner: Pfad einfügen, Ordner hinzufügen, Dateien hinzufügen · ③ Abkürzungen, Matrix, Statistik, Ziehen je Datensatz · ④ Auswerten*

**3. Ergebnisse lesen**

**Auswerten** klicken.

- **Übersicht** — eine Zeile je Gruppe: Zahl der Läufe, Genauigkeit für *Alle*, *Eindeutig* und *Mehrdeutig*, jeweils mit Standardabweichung über die Läufe (SD), 95%-Konfidenzintervall (KI) und Zahl der BG (n); dazu Macro-Precision, -Recall und -F1.
- **Konfusionsmatrix** — Zeilen = Referenzlabel, Spalten = vorhergesagte Klasse; blau = richtig, orange = falsch. **SVG herunterladen** / **PNG herunterladen** speichern die Abbildung.
- **Läufe**, **Stabilität** (BG, deren Vorhersage zwischen den Läufen wechselt) und **Prüfungen** (nicht erkannte Labels, Duplikate, leere Vorhersagen) lassen sich darunter aufklappen.
- **Dateien** — die Excel mit allen Zahlen, die Abbildung und die Bootstrap-Werte, gespeichert im Datenordner des Programms.

<img src="images/de-11-evaluation-result.png" alt="Ergebnis der Auswertung" width="600">

*① Übersicht mit Genauigkeit und 95%-KI · ② Konfusionsmatrix (als SVG oder PNG herunterladen) · ③ Läufe, Stabilität und Prüfungen (zum Aufklappen)*

**So entsteht das 95%-Konfidenzintervall:** Das Programm zieht zufällig und mit Zurücklegen dieselbe Zahl an BG (jede BG mit den Ergebnissen aller ihrer Läufe) und berechnet die Genauigkeit neu; das wiederholt es 2000-mal (Seed 42) und nimmt das BCa-Intervall dieser 2000 Werte. Ist *Konfidenzintervall je Datensatz ziehen* angehakt, wird in jedem Datensatz einzeln gezogen (jeder behält seine Zahl an BG), und die gezogenen BG werden dann für eine gemeinsame Genauigkeit zusammengelegt.

Eine leere Vorhersage fehlt in ihrem Lauf; sie zuerst nachholen (*Fehlende Zeilen nachholen*). Eine nicht erkannte Vorhersage zählt als falsch.

## Fehlerbehebung

| Problem | Lösung |
| --- | --- |
| *Verbindung testen* scheitert mit 407 (Proxy-Authentifizierung erforderlich) | RB Local Proxy Manager öffnen, Execute klicken und das Programm neu starten. In einem Netz ohne Proxy `WORKBENCH_PROXY=direct` in `.env` eintragen |
| *Verbindung testen* scheitert mit 502, 504 oder Zeitüberschreitung | VPN bzw. Firmennetz prüfen; später erneut versuchen |
| *Verbindung testen* scheitert weiterhin, obwohl der RB Local Proxy Manager läuft | In `.env` das `#` und das Leerzeichen vor `WORKBENCH_PROXY=http://127.0.0.1:3128` löschen (fehlt die Zeile, sie ohne `#` ergänzen), speichern und das Programm neu starten |
| Fehlermeldung zum fehlenden Farm-Key | Prüfen, ob `.env` im Ordner `program` liegt und `BOSCH_FARM_SUBSCRIPTION_KEY=…` enthält |
| Die Browserseite zeigt nichts oder verbindet nicht | Das schwarze Befehlsfenster wurde geschlossen: `Bosch_Assembly_Assistant.bat` erneut doppelklicken |
| Eine Ergebnisdatei lässt sich nicht nachholen oder lesen | Sie zuerst in Excel schließen; Excel sperrt geöffnete Dateien |
| *n Zeilen ohne Antwort* nach einem Lauf | **Fehlende Zeilen nachholen** klicken. Bei Zeilen *ohne Eingabedateien* den BG-Ordner ansehen |
| Das Fenster *Speichern unter* erscheint nicht | Es liegt eventuell hinter dem Browser: die Taskleiste prüfen |
| Meldung, dass die Version schon existiert | Einen anderen Versionsnamen wählen |
| Die Auswertung meldet leere Vorhersagen | Zuerst die Ergebnisdatei nachholen; leere Vorhersagen fehlen in ihrem Lauf |
| Text in der falschen Sprache | Sprache oben rechts wählen (GUI); bleibt der Text falsch, die Stelle melden |
| Das gewünschte Modell fehlt im Menü | Zuerst das Modellmenü aktualisieren (siehe Tipps). Fehlt es dann noch, unten im Modellmenü „Andere: Modell-ID eingeben…“ wählen und die ID von der Model-Endpoint-Reference-Seite eingeben: Endpoint #2 → Model ID; #1 → Deployment Name; #6 → Model ID, und wenn die Spalte „model“ abweicht, `vllm:ID=model`; #3 → `vertex-openai:google/…` (selten nötig). Die Endpoints #4 und #5 werden nicht verwendet. |

Das Protokoll des Programms liegt in `program\AI_Bot_State\logs`, das Batch-Protokoll im Ausgabeordner unter `logs` (Standard: `program\outputs\logs`). Bei einem Problem bitte einen Screenshot und den roten Meldungstext mitschicken.
