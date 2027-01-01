# Bosch Assembly Assistant – User guide

As of 1 January 2027

## What the program does

The Bosch Assembly Assistant classifies assemblies (BG) with Bosch Farm language models, following a fixed set of classification rules. It runs only on your computer at `http://127.0.0.1:8765`; only the text and pictures sent to the chosen Farm model leave it.

## Installation and start

You need Windows, Python 3.10 or newer (Anaconda is fine), a Bosch Farm subscription key and, on a Bosch PC, the RB Local Proxy Manager.

**One-time setup**

1. Unpack `Bosch_Assembly_Assistant.zip` into a normal folder, not into Downloads and not a temporary or OneDrive-synced folder (the program may not start there), and do not start it from inside the zip window. For example `Documents\Bosch_Assembly_Assistant`. The folder then looks like this:

   - `Bosch_Assembly_Assistant.bat`: starts the program. This is the only file you double-click.
   - Folder `program`: all program files. Do not rename it, and keep it next to the .bat file.
2. Open the file `.env` in the folder `program` with VS Code (or another text editor) and enter your key after `BOSCH_FARM_SUBSCRIPTION_KEY=`, then save. The line then looks like this:

   ```
   BOSCH_FARM_SUBSCRIPTION_KEY=your-key
   ```
3. **Open the RB Local Proxy Manager (Bosch PC), click Execute and leave it running**. Without it, the Bosch proxy refuses the program (error 407).
4. Double-click `Bosch_Assembly_Assistant.bat`. If no suitable Python is found, answer **Y**: the window creates a private Python environment in the folder `program` and installs the packages once.

**Daily use**

1. Open the RB Local Proxy Manager, click Execute and leave it running; then double-click `Bosch_Assembly_Assistant.bat`.
2. Keep the black command window open (it opens with the .bat file and shows the program’s log): closing it stops the program. The program also stops by itself about 30 seconds after you close its last tab. Tabs of other websites do not count, and it never stops while a request or batch run is still working.

**Tips**

- For a desktop icon, right-click `Bosch_Assembly_Assistant.bat` → *Send to* → *Desktop (create shortcut)*.
- **Where your data is kept:** settings, rules, chats and reference labels are stored in the folder `program\AI_Bot_State`. Before you pass the program on, delete this folder, `outputs` and the key in `.env`.
- **Prices:** the costs under Tokens & cost use the prices as of \[day\] December 2026. To update them:
  1. Open the Docupedia page Pricing - Bosch Model Farm in the browser: \[URL\]
  2. Press Ctrl+S and choose the type “Webpage, HTML only”.
  3. Put the saved .html file into the folder `program` and replace the old Pricing .html. The program uses the new prices from its next start.
- **Model menu:** the menu comes with a built-in model list. If a saved Model Endpoint Reference page is in the folder `program`, models that are new on the page are added to the menu automatically. The line *Model list* under Tokens & cost shows which page is used, its date and how many models it added. To update it:
  1. Open the Docupedia page Model Endpoint Reference in the browser: \[URL\]
  2. Press Ctrl+S and choose the type “Webpage, HTML only”.
  3. Put the saved .html file into the folder `program`, replace the old Model Endpoint Reference .html and restart the program.

## Chat: classify one BG

<img src="images/en-01-chat.png" alt="Chat window" width="600">

*① Switch between Chat and Batch & evaluation · ② Classification rules and Documents to classify (Manage) · ③ Single model / Several models, current model, Test connection (click it after every start; green dot = Bosch Farm reachable since this start) · ④ Question field, Send and Stop · ⑤ Export chat · ⑥ Colour theme and language · ⑦ Document scan status → View: pages per file, which were read and why; Read all pages reads the rest of a long PDF · ⑧ Tokens & cost → View: tokens and estimated cost of the last request and of the whole chat · ⑨ Start classification (later: Classify again)*

Steps 1 and 2 can be done in either order. Ordinary questions need no rules; a classification needs locked rules.

**1. Classification rules (once)**

1. Card *Classification rules* → **Manage**; keep the suggested rule-parsing model (①).
2. Click **Browse** and choose the rules file (PDF, DOCX or TXT) (②), then click **Prepare classification rules** (③).
3. Check the prepared rules, then click **Confirm and lock these classification rules**. They stay in use for later chats until you choose another file.

<img src="images/en-02-rules.png" alt="Classification rules panel" width="600">

*① Model that prepares the rules · ② Rules file and Browse · ③ Prepare classification rules*

**2. Documents to classify**

1. Card *Documents to classify* → **Manage** → **Folder** (the BG folder) or **File** (a single file).
2. Tick the files you need in the file tree and click **Confirm selected materials**.
3. Nothing is sent yet: confirming only reads the files on your computer. The window then closes by itself; the scan report opens only if a file could not be read.

<img src="images/en-03-materials.png" alt="Documents panel" width="600">

*① Path and Folder / File buttons · ② Tick the files or BG folders · ③ Confirm selected materials*

**3. Ask**

1. Choose the model at the bottom (*Current model*). **Test connection** checks it.
2. Click **Start classification** (⑨), or type a question and click **Send** (Enter sends, Shift+Enter starts a new line). While the program works, Send becomes a red **Stop**, which cancels the request.
3. The first classification question reads each document once with the model (this takes longest); later questions reuse that summary.

**Several models side by side:** click **Several models**. The current model is added automatically; **+ Add model** adds more, up to four in total, and × removes one. Every question then goes to all chosen models and their answers appear next to each other.

<img src="images/en-04-several-models.png" alt="Several models" width="600">

*① Several models · ② Chosen models (× removes one) · ③ + Add model*

**Good to know**

- The chat is named after the BG; the class is added after the first classification, for example *BG\_1001 · Rotationseinheit*.
- Results stay in the chat after you reload the page or restart the program. A running request also continues when you reload the page. If you choose another folder, a new chat starts; the old one stays in the list on the left.
- A result marked *Old rules* was made before the rules were changed: click **Classify again**.
- The button at the top right of an answer copies it.

## Batch & evaluation

### 1. Batch classification: classify many BG from an Excel list, in one or more runs

1. Click **Download Excel template** (①) and fill in one row per BG; delete the two grey example rows. The second sheet of the template explains every column; the Ground Truth column is used only as reference labels and is never sent to the model.
2. In **List to classify (Excel)** (②) choose the filled template, then choose **File type used** (③), the **Model** (④) and the **Rule file** (⑤). After you choose the rule file, the chosen model reads it and extracts its classes (a spinner shows this). A window with the rules and classes then opens: check them, edit them if needed and click **Lock and use**. **View / edit** (⑧) opens the window again.
3. For a first test set **Max rows** to 5 and keep the other numbers at their defaults; click **Start** (⑦). Start needs locked classes. If something is missing, a list shows all problems at once and the fields turn red. Progress and the log appear below, and the progress also shows in the top bar while you use the chat; a BG without an answer is sent again automatically (2 rounds by default); **Stop** ends after the requests already running. Unless you choose another output folder, result files are saved in `outputs` in the program folder.

Click ⓘ next to a field name for a short explanation.

<img src="images/en-05-batch-form.png" alt="Batch classification form" width="600">

*① Download Excel template · ② List to classify (Excel) · ③ File type used: only this kind of file in each BG folder is sent; the program does not convert files. With Text only, a Text folder field appears: fill it to use the .txt named by each SAP-Nummer, or leave it empty to use the .txt files in each BG folder · ④ Model · ⑤ Rule file: a prompt (.txt) or a codebook · ⑥ Runs (one result file each) · ⑦ Start · ⑧ View / edit: check, edit and lock the rules and classes; the line below the rule file shows how many classes there are and whether they are locked. If the rule file brings its own answer format (like P3), it is sent as it is and the classes only check the answers*

**Rule preview and lock**

After you choose the rule file, the window *Rule preview and lock* opens (**View / edit** next to the rule file opens it again). It shows everything the model gets with every BG request:

- **Rule text**: exactly the text the model receives; you can edit it. Word’s automatic numbering is written out; PDF pages are headed `--- Seite N ---`.
- **Pictures**: text in pictures is read by the OCR that comes with the program and inserted, marked, where the picture is. For a picture without text, such as a flow chart, click **Let the model describe this picture**: the model chosen above writes it as text rules; please check them.
- **Save as new version**: edits, OCR text and picture descriptions are sent only after you save the text as a version. Versions are kept in `program\AI_Bot_State\rule_versions`; the original file is never changed.
- **Lock and use**: locks the classes and closes the window. To change locked classes, open the window again and click the grey class box. It is not possible while changes are unsaved.
- If the original file is changed after locking, **Start** stops and reads the file again: check and lock again.
- Each result file gets a `.rules.json` next to it that names the rule text used.

<img src="images/en-06-rule-window.png" alt="Rule preview and lock" width="600">

*Rule preview and lock: on the left what the model gets, on the right the classes, the conversion check and the pictures*

**Result files**

After the run each result file is listed with its state:

- *✓ complete* — every row has an answer.
- *⚠ n of m rows without an answer* — click **Re-run missing rows**: only these rows are sent again and written into the same file.
- *⚠ n without input files or too large* — a re-run does not help; check the BG folders listed below the file.

**Open result** next to a file opens it in Excel.

**Evaluate these files** opens the evaluation with these files. After a restart the list is empty: open **Complete an earlier result file**, choose the file, check that list, rule file and model are as in that run, and click **Start**.

<img src="images/en-07-batch-results.png" alt="Result files after a stopped run" width="600">

*① Warning: rows without an answer · ② Re-run missing rows · ③ Evaluate these files · ④ Complete an earlier result file · ⑤ Open result*

### 2. Reference labels: set the correct classes (ground truth), edit and save them

Every save is a new version; a saved version never changes, so each evaluation names exactly which labels it used. Your original Excel file is never changed.

**1. Import**

- **From the list to classify:** if the Excel chosen on *Batch classification* contains filled Ground Truth cells, the tab *Reference labels* shows *The list to classify … contains reference labels* right under the heading. Click **Import as reference labels**.
- **From another file:** *Import reference labels (ground truth)* → **Choose file** (Excel or .md) → optionally a version name (empty = taken from the file name, long names are shortened) → **Import**.

The Excel needs the columns SAP-Nummer (or Teamcenter) and Ground Truth; *Weitere zulässige Ground Truth* is optional. The column names must be exactly these, because the program finds the columns by their names.

<img src="images/en-08-labels-import.png" alt="Import reference labels" width="600">

*① Import from the list to classify · ② Import from a file: path, Choose file, name, Import*

**2. Check and edit**

*Version in use* selects the version shown in the table below. The line under it counts the BG: evaluated, ambiguous, excluded from evaluation, without label.

In the table *Edit*:

- **Reference label** — the correct class (drop-down).
- **Further allowed labels** — click a class to accept it as correct as well (blue = allowed). A BG with more than one allowed class counts as *ambiguous*.
- **Exclude from evaluation** — a ticked row is left out of accuracy and all statistics, for example a BG used to develop the rules.
- Search and the filter (*All*, *Ambiguous*, *Changed (unsaved)*, *Excluded from evaluation*, *No label*) help in long lists.

**3. Save as new version**

Changes are always saved as a new version: the name field already suggests one (R1 → `R1_v2`, then `R1_v3`); change it if you like, add a note for the change log, and click **Save as new version**. The original version stays as it is. **Discard changes** throws the unsaved changes away.

<img src="images/en-09-labels-edit.png" alt="Edit reference labels" width="600">

*① Version in use · ② Reference label · ③ Further allowed labels · ④ Exclude from evaluation · ⑤ Name of the new version and Save as new version*

**Save as Markdown** / **Save as Excel** export the version in use with its change log; **Delete** removes a version (click twice to confirm).

### 3. Evaluation: compare results with the reference labels for accuracy, confidence intervals and a confusion matrix

It calculates exactly like the thesis evaluation.

**1. Choose what to evaluate**

1. **Reference labels** — the version to compare with. Next to it: the file it comes from and how many changes it has. If there are none yet, a button leads to the import.
2. **Result files or folders** — **Add folder…** (all .xlsx inside are read) or **Add files…** (hold Ctrl or Shift to choose several at once); you can also paste a path into the field and press Enter. × removes one. From *Batch classification*, **Evaluate these files** puts exactly this run’s result files in the list. Opened directly from the Evaluation tab, or after a restart, the list is empty: add the files yourself. Note: Add folder… reads every .xlsx in the folder, older results included; to evaluate only this run, use Evaluate these files or add only the files of this run.
3. **Check files** (optional) shows which groups and datasets the program found.

**2. Options** (the defaults suit most cases)

| Option | Meaning |
| --- | --- |
| Abbreviations | Class abbreviations in the figure: EN (MAS RU RO GR LU CU NC) or DE (LE RE GR MA RO KE SO); the figure’s text follows this language |
| Matrix | Numbers in the confusion matrix: *mean per run*, *sum over runs*, *both* or *none* |
| Statistic | *automatic*: accuracy per run, then the mean over runs (as in the thesis); *per BG* when datasets have different numbers of runs |
| Resample confidence intervals per dataset | Only matters when the results cover different sets of BG (for example 115 and 70); ⓘ explains it |
| Group runs by | Runs with the same model, rule file and input mode are evaluated together; tick *folder* to separate folders too |

A **dataset** is a set of result files with the same BG. Results of several datasets give one row *all datasets* plus one row per dataset.

<img src="images/en-10-evaluation-form.png" alt="Evaluation form" width="600">

*① Reference labels and their source file · ② Result files or folders: paste a path, Add folder, Add files · ③ Abbreviations, matrix, statistic, resampling per dataset · ④ Evaluate*

**3. Read the results**

Click **Evaluate**.

- **Overview** — one row per group: number of runs, accuracy for *All*, *Unambiguous* and *Ambiguous* BG, each with the standard deviation over runs (SD), the 95% confidence interval (CI) and the number of BG (n); and macro precision, recall and F1.
- **Confusion matrix** — rows = reference label, columns = predicted class; blue = correct, orange = wrong. **Download SVG** / **Download PNG** save the figure.
- **Runs**, **Stability** (BG whose prediction changes between runs) and **Checks** (unrecognised labels, duplicates, empty predictions) open below.
- **Files** — the Excel with all numbers, the figure and the bootstrap values, saved in the program’s data folder.

<img src="images/en-11-evaluation-result.png" alt="Evaluation result" width="600">

*① Overview table with accuracy and 95 % CI · ② Confusion matrix (download as SVG or PNG) · ③ Runs, stability and checks (click to open)*

**How the 95% confidence interval is computed:** the program draws the same number of BG at random with replacement (each BG with the results of all its runs) and computes the accuracy again; it repeats this 2000 times (seed 42) and takes the BCa interval of these 2000 values. With *Resample per dataset* ticked, each draw is made within every dataset (each keeps its number of BG), and the drawn BG are then put together for one accuracy.

An empty prediction is left out of its run; re-run it first (*Re-run missing rows*). An unrecognised prediction counts as wrong.

## Troubleshooting

| Problem | What to do |
| --- | --- |
| *Test connection* fails with 407 (proxy authentication required) | Start the RB Local Proxy Manager and restart the program. On a network without proxy, add `WORKBENCH_PROXY=direct` to `.env` |
| *Test connection* fails with 502, 504 or a timeout | Check VPN or company network; try again later |
| *Test connection* still fails although the RB Local Proxy Manager is running | In `.env`, delete the `#` and the space before `WORKBENCH_PROXY=http://127.0.0.1:3128` (if the line is missing, add it without `#`), save and restart the program |
| Error about a missing Farm key | Check that `.env` is in the folder `program` and contains `BOSCH_FARM_SUBSCRIPTION_KEY=…` |
| The browser page shows nothing or cannot connect | The black window was closed: double-click `Bosch_Assembly_Assistant.bat` again |
| A result file cannot be re-run or read | Close it in Excel first; Excel locks open files |
| *n rows without an answer* after a run | Click **Re-run missing rows**. Rows *without input files* need a look into their BG folder |
| The *Save as* window does not appear | It may be behind the browser: check the task bar |
| *Version … exists already* | Choose another version name |
| The evaluation reports empty predictions | Re-run the result file first; empty predictions are left out of their run |
| Text in the wrong language | Choose the language top right (GUI); report the place if it stays wrong |
| The model you want is not in the menu | First update the model menu (see Tips). If it is still missing, choose “Other: enter a model ID…” at the bottom of the model menu and enter the ID from the Model Endpoint Reference page: endpoint #2 → Model ID; #1 → Deployment Name; #6 → Model ID, and if the “model” column differs, write `vllm:ID=model`; #3 → `vertex-openai:google/…` (rarely needed). Endpoints #4 and #5 are not used. |

The log of the program is in `program\AI_Bot_State\logs`; the batch log is in the output folder under `logs` (default: `program\outputs\logs`). When you report a problem, add a screenshot and the red message text.
