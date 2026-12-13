# Überarbeitung MA v0.1 → v0.2 – Stand

Datei: `MA_Duanni_Wang_v0.2.docx` (basiert auf Jonas' Kommentarversion `MA_D_v0.1_Fa.docx`).
Arbeitsweise: kleine Änderungen im Überarbeitungsmodus, Antwort unter Jonas' Kommentar (Autor „Duanni Wang“), Kommentare nicht auflösen – das entscheidet Duanni.
Kommentar-Nummern wie in `thesis/Kommentare_Jonas_MA_v0.1.md`. Jonas' Abkürzungen: G Grammatik, R Rechtschreibung, A Ausdruck, F Format, P Präzision, S Struktur, D Darstellung, L Logik, I Inhalt, Q Quelle.

## Runde 1 (12.12., per Skript, im Überarbeitungsmodus)
- 6 retrieved → documented
- 13 „mainly distinguished“
- 15, 17 als Vorgabe des Codebooks formuliert
- 16 Einschätzung liegt beim Klassifizierenden (Bewegungsablauf, Aktoren, Gantry-Kriterien)
- 18 „not covered by any of the class definitions“
- 21 Bildunterschrift „Codebook classification decision flowchart“
- 22 Satz am Ende der Decision Logic: Regeln → eine Klasse; Referenz erlaubt mehrere Labels (Section 4.4) – **Abschnittsverweis prüfen**
- 23 Fragen/Beispiele vor dem Klassifizieren ergänzt
- 25/27 α inkl. M (0.751) und Vergleich gestrichen
- 29 „and for the classification performance“
- 32 Temperatur: 0 für alle Modelle, die den Parameter unterstützen; GPT-5.5 nur Standard-Temperatur; Antwort enthält Daten + Begründung
- 37 „suggests two likely causes“

## Runde 2 (13.12., von Duanni selbst in Word)
### 12 (Kontext „exactly one class“) – 4.2.1 Classes, erster Absatz jetzt:
> Following the concept of main function introduced in Section 2.1, the classification scheme comprises seven classes defined by the dominant main function, that is, the purpose for which the assembly exists in the process: six classes for handling functions and one for assemblies that fall outside them (Figure 4.1, Table 4.2). Apart from the gripper, the handling classes are mainly distinguished by the number of rotary (R) and translational (T) actuators that realize the motion sequence. To compose the dataset, each assembly was initially assigned to one class (N in Figure 4.1); the reference labels were established later in the review.

Antwort an Jonas: „Gemeint war die initiale Einteilung beim Zusammenstellen des Datensatzes (N in Abb. 4.1). Die Referenzlabels entstanden erst im Review. Satz entsprechend umformuliert.“

(In v0.3 korrekt übernommen.)

### Offen aus Runde 1/2
- 19 (R = Rechtschreibung): „None of the Available Classes“ → „None of the available classes“ (11 Stellen); evtl. alle Klassennamen wie im ICED-Paper („Combined unit“) – mit Jonas klären
- 1 FN/FP: kommen im Text nicht vor → nichts ändern

## Runde 3 (13.12., per Skript → `MA_Duanni_Wang_v0.3.docx`)
Basis: v0.2 aus Runde 1 + Duannis Absatz 4.2.1 nachgebildet (ohne Tippfehler).
- 12: Absatz 4.2.1 wie oben; Antwort ergänzt: Codebook = eine Klasse + optionale Zweitwahl; LLM = Hauptklasse + optional Alternativklassen (kaum genutzt); Referenz erst im Review
- 16: an Codebook angepasst: „Unless the classifier can recognize the motion sequence unambiguously from the image“ (Codebook nennt nur den Bewegungsablauf)
- 22: „The codebook requires one class per assembly, with an optional second choice if the assignment is ambiguous; where the documentation supports several classes, the reference allows several labels (Section 4.5.1).“
- 32: bleibt (Klasse + verwendete Daten + Begründung, von Duanni bestätigt)
- Kap. 5 Ausgabeformat (Vorexperiment L1–L4): „required“ statt „requested“, „and an assessment of ambiguity“, Schlusssatz: Alternativklassen optional, kaum genutzt, nicht ausgewertet. (Finales Format = L1: Pflicht nur Hauptklasse; L2–L4 erzwangen Alternativen/Mehrdeutigkeit.)
- 19: Klassennamen wie im ICED-Paper (nur erstes Wort groß): Linear unit, Rotary unit, Combined unit, Multi-axis system, None of the available classes – 74 Buchstaben im Überarbeitungsmodus. Bilder (Abb. 4.1) nicht geändert. ICED-Paper nennt Klasse 7 „None of the classes“ – mit Jonas klären.
- Codebook (Anhang A, deutsch, Version 2) liegt nur in der MA-Datei, nicht im Repo (Repo öffentlich).

## Duannis Stil für Antworten an Jonas (13.12.)
- kurz, Einstieg „korrigiert: …“ (statt „Umgesetzt: …“), z. B. „korrigiert: mainly distinguished“
- keine Zusatzsätze wie „Satz entsprechend umformuliert“, keine Abbildungsverweise in der Antwort, wenn nicht nötig
- Antwort zu 12 (final, von Duanni): „Gemeint war die initiale Einteilung beim Zusammenstellen des Datensatzes. Laut Codebook vergeben die Teilnehmenden eine Klasse, bei Mehrdeutigkeit optional eine Zweitwahl; das LLM gibt eine Hauptklasse aus, optional Alternativklassen bei Mehrdeutigkeit (kaum genutzt). Die Referenzlabels entstanden erst im Review.“
- Duanni bearbeitet v0.3 lokal weiter → vor der nächsten Skript-Runde ihre aktuelle Datei hochladen lassen

## Nächste Schritte
1. Kapitel 4 Struktur: Klassen/Codebook vor Datensatz (9, 10), Datensatz als ein Ganzes (3), Systemvorstellung (7), Gantry-Test konkret (14); Entwurf 4.2 (`thesis/Entwurf_4.2_Codebook_Decision_Logic.md`) einarbeiten
2. Kapitel 5: alle Zahlen auf R3 / 185 BG / 10 Läufe / BCa; gelb markierte Stellen (13 Stück, u. a. E1 117/E2 47/M 35 → R3, Bootstrap-Beschreibung, 10.6 pp, paired bootstrap test, 2.5–6.8 %, Holm)
3. Fehleranalyse mit Belegquellen (51), Methodik nach ICED-Paper
4. Diskussionspunkte für Jonas: 8, 41, 42, 48, 52, 56
