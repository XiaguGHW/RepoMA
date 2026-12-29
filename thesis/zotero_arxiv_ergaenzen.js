// Zotero: Werkzeuge -> Entwickler -> Run JavaScript ("Run as async function" angehakt)
// Traegt bei arXiv-Artikeln ohne Zeitschriftentitel "arXiv" ein. Aendert sonst nichts.
const all = (await Zotero.Items.getAll(Zotero.Libraries.userLibraryID, true, false)).filter(i => i.isRegularItem());
const log = [];
for (const item of all) {
  if (Zotero.ItemTypes.getName(item.itemTypeID) !== "journalArticle") continue;
  if (!item.getField("DOI").toLowerCase().startsWith("10.48550/arxiv")) continue;
  if (item.getField("publicationTitle")) continue;
  item.setField("publicationTitle", "arXiv");
  await item.saveTx();
  log.push(item.getField("title"));
}
return log.length + " x arXiv\n" + log.join("\n");
