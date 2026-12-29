// Zotero: Werkzeuge -> Entwickler -> JavaScript ausfuehren ("Als asynchrone Funktion ausfuehren" angehakt)
// Ergaenzt fehlende Angaben bei vorhandenen Eintraegen. Fuellt NUR leere Felder, ueberschreibt nichts, loescht keine Eintraege.
// [Nachname des 1. Autors, Titelanfang, {Feld: Wert}]
const DATA = [
  ["Karhunen", "Supporting design reuse", {proceedingsTitle: "Proceedings of NordDesign 2024", place: "Reykjavik, Iceland"}],
  ["Plank", "The “Problem” of Human Label", {proceedingsTitle: "Proceedings of the 2022 Conference on Empirical Methods in Natural Language Processing", place: "Abu Dhabi, United Arab Emirates"}],
  ["Shankar", "Evaluating Machine Accuracy", {proceedingsTitle: "Proceedings of the 37th International Conference on Machine Learning"}],
  ["Berg-Kirkpatrick", "An Empirical Investigation", {proceedingsTitle: "Proceedings of the 2012 Joint Conference on Empirical Methods in Natural Language Processing and Computational Natural Language Learning"}],
  ["Koehn", "Statistical Significance Tests", {proceedingsTitle: "Proceedings of the 2004 Conference on Empirical Methods in Natural Language Processing"}],
  ["Fastabend", "Accuracy, Ambiguity and Agreement", {proceedingsTitle: "International Conference on Engineering Design (ICED 2027)"}],
  ["Sclar", "Quantifying Language Models", {proceedingsTitle: "International Conference on Learning Representations (ICLR 2024)"}],
  ["Liu", "Error Notebook-Guided", {proceedingsTitle: "International Conference on Learning Representations (ICLR 2026)"}],
  ["Pahl", "Grundlagen technischer Systeme", {place: "Berlin, Heidelberg"}],
  ["Krippendorff", "Content Analysis", {place: "Thousand Oaks, CA"}],
  ["Efron", "An Introduction to the Bootstrap", {place: "New York"}],
  ["Hall", "The Bootstrap and Edgeworth", {place: "New York"}],
  ["Thulin", "Modern Statistics with R", {place: "Boca Raton"}],
  ["Hesse", "Grundlagen der Handhabungstechnik", {place: "München"}]
];
const norm = t => t.toLowerCase().replace(/[^a-z0-9äöüß]+/g, " ").trim();
const all = (await Zotero.Items.getAll(Zotero.Libraries.userLibraryID, true, false)).filter(i => i.isRegularItem());
const log = [];
for (const [name, start, fields] of DATA) {
  const hits = all.filter(i => norm(i.getField("title")).startsWith(norm(start)) && (i.getCreators()[0] || {}).lastName === name);
  if (!hits.length) { log.push("NICHT GEFUNDEN: " + name); continue; }
  for (const item of hits) {
    const done = [];
    for (const [f, v] of Object.entries(fields)) {
      if (!Zotero.ItemFields.isValidForType(Zotero.ItemFields.getID(f), item.itemTypeID)) { done.push(f + ": passt nicht zum Eintragstyp"); continue; }
      if (item.getField(f)) { done.push(f + ": schon vorhanden (" + item.getField(f) + ")"); continue; }
      item.setField(f, v); done.push(f + " = " + v);
    }
    await item.saveTx();
    log.push(name + " -> " + done.join("; "));
  }
}
// fehlerhafte Zeile "publisher: [object Object]" im Feld Extra entfernen
let n = 0;
for (const item of all) {
  const e = item.getField("extra");
  if (e.includes("[object Object]")) {
    item.setField("extra", e.split("\n").filter(l => !l.includes("[object Object]")).join("\n"));
    await item.saveTx(); n++;
  }
}
log.push("Extra bereinigt: " + n);
return log.join("\n");
