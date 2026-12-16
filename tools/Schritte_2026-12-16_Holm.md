# Schritte 16.12.2026: Differenzen zwischen allen Konfigurationen, p-Werte und Holm-Korrektur

Ziel: zusätzlich zu LLM − Mensch auch die Differenzen zwischen den LLMs (alle 10 Paare) als BCa-Intervalle,
dazu zweiseitige p-Werte passend zum BCa-Intervall und Holm-Korrektur je Familie.
Es wird **nichts neu gezogen**: das Skript liest nur die vorhandenen Bootstrap_Werte-Dateien.

## Neue Dateien herunterladen (nach `00_Skripte`)
- `scripts/17_pdf_metrics/bootstrap_common.py` (neu: `p_bca`, `holm`; sonst unverändert)
- `scripts/17_pdf_metrics/diff_mensch_llm.py`

## Ausführen (PowerShell, conda env `thesis`, in `00_Skripte`)
```powershell
python diff_mensch_llm.py --dir "..\05_Ergebnisse_R3" --gt-name R3 --scope 185
```
Ausgabe: Konsole + `Differenzen_Mensch_LLM_R3.xlsx` (wird überschrieben) im Ergebnisordner.

## Was in der Ausgabe steht
- Einzelintervalle wie bisher.
- „Differenz LLM − Mensch“: wie bisher, neu mit Spalten `p (BCa)`, `p (Holm)`, `Signifikanz nach Holm`.
- „Differenz LLM − LLM“: neu, 10 Paare × alle / eindeutig / mehrdeutig = 30 Zeilen.
- Holm-Familien: Art des Vergleichs × Teilmenge (LLM − Mensch: je 5 Tests, LLM − LLM: je 10 Tests).
- Je Teilmenge eine Zeile „ohne Korrektur x, nach Holm y von n signifikant“.
- Spalte „Hinweis“ / Pfeil `<-`: „Perzentil anders“ (BCa- und Perzentil-Entscheidung weichen ab) oder
  „Grenzfall p/Intervall“ (p liegt sehr nahe an 0,05; durch die Interpolation der Quantile kann die
  Entscheidung nach p und nach Intervall dann minimal abweichen).

## Kontrolle
- Die Zeilen „Differenz LLM − Mensch“ müssen dieselben Punktschätzer und BCa-Grenzen wie beim letzten Lauf haben
  (7 signifikant ohne Korrektur).
- Bitte Konsolenausgabe (Screenshot) schicken.
