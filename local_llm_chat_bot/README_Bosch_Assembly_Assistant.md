# Bosch Assembly Assistant

Local web app for classifying a Baugruppe with a locked Codebook and Bosch Farm
models. It runs only on this computer (`http://127.0.0.1:8765`); source files
never leave it except the excerpts sent to the selected Farm model.

## 1. One-time setup

Short version for a Bosch PC: start **RB Local Proxy Manager**, put the `.env`
(step 3) into this folder and double-click `Bosch_Assembly_Assistant.bat`. If
no suitable Python is found, answer **Y**: it creates a `.venv` here (from
Python or Anaconda) and installs the packages through Px.

1. Python 3.10 or newer (a conda environment or Anaconda is fine).
2. Install the packages into that Python, from this folder (on a Bosch PC with
   RB Local Proxy Manager running; the launcher does this for a new `.venv`):

   ```powershell
   python -m pip install --proxy http://127.0.0.1:3128 -r requirements.txt
   ```

3. Put your Farm key into a file named `.env` in this folder:

   ```dotenv
   BOSCH_FARM_SUBSCRIPTION_KEY=...
   # Only if your Farm address differs from the default:
   # BOSCH_FARM_BASE_URL=https://aoai-farm.bosch-temp.com/api
   # Usually not needed: when the local Px proxy (RB Local Proxy Manager,
   # 127.0.0.1:3128) runs, the program uses it by itself. Only for another
   # proxy, or "direct" on a network without proxy:
   # WORKBENCH_PROXY=http://127.0.0.1:3128
   # WORKBENCH_PROXY=direct
   ```

   `WORKBENCH_PROXY` is the proxy this program uses, even if Windows sets
   another one (for example the company proxy, which needs authentication).
   The model list is `farm_models.json`; models that are not listed can be
   typed under "Other model" (see README).
   Use the local proxy your other Python tools use; `echo $env:HTTPS_PROXY`
   in a terminal where they work shows it.

4. Recommended for scanned Codebook pages: install Tesseract OCR for Windows
   with the German (`deu`) language data. Without it the program still works
   and records that OCR was unavailable.

## 2. Start

Double-click `Bosch_Assembly_Assistant.bat`. It finds a Python with the packages
(`.venv`, `python` on PATH, any conda environment — no `conda activate`
needed), starts the program and opens the browser. There is nothing to
choose: rules, materials, chats, model and language of the last session are
restored. Keep the black window open; closing it stops the program.
Double-clicking again while it runs only opens the page.

Before that it checks that Px (RB Local Proxy Manager, 127.0.0.1:3128) runs:
without it the Bosch proxy refuses Python (error 407) for Farm requests and
package downloads. If Px is missing it asks: R = check again after starting
RB Local Proxy Manager, C = open without Px (models not reachable), Q = quit. No check when
`WORKBENCH_PROXY` is set in `.env`. The window messages are German, English or
Chinese (the program's language, else the Windows language;
`launcher_messages.txt`).

If no suitable Python is found, the window offers to create a private `.venv`
here and install `requirements.txt` once, through Px. The `.venv` can be made
from Python on PATH, the `py` launcher or an Anaconda/Miniconda installation.

Desktop icon: right-click `Bosch_Assembly_Assistant.bat` → *Send to* → *Desktop
(create shortcut)*. Options for the shortcut target or the command line:

| Option | Meaning |
|---|---|
| `--port 8877` | Use another local port |
| `--env-file "C:\path\x.env"` | Use another configuration file |
| `--no-browser` | Do not open the browser |

To force a specific Python, set the environment variable `WORKBENCH_PYTHON` to
its full `python.exe` path.

## 3. Where your data is kept

Settings, locked rules, material caches and chats are stored in the
`AI_Bot_State` folder inside this program folder, wherever it is unpacked. The
status card (*Material cache & audit → View*) shows the folder in use.

When updating, unpack the new version over the existing folder (or copy
`AI_Bot_State` and `.env` into the new folder) to keep everything.
Coming from the earlier *Baugruppen_Classifier* folder: copy its `AI_Bot_State`
folder and `.env` into the new `Bosch_Assembly_Assistant` folder. To store
the data elsewhere, set the environment variable `WORKBENCH_STATE_DIR`.

## 4. How materials are read

Confirming materials only reads and indexes files locally (no model call).
The first classification question pre-reads each file once with the model and
caches the summary:

- Text is read together with pictures: CAD screenshots, DFC structure images
  (with their OCR), and drawing pages. At most 5 pictures / 2.4 MB per call.
- PDFs up to 20 pages are read completely. Longer PDFs read 15 chosen pages:
  the first 3, pages with part numbers from the BOM, pages with words from the
  classification rules, up to 3 graphic pages, then the pages with most text.
  The file name does not matter. *Read all pages* in the scan status reads the
  rest.
- Each summary names the document type and keeps part numbers and parameters
  with units and page labels.

The scan report and scan status show for every file how many pages it has,
which pages were read and why, and how many pictures were used.

## 5. Keeping model prices current

Costs are estimates. To use the current BMF prices, open the Docupedia page
*Bosch Model Farm → Pricing*, press Ctrl+S and save it as HTML directly into
this folder (next to `chat_workbench.py`; the `_files` folder Chrome creates
is not needed). Restart the program. *Material cache & audit → View* then shows
"Price list: saved Docupedia page … (date, N models)". Models missing on the
page keep the bundled prices from `model_pricing.json`; rows priced in EUR are
ignored. If the page cannot be read, the bundled prices stay in effect and the
status card says so. To return to the bundled prices, delete the saved page.

## 6. Files

| File | Purpose |
|---|---|
| `Bosch_Assembly_Assistant.bat` | One-click start (Windows) |
| `chat_workbench.py` | Web app and server |
| `workbench_frontend.py`, `static/` | Browser page (HTML, CSS, JavaScript) |
| `workbench_rules.py` | Rule file parsing helpers |
| `workbench_materials.py` | Material reading plan and pre-read groups |
| `workbench_classification.py` | Rule evidence and answer validation |
| `workbench_model_calls.py`, `workbench_messages.py`, `workbench_models.py` | Model-call accounting, interface messages, API request models |
| `workbench_state_files.py` | Format versions and migrations of the state files |
| `workbench_session.py` | Type of the active session |
| `workbench_tasks.py` | Model slot: one model task at a time, stoppable by ID |
| `workbench_startup.py` | Start options and checks |
| `code_chat_agent.py` | Prompts, session state, pricing |
| `local_document_library.py` | Local reading of PDF, Word, Excel, images, OCR |
| `llm_connector_with_prompt_caching.py` | Bosch Farm model connection |
| `request_runtime.py` | Time limits and Stop |
| `release_safety.py` | Usage accounting and safety checks |
| `workbench_i18n.py`, `workbench_i18n.json` | Interface languages (ZH / EN / DE) |
| `model_pricing.json` | Bundled prices for the cost estimate |
| `price_page.py` | Reads a saved Docupedia pricing page |
| `requirements.txt` | Python packages |

Never share or commit `.env`.

## 6a. Batch classification (command line)

Classifies all selected Baugruppen of an Excel dataset and writes one result
file per run, like the thesis scripts. In a terminal in this folder (with the
same Python as the program):

```powershell
python batch_classification.py --mode pdf --input-excel "C:\...\Experiment_Dataset.xlsx" `
  --prompt-file "C:\...\prompts\P1.txt" --model gemini-2.5-pro --runs 1
```

- `--mode image` reads the images in each Data_Folder_Path; `--mode text`
  needs `--text-input-dir` (one `<SAP-Nummer>.txt` per Baugruppe).
- `--runs 10` repeats the whole run ten times (one file per run).
- All rows of the Excel file are classified.
- A Baugruppe without a predicted label (for example a Farm error) is sent
  again automatically, up to 2 extra rounds (`--retry-rounds`).
- Baugruppen still without a label are listed at the end with their folder
  path, and in the sheet `Missing_Labels` of the result file: check these
  folders, then run `--resume <result file>`.
- If a run stops, `--resume <result file>` continues it; rows with a label are
  not sent again.
- Results go to `outputs\`, the log to `outputs\logs\`.

## 6b. Evaluation (command line)

```powershell
python evaluation.py --gt "C:\...\R1.md" --results "C:\...\outputs" --out "C:\...\Auswertung_R1" --labels de
```

- `--gt`: ground truth as Markdown table (R1.md) or Excel file.
- `--results`: result files or folders (all `.xlsx` inside are read).
- Runs of the same model, prompt and input mode are evaluated together.
- Output folder: Excel with all numbers and confusion matrices, an SVG
  figure, the bootstrap values and the bootstrap draws.
- Empty predictions are listed with their folder: re-run them first with
  `batch_classification.py --resume <result file>`.

## 6c. Batch & evaluation page

Click **Batch & evaluation** in the top bar (opens in a new tab).

0. **Batch classification**: choose the dataset Excel, input (PDF, image or
   text), rule file and model, set the runs and click Start. The rule file is
   your prompt (.txt) or a codebook (.docx, .pdf, .md); for a codebook click
   "Find classes in the rules" and check the class list first. The progress,
   the log and the Baugruppen still without a label (with their folder) are
   shown; Stop ends after the current requests. "Continue" next to a result
   file sends only its rows without a label; "Evaluate these files" opens the
   evaluation with the new files.

1. **Ground truth**: under "Import a ground truth" choose R1.md or an Excel
   file and import it. Change a class with the drop-down, click further labels
   to allow them, tick "Excluded" to leave a Baugruppe out. Save, or save as a
   new version (e.g. "R2"). Every change is in the change log. Export as .md
   or .xlsx.
2. **Evaluation**: choose the version, add result folders or files, click
   "Check files". Empty predictions are listed with their folder; re-run them
   first with `--resume` if possible. Then click "Evaluate". Download the
   figure as PNG or SVG and the Excel file below the results.

## 6d. Search method (chat)

The materials panel has the switch **Search method**:

- **BM25 (default)** looks for words and part numbers, on this computer only.
- **BM25 + vectors** also finds passages in other words and drawings with
  hardly any text. The selected material is sent to an embedding model on
  Bosch Farm (`gemini-embedding-2`, otherwise `gemini-embedding-001`), each
  file once; the vectors are kept in `AI_Bot_State/vectors`. If the Farm
  refuses, BM25 goes on alone. The cost is not part of "Tokens & cost".

To check by hand whether your key may use these models:

```powershell
python vector_search.py
```

## 7. Common problems

First look at the start window or `AI_Bot_State/logs/assistant.log`: it shows the technical cause of every failed request (for example a proxy that refuses the connection), without keys or document content.

| Problem | Fix |
|---|---|
| Missing Python packages | Run `python -m pip install -r requirements.txt` with the Python shown in the black window. |
| No Farm key | Create `.env` as above, then start again. |
| Port in use | The program is probably running already: open `http://127.0.0.1:8765`. Otherwise start with `--port 8877`. |
| Page says it is out of date | Another tab changed the session; press F5. |
| Slow models | Increase `WORKBENCH_RESPONSE_TIMEOUT_SECONDS` (default 300) in `.env` and restart. |
| Turning Gemini/Claude streaming off | On by default (falls back automatically if Farm refuses it). To switch it off, add `WORKBENCH_FARM_STREAMING=0` to `.env` and restart. |
| Turning native structured output off | On by default (falls back automatically if Farm refuses it). To switch it off, add `WORKBENCH_STRUCTURED_OUTPUT=0` to `.env` and restart. |
