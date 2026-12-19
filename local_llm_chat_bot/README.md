# Bosch Assembly Assistant — developer notes

The downloadable `Bosch_Assembly_Assistant.zip` (repository root) contains only the
Bosch Assembly Assistant web app (files listed in `PACKAGE_MANIFEST.txt`; see
`README_Bosch_Assembly_Assistant.md`). Continuing the code: start with
`HANDOVER.md` (architecture, model-call layer, switches, tests, release).

Download the complete `local_llm_chat_bot` folder anywhere on your Bosch computer.
Use Python 3.10 or newer and keep the complete folder together, including all
Python/JSON files and requirements.txt. The graphical workbench also needs
chat_workbench.py with its workbench_*.py modules, the static/ folder (browser page),
workbench_startup.py, workbench_i18n.py/workbench_i18n.json,
request_runtime.py, release_safety.py, code_chat_agent.py and
local_document_library.py.

## Recommended Bosch-computer setup and later updates

This downloads only this folder, while preserving the normal `git pull` update
workflow. In VS Code's PowerShell terminal, run these commands once:

```powershell
cd $env:USERPROFILE\Documents
git clone --filter=blob:none --no-checkout https://github.com/XiaguGHW/RepoMA.git BoschTools
cd .\BoschTools
git sparse-checkout init --cone
git sparse-checkout set local_llm_chat_bot
git checkout main
```

The resulting structure is deliberately short:

```text
Documents
└── BoschTools
    └── local_llm_chat_bot
```

For every later update, run only:

```powershell
cd $env:USERPROFILE\Documents\BoschTools
git pull
```

Then start the graphical workbench:

```powershell
cd .\local_llm_chat_bot
python -m pip install -r requirements.txt
python .\chat_workbench.py
```

### One-click start (no VS Code needed)

After the packages are installed once, double-click `Bosch_Assembly_Assistant.bat` in
the `local_llm_chat_bot` folder. It starts the Bosch Assembly Assistant,
opens `http://127.0.0.1:8765` in the default browser and restores rules,
materials, chats, model and language. Keep the black window open; closing it stops the
Workbench. Double-clicking again while it runs only opens the browser page.

For a desktop icon: right-click `Bosch_Assembly_Assistant.bat` → *Send to* → *Desktop
(create shortcut)*. Flags: `--port`, `--env-file`, `--no-browser`.
No workspace needs to be chosen; settings, rules, materials and chats are kept
in `AI_Bot_State` inside the program folder (override: `WORKBENCH_STATE_DIR`).

The launcher finds a Python that has the Workbench packages by itself, in this
order: `WORKBENCH_PYTHON` (a full path to `python.exe`), the Python used last
time, a `.venv` next to or above the folder, `python` on PATH, every conda
environment registered in `%USERPROFILE%\.conda\environments.txt`, the usual
Anaconda/Miniconda/Miniforge folders, then `py -3`. A conda environment is used
directly — no `conda activate` needed. The choice is remembered in
`AI_Bot_State\python_path.txt`. If nothing suitable exists, the window offers to
create a private `.venv` in the folder and install `requirements.txt` once.

Put your existing Farm `.env` file in this downloaded tool folder (or provide
its location with `--env-file`). Do not put its secret into any Python file:

```dotenv
BOSCH_FARM_SUBSCRIPTION_KEY=...
# Optional if your Farm base URL differs from the connector default:
BOSCH_FARM_BASE_URL=https://aoai-farm.bosch-temp.com/api
```

### GUI startup, configuration and recovery

The GUI listens only on `127.0.0.1`, on port `8765` by default. Its default `.env`
and `AI_Bot_State` are resolved beside the program, independently of the current
terminal directory or selected workspace/BG. It never creates a default `.env`
or state directory in a selected BG source folder.

For example, from another directory in PowerShell, using the
`Documents\Python_Projects\BoschTools` layout:

```powershell
python "$env:USERPROFILE\Documents\Python_Projects\BoschTools\local_llm_chat_bot\chat_workbench.py" `
  --env-file "C:\path with spaces\Farm ü.env" `
  --port 8877
# Open http://127.0.0.1:8877
```

`--env-file` selects an existing UTF-8 file (a UTF-8 BOM is supported). Relative
paths use the launch directory; the default always uses the program directory.
An explicitly selected missing/unreadable file fails with recovery instructions,
even if an environment key exists. Existing process environment variables take
precedence over dotenv values. On a successful config-file change, values loaded
from the previous file are replaced; failed changes restore the previous runtime
environment and active session. No key is printed, returned by the GUI or saved
in session/settings files. Keep keys in the config file or process environment,
never in command arguments.

The configuration file actually used (default `.env`, or the `--env-file`
path) and any file named `*.env`/`.env*` are never readable, diffable or
writable by the model, even when they lie inside the selected workspace. The
active Farm key is also replaced with `[redacted]` in every prompt, streamed
preview, answer, change plan and saved conversation, if it appears in any file.

The GUI does not need an env-file picker. Setup, model tests and diagnostics use
the selected application config. After editing that file, reopen the workspace
to apply it to the active connector; diagnostics/model probes can inspect the
updated file without changing an existing session. For API callers only, a
nonempty `/api/setup` `env_file` overrides the application file for successful
setup; later empty values retain it until restart. Pass the CLI flag again on
restart when using a custom file. GUI `state_dir` overrides are rejected;
application state remains beside the program.

Run `python .\chat_workbench.py --help` for supported flags. Unknown options,
invalid ports and `--host` are rejected, rather than silently starting a server.
Help/argument validation works even before dependencies are installed.

| Failure | Recovery |
|---|---|
| Python/dependency missing or broken | Select Python 3.10+, then install requirements.txt with that interpreter. The error prints a command using its exact executable (PowerShell syntax on Windows). Keep the complete downloaded folder together. |
| Config missing/unreadable or no Farm key | Create/fix the selected UTF-8 env file with BOSCH_FARM_SUBSCRIPTION_KEY or BOSCH_FARM_API_KEY, then retry/restart with the same `--env-file`. A default missing .env is allowed when a process environment key exists. |
| Invalid Farm URL | Set BOSCH_FARM_BASE_URL to an HTTP(S) URL without embedded username/password. |
| State directory/file locked or not writable | Check permissions, available space and file locks. If necessary, close Workbench and move the complete program folder to a writable location before restarting. Do not put state in a BG source folder. |
| Port already in use | If it is an existing Workbench instance, open its local URL. Otherwise choose another port, for example `--port 8877`. A different service on that port is not a Workbench instance. |

### Request time limits and Stop

Model calls are bounded so a stalled request cannot block the workbench, but the
defaults leave room for real multimodal work. Override any value in the same
`.env` file (or the process environment) and restart:

| Variable | Default | Allowed | Meaning |
|---|---:|---:|---|
| `WORKBENCH_RESPONSE_TIMEOUT_SECONDS` | 300 | 0.05–3600 | Wait for one complete response. Gemini/Claude send nothing until they finish generating (unless `WORKBENCH_FARM_STREAMING` is on; then it bounds each wait for the next chunk). |
| `WORKBENCH_READ_TIMEOUT_SECONDS` | 60 | 0.05–600 | Maximum silence between chunks of a streamed response. |
| `WORKBENCH_REQUEST_TIMEOUT_SECONDS` | 3600 | 0.1–14400 | Whole user operation, e.g. all Codebook pages plus merge, or all material summaries plus the answer. |
| `WORKBENCH_CONNECT_TIMEOUT_SECONDS` | 15 | 0.05–60 | TCP/TLS connection and proxy tunnel setup. A timeout here means the request was never sent, so it is retried. |
| `WORKBENCH_MAX_ATTEMPTS` | 3 | 1–3 | Attempts for connection failures and HTTP 429/5xx. |
| `WORKBENCH_RETRY_BACKOFF_SECONDS` | 1 | 0–5 | First retry delay (doubles per retry). |

A response that exceeds `WORKBENCH_RESPONSE_TIMEOUT_SECONDS` is reported, and is
never sent again automatically, because the provider may still be generating
and billing it. Increase the value if a model regularly needs longer. The Stop
button also stops Codebook preparation, material pre-reading, model comparison
and dossier rebuilding. Stopped work saves no profile, report or answer.
Usage that was already consumed is still counted.

### Parallel pre-read

The pre-read sends up to three group requests at the same time
(`WORKBENCH_PREREAD_PARALLEL`, 1–4, default 3; `1` = one after another). It
sends exactly the same requests as reading one by one, and applies the answers
in file and group order, so notes, failures, split halves, merged summaries,
usage and cost do not change — only the waiting time. Groups that need to be
read in halves and the per-file merges follow afterwards, one at a time. Stop
lets requests already on their way finish and starts no new ones. Lower the
value if Farm answers with HTTP 429 (too many requests).

### Runtime log

The start window shows a live log, and the same lines go to
`AI_Bot_State/logs/assistant.log` (2 MB, five older files kept; the path is
printed at start). At start it records the Farm endpoint, the proxy variables
the program sees (credentials removed) and the two switches. Every Farm request
writes one line with model, endpoint, result, duration and tokens; every failed
attempt writes the full technical cause, e.g. `ProxyError … Tunnel connection
failed: 407 Proxy Authentication Required`. Failed questions, pre-read groups,
Codebook jobs and model tests are logged too. Prompts, document text, answers
and keys are never written. `WORKBENCH_LOG_LEVEL` = `DEBUG`, `INFO` (default),
`WARNING` or `ERROR`.

### Proxy

Model requests use the usual `HTTPS_PROXY`/`HTTP_PROXY`/`NO_PROXY` variables.
Variables set by Windows take precedence over `.env`, except one:
`WORKBENCH_PROXY=http://host:port` in `.env` replaces `HTTPS_PROXY` and
`HTTP_PROXY` for this program only. Use it when Windows points every program
at a proxy that needs Windows authentication (model test: `407 Proxy
authentication required`) while a local authenticating proxy (e.g.
`http://127.0.0.1:3128`) works. The start window shows which proxy is used.

Order in which the proxy for Farm calls is chosen (once per run):

1. `WORKBENCH_PROXY` in `.env`: that address; `WORKBENCH_PROXY=direct` means
   no proxy at all (also not the one Windows sets).
2. A system `HTTPS_PROXY` that already points to this computer
   (`127.0.0.1`/`localhost`, any port): kept.
3. The local Px proxy of the RB Local Proxy Manager (`127.0.0.1:3128`)
   accepts connections: used from the first request (one log line says so).
   PCs with a PAC script never get a 407, so waiting for one does not work.
4. Otherwise the system proxy, or a direct connection.

If Px starts later, a 407 from the company proxy still switches to it for the
rest of the run. HTTP 502/504, timeouts or no connection through a local proxy
log a hint: check VPN / company network, or set `WORKBENCH_PROXY=direct`.

### Models (`farm_models.json`)

The model menus (chat, comparison, batch) and both connectors read
`farm_models.json`: per maker group (Anthropic, Google, OpenAI, open models)
the model ID, label and Farm endpoint (`vertex`, `azure`, `vertex-openai`,
`vllm`), plus where needed the URL ID (`path_id`) and the request name
(`model`, case-sensitive on vLLM). The Farm list changes often: edit the
file (it is read again when it changes) or choose "Other model" and type
`<endpoint>:<id>=<request name>`, e.g. `vllm:glm-5.4=GLM-5.4`. Unlisted IDs
are placed by name (gemini/claude → Vertex, `-maas`/`-oss` → Vertex
OpenAI-compatible, glm/qwen → vLLM, gpt/o1/o3/llama/deepseek → Azure).

### Gemini/Claude streaming (on by default)

Every Gemini and Claude request goes to
the streaming endpoint (`:streamGenerateContent?alt=sse`, `:streamRawPredict`)
instead of waiting for one complete response. The answer preview then fills in
while the model writes, and the connection carries data during long requests.
Completeness rules do not change: a stream without its finish event, or one
that stops at the output limit, is never accepted as a result and never sent
again automatically. If Farm refuses a streaming endpoint (HTTP 400/404/405/501,
nothing generated), the same request is sent once as a complete one and that
model uses complete responses for the rest of the run ("Farm rejected
streaming"). The wait for the first and every later chunk uses
`WORKBENCH_RESPONSE_TIMEOUT_SECONDS`, as for complete responses. The model test
shows whether a model streamed natively. OpenAI-compatible models already
stream and are not affected by this switch. `WORKBENCH_FARM_STREAMING=0` in
`.env` switches it off (complete responses only).

### Native structured output (on by default)

Answer, classification-repair
and comparison requests carry a JSON Schema in addition to the prompt's JSON
instructions: Gemini `responseSchema` (with `responseMimeType`), a forced
Claude tool call, or an OpenAI-compatible `json_schema` response format. The
schema fixes the answer/classification shape, the locked class names and rule
IDs (up to 200 each) and the confidence values; the local validation still
checks every value. Codebook preparation, pre-reading and the dossier never
send a schema. If an endpoint refuses the schema (HTTP 400/422, nothing was
generated), the request is sent once more without it and that model skips the
schema for the rest of the run. With the switch on, the model test sends one
more tiny request with a schema and reports "Structured output: native",
"refused by Farm" or "accepted, but the reply was not the requested JSON".
`WORKBENCH_STRUCTURED_OUTPUT=0` in `.env` switches it off.

### Batch classification (thesis scripts rebuilt)

`batch_classification.py` classifies many Baugruppen in one run (PDF, image
or text input) and writes the result sheet ("Sheet1") of the thesis scripts.
`batch_requests.py` sends the requests exactly like the thesis connector (no
streaming, no response schema, same attachments, order, parameters, retries
and request-size reduction). Specification and the scripts' quirks:
`docs/batch_classification_spec.md`.

```powershell
python batch_classification.py --mode pdf --input-excel input\Experiment_Dataset.xlsx `
  --prompt-file prompts\P1.txt --model gemini-2.5-pro --runs 10
```

Options: `--mode pdf|image|text`, `--sheet-name` (Experiment_Dataset),
`--temperature` (0.0), `--max-output-tokens` (10000), `--max-workers` (4),
`--text-input-dir` (text mode: `<SAP-Nummer>.txt`, else `<Teamcenter>.txt`),
all rows by default (`--prompt-engineering-only` / `--exclude-prompt-engineering`
need the prompt_engineering column), `--max-rows`, `--runs N` (one file per run,
`_runNN` in the name), `--retry-rounds` (2: rows without a predicted label are
sent again after each run), `--resume <result.xlsx>` (sends only rows without a
label), `--output-dir` (outputs; log in `outputs/logs`). The key and proxy come
from `.env` like the Workbench.

Rows still without a label after the retry rounds (request error, invalid
answer, no input files, too large) are listed with SAP number, folder path and
status in the sheet `Missing_Labels` of the result file and on the console.

Deliberate differences from the scripts: real line breaks in every mode, an
empty name is sent empty (not "nan"), request errors are "ERROR: ..." instead
of SUCCESS, an answer without a class label is "CHECK: answer has no class
label", automatic retry rounds, no evaluation sheets (evaluation follows as a separate step).

### Evaluation (thesis evaluation ported)

`evaluation.py` evaluates result files against a ground-truth version (R1.md
or an Excel file with SAP-Nummer, Teamcenter, Ground Truth, Weitere zulässige
Ground Truth) and gives the numbers of `scripts/17_pdf_metrics/evaluate_r1.py`
(`tests/test_evaluation_parity.py` compares every value).

```powershell
python evaluation.py --gt "C:\...\R1.md" --results "C:\...\outputs" --out "C:\...\Auswertung_R1" --labels de
```

- Groups: Run_Model + Prompt_Config + input mode (`--group-by`, e.g.
  `model,prompt,mode,folder`). Batches: result files with the same
  Baugruppen; several batches give one overall result plus one per batch,
  from the same stratified bootstrap draws (`--no-stratify` to switch off).
- Statistic: per run (thesis) when all batches have the same run count,
  otherwise per BG (`--statistic auto|per-run|per-bg`).
- Output: `Evaluation_<GT>.xlsx` (overview, values with percentile CI, runs,
  stability, checks with empty predictions and their folder, confusion
  matrices `KM_`/`KMS_` via `--matrix mean|sum|both|none`),
  `Evaluation_<GT>_confusion.svg` (supervisor style), `Bootstrap_Werte_<GT>.csv`
  (all 2000 values) and `Bootstrap_Ziehungen_<GT>_<n>BG_<hash>.csv` (draws,
  reused next time). `--labels en` (MAS, RU, ...) or `de` (LE, RE, ...).

### Colour themes

Dark (default), light or "System" in the top bar next to the language. Every
colour is a CSS variable (`--c-…`, defined at the top of `static/workbench.css`
for `:root` and `html[data-theme="light"]`); the accents follow the Bosch
palette (blue #007BC0, turquoise #18837E, green #00884A, red #ED0007 only for
errors) and a thin Bosch colour bar sits on top of the page. The choice is
stored in the browser (`workbench.theme`) and also used by the evaluation page;
confusion-matrix figures stay white.

### Batch & evaluation page

The top bar link "Batch & evaluation" opens `/evaluation` (`evaluation_page.py`,
`static/evaluation.html`) with three tabs:

- Batch classification: the options of `batch_classification.py` in a form
  (list to classify (Excel), sheet, file type used, text folder, rule file, model, output
  folder, resume file, runs, temperature, output tokens, parallel requests,
  max. re-runs of rows without a label, max rows; the page always classifies all
  rows, the prompt_engineering selection stays in the CLI). One job at a time in a background
  thread; progress, stop, log, Baugruppen without a label with their folder,
  result files, each with its state ("complete" or "n rows without an answer")
  and a "Re-run missing rows" button that starts the same job again on that file
  (resume, one run). A result file from an earlier session is chosen under the
  collapsed "Re-run an earlier result file" (same state shown; runs fixed to 1;
  warning when the file's model differs). Key, endpoint and proxy come from the
  active `.env` like the chat.

  Rule file (`rule_files.py`): .txt, .md, .docx or .pdf, sent as the system
  prompt like the thesis scripts did. A file that asks for `class_label` itself
  (the thesis prompts P1-P4) is sent unchanged. Otherwise the page needs a class
  list ("Find classes in the rules": one model request per file content, cached
  in `AI_Bot_State/rule_classes/`; every name is checked against the rule text
  and can be edited) and the program appends the JSON answer format with those
  classes. CLI: `--rule-file` (= `--prompt-file`) and `--classes "A;B;C"`.

- Ground truth: import R1.md or an Excel file as a named version, change the
  class, further allowed labels or exclusion per Baugruppe, save (change log
  with time, before, after, note) or save as a new version, export `.md`
  (R1.md format) or `.xlsx`.
- Evaluation: choose a version and result files or folders, check the files
  first (groups, batches, runs, empty predictions with their folder), then
  evaluate: overview, figure (download SVG or PNG, drawn in the browser),
  runs, stability, checks, Excel and bootstrap CSV.
- Data: `AI_Bot_State/evaluation/` (`ground_truth/`, `draws/`, `results/`).

### Evidence labels

Citations name the exact source. A file inside a subfolder of the selected
material folder is cited with its relative path (`sub1/notes.txt`), so
same-named files stay distinguishable. Text, Markdown and Word files longer
than one chunk are cited per section (`notes.txt — section 2/5`), CSV files
by row range, PDFs by page and Excel by sheet and rows. Indexes created by
older versions are re-read locally once to get these labels (no model call).

`AI_Bot_State/`, the terminal chat folders, any `*.env` file and
`*_ai_updated*` Excel copies are listed in `.gitignore`; keep them out of
commits even if you work inside a git checkout.

### Several tabs or windows

The workbench has one active session. Every page sends the session/context it
displays; if another tab has since switched the session, materials, rules or
model, actions from the older page are refused with "This page is out of date"
and nothing is run or changed. Reload that page (F5) to continue with the
current state. Stop still works from any page.

Startup checks are local and never contact Farm. Dependency/configuration/state
or port failures exit nonzero with instructions. The port check is advisory;
a later Uvicorn bind failure also prints recovery instructions. Native Windows
ACL/locking and real Bosch connectivity still require separate local verification.

The automated test environment, pinned test tools, commands and known static
findings are documented in [TESTING.md](TESTING.md). No release ZIP is generated
by running those tests.

Install the listed packages once in the Python environment that already uses
your Bosch proxy, from inside the downloaded tool folder:

```powershell
python -m pip install -r requirements.txt
```

### Codebook OCR（建议安装）

Codebook 的准备会保留 PDF 原生文字、生成整页高清图，并尝试以
Tesseract OCR 读取扫描页。Python 依赖会随 `requirements.txt` 安装；在
Windows 上还需安装本机的 Tesseract 程序及 German (`deu`) language data。
如果它不可用，界面仍会完成原生文字 + 页面图片 + 多模态解析，并在
锁定的 `codebook_profile.json` 中明确记录该页 OCR 不可用，而不会悄悄把
OCR 当作已经成功。

## Bosch Farm model catalogue (confirmed 2026-10-23)

Use the **Model ID** exactly as listed below. In particular, `Claude Haiku
5.5` is `claude-haiku-5-5`, not `claude-haiku-5.5`; the latter produces a
Farm `HTTP 404` because that model does not exist at the Anthropic Vertex
endpoint.

| Publisher | Model name | Model ID |
|---|---|---|
| Anthropic | Claude Opus 5 | `claude-opus-5` |
| Anthropic | Claude Opus 4.8 | `claude-opus-4-8` |
| Anthropic | Claude Opus 4.7 | `claude-opus-4-7` |
| Anthropic | Claude Opus 4.6 | `claude-opus-4-6` |
| Anthropic | Claude Opus 4.5 | `claude-opus-4-5@20251101` |
| Anthropic | Claude Sonnet 5.5 | `claude-sonnet-5-5` |
| Anthropic | Claude Sonnet 5 | `claude-sonnet-5` |
| Anthropic | Claude Sonnet 4.6 | `claude-sonnet-4-6` |
| Anthropic | Claude Sonnet 4.5 | `claude-sonnet-4-5@20250929` |
| Anthropic | Claude Haiku 5.5 | `claude-haiku-5-5` |
| Anthropic | Claude Haiku 4.5 | `claude-haiku-4-5@20251001` |
| Google | Gemini 3.7 Flash | `gemini-3.7-flash` |
| Google | Gemini 3.6 Flash | `gemini-3.6-flash` |
| Google | Gemini 3.5 Flash | `gemini-3.5-flash` |
| Google | Gemini 3.5 Flash-Lite | `gemini-3.5-flash-lite` |
| Google | Gemini 3.1 Flash-Lite | `gemini-3.1-flash-lite` |
| Google | Gemini 2.5 Pro | `gemini-2.5-pro` |
| Google | Gemini 2.5 Flash | `gemini-2.5-flash` |
| Google | Gemini 2.5 Flash-Lite | `gemini-2.5-flash-lite` |
| Google | Gemini 3.1 Flash Image (Nano Banana 2) | `gemini-3.1-flash-image` |
| Google | Gemini 2.5 Flash Image (Nano Banana) | `gemini-2.5-flash-image` |
| Google | Gemini Embedding 2 | `gemini-embedding-2` |
| Google | Gemini Embedding 1 | `gemini-embedding-001` |
| Mistral AI | Mistral OCR 2 (25.05) | `mistral-ocr-2505` |
| Endpoint #3 | DeepSeek R1 (0528) | `deepseek-r1-0528-maas` |
| Endpoint #3 | Llama 3.3 70B | `llama-3.3-70b-instruct-maas` |
| Endpoint #3 | GLM-5 | `glm-5-maas` |
| Endpoint #3 | GLM-4.7 | `glm-4.7-maas` |

The workbench's normal model list deliberately contains the common **chat**
models; choose **Other** and paste any other exact ID. The catalogue is a Farm
availability list, not a statement that every item fits the current chat
connector: embedding models cannot answer chat prompts, image models have a
different output use case, and `mistral-ocr-2505` needs a dedicated OCR
connector (it is not currently routed by this chat tool). The pricing file
recognises the exact current IDs for the chat models where a price is already
configured; it does not invent prices for models whose Farm pricing is unknown.
