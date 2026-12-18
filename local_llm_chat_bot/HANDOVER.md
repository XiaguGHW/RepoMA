# Bosch Assembly Assistant — developer handover

> **For an AI assistant taking over this work, read `docs/AI_HANDOVER.md` first** (complete
> handover: purpose, working rules with the user, architecture, decisions, edge cases, tests,
> release, open work; state after PR #71). This file is the short developer overview.

State: December 2026, `main` after PR #33. For users, see
`README_Bosch_Assembly_Assistant.md`; for configuration details, `README.md`;
for test history, `TESTING.md`. This file is for whoever continues the code.

## 1. What the program does

A local browser application (FastAPI + static page) that classifies a
Baugruppe (BG) by a locked rule file (Codebook) with Bosch Model Farm models
and answers questions about the BG's documents. Everything runs on the user's
PC; only model requests leave it.

One classification goes through these stages:

1. **Rules** — the Codebook (PDF/DOCX/…) is parsed page by page (or block by
   block) by the model, merged into one rule profile and locked by the user.
2. **Materials** — the user selects the BG folder and files.
3. **Pre-read** — every file is summarised in groups of pages/blocks
   (pictures attached where useful), one summary per file, cached.
4. **Dossier** — several file summaries are combined into one BG dossier
   (only when more than one file), cached.
5. **Answer** — the answer prompt contains the locked profile, dossier or
   summaries and locally retrieved excerpts; the model returns
   `{"answer": ..., "classification": ...}`.
6. **Validation** — the classification is checked locally (exact class name,
   existing rule IDs, cited evidence labels, Codebook pages); one repair
   request at most, otherwise nothing is committed.

## 2. Modules

| Module | Responsibility |
|---|---|
| `chat_workbench.py` | FastAPI app and routes; orchestration of the stages above (`prepare_codebook_profile`, `prepare_coverage`, `prepare_bg_dossier`, `call_model`, `compare_models`) |
| `code_chat_agent.py` | Session state on disk, prices (`PricingCatalog`), the answer system prompt `SYSTEM` and `prompt_for()` |
| `llm_connector_with_prompt_caching.py` | Bosch Farm connector: Gemini, Claude (Vertex), OpenAI-compatible; retries before generation, usage, optional structured output and streaming |
| `workbench_structured.py` | **The one model-call layer**: `CallTask` (system, prompt, attempt ladder, files, schema), `call_model_text()`, `structured_call()`, `StructuredCallError` |
| `workbench_model_calls.py` | `accounted_model_call()` (usage ledger, stop, size limit, key redaction), connector failure detection |
| `workbench_schemas.py` | Response schema for answers; `WORKBENCH_STRUCTURED_OUTPUT` switch |
| `workbench_rules.py` | Codebook parsing helpers, budgets (`CodebookParseBudget`), failure classification |
| `workbench_materials.py` | Material tree, document kinds, reading plan of long files |
| `workbench_classification.py` | Classification evidence, validation, repair prompt |
| `local_document_library.py` | Text extraction (PDF, DOCX, XLSX, …), chunks, lexical retrieval |
| `request_runtime.py` | Time limits, cancellation, answer-only JSON preview |
| `workbench_tasks.py` | Model slot: one model task at a time, stoppable by ID |
| `workbench_session.py` | `Session` type of `chat_workbench.ACTIVE` |
| `workbench_state_files.py` | Format versions and migrations of the program's JSON state files |
| `workbench_startup.py` | Start-up, Farm settings (`.env`), dependency recovery |
| `workbench_messages.py`, `workbench_i18n.py`, `workbench_i18n.json` | UI messages in zh/en/de (never translates documents or class names) |
| `workbench_models.py` | Request bodies of the HTTP API |
| `workbench_frontend.py`, `static/` | The page: `workbench.html` includes `workbench.css` and `workbench.js` |
| `price_page.py`, `model_pricing.json` | Prices from a saved Farm pricing page, bundled fallback |
| `release_safety.py` | Secret redaction, usage normalisation, safe errors |

## 3. Model calls

Every billed request goes through `workbench_structured.call_model_text()`
(directly or via `model_text()` / `structured_call()` in `chat_workbench.py`).
A `CallTask` carries an **attempt ladder**: the next attempt is only sent after
an output-limit stop; any other failure raises `StructuredCallError` with a
stable reason (`output_limit`, `http`, `timeout`, `connect_timeout`, `proxy`,
`network`, `empty`, `model_error`). Callers map it to their own errors.

| Call | Ladder | After the last output limit |
|---|---|---|
| Codebook page/block | 8192 per piece | piece split once (`max_split_depth`), then failure |
| Codebook merge | 8192 | merge by sections (outline, each class, general, tables), cached per section |
| Codebook JSON repair | 8192, one request | failure |
| Pre-read group (up to `WORKBENCH_PREREAD_PARALLEL` = 3 at a time, results applied in order) | `MATERIAL_GROUP_TOKENS`; pictures refused → once without pictures | group split into halves |
| File summary merge | `MATERIAL_MERGE_TOKENS` | failure (notes kept joined) |
| Dossier | `BG_DOSSIER_TOKENS` | failure (answer continues without dossier) |
| Answer / repair | `ANSWER_OUTPUT_TOKENS`, then `ANSWER_RETRY_OUTPUT_TOKENS` + "shorter" | `model.answer_too_long` |
| Comparison | `ANSWER_OUTPUT_TOKENS`, one attempt | failure for that model |

Never accepted: a truncated response, a stream without its finish event, an
unvalidated classification. A response timeout is never re-sent automatically
(the provider may still be generating and billing).

After a turn the page shows little besides the answer: the progress card
shrinks to "✓ Done"; the material card is one line ("Materials read: n files")
and lists only files that need attention (not fully read, pages left unread,
pictures over the size budget) with "Read again" / "Read all pages"; per-file
rows sit in collapsed details. Images read as "picture read", text files as
"read", PDFs as "all n pages read". Notices that only describe processing
(`TECHNICAL_NOTICES` in `workbench.js`: pre-read, dossier, attachments, DFC,
streaming/schema fallbacks, repair) are folded into "Processing details"; every
notice of a turn is also logged ("Turn notices: …").

Classification answers are concise: `answer` is the conclusion in one or two
sentences; the classification object adds `reasons` (1–3 deciding facts, each
with evidence labels from `evidence_labels`), `decisive_uncertainty`,
`check_next` and `decision_path`. The card shows class, reasons, the deciding
uncertainty and what to check; decision path, rule IDs/pages, the merged
evidence list and all uncertainties sit in a collapsed "Details" section. The
Markdown export lists the same fields. Results without these fields (older
chats, older replies) remain valid and show their evidence list instead.

Batch classification: `batch_classification.py` (rows, discovery, prompts,
reduction stages, parsing, Sheet1, runs, resume, CLI) and `batch_requests.py`
(requests identical to the thesis connector). It does not use the Workbench
call layer on purpose. Spec, quirks and decisions:
`docs/batch_classification_spec.md`. Tests: `tests/test_batch_classification.py`
(mock Farm; PDF cases need PyMuPDF).

Evaluation: `evaluation.py` (ground truth, result files, groups and batches,
bootstrap draws, BCa, metrics, confusion matrices, Excel, SVG, CLI) ports
`scripts/17_pdf_metrics/evaluate_r1.py` + `bootstrap_common.py` with the
agreed generalisations (spec section "Evaluation"). Parity test:
`tests/test_evaluation_parity.py` (needs pandas and the scripts folder);
other cases: `tests/test_evaluation.py`. Uses numpy (same draws as the thesis).
Batch & evaluation page: `evaluation_page.py` (router included by `chat_workbench.py`;
batch jobs run `batch_classification.run_batch` in one background thread with
key/endpoint from `batch_farm_settings()`, log lines of the batch modules
collected by `BatchLog`;
imports `evaluation` only per request so the chat starts without numpy) and
`static/evaluation.html` (own small zh/en/de text table, not the main catalog).
Tests: `tests/test_evaluation_page.py`, browser test
`test_evaluation_page_edits_ground_truth_and_exports_the_figure`.

## 4. Settings and switches (`.env`)

Required: `BOSCH_FARM_SUBSCRIPTION_KEY`; optional `BOSCH_FARM_BASE_URL`.
Time limits: `WORKBENCH_*_TIMEOUT_SECONDS`, `WORKBENCH_MAX_ATTEMPTS`,
`WORKBENCH_RETRY_BACKOFF_SECONDS` (table in `README.md`). State folder:
`WORKBENCH_STATE_DIR` (default `AI_Bot_State` next to the program).

Proxy: Windows on Bosch PCs often sets `HTTPS_PROXY` to `rb-proxy-de.bosch.com:8080`,
which answers 407 to Python (it needs Windows authentication). The RB Local Proxy
Manager runs Px on `127.0.0.1:3128` (and starts VS Code with it). `WORKBENCH_PROXY`
in `.env` sets this program's proxy explicitly (`direct` = none). Without it, and
without a system proxy on localhost, `local_proxy()` probes Px (`LOCAL_PX_ADDRESS`)
once and uses it from the first request (`farm_proxy()` / `requests_proxies()` /
`httpx_client()` in `llm_connector_with_prompt_caching.py`, shared by the batch
connector). A 407 later still switches to Px (`switch_to_local_proxy`).
`local_proxy_hint()` logs what to check after 502/504/no connection via a local proxy.

Models: `farm_models.py` + `farm_models.json` (endpoint, URL ID, request name,
menu group per model; `resolve()` also takes `<endpoint>:<id>=<request name>`).
`/api/models` serves the grouped menu to both pages.

Two switches, **on by default** (`=0` in `.env` turns one off), both read per request:

| Switch | Effect | Fallback |
|---|---|---|
| `WORKBENCH_STRUCTURED_OUTPUT` | Answer, repair and comparison requests carry a JSON Schema (Gemini `responseSchema`, forced Claude tool `submit_result`, OpenAI `json_schema`) with the locked class names and rule IDs as enums | HTTP 400/422 → sent once without; the model skips the schema for the run (`notice.schema_fallback`) |
| `WORKBENCH_FARM_STREAMING` | Gemini `:streamGenerateContent?alt=sse`, Claude `:streamRawPredict` for every request; with a schema the Claude tool sets `eager_input_streaming` (otherwise Claude delivers each tool value in one piece). Each stream logs its text pieces and timing | HTTP 400/404/405/501 → once as complete response; the model stays on complete responses (`notice.stream_fallback`). `eager_input_streaming` refused (400) → streamed without it for the run |

With a switch on, the model test reports support: streaming native / fell
back; structured output native / refused / wrong JSON / failed. Keep both off
for runs that must be comparable with earlier evaluation results — the
classification results in the thesis were produced without them. Whether Farm
supports them for each model was not yet verified at the time of writing.

## 5. State on disk

Under the state folder: settings, the Codebook profile and job, material
selections, coverage (pre-read) cache, dossier cache, model tests, one folder
per chat session. JSON files are written atomically and carry
`format_version`; `workbench_state_files.py` migrates older files on read. Add
a migration there when a format changes; never edit files in place.

## 6. Concurrency

`MODEL_SLOT` (`workbench_tasks.py`) allows one model task at a time. The global
`LOCK` is held only for state changes, not during model calls; routes that only
read or change unrelated state stay available while a model task runs
(`alongside_model_work`). Context changes during model work are rejected.

## 7. Tests and CI

```bash
cd local_llm_chat_bot
python -m unittest discover -s tests -p 'test_*.py'   # ~390 tests, mock Farm, no credentials
python tests/browser_release.py                        # 28 Playwright tests (Chromium)
python -m ruff check .
python -m mypy                                         # must report no issues
```

`tests/fixture_support.py` is a real loopback HTTP mock of Bosch Farm (Gemini
and Claude, complete and streaming; options: `response_transform`,
`refuse_schema`, `refuse_stream`, `cut_stream`). CI
(`.github/workflows/tests_bosch_assembly_assistant.yml`) runs all of the above
on every push and PR on ubuntu-24.04 (Playwright 1.51 does not support newer
runners); `MYPY_BASELINE` is 0.

**Behaviour-preserving changes** are proven by comparing what is sent to the
model before and after:

```bash
python tools/request_log_compare.py record /tmp/branch.json
# in a checkout of main:
python tools/request_log_compare.py record /tmp/main.json
python tools/request_log_compare.py compare /tmp/main.json /tmp/branch.json   # must print 0 differing tests
```

New modules must be added to `pyproject.toml` (`[tool.mypy] files`, otherwise
mypy silently skips them) and, if the program needs them, to
`PACKAGE_MANIFEST.txt` (sorted; `test_package_manifest` checks it).

## 8. Release

1. Every change: own branch, own PR; CI green; merge.
2. Run the workflow *Package Bosch Assembly Assistant* (manual dispatch). It
   runs the tests, builds `Bosch_Assembly_Assistant.zip` from
   `PACKAGE_MANIFEST.txt` and commits it to `main`.
3. Check the ZIP: unpack it and compare every listed file with `main`
   (only line endings of `.bat` may differ); no extra files.

## 9. History and references

- Refactoring plan and its reasoning: `docs/handover/Handover_2026-11-08_Refactor.md`
  on branch `docs/handover-2026-11-08`; executed in PRs #13–#33 (step 0: #13–#15, files split: #16–#18, state: #19–#22, old features and prompt: #23, #26, call layer: #27–#29, switches: #30–#32).
- Code before any classification-relevant change: branch
  `archive/pre-refactor-classification` (`44d55c3`).
- The answer prompt was shortened in PR #26 (classification behaviour may
  differ from runs before that PR).
- Research scripts that produced the thesis results live in `../scripts/`
  (PDF, text and image batch classification, evaluation); they use their own
  copy of the connector and are independent of this program.

## 10. Open work

- **Batch classification** in the program: one shared module for the three
  research input modes (PDF, text, image) that sends exactly the requests of
  the research scripts and writes the same result Excel columns, so the
  evaluation scripts in `../scripts/` work unchanged. Planned; waiting for the
  current script versions and prompt files.
- Farm verification of the two switches (model test with both on), then
  decide whether to enable them by default.
- Split the long functions `call_model` (~260 lines), `prepare_coverage`
  (~210), `chat_stream`, `prepare_codebook_profile` (~120 each), proving
  unchanged requests with `tools/request_log_compare.py`.
- Optional long-term memory across chats (after the thesis evaluation, behind
  a switch that is off during evaluation).

Themes: colours are CSS variables (`--c-<hex>` / `--c-<r>-<g>-<b>-<alpha>`) with a dark and a light value at the top of
`static/workbench.css` (evaluation page: its own block in `static/evaluation.html`). New colours: add a variable with both
values instead of a literal colour. White text on accent buttons stays a literal `#fff`.
