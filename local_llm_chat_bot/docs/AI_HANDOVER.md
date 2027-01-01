# Bosch Assembly Assistant — complete handover for an AI assistant

State: 1 January 2027, `main` after PR #128.
Audience: an AI coding assistant with access to the repository `XiaguGHW/RepoMA` that continues this
work for the owner of the repository (in this document: **the user**). Read it completely before the
first change. It complements, and partly repeats, `HANDOVER.md` (short developer overview),
`README.md` (configuration reference), `README_Bosch_Assembly_Assistant.md` (end-user guide),
`docs/batch_classification_spec.md` (batch and evaluation decisions), `docs/test_checklist.md` (what the user
has tested on the company PC) and `TESTING.md` (test history).
Where they disagree, the code and this document (newer) win; fix the older file in the same PR.

Contents

1. Context and purpose
2. Working agreement with the user (mandatory)
3. Repository map
4. Runtime environment on the company PC
5. Architecture
6. Feature catalogue: what, why, decided by whom
7. Bosch Model Farm: endpoints, model table, proxy
8. HTTP API
9. State on disk
10. Languages (i18n)
11. Frontend
12. Invariants that protect the thesis results
13. Edge cases and lessons learned
14. Tests and CI
15. Release: package and verify
16. Environment switches
17. History (PRs #1–#128)
18. Open work, unverified items, ideas
19. How to work with this user
20. Glossary

---

## 1. Context and purpose

### 1.1 The thesis

The user writes a master's thesis (University of Stuttgart, institute IKTD, in a research
collaboration with Bosch Manufacturing Solutions, BMG) on **LLM-based classification of mechanical
assemblies (Baugruppen, BG)** into functional classes. There is a supervisor at the
university and one at Bosch. The thesis is written in English. Classes and data are German.

- A **Codebook** (rule document, developed with the university supervisor) defines the classes. The thesis classes are
  seven: Lineareinheit, Rotationseinheit, Greifer, Multi-Achs-System (Gantry), Roboter,
  Kombinierte Einheit (= Umsetzeinheit), Keine der verfügbaren Klassen.
- A BG may have one accepted class (unambiguous) or a set of accepted classes (ambiguous).
- Ground-truth versions: **R1** (after the workshops), **R2**, **R3** ("Referenz final", after a
  review of LLM errors by the supervisor and colleagues). Accuracy is computed per version.
- Data set: 129 BGs (115 + 14 prompt-engineering BGs) for main experiments, 70 supplementary BGs.
  Input material from Teamcenter and Bosch DFC, given to the model as PDF, images or text,
  roughly information-equivalent.
- Experiments: mainly Gemini Pro, Gemini Flash, GPT and DeepSeek (no Claude), each 10 runs
  (stability), main metric **Allowed-Label-Set Accuracy** (prediction ∈ accepted set) with
  bootstrap confidence intervals (BCa).

### 1.2 Role of this program

**The thesis numbers do not come from this program.** They come from the user's research scripts
in `scripts/` (three batch classification scripts — PDF only, images only, text only — sharing one
connector, and the evaluation scripts, e.g. `scripts/17_pdf_metrics/evaluate_r1.py` +
`bootstrap_common.py`). The program is presented in the thesis as a **prototype / tool**
("Prototype Implementation: Bosch Assembly Assistant"). Therefore:

- The chat's prompts and behaviour may change freely.
- The **batch classification** was rebuilt from the scripts but may now differ from them: since
  2026-12-22 the user wants it as good as possible for colleagues, not identical to the thesis. The
  differences are listed at the end of `docs/batch_classification_spec.md`; add new ones there.
- The **evaluation** must still reproduce the thesis numbers (section 12, parity tests).
- `scripts/`, the thesis abbreviations and the class order are never changed.

The supervisor allows AI help for programming and wants it described in the thesis and mentioned
in the presentation. The repository history openly shows it (commits by "Claude", co-author lines);
do not remove or hide these traces.

### 1.3 Users

- The user (Chinese native speaker; works in German and English).
- Colleagues at Bosch: mostly German, some English. They are engineers, not programmers. They
  start the program by double-clicking `Bosch_Assembly_Assistant.bat` on a Windows company PC.
- The supervisor sees results, figures and the thesis.

After December 2026 assume that the user can no longer test on the company PC or reach the Bosch
intranet; ask who can test. The package goes first to the supervisor, then to colleagues.

### 1.4 Hard constraints

- **Company data never leaves the company PC** except as model requests to the Bosch Model Farm.
  The user cannot upload company files to the assistant; they describe or photograph things.
  Screenshots/photos of the screen are the usual way to report problems.
- Everything runs locally: FastAPI on `127.0.0.1` only, the page in the browser.
- Program data stays in the program folder (`AI_Bot_State/`), not in AppData (user's wish).
- No admin rights on the company PC; Python comes from Anaconda/conda or a `.venv`.
- Network: Bosch proxy needs Windows authentication; Python goes through Px (section 7.4).

---

## 2. Working agreement with the user (mandatory)

These rules were stated by the user and apply to every session.

1. **Answer in Chinese**, short; the user often reads on a phone. Lead with the result. Plain
   language, no unexplained jargon. Do not narrate tool steps.
2. **Do not send repository files in the chat.** Change them in the repository and push.
3. **Every program change: its own branch and its own PR.** Merge **only after the user replies
   "确认" / "确定" / "可以"** to that PR. "确认" given before a PR existed does not cover it (an
   automatic safety check also refuses such merges). Small follow-up fixes the user asks for while a
   PR is open may go into that open PR; say so.
4. **After every merge that changes the program:** dispatch the workflow
   `package_local_llm_chat_bot.yml`, wait for it, pull `main`, unpack `Bosch_Assembly_Assistant.zip`
   and compare **every file** with `PACKAGE_MANIFEST.txt` and `main` (only the `.bat` may differ in
   CRLF). Report the file count. Script in section 15.
5. **Temporary troubleshooting commands** (things the user runs on the company PC to diagnose)
   go straight into `local_llm_chat_bot/docs/temp_checks.md` **on `main`, no branch, no PR**.
6. Never show the `.env` subscription key; mask proxy passwords in anything you write.
7. Deleting branches through the API is not allowed (403) — leave merged branches.
   The repository is private since 31 December 2026 (it was public before). Still: no keys, no company data, no saved Docupedia pages and no names of
   people in files, commits or pull requests.
8. Before building larger UI changes: explain the plan in a few lines, wait for "可以/开始".
   After building: send screenshots (rendered with Playwright against a fake server, section 14.5),
   then wait for "确认".
9. When the user asks "怎么做/思路/先不要实施": answer with a plan only, no code.
10. Be honest about what is untested on the real Farm / company PC; list what the user should try.
11. Naming in the UI is decided by the user; propose wording in all three languages (zh/en/de)
    in a small table and let the user pick. The user dislikes vague or internal terms (e.g. "BG"
    is not understood by everyone; "Scanstatus" alone was unclear).
12. Wording: "Baugruppe" only in German (English "assembly", Chinese "装配体"; "BG" stays as the
    abbreviation). German texts say **du**, never Sie. Tests check both.
13. Both GitHub checks ("tests") must be green before every merge. Give the user the PR link and ask
    for "确认".
14. Real users do not follow the intended order. Any order of materials, rules, questions and reloads
    must work, and nothing may be lost.
15. Documentation-only changes need a PR and "确认" too, but no new package.

---

## 3. Repository map

```
RepoMA/
  local_llm_chat_bot/          the program (this document is in its docs/)
  Bosch_Assembly_Assistant.zip release package, rebuilt by the package workflow (do not edit)
  scripts/                     the user's research scripts (thesis numbers) — do not change
  thesis/, presentation(s)/, workshop/, planning/, messages/, docs/, tools/   thesis material
  .github/workflows/
    tests_bosch_assembly_assistant.yml   CI on every PR (not for docs/ alone)
    package_local_llm_chat_bot.yml       manual dispatch: tests, build zip, commit to main
```

`local_llm_chat_bot/`:

| Path | Purpose |
|---|---|
| `chat_workbench.py` (~4150 lines) | FastAPI app, routes, orchestration of rules → materials → pre-read → dossier → answer, multi-model turns, instance/presence endpoints, `main()` |
| `code_chat_agent.py` | `ProjectState` (session on disk, history, usage aggregate incl. per-model table), `PricingCatalog`, `SYSTEM` prompt, `prompt_for()` |
| `llm_connector_with_prompt_caching.py` | Farm connector for the chat (Gemini, Claude on Vertex, OpenAI-compatible), streaming, schemas, usage, proxy helpers (`farm_proxy`, `requests_proxies`, `httpx_client`, `local_proxy`, `switch_to_local_proxy`, `local_proxy_hint`) |
| `farm_models.py` + `farm_models.json` | Model table: endpoint, URL id, request name, menu group; `resolve()`, `menu()` |
| `workbench_structured.py` | The one model-call layer: `CallTask`, `Attempt`, `call_model_text`, `structured_call`, `StructuredCallError` |
| `workbench_model_calls.py` | `accounted_model_call` (usage ledger, stop, size limit, key redaction) |
| `workbench_schemas.py` | JSON schema of answers (`answer_schema`), `WORKBENCH_STRUCTURED_OUTPUT` |
| `workbench_classification.py` | Evidence manifest, `validate_classification`, repair prompt, **citation label canonicalisation** |
| `workbench_rules.py` | Rule text as numbered passages, rule profile, failure reasons |
| `workbench_materials.py` | Material tree, document kinds, reading plan for long files |
| `local_document_library.py` | Text extraction (PDF, DOCX, XLSX, TXT, images), chunks, lexical retrieval |
| `request_runtime.py` | Time limits, cancellation, answer-only JSON preview |
| `workbench_tasks.py` | `MODEL_SLOT`: one model task at a time, stoppable by id |
| `workbench_session.py` | `Session` type of `chat_workbench.ACTIVE` |
| `workbench_state_files.py` | Format versions and migrations of state JSON |
| `workbench_startup.py` | Bootstrap before imports, CLI options, `.env` handling (`FarmEnvironment`), port checks, `running_workbench` |
| `workbench_logging.py` | Console + `AI_Bot_State/logs/assistant.log` |
| `workbench_messages.py`, `workbench_i18n.py`, `workbench_i18n.json` | UI messages zh/en/de |
| `workbench_models.py` | Pydantic request bodies (`ChatRequest` has `models: list[str]` for multi-model) |
| `workbench_frontend.py`, `static/workbench.html/.css/.js` | Main page (chat) |
| `static/evaluation.html` | Batch & evaluation page (own JS and own zh/en/de table inside the file) |
| `evaluation_page.py` | Router for `/evaluation`, GT versions, evaluation runs, batch jobs, rule-file endpoints |
| `evaluation.py` | Evaluation engine (port of evaluate_r1 + bootstrap_common), class schemes, Excel/SVG |
| `batch_classification.py`, `batch_requests.py` | Batch classification (from the three thesis scripts, improved since) |
| `pdf_compress.py` | Makes too large PDFs smaller for the batch, in its own process |
| `rule_documents.py` | Rule file → the text the batch sends (Word numbering, PDF pages, OCR of pictures), rule versions |
| `excel_template.py` | Excel template for the list to classify, with the ground-truth column |
| `lexical_search.py` | BM25 ranking for the chat, German–English glossary, part numbers |
| `vector_search.py` | Optional second search with embedding vectors from the Farm (off by default) |
| `model_page.py` | Reads a saved "Model Endpoint Reference" page into the model menus |
| `rule_files.py` | Rule files in any format, class detection, answer-format block |
| `page_presence.py` | Program closes itself after its pages are closed |
| `price_page.py`, `model_pricing.json` | Prices (saved Docupedia pricing page or bundled file) |
| `release_safety.py` | Redaction, usage normalisation, safe errors |
| `Bosch_Assembly_Assistant.bat`, `launcher_messages.txt` | Windows launcher (ASCII, CRLF) and its zh/en/de messages (UTF-8) |
| `PACKAGE_MANIFEST.txt` | Exactly the files of the zip's `program/` folder, sorted |
| `package/Bosch_Assembly_Assistant.bat` | Start file on the zip's top level; only calls `program\Bosch_Assembly_Assistant.bat` |
| `pyproject.toml` | ruff + mypy config; **new modules must be added to `[tool.mypy] files`** |
| `requirements.txt` / `requirements-dev.txt` | Runtime (fastapi, uvicorn, pydantic, python-dotenv, requests, httpx, openai, PyMuPDF, python-docx, openpyxl, Pillow, numpy, …) / dev (pandas, playwright, ruff, mypy, …) |
| `tests/` | ~70 test modules + `browser_release.py` (Playwright) + `fixture_support.py` (mock Farm) |
| `tools/request_log_compare.py` | Prove refactors send identical requests |
| `tools/eval_retrieval.py` + `retrieval_questions.json` | 60 questions to compare search changes (`--vectors` needs the Farm) |
| `tools/fetch_tesseract.py` | Used by the package workflow: portable Tesseract 5.5.3 (deu, eng) into `ocr/` |
| `docs/` | This file, `batch_classification_spec.md`, `SETUP_NEW_PC.md` (repo only), `temp_checks.md`, `test_checklist.md`, `proxy_407_commands.md` |
| `ui_terminology.json`, `ui_copy_inventory.json`, `I18N_MIGRATION.md`, `ui_preview.html` | Historical i18n work material; not used at runtime |

---

## 4. Runtime environment on the company PC

### 4.1 Start

The user/colleague unpacks the zip anywhere (often a OneDrive or `Documents\Python_Projects` path,
may contain spaces, umlauts, Chinese). Since #128 the top level holds only a start file, everything else is
in `program/` (the repository itself stays flat). They put their own `.env` and the saved Pricing / Model
Endpoint Reference pages into `program/` and double-click the start file. `AI_Bot_State` and `outputs` also
lie in `program/`. Setup for a new PC: `docs/SETUP_NEW_PC.md` (de/en/zh; kept out of the zip on purpose until the
user releases it).

`.env` (never committed, never shown):

```
BOSCH_FARM_SUBSCRIPTION_KEY=...
# BOSCH_FARM_BASE_URL=https://aoai-farm.bosch-temp.com/api   (default)
# WORKBENCH_PROXY=http://127.0.0.1:3128   or   WORKBENCH_PROXY=direct
```

### 4.2 Launcher `Bosch_Assembly_Assistant.bat`

ASCII only, CRLF line endings (tests check both), no `EnableDelayedExpansion` (paths with "!").
Steps:

1. Language for messages: GUI language from `AI_Bot_State/workbench_settings.json`, else Windows UI
   language; texts from `launcher_messages.txt` (keys `de.x=`, `en.x=`, `zh.x=`, UTF-8, `chcp 65001`).
2. Px check (TCP 127.0.0.1:3128 via PowerShell). Missing → choice R(etry) / C (open without Px: models are not reachable, but old
   chats, reference labels and evaluation work) / Q(uit).
   Skipped when `.env` has `WORKBENCH_PROXY=` (its value becomes `PIP_PROXY`).
3. Find Python that imports `fastapi, uvicorn, fitz`: `WORKBENCH_PYTHON` → remembered path
   (`AI_Bot_State/python_path.txt`) → `.venv` here/above → `where python` → conda envs from
   `%USERPROFILE%\.conda\environments.txt` → usual Anaconda/Miniconda roots → `py -3`.
   Conda DLL folders are put on PATH (works without `conda activate`; `.venv` made from conda reads
   `pyvenv.cfg` home).
4. Nothing found → offer to create `.venv` and `pip install -r requirements.txt` (through Px).
5. Run `python chat_workbench.py %*`; on failure pause so the message stays visible.

### 4.3 One program per port; closing by closing the page

Default port 8765 (`--port`). `main()` → `take_over_or_reuse(port)`:

- Same program already running (any folder state "running", same folder, or an older version
  without `/api/instance`) → open its page in the browser and exit. The page's hello cancels a
  pending auto-exit.
- Running program is **closing** → wait until the port is free (≤ 20 s), then start.
- Running program from **another folder** (older copy) and idle → `POST /api/instance/exit` with
  header `X-Workbench-Launcher: 1` → wait for port → start.
- Port used by something else → `startup.port_busy` message.

`page_presence.py`: every top-level page (workbench, or `/evaluation` opened alone) sends
`/api/page/hello` every 30 s and on visibility; `sendBeacon('/api/page/bye')` on `pagehide`.
Watchdog (2 s ticks): no page left → wait `GRACE_SECONDS` = 30 (reload, second tab, double click) →
`server.should_exit = True`. Never while busy (`MODEL_WORK_IN_PROGRESS` or batch thread alive); after
the work ends, grace again. Pages that stop saying hello time out after 180 s (browser crash).
Tick gaps > 30 s (computer slept) refresh all pages. Nothing happens before the first page
connected (so `--no-browser` and scripts are safe). `WORKBENCH_AUTO_EXIT=0` disables it;
`WORKBENCH_EXIT_GRACE` shortens the grace (tests). `beforeunload` asks before closing a page while
chat/batch work runs.

Note for users of versions before #71: an old running copy cannot be asked to exit; they must close
its console window once.

### 4.4 Logs

Console window shows live log lines; file `AI_Bot_State/logs/assistant.log`. `WORKBENCH_LOG_LEVEL`.
Keys are redacted. The model test logs streaming/structured/token details (the page only says
"available").

---

## 5. Architecture

### 5.1 Process

One Python process: uvicorn server (object kept in `UVICORN_SERVER["server"]`), FastAPI `app`,
global session `ACTIVE` (type `Session`), global `LOCK` for state changes only, `MODEL_SLOT` for
model work (one task at a time; routes marked `alongside_model_work` stay available), batch jobs in a
background thread (`evaluation_page.BATCH`), codebook jobs (`CODEBOOK_JOB`), the page-presence
watchdog thread.

### 5.2 One chat turn (`POST /api/chat/stream`, SSE)

1. Page sends `{question, request_id, require_classification, focus_source_id, models}`.
2. `chat_stream` reserves `MODEL_SLOT`, starts a worker thread, streams events:
   `start`, `progress` (phase/percent/message), `notice`, `answer_delta` (live preview of the
   answer text), `model_status` (multi-model), `result`, `error`, `end`.
3. Worker → `call_model` (single model) or `call_multi` (when `models` non-empty):
   - `resolve_turn_scope` (BG context, focus file), `gather_turn_evidence` (local retrieval +
     visuals), `prepare_turn_material` (pre-read summaries per file, cached; BG dossier when > 1
     file), `classification_mode` (button = required; otherwise detected), `prompt_for(...)`,
     `answer_schema(...)`.
   - `model_text` → `call_model_text` with attempt ladder (`ANSWER_OUTPUT_TOKENS`, then
     `ANSWER_RETRY_OUTPUT_TOKENS` + "shorter").
   - `validated_model_action` → parse `{answer, classification}`; `validate_classification`
     (exact class name, rule ids, Codebook pages, **evidence labels**, see 6.6); one repair request
     at most; otherwise error, nothing committed.
   - `commit_answer`: add turns to the session, last BG analysis, usage.
4. Page renders result (`showChatResult` or `showMultiResult`), sources, usage, status.

The client can poll `/api/chat/running` and `/api/chat/task/{id}` and cancel with `/api/chat/cancel`. The answer does not
need a reader: a reload or another chat does not stop it (6.13).

### 5.3 Rule preparation (Codebook)

Since #114 as in the batch: the program reads the **original text** (`rule_documents.convert`, with OCR of pictures),
the model only lists the classes (`rule_files.detect_classes`, one short request). A picture without readable
text (flow chart) is described by the model once; one that cannot be read is named on the page, the rest is still
usable. `workbench_rules.rule_passages` numbers the text without changing it: `S3-2` = page 3, passage 2 (PDF),
`A12` (Word/TXT); at most 150 passages, because the IDs are allowed values in the answer schema. Since #116
`class_owners` finds the section of each class (a line that opens with the class name, also after "Klasse 2:" or a
number, up to the next class or chapter heading): one passage up to about 1000 characters, longer ones cut at line
ends, every part with `"class": name` (shown under the ID, sent to the model). When in doubt no label: class lists,
table rows, sentences like "6.1 Greifer als Endeffektor", and after 3000 characters. A heading without a number after
the last class is not recognised, so up to 3000 characters after it can carry that class. The profile keeps
its old shape (`classes`, `global_rules` = the passages, `rules_text: "original"`), so checks, citations, editing
and older locked profiles work unchanged. Before #114 the model rewrote every page and merged the notes (3+ long
requests, minutes, cut by Px with GPT-5.5); the user asked for the batch way after seeing 6 s there.
User edits (`/api/codebook/edit`) and **locks** (`/api/codebook/lock`). Locked profile = class names, passage IDs,
pages; enums in the answer schema.

### 5.4 Batch & evaluation

Separate page `/evaluation` embedded in the main window (section 6.12). Batch: `run_batch` in a
thread; evaluation: synchronous request that writes result files.

---

## 6. Feature catalogue: what, why, decided by whom

Each item: behaviour, user's decision/reason, where in code, tests.

### 6.1 Two modes in one window (PR #67, #70)

Top bar: mode switch **Chat | Batch & evaluation** (zh 对话 | 批量与评估; de Chat | Batch & Auswertung).
The batch page is an `<iframe id="batchframe">` loaded on first use with
`/evaluation?embedded=1&lang=..&model=..`; embedded pages hide their own brand/lang/back link
(`html.embedded`). Switching only shows/hides (no reload; chat and running batch survive). Mode is
remembered (`localStorage workbench.mode`, `#batch`). Language and theme changes are sent with
`postMessage` (same origin only). The batch model follows the chat model until the user changes it
on the batch page (`batch_model_own`). Old names ("Single BG chat") were rejected as unclear.

### 6.2 Chat and the "Start classification" button

- Default chat = explanation/follow-up questions about the selected materials.
- Fixed-rule classification only via one **"开始分类 / Klassifizierung starten"** button near the input
  once a BG is selected (user decision 2026-10-30; no duplicate button).
- Suggested questions above the input only **fill** the input (PR #68); they never send.
- Answers are concise: conclusion in 1–2 sentences; classification card shows class, reasons
  (1–3 facts with evidence labels), deciding uncertainty, what to check; details collapsed
  (PR #44, #46). The user found long answers unreadable.

### 6.3 Single model / several models (PR #68, #70)

Composer tools row: **Ein Modell | Mehrere Modelle** switch. Multi: chips (2–4 models, "+ add" grouped
select), single-model select and custom row hidden via `#composertools.mm-on` CSS (never by
toggling the elements' classes: `loadModelStatus` rewrites the test button's class).

- "Start classification" and "Send" follow the mode. Backend `call_multi`: same scope, evidence,
  pre-read, dossier and prompt as a normal turn; each model answers with the normal validation
  (one repair, shortened retry), `MULTI_PARALLEL` = 3 at a time; `model_status` events.
- Display: classification → table (model | class | confidence | time) + agreement line
  ("n/total models: label", "models disagree"); every answer in tabs (two models on ≥ 1280 px side
  by side); each panel starts with a meta line (model · seconds · tokens in/out · cost) — the user
  wanted cost only there, not in the table; non-classification questions → no table.
- Failed model: error + "Retry this model" (a one-model multi run). Successful: "Continue with this
  model" → switches to single mode with that model.
- Stored as **one turn**: history text lists every model's answer (labelled, ≤ 1500 chars each);
  transcript keeps the structured result in `multi`; `/api/history` returns it; reload renders the
  same block.
- "Test connection" in multi mode tests every chosen model, dot on each chip (green/red, reason on
  hover), summary "x of y models reachable".
- The user rejected showing "costs ×n" hints. The old compare drawer button is gone; `/api/compare`
  and `call_comparison` still exist (tests use them) — candidates for removal.

### 6.4 Model choice and connection test

Model select grouped by maker from `/api/models` (`farm_models.json`), "Andere: Modell-ID eingeben …"
for custom ids, incl. syntax `<endpoint>:<id>=<request name>`. "Test connection"
(`/api/model-test`) sends a tiny request; success shows only "Model available: id"; details go to the
log (PR #62). Old ids are migrated (`MODEL_ID_MIGRATIONS`).

### 6.5 Right-hand panels (PR #64, #70)

1. **Documents to classify** (zh 待分类的资料; de Zu klassifizierende Unterlagen) — material selection.
2. **Document scan status** (zh 资料扫描情况; de Scanstatus der Unterlagen) — report: "Document scan
   report" / 资料扫描报告 / Scanbericht der Unterlagen.
3. **Tokens & cost** (zh Token 与费用; de Token & Kosten) — per-round box ("shown after a request" until
   a round exists; never the misleading "gateway returned no usage") and the session table per model:
   a simple estimate per model with five columns (#87); cache tokens cost the input price when the price
   page has no cache price; requests without token counts are named and not counted. BMF Usage is the
   official number.

### 6.6 Classification validation and citation labels (PR #61)

The model must cite evidence by the labels the program supplies (e.g. `BOM.png — image`,
`Liste.xlsx — sheet …, rows 1-40`). Models retype them (other dash, brackets, file name only,
", row 5", different case/spaces). `canonicalize_citation_labels` replaces a citation by the supplied
label when it names exactly one (normalisation, file-name alias, label prefix + location);
ambiguous/unknown stay and are rejected; the rejection lists wrong and allowed labels so the repair
round can copy them. Trigger: a colleague's screenshot-only BG failed every time.

### 6.7 Materials, pre-read, dossier

Pre-read groups run in parallel (`WORKBENCH_PREREAD_PARALLEL`=3, results applied in order, PR #41);
cached per file (`material_cache`), dossier cached (`bg_dossier_cache`). After a turn the material
card is one line; only files needing attention are listed (PR #46). A new chat starts with an empty
material panel (PR #42). Users asked how the model "remembers" many files: answer = per-file
summaries + dossier + retrieved excerpts in every request.

### 6.8 Structured output and streaming (PR #30–#32, #44, #45)

Both on by default (`=0` to switch off). Fallback once per model per run when refused. Thesis
results were produced without them (irrelevant now, see 1.2).

### 6.9 Themes (PR #57)

Light (default since #79), dark, system (`localStorage workbench.theme`), Bosch palette, 4 px colour bar. All colours are
CSS variables with a dark and light value at the top of `workbench.css` (evaluation page: own block).
White text on accent buttons stays literal `#fff`.

### 6.10 Batch classification (PR #51, #52, #55, #56, #65, #69)

Started as a port of the three thesis scripts (changes since: 6.15): PDF / image / text input (own builder
`batch_requests.py`, no streaming, no schema), same Sheet1 columns, reduction stages for oversized
requests, resume. Details: `docs/batch_classification_spec.md`. Decisions:

- All rows by default (future data sets have no prompt-engineering BGs).
- Missing `Predicted_Label` → automatic re-runs, at most 2 rounds (`retry_rounds`, page field
  "Max. Nachläufe (fehlende Antwort)"); rows still missing → sheet `Missing_Labels` with folder paths
  and a list on the page.
- N runs per model, one result file each ("Läufe (je eine Ergebnisdatei)").
- **Rule file** (was "prompt file"; zh 规则文件, de Regeldatei): `.txt .md .docx .pdf`
  (`rule_files.py`). A file containing `class_label` (thesis P1–P4) is sent unchanged (parity).
  Otherwise: "Find classes in the rules" asks the model once per file content (cache
  `AI_Bot_State/rule_classes/<sha>.json`), each name must occur in the text (else warning), the user
  edits the class list, the program appends the JSON answer format with these classes; start is
  refused without classes (page and server). Size hint in tokens, warning above 60k.
- Model field: grouped select like the chat + "other" (PR #69).

### 6.11 Ground truth and evaluation (PR #53, #54, #66)

- GT versions = JSON in `AI_Bot_State/evaluation/ground_truth/` (rows, issues, log, optional
  `scheme`). Import from R1.md or Excel; editor with change log; export md/xlsx.
- Evaluation = port of `evaluate_r1` + `bootstrap_common` (strata = BGs in the same batches, draws
  `default_rng(42)`, statistic per run or per BG, BCa + percentile CI, macro P/R/F1, confusion
  matrices in the supervisor's format: unambiguous / ambiguous blocks, normalised per assembly,
  mean of runs; colours dark blue / light blue / orange / light orange). Excel + SVG (PNG in the
  browser).
- **Class schemes** (PR #66): thesis classes (synonyms, DE/EN orders, the user's own abbreviations
  DE `LE RE GR MA RO KE SO`, EN `MAS RU RO GR LU CU NC`) or the GT file's own classes (detected on
  import when not all labels are thesis classes). Panel "Classes and abbreviations": auto
  abbreviations (all names ≤ 12 chars → names kept; else initials / first two letters, unique),
  editable for other classes, duplicates/empty refused; matrix labels abbreviations (legend) or
  full names (slanted headers, no legend); classes can be added (e.g. from the batch class list).
  For other classes the figure language follows the class names (German hints) and the DE/EN
  select is hidden; the thesis classes keep the select. Thesis SVG output is byte-identical to
  before (checked).

### 6.12 Proxy handling (PR #40, #50, #60)

See 7.4. Background: colleague PCs with PAC never get 407, so the program now uses Px from the
start when it listens.

### 6.13 Chat behaviour since #102

- An answer no longer depends on the page (#120). A reload, a closed tab or another chat only ends the reading
  (`watch_reader`, `unread`); the worker finishes and saves the answer in the chat it was asked in. Only Stop cancels.
  `GET /api/chat/running` gives question, chat and progress; the page follows it (`followAnswer` in `workbench.js`).
  While an answer is written, `/api/session/open` is allowed (not new, setup, materials, rules, model). The chat of the
  answer then keeps its **one** `ProjectState` (`running_answer()["data"]["state"]`): never load it a second time.
- Each browser tab remembers its chat (`sessionStorage`, `workbench.chat`) and opens it again after a reload, whatever
  another tab or browser did. A deleted chat: the last used one, with a message (`Setup.remembered`).
- New locked rules (#120): opening an old chat changes nothing in it. `rules_updated` in the status shows a hint above the
  question field; the line "rules updated" and the connection come with the next question (`begin_question`). The same rules
  locked again (same file and draft) are no change; the profile version alone does not count.
- New materials never remove the conversation (#117, `analyze_target`). Another folder or file than the one the
  chat is about: a new chat opens and the old one stays complete in the list. Other files of the same folder, or
  the first materials after general questions: the chat goes on below a line (`divider.materials_changed`). The same
  files confirmed again: nothing changes. No dialog, by the user's decision. Before, the turns were moved to
  `archives/` of the chat folder, and the warning was missing when only the classify button had been used.
- Only the conversation scrolls; top bar, chat header, side bars and question field stay in view (#102).
- Any order works (#103): rules locked after the materials are connected to them (`rules_changed()`,
  `reconnect_rules()`); `start_new_part()` in `code_chat_agent.py` keeps earlier turns visible above a
  divider but no longer sends them. The question field is never locked; what is missing is said beside it,
  with a button (`blockedByWork`, `contextGuard`, `syncComposer` in `workbench.js`).
- Reload during other work (reading files): `attachToEndingWork`. `rememberPending` and `restorePending` bring back a
  question that got no answer, for example because the program ended. Every chat keeps its draft. Enter during IME input does not send;
  Shift+Enter starts a new line.
- Without locked rules, ordinary questions work and pictures reach the model (up to 10 files, #85).
- Chat titles (#104): BG name, after a classification "BG · class"; twins get a time or number; a name typed
  by the user stays (`sidebar_named`). Results made before a rule change are marked.
- Answers render headings, lists, tables and bold; copy button. Confirming materials closes the window; the
  scan report opens only when a file could not be read.
- The dot of "Test connection" is green only after a test since this program start (#86).

### 6.14 Search in the materials (#92, #98, #108)

- `LocalDocumentLibrary.search`: BM25 over excerpts. Optional switch "Search method: BM25 / BM25 + vectors"
  in the materials panel; the default is BM25. The two rankings are merged by reciprocal rank fusion
  (k = 60), exact part numbers first. Any vector failure → BM25 plus a notice.
- Vectors: `gemini-embedding-2` (text and pictures), else `gemini-embedding-001` (text only); 768
  dimensions; `AI_Bot_State/vectors/`, named by content hash, `LABEL_VERSION` and model. Pictures are image
  files, PDF pages with little text and title blocks of drawings. Up to 6 excerpts in total → no vectors.
- Excerpts (at most 3500 characters, 900 per file): PDF by page; Word paragraphs, then tables; Excel in groups
  of 80 rows; CSV by rows (comma, semicolon or tab; Windows letters). Tables are cut between rows, long text
  between sentences. `chunk["lead"]` holds the column names or the end of the excerpt before.
  `lexical_search.excerpt()` joins it for search, vectors and answers; pre-reading and rule preparation use
  `text` alone, so nothing is read twice.
- Change the cutting → raise `LABEL_VERSION`, so files are cut again.
- Without locked rules: the 6 best places and up to 4 neighbours. With rules: the 6 best and at least one per
  file, at most 12.
- The user wants to hide the switch and make vectors the default **only after** good results in their test.

### 6.15 Batch since #73

- **Rule window** (#90, #100, `/api/batch/rules/…`): opens after choosing a rule file. It shows the exact text
  that is sent (editable), OCR text and model descriptions of pictures, and the classes. "Save as new version"
  writes to `AI_Bot_State/rule_versions`; the original is never changed. "Lock and use"; Start needs locked
  classes. Each result file gets `<result>.rules.json`.
- Result list with a state per file, "Re-run missing rows", "Open result", "Evaluate these files" (exactly this
  run's files; the list is not remembered, #91).
- Start checks everything at once (`/api/batch/check`, red fields). Progress also shows in the top bar of the chat.
- Too large requests: compress first, then leave out pages (#96, #97). A result file open in Excel does not
  stop the run (#94).
- Temperature: Claude up to 4.6 takes 0, newer ones take none (field greyed out, column says "model default").
- One Excel template for list and ground truth (#75). Ground-truth versions are never overwritten (#77).

### 6.16 Models, prices, OCR

- A saved "Model Endpoint Reference" page (.html) in the program folder decides which models the menus show
  (#82, #84); a saved "Pricing" page gives the prices. Both come from the user, are not in the repository and
  must not be committed. Without them: `farm_models.json` and `model_pricing.json`.
- Tesseract is in the package (`ocr/`, git-ignored, #89).
- The openai package brings `httpx2` instead of `httpx`: never import httpx directly, use
  `openai_transport()` / `openai_http_client()` (#101).

---

## 7. Bosch Model Farm: endpoints, model table, proxy

### 7.1 Endpoints (Confluence "FARM – Model Endpoint Reference"), base `https://aoai-farm.bosch-temp.com/api`

| # | Kind | Path | Used for |
|---|---|---|---|
| 1 | Azure OpenAI | `openai/deployments/{deployment}/chat/completions?api-version=2024-08-01-preview` | OpenAI GPT, DeepSeek, Llama |
| 2 | Vertex AI | `google/v1/publishers/{publisher}/models/{model}:{method}` (`generateContent`, `streamGenerateContent?alt=sse`, `rawPredict`, `streamRawPredict`) | Gemini (`google`), Claude (`anthropic`) |
| 3 | Vertex OpenAI-compatible | `google/v1/endpoints/{model_id}/openapi/chat/completions`; body `model` with publisher prefix (`google/...`, `meta/...`) | `-maas` / `-oss` models |
| 6 | vLLM (Bosch hosted) | `providers/bosch/msp/{url_id}/v1/chat/completions`; body `model` **case-sensitive, differs from URL id** | GLM, Qwen, DeepSeek flash variants |

Header `genaiplatform-farm-subscription-key` (Gemini/OpenAI) or `Authorization: Bearer` (Claude);
sticky session headers `X-SESSION-ID`.

### 7.2 `farm_models.json`

```json
{"updated": "...", "groups": [
  {"group": "anthropic", "label": "Anthropic (Claude)", "models": [
    {"id": "claude-haiku-5-5", "label": "Claude Haiku 5.5", "endpoint": "vertex", "publisher": "anthropic"}]},
  {"group": "open", "label": "...", "models": [
    {"id": "glm-5.2", "label": "GLM-5.2", "endpoint": "vllm", "model": "zai-glm-52"},
    {"id": "llama-3.3-70b-instruct", "label": "Llama 3.3 70B", "endpoint": "azure",
     "model": "llama-3.3-70B-instruct", "path_id": "llama-3.3-70B-instruct"}]}]}
```

Fields: `id` (what users type, lower-case), `label`, `endpoint` (`vertex|azure|vertex-openai|vllm`),
optional `publisher`, `path_id` (URL id), `model` (request name). Read again when the file changes;
broken file → empty table + warning, name rules still work. `resolve()` order: manual syntax
`<endpoint>:<id>[=<request name>]` → table → name rules (gemini/claude → vertex; `-maas`/`-oss` →
vertex-openai; glm/qwen → vllm; gpt/o1/o3/llama/deepseek → azure; else `ValueError`).

**The Farm list changes often.** To update: get the current Confluence page from the user (photos
or a saved HTML), edit the JSON, keep groups anthropic / google / openai / open, add tests in
`tests/test_farm_models.py` for any special request name. Retired: `deepseek-r1-0528-maas`,
`glm-5-maas`, `llama-3.3-70b-instruct-maas` (404 "Resource not found"). Idea not done: read the saved
Confluence HTML automatically (user must provide it).

Prices: `model_pricing.json` and the saved Docupedia pricing page (`price_page.py`); new models
(GPT-6, DeepSeek-V4, GLM-5.2, …) may lack prices → "price unknown".

Reasoning models (GPT-5.x/6, o1/o3, deepseek-r1): no temperature, `max_completion_tokens`.

### 7.3 Errors

404 = wrong path or retired model (not a proxy issue). 407 = Bosch proxy wants Windows auth. 413 /
"too large" = batch reduction stages. 502/504 via local proxy = Px/VPN problem (`local_proxy_hint`
logs advice). Response timeouts are never re-sent automatically (billing).

### 7.4 Proxy order (chat and batch share it)

1. `WORKBENCH_PROXY` in `.env` (an address; `direct`/`none`/`off` = no proxy at all, also clears the
   Windows proxy variables and sets `NO_PROXY=*`).
2. System `HTTPS_PROXY` already pointing to localhost (any port) → kept.
3. Px `127.0.0.1:3128` accepts connections → used from the first request (logged once).
4. Else system proxy or direct.
A 407 later still switches to Px (`switch_to_local_proxy`). Bosch PCs: Windows sets
`rb-proxy-de.bosch.com:8080`; VS Code must be started from the RB Local Proxy Manager ("with PX");
PAC-configured PCs show no proxy to Python. Diagnosis commands: `docs/temp_checks.md`,
`docs/proxy_407_commands.md`.

### 7.5 Silent connections cut by the local proxy (PR #113)

Px closes a tunnel on which nothing arrives for 30 s (its setting `idle`). Models that think first (GPT-5.x)
send nothing meanwhile, so a long answer ended as "Farm not reachable". `closed_by_idle_proxy`: local proxy in
use, connection was up, at least 28 s of silence (`request_runtime.PROXY_IDLE_SECONDS`) → its own message
(`model.proxy_idle`, `rulejob.reason.proxy_idle`, `eval_page.proxy_idle`, `b_proxy_idle`). The batch never lowers the
thinking, so all rows of a run stay comparable.

Since #115 the chat (also several models, pre-reading and the class list) sends such a request **once more with as
little thinking as the model allows** and says so: `progress.timeout_retry` while waiting, `answer.fast_note` under
the answer (stored as `card.fast` / `multi.results[].fast`). No button, by the user's decision: colleagues would not
understand "standard / fast". From then on this chat asks that model with the fast setting at once
(`SLOW_MODELS`, until the program ends). The settings are in `farm_models.fast_setting`, measured for all 43 models
(`docs/temp_checks.md`, section 11). Models where it gains nothing are not sent again. A refused setting (400)
keeps the first error.

Claude Sonnet/Opus 5.5 and newer refuse a forced tool call (400), and the Farm's organization policy forbids
`structured_outputs` for Claude (section 12): `refuses_forced_tool` → these models get no schema, only the JSON
description in the prompt. Before #115 two refused requests were sent first. Do not work around the policy.

Confirmed on the company PC on 2026-12-31: `C:\Program Files\Px\px.ini` has `idle = 30`. Streaming does **not**
help: Gemini's text pieces all arrive within 0.3 s at the end (146 pieces, first after 16.4 s, last after 16.7 s),
and a direct test (`docs/temp_checks.md`, section 9) shows the same for Claude Haiku 5.5, with and without
compression. So the Farm or something between it and the PC collects the answer, and with Px every request has to
finish within 30 s. Not checked: who collects. Not verified: that Cntlm has no such limit (named in the message at the user's wish; the user expects
that `idle` cannot be changed by colleagues, so the message does not mention it).

---

## 8. HTTP API

Main app (`chat_workbench.py`):

| Route | Purpose |
|---|---|
| `GET /` | Page (HTML with embedded i18n catalog) |
| `POST /api/setup`, `GET /api/settings`, `POST /api/language`, `POST /api/model` | Workspace, settings, UI language, current model |
| `GET /api/status`, `GET /api/diagnostics` | Session status / diagnostics |
| `GET /api/models` | Grouped model menu |
| `POST /api/model-test`, `GET /api/model-tests` | Connection test, last results |
| `GET /api/sessions`, `POST /api/session/{open,new,rename,delete,pin}`, `GET /api/history`, `GET /api/session/context` | Chats |
| `GET /api/pick/{kind}` | Native picker (Windows dialog on the server side): `file`, `folder`, `save`; `files` = several Excel files, answers `paths` |
| `GET /api/documents`, `POST /api/document`, `POST /api/bg`, `DELETE /api/bg`, `POST /api/target`, `GET /api/target-tree`, `GET /api/scan/report` | Materials / BG selection / scan report |
| `GET/POST /api/codebook…`, `DELETE /api/codebook` | Rule preparation, edit, lock, job state |
| `GET/POST /api/coverage`, `GET /api/cache/audit`, `POST /api/cache/{file/rebuild,dossier/rebuild,clear}` | Pre-read cache |
| `POST /api/export/session`, `POST /api/export/bg-analysis` | Markdown exports. Since #118 the chat export holds what the page shows: comparison table, model, time, tokens, cost, result card, files, and the wording of the cited rules (only for turns under the rules locked now) |
| `POST /api/chat`, `POST /api/chat/stream`, `GET /api/chat/task/{id}`, `POST /api/chat/cancel`, `POST /api/operation/cancel` | Turns |
| `GET/POST /api/retrieval` | Search method (BM25 / BM25 + vectors) and vector progress |
| `POST /api/compare` | Old comparison (no UI anymore) |
| `POST /api/page/hello`, `POST /api/page/bye`, `GET /api/instance`, `POST /api/instance/exit` | Presence / instance (exit needs header `X-Workbench-Launcher: 1`) |

Router (`evaluation_page.py`): `GET /evaluation`; `GET /api/eval/gt`, `GET /api/eval/gt/version`,
`POST /api/eval/gt/{import,save,delete,classes}`, `GET /api/eval/gt/export`, `POST /api/eval/scan`,
`POST /api/eval/run`, `GET /api/eval/file`, `/api/eval/gt/list-status`, `/api/template.xlsx`;
`/api/batch/rules`, `/api/batch/rules/{document,picture,describe,save,open,lock,classes}`,
`/api/batch/{check,start,stop,status,result-status,temperature,open}`.

Security model: bound to 127.0.0.1; `WORKBENCH_ALLOW_TEST_HOST` only for tests; paths validated
(`test_path_safety`); keys never in responses (`test_secret_boundary`).

---

## 9. State on disk (`AI_Bot_State/`, or `WORKBENCH_STATE_DIR`)

`workbench_settings.json` (workspace, session, model, language), `python_path.txt` (launcher),
`logs/assistant.log`, session folders (history, transcript with `multi` turns, usage aggregate incl.
`by_model`, last BG analysis), codebook profile/job, `rule_documents/`, `rule_classes/`,
`material_selections`, `material_cache/` (pre-read), `bg_dossier_cache/`,
`model_tests.json`, `evaluation/ground_truth/*.json`, `evaluation/results/<time>_<version>/`,
`evaluation/draws/`, `rule_classes/`, `rule_versions/`, `vectors/`. JSON written atomically with `format_version`; migrations in
`workbench_state_files.py` — add one when a format changes; never edit files in place. The user tests
"new user" scenarios by deleting `AI_Bot_State`.

---

## 10. Languages (i18n)

- UI languages zh / en / de. Never translate documents, class names or model output.
- Main page: `workbench_i18n.json` → `messages.{zh,en,de}` and `legacy_keys` (maps literal Chinese
  text in `workbench.html` to keys; when you change such a literal, update the legacy key too).
  `STATIC_ELEMENT_BINDINGS` in `workbench.js` binds element selectors to keys. Use **literal keys**
  in `t('…')` (a test rejects computed keys like `t('multi.'+x)`). Server messages: `ui_message(data,
  'key', **params)`.
- Batch/evaluation page: own dictionary inside `static/evaluation.html` (`T={en:{…},de:{…},zh:{…}}`),
  label bindings list `[['t_id','key'],…]`.
- Launcher: `launcher_messages.txt`.
- Tests: `tests/test_workbench_i18n.py`, `test_i18n_residuals.py`.

---

## 11. Frontend

- `static/workbench.js` (~1380 long lines; functions are dense one-liners): globals `busy`,
  `uiLanguage`, `lastStatusSnapshot`, `modelMenu`, `multiMode`, `multiModels`; key functions
  `chat(options)`, `showChatResult`, `showMultiResult`, `multiBlock`, `renderMultiControls`,
  `initComposerControls`, `testModel`/`testMultiModels`, `loadHistory`, `renderStatusForLanguage`,
  `usageTableHTML`, `setMode`, `askSuggested`.
- `static/workbench.css` (few very long lines; new rules are appended at the end with a comment).
- `static/evaluation.html` (HTML + CSS + JS in one file): tabs batch / ground truth / evaluation;
  functions `startBatch`, `ruleFileChanged`, `detectClasses`, `fillBatchModels`, `syncBatchModel`,
  `renderClassPanel`, `saveClasses`, `batchIsRunning` (called by the workbench).
- **Pitfall:** CSS `display:…` on an element overrides the `hidden` attribute. Always add
  `[hidden]{display:none}` for such elements (bugs fixed in #67 and #68).
- **Pitfall:** layout changes on `blur`/`change` can move a button under the mouse and swallow the
  click (rule file field, fixed in #65 by not re-rendering for the same file).
- Grid forms on the evaluation page are two columns (label | field); new rows need a placeholder
  `<span></span>` in the label column.

---

## 12. Invariants that protect the thesis results

1. `batch_requests.py` no longer has to match the scripts (user, 2026-12-22). Every deliberate difference is
   listed in `docs/batch_classification_spec.md`; `scripts/` itself stays unchanged.
2. Rule files containing `class_label` are sent byte-identical (`test_rule_files`).
3. `evaluation.py` with the thesis scheme reproduces `evaluate_r1.py`/`bootstrap_common.py`
   exactly (`tests/test_evaluation_parity.py`, needs pandas and `scripts/`): numbers, all 2000
   bootstrap values, draws, confusion matrices. Thesis SVG unchanged.
4. Thesis abbreviations and orders (DE/EN) are the user's; do not change.
5. Changes to these modules: run parity tests locally if possible, never weaken assertions.

---

## 13. Edge cases and lessons learned

| Situation | Handling | Where / test |
|---|---|---|
| Model retypes evidence labels | canonicalise unique near-copies; list allowed labels in the repair | `workbench_classification.py`, `test_citation_labels` |
| Image-only BG (screenshot) | label `x.png — image`; same as above | — |
| Scanned PDF as rule file | refused: "no readable text" | `test_rule_files` |
| Codebook without answer format | classes required, appended format | `test_rule_files`, `test_evaluation_page` |
| Rule class names invented by the model | must occur in text, else warning | `rule_files.parse_detected` |
| Empty Predicted_Label | 2 automatic re-run rounds, Missing_Labels sheet | `test_batch_classification` |
| Request too large (batch) | thesis 3-stage reduction | spec §4 |
| Farm 404 for old model ids | retired; table updated | `test_farm_models` |
| Colleague PC with PAC, no 407 | Px used from start when listening | `test_local_px_fallback` |
| `WORKBENCH_PROXY=direct` | no proxy at all (requests `proxies={'http': '', 'https': ''}`, httpx `trust_env=False`) | same |
| `.env` from another PC with absolute paths | `.env` must lie next to the `.bat` | `SETUP_NEW_PC.md` |
| conda env not activated | launcher adds DLL folders | `test_one_click_start` |
| Paths with spaces/umlauts/Chinese | all tests use such temp paths | many |
| Old program still on the port / new copy in another folder | reuse / wait / take over | `test_startup_configuration` |
| Page closed during a batch | browser asks; work finishes; then exit | `page_presence` |
| Laptop sleeps | tick gap refresh, no exit | `test_page_presence` |
| `hidden` overridden by CSS | `[hidden]{display:none}` | browser tests |
| Status class rewrite un-hides button | hide via parent class | #70 |
| Hidden message area → "no reaction" | never hide the element that shows results of an action | #70 |
| Tests starting a real server in-process → CI hangs forever | patch `uvicorn.Server`/`Config` and `page_presence.watch` in tests calling `main()` | #71 |
| Two models: tabs vs. columns depend on width | browser test sets viewport 1100 px | `browser_release.py` |
| Cache tokens without a price | counted at the input price, no "+ ?" any more | #87 |
| Mixed-model session totals confused the user | per-model table | #63 |
| Gemini rate/timeout during multi | per-model failure, retry button | #68 |
| Page reloaded while the program reads files | retry loop `attachToEndingWork` | #103 |
| Two chats of the same BG in one minute | number added to the title | #104 |
| Empty element with a space makes a blank line in a card | hide it with CSS when done | #105 |
| Menu open, click elsewhere | close in the capture phase without redrawing the bar, so the clicked button works | #107 |
| CI red on `main` for days, tests silently skipped | mypy runs before the tests; look at every check | #93 |

---

## 14. Tests and CI

### 14.1 Commands

```bash
cd local_llm_chat_bot
python -m unittest discover -s tests -p 'test_*.py'   # backend, mock Farm, no credentials
python tests/browser_release.py                        # Playwright/Chromium UI tests
python -m ruff check .
python -m mypy                                         # must report no issues
```

CI (`tests_bosch_assembly_assistant.yml`, ubuntu-24.04, Python 3.12) runs all of them in two parallel jobs,
`program` and `browser`. Since #122 it runs only for pull requests, once per pushed state, and not when only
`docs/` changed (such a PR has no checks). Before pushing, run ruff, mypy and the tests that concern the change,
not the whole suite: CI does that. The merge does not start it again, so bring `main` into the branch first
when `main` has newer program changes. A normal run takes ~6 minutes; **more than ~15 minutes means something hangs** — cancel the run
(`gh api -X POST repos/XiaguGHW/RepoMA/actions/runs/<id>/cancel`), then read the job log
(`gh api repos/XiaguGHW/RepoMA/actions/jobs/<job>/logs`) for the last test output.

GitHub GraphQL is not available in these sessions; use REST (`gh api repos/...`) for PRs: create
`gh api repos/XiaguGHW/RepoMA/pulls -f title=… -f head=… -f base=main -f body=…`, merge
`gh api -X PUT repos/XiaguGHW/RepoMA/pulls/<n>/merge -f merge_method=merge`, checks
`gh api repos/XiaguGHW/RepoMA/commits/<sha>/check-runs`.

### 14.2 Local environment of the assistant

About 620 unit tests and 54 browser tests, ~5 minutes each; run them side by side. Random-click test:
`WORKBENCH_MONKEY_SEED`, `WORKBENCH_MONKEY_STEPS`. Search changes: `python tools/eval_retrieval.py`.
The cloud workspace may lack fastapi/openai/pandas and has no network for pip. Pure modules
(`farm_models`, `rule_files`, `evaluation`, `page_presence`, `workbench_classification`) test
locally; for others use small stubs on `PYTHONPATH` or rely on CI. Chrome + the playwright Python
package are usually available for screenshots.

### 14.3 Fixtures

`tests/fixture_support.py`: `FixtureEnvironment` (temp workspace with Codebook `rules`, BG folders
`bg_a`…, `.env`, state dir) and a loopback **mock Farm** (Gemini/Claude complete + streaming;
options `response_transform`, `refuse_schema`, `refuse_stream`, `cut_stream`). Batch tests have their
own mock (`test_batch_classification.py`), evaluation page tests a `FakeFarm` connector
(`evaluation_page.BATCH_CONNECTOR`).

### 14.4 Browser tests

`tests/browser_release.py` starts the app with uvicorn in a thread and drives Chromium. Patterns:
`self.button("chat()")` finds a button by its `onclick`; wait with `wait_for_function`; set viewport
for layout-dependent checks; after a multi-mode test switch back to single (localStorage persists).

### 14.5 Screenshots for the user (fake server)

The real app needs the Farm; for UI screenshots run a tiny fake HTTP server that serves
`load_frontend_html()` with the i18n catalog, `static/…`, `/evaluation`, and canned JSON for
`/api/settings`, `/api/models`, `/api/batch/status`, `/api/eval/gt…`, and an SSE body for
`/api/chat/stream`. Run it as a background command (not with `&` inside a foreground command), drive
it with Playwright (`executable_path='/usr/bin/google-chrome'`); never `await` `chat()` inside
`page.evaluate` (use `setTimeout`). Tell the user that fake-data artefacts (e.g. "undefined" model,
"stopping" status) do not occur in the real app.

### 14.6 Behaviour-preserving refactors

`tools/request_log_compare.py record/compare` must report 0 differing tests.

### 14.7 Housekeeping rules

New module → `pyproject.toml` mypy `files` and, if shipped, `PACKAGE_MANIFEST.txt` (sorted;
`test_package_manifest`). New UI text → all three languages. New colour → CSS variable with dark and
light value.

---

## 15. Release: package and verify

```bash
cd RepoMA
gh api -X POST repos/XiaguGHW/RepoMA/actions/workflows/package_local_llm_chat_bot.yml/dispatches -f ref=main
# wait for the newest run of that workflow to complete (success), then:
git checkout main && git fetch origin && git reset --hard origin/main
rm -rf /tmp/zchk && mkdir /tmp/zchk && cd /tmp/zchk && unzip -q ~/RepoMA/Bosch_Assembly_Assistant.zip
ls Bosch_Assembly_Assistant   # expect only: Bosch_Assembly_Assistant.bat  program
cd Bosch_Assembly_Assistant/program && python3 - <<'EOF'
from pathlib import Path
repo = Path("~/RepoMA/local_llm_chat_bot").expanduser()
manifest = [l.strip() for l in (repo / "PACKAGE_MANIFEST.txt").read_text().splitlines()
            if l.strip() and not l.startswith("#")]
inzip = sorted(str(p) for p in Path(".").rglob("*") if p.is_file())
crlf = lambda b: b.replace(b"\r\n", b"\n")
diff = [f for f in manifest if (repo / f).read_bytes() != Path(f).read_bytes()
        and not (f.endswith(".bat") and crlf((repo / f).read_bytes()) == crlf(Path(f).read_bytes()))]
print(len(manifest), len(inzip), set(manifest) ^ set(inzip), diff)   # expect: n n set() []
EOF
```

State at handover: 46 program files and 70 files in `ocr/`, no `.env`. The script above lists the `ocr/`
files as a difference; that is expected. Report to the user: merged, packaged, n files identical, what to try.

---

## 16. Environment switches

| Variable | Default | Meaning |
|---|---|---|
| `BOSCH_FARM_SUBSCRIPTION_KEY` (or `BOSCH_FARM_API_KEY`) | — | required |
| `BOSCH_FARM_BASE_URL` | Farm URL | endpoint base |
| `WORKBENCH_PROXY` | — | proxy for this program; `direct` = none |
| `WORKBENCH_STATE_DIR` | `AI_Bot_State` beside the program | state folder |
| `WORKBENCH_STRUCTURED_OUTPUT` | on | `0` = no response schema |
| `WORKBENCH_FARM_STREAMING` | on | `0` = complete responses |
| `WORKBENCH_PREREAD_PARALLEL` | 3 | parallel pre-read groups |
| `WORKBENCH_RESPONSE_TIMEOUT_SECONDS` | 300 | one complete response / next chunk |
| `WORKBENCH_READ_TIMEOUT_SECONDS` | 60 | silence between chunks |
| `WORKBENCH_REQUEST_TIMEOUT_SECONDS` | 3600 | whole operation |
| `WORKBENCH_CONNECT_TIMEOUT_SECONDS` | 15 | connect/proxy tunnel (retried) |
| `WORKBENCH_MAX_ATTEMPTS` | 3 | attempts for connect failures, 429/5xx |
| `WORKBENCH_RETRY_BACKOFF_SECONDS` | 1 | first retry delay |
| `WORKBENCH_MAX_ANSWER_CHARS` | see code | answer size limit |
| `WORKBENCH_PROMPT_CACHE_BREAK` | — | prompt-cache break marker (advanced) |
| `WORKBENCH_LOG_LEVEL` | INFO | log level |
| `WORKBENCH_AUTO_EXIT` | on | `0` = never close automatically |
| `WORKBENCH_EXIT_GRACE` | 30 | seconds after the last page (tests use 3) |
| `WORKBENCH_PYTHON` | — | launcher: use exactly this Python |
| `WORKBENCH_ALLOW_TEST_HOST`, `WORKBENCH_TEST_OUTPUT`, `WORKBENCH_CHROMIUM_EXECUTABLE` | — | tests only |

CLI: `chat_workbench.py [--port N] [--env-file PATH] [--no-browser]`; batch CLI
`python batch_classification.py --mode pdf|image|text --input-excel … --prompt-file (= --rule-file) … --model …
[--classes "A;B"] [--runs N] [--retry-rounds 2] [--resume FILE] [--text-input-dir DIR] …` (see `--help`);
evaluation CLI `python evaluation.py --gt R1.md --results DIR… [--labels de|en] [--statistic …] [--no-stratify]`.

---

## 17. History (PRs #1–#128)

- #1–#6 initial workbench, packaging. #7–#12 Codebook robustness, pre-read caching, answer limits.
- #13–#33 refactoring plan (step 0 CI/tests, step 3 files split, step 4 state/session/model slot,
  step 2 old features and shorter classification prompt (#26 changes classification prompts), step 1
  unified call layer (#27–#29), switches structured output/streaming (#30–#32), mypy 0 (#33)).
- #34 developer handover + request-log tool. #35–#37 long functions split (behaviour unchanged).
- #38 package workflow robustness. #39 runtime log. #40 `WORKBENCH_PROXY`. #41 parallel pre-read.
  #42 new chat empty materials. #43 dossier bounds. #44 concise answers, switches on. #45 Claude
  eager streaming. #46 simpler material status. #47–#49 temporary check docs. #50 407 → Px.
- #51 batch classification (scripts rebuilt). #52 all rows, auto re-runs, Missing_Labels.
  #53 evaluation core + parity. #54 evaluation page (GT editor). #55 batch page. #56 batch field
  names. #57 themes. #58 launcher (Px, Anaconda, 3 languages). #59 new-PC guide (docs only).
- #60 Farm model table, grouped menus, manual entry, proxy order. #61 citation labels.
  #62 short model test message, honest usage box. #63 per-model usage table. #64 panel names.
  #65 rule files any format + class detection. #66 evaluation with other classes, abbreviations,
  full names, figure language. #67 two modes in one window. #68 multi-model mode, suggestions fill
  input. #69 grouped model select on the batch page. #70 names (Chat, Test connection, Document scan
  status), composer spacing, multi-mode connection test. #71 auto-exit after pages, safe second
  start.

Older handover of the refactoring plan: branch `docs/handover-2026-11-08`. Code before
classification-relevant changes: branch `archive/pre-refactor-classification`.

- #72 first version of this document. #73 re-run missing rows. #74, #77 ground-truth wording, versions never
  overwritten. #75 Excel template. #76 language fixes. #78 export as download. #79 light theme default.
  #80, #81 batch help and class lock. #82, #84 models from the saved page. #83 multi-model starts fresh.
  #85 pictures without rules. #86 connection dot. #87 simple cost table. #88 model before rule file.
  #89 Tesseract in the package. #90 rule window. #91 evaluation list not remembered. #92 BM25. #93 mypy green.
- #94, #95 edge cases of batch and chat. #96, #97 batch better than the scripts, compression. #98 vectors.
  #99 temperature asked once. #100 classes only in the rule window. #101 no httpx import. #102 fixed bars.
  #103 any order, nothing lost. #104 titles, answers, messages. #105 blank line. #106 du.
  #107 file list closes on outside click. #108 excerpts cut at rows and sentences.
  #109 this document up to date. #110 launcher text for starting without Px.
  #111 test checklist in the repository.
- #112 model page: header rows repeated inside a table are no models; Mistral/Codestral on #2 are left out
  (the connectors only speak the Gemini and Claude formats there). A table entry stays in the menu only if its
  ID is in use on the page; DeepSeek-V4-Flash retired on #6 (2026-12-14, HTTP 500) and now runs on #1.
- #113 connections cut by the local proxy after 30 s of silence: own message, rules in smaller steps (7.5).
- #114 chat rules: original text in numbered passages instead of a rewritten version (5.3); replaces the smaller
  steps of #113. GPT streams were refused above about 2500 tokens, because the raw bytes (about 400 per token)
  were limited to 1 MB (`STREAM_RAW_FACTOR`).
- #115 after a timeout of the local proxy one more request with less thinking, with a note (7.5); no refused
  format requests for Claude Sonnet/Opus 5.5.
- #116 chat rules: the definition of a class is one passage and carries the class name (5.3).
- #117 new materials never remove the conversation: another folder opens a new chat (6.13).
- #118 chat export: everything the page shows, instead of one sentence per answer.
- #119 rule model: Sonnet 5.5 is selected first instead of Haiku 5.5 (then Haiku, then the chat model, if the menu
  lacks it); Haiku is marked "cheap, fast" instead of "recommended". A judgement, not measured.
- #120 a reload keeps the chat and the answer; other chats can be read meanwhile; new rules change an old chat only
  with the next question (6.13).
- #122 CI: one run per pull request in two parallel jobs instead of two full runs; none for docs/ alone (14.1).
- #125 importing reference labels works with any file name (long result file, umlauts): the version name is
  shortened and cleaned automatically.
- #127 evaluation: two buttons (folder, files) instead of three; several files at once; a pasted path is added with
  Enter or when checking / evaluating.
- #128 package layout: the zip's top level holds only the start file, all program files are in `program/`.

---

## 18. Open work, unverified items, ideas

### Not yet verified on the company PC / real Farm (all tests use a mock Farm)
- #115 in the single-model chat. Confirmed on 2027-01-01 with a BG of 17 files and two models: GPT-5.6 Sol was cut,
  repeated and answered (56 s in total), Sonnet 5.5 answered in 17 s; the Farm accepts the settings of both Claude 5.5 models.
- GPT models in batch after #101 (for example GPT 5.5), including class extraction.
- Embedding models, and the effect of vectors on real questions and drawings; the new cutting (#108) on real
  parts lists.
- Temperature 0 on Claude Opus/Sonnet 4.6. "Open result" and Excel locks on Windows.
- Chat rules of #114 (original text, class list by the model, descriptions of flow charts) and GPT answers above
  2500 tokens with a real model; the message for a connection cut by Px (#113): no request was slow enough yet.
- Chat behaviour of #102–#107 with real models. Effect of the batch changes (#96, #97) on accuracy.
- Evaluation numbers vs. the thesis: confirmed on the company PC on 2027-01-01 for Gemini 2.5 Pro (10 runs, R3, 185 and
  115 BGs; accuracy, SD, BCa intervals, macro values equal). The other models are not compared there yet.

The full list with what is already tested is `docs/test_checklist.md` (Chinese). Tick an item with the date
when the user reports it, and add items for new changes in the same PR. The user ticks items in the Claude
document "BAA 测试清单" (https://claude.ai/artifact/C47agRXHJituj8K43jMteG); the repository file follows it, so
compare both before working with the list. New items always go into both (user decision, 1 January 2027).

Three user guides (EN, DE, ZH) are Claude documents; `docs/guides/` holds a copy with pictures (1 January
2027), made so that the user can copy the rendered page into Word (`docs/guides/README.md`). When the UI
changes, update both, text and screenshots. Keep the pictures at `width="600"` (fits A4 in Word).

### Open
- Streaming: answers appear only at the end, for Gemini and Claude (tested 2026-12-31, `docs/temp_checks.md`,
  section 9). Not compression, and other request headers do not help. Open: whether the Farm or a proxy collects
  the answer; ask the Farm team.
- Real German questions from colleagues → `tools/retrieval_questions.json`, once the user sends them.
- After good test results: hide the search switch, vectors as the default.
- If small details are often missed: shorter excerpts (about 1000 characters), measured first.
- User guides: addresses of the Pricing and Model Endpoint Reference pages and the price date (the user fills
  them in).

### Ideas (only with the user's go)
- Remove `/api/compare` + `call_comparison` + compare drawer code now that multi mode exists
  (update tests).
- Batch page layout in the card style of the chat (the user mentioned the two pages looked
  separate; the shell is unified, the inner form is still the old layout).
- Split remaining long functions with the request-log comparison.
- Optional long-term memory across chats (behind a switch).

---

## 19. How to work with this user

- Phone photos of the screen are the bug reports; read UI text in them carefully (language, which
  panel, which button). Ask one precise question when unclear, otherwise act.
- The user thinks in user terms ("对话框太大", "没反应"); translate to the cause, explain it in one
  or two sentences, then fix.
- Propose → user says "可以/开始" → build on a branch → CI green → screenshots → user "确认" →
  merge → package → verify → short report with what to try. Keep reports short with bullet lists.
- When the user asks for options ("怎么设计合理"), give a concrete recommendation with reasons, not a
  neutral list.
- Do not add costs/technical details to the UI the user did not ask for; the user prefers minimal,
  clear UI and details in logs or collapsed sections.
- Respect thesis scope: anything that changes thesis-relevant numbers must be flagged before
  building.
- Keep `HANDOVER.md` and this file current: add a line per PR to section 17 and adjust sections when
  behaviour changes (same PR).

---

## 20. Glossary

| Term | Meaning |
|---|---|
| BG / Baugruppe | mechanical assembly to classify |
| HBG | Hauptbaugruppe (main assembly), used in older scripts |
| Codebook | rule document defining the classes |
| Rule profile | the original rule text in numbered passages plus the classes, locked by the user in the chat |
| Rule file | batch input: thesis prompt (P1–P4) or a codebook file |
| R1 / R2 / R3 | ground-truth versions (R3 = "Referenz final") |
| Allowed / accepted label set | classes accepted for an ambiguous BG |
| Teamcenter, SAP-Nummer | identifiers of a BG (dataset columns) |
| DFC | Bosch data source of the assemblies' structure screenshots (the program detects "DFC structure" images) |
| Benennung (D)/(E) | German/English name of the BG |
| Bosch Model Farm (BMF, "Farm") | Bosch gateway to LLM providers |
| Px / RB Local Proxy Manager | local authenticating proxy on 127.0.0.1:3128 |
| Pre-read / Vorlesen | per-file summaries before the answer |
| Dossier | combined summary of several files of one BG |
| Material scan | local reading/indexing of the selected files (scan report) |
| GT | ground truth |
| KM_ / KMS_ | confusion-matrix sheets (mean / sum) |
| IKTD, BMG | university institute / Bosch Manufacturing Solutions |
