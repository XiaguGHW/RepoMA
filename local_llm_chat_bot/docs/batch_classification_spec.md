# Batch classification: spec of the three thesis scripts (working notes)

Source: the user's Gemini 4 Carbon summary of the three runner scripts and
`llm_connector_with_prompt_caching.py` (photographed), plus source photos of
the inline prompts. Prompt files P1..P4 are photographed separately.
Status: Gemini summary complete (sections 1-13); prompt files P1..P4 still to be photographed.

## 1.1 Scripts
- `run_prompt_development_with_prompt_caching.py` = PDF mode: BGs from Excel dataset; `.pdf` found recursively in each item's Data_Folder_Path; 3-stage PDF page truncation/dropping on oversized requests; concurrent execution; atomic Excel checkpointing; 4-sheet evaluation report; standalone re-evaluation of an existing result workbook.
- `run_prompt_development_with_image_only.py` = image mode: `.png/.jpg/.jpeg` under Data_Folder_Path, grouped into logical multi-page documents by subfolder; mirrors the 3-stage reduction at group/image level.
- `run_prompt_development_with_text_only.py` = text mode: `.txt` looked up by `<SAP-Nummer>.txt` / `<Teamcenter>.txt` in `--text-input-dir` or discovered under Data_Folder_Path; text inline in the user prompt; no attachments.
- `llm_connector_with_prompt_caching.py`: `LLMConnector`; Gemini / Claude / OpenAI-compatible / MaaS; sticky session headers; Claude ephemeral system-prompt caching; image resize/JPEG; model-specific PDF truncation/rendering; backoff retries; token usage.

## 1.2 CLI (PDF | Image | Text)
- `--input-excel`: `PROJECT_DIR/"input"/"Experiment_Dataset.xlsx"` | `.../"classification_experiment_dataset_v2.xlsx"` | same as image
- `--sheet-name` "Experiment_Dataset"; `--prompt-config` choices P1..P7, default None (required unless `--evaluate-existing`); `--evaluate-existing` None; `--prompt-file` None
- `--model` "gemini-1.5-pro"; `--temperature` 0.0 (0..2 else ValueError("--temperature must be between 0 and 2."))
- `--max-output-tokens` 8192 | 4096 | 4096 (user: later experiments mostly 8192 or 10000)
- `--output-dir` PROJECT_DIR/"outputs"; `--max-rows` None; `--max-workers` 4; `--text-input-dir` (text only) None
- `--all-rows` / `--exclude-prompt-engineering` (store_true, mutually exclusive); `--session-id` None
- User: P1..P7 was redundancy; 4 prompt files actually used.

## 1.3 Constants
- `PROJECT_DIR = Path(__file__).resolve().parent`; `DEFAULT_PROMPT_DIR = PROJECT_DIR/"prompts"`; `DEFAULT_OUTPUT_DIR = PROJECT_DIR/"outputs"`
- SUPPORTED_EXTENSIONS: PDF {".pdf"}; image {".png",".jpg",".jpeg"}; text {".txt"}
- `CANONICAL_CLASS_ORDER = ("Lineareinheit","Gantry","Greifer","Umsetzeinheit","Roboter","Rotationseinheit","Keine der verfügbaren Klassen")`
- `LABEL_ALIASES` (12, complete): "lineareinheit"→Lineareinheit, "gantry"→Gantry, "multi achs system gantry"→Gantry, "greifer"→Greifer, "umsetzeinheit"→Umsetzeinheit, "kombinierte einheit"→Umsetzeinheit, "umsetzeinheit/kombinierte einheit"→Umsetzeinheit, "umsetzeinheit kombinierte einheit"→Umsetzeinheit, "roboter"→Roboter, "rotationseinheit"→Rotationseinheit, "keine der verfügbaren klassen" and "keine der verfugbaren klassen"→Keine der verfügbaren Klassen
- connector: `FARM_BASE = "https://<farm>/api"`; MIME_MAP .pdf application/pdf, .png image/png, .jpg/.jpeg image/jpeg

## 1.4 / 1.5 Env and paths
- `load_dotenv(PROJECT_DIR/".env")`; `BOSCH_FARM_SUBSCRIPTION_KEY` required in run() (not for evaluate-existing) else `EnvironmentError("BOSCH_FARM_SUBSCRIPTION_KEY is not set.")`
- prompt: `args.prompt_file or DEFAULT_PROMPT_DIR / f"{args.prompt_config}.txt"`
- output: model sanitised `re.sub(r"[^A-Za-z0-9_.-]+", "_", args.model)`; timestamp `%Y-%m-%d_%H-%M-%S`; `output_dir.mkdir(parents=True, exist_ok=True)`
  - PDF `nachlauf_prompt_development_{prompt_config}_{model}_pdf_only_{timestamp}.xlsx`
  - Image `prompt_development_{prompt_config}_{model}_image_only_{timestamp}.xlsx`
  - Text `prompt_development_{prompt_config}_{model}_text_only_{timestamp}.xlsx`
  - log `output_dir/"logs"/f"prompt_dev_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"`

## 2. Prompt files
- `read_prompt(args)` identical: not `is_file()` → `FileNotFoundError(f"Prompt file not found: {prompt_path}")`; `read_text(encoding="utf-8").strip()`; empty → `ValueError(f"Prompt file is empty: {prompt_path}")`; no replacements/format. Whole file = system_prompt of every call. Codebook rules live inside the prompt file.
- Inline user prompts (VERBATIM, from source photos):

PDF `build_question` (lines 211-220) — `\\n` = literal backslash-n sent to the model:
```python
def build_question(row: pd.Series) -> str:
    english_name = str(row.get("Benennung (E)", "")).strip()
    german_name = str(row.get("Benennung (D)", "")).strip()
    return (
        "Klassifiziere die beigefügte Baugruppe gemäß den Systemanweisungen.\\n"
        f"Benennung (E): {english_name}\\n"
        f"Benennung (D): {german_name}\\n\\n"
        "Berücksichtige alle beigefügten technischen Dateien. "
        "Gib ausschließlich das angeforderte JSON-Objekt zurück."
    )
```
Image `build_question` (lines 217-226): identical text with real newlines `\n`.

Text `full_question` in `process_single_task` (lines 227-240), real newlines; typo BAUGUPPPE kept:
```python
full_question = (
    "Klassifiziere die beigefügte Baugruppe gemäß den Systemanweisungen.\n"
    f"Benennung (E): {english_name}\n"
    f"Benennung (D): {german_name}\n\n"
    "--- START OF BAUGUPPPE TECHNICAL TEXT ---\n"
    f"{baugruppe_text_content}\n"
    "--- END OF BAUGUPPPE TECHNICAL TEXT ---\n\n"
    "Berücksichtige alle bereitgestellten technischen Informationen. "
    "Gib ausschließlich das angeforderte JSON-Objekt zurück."
)
```
(The text script also defines an unused PDF-style `build_question`, lines 148-157.)
- Names: `str(row.get("Benennung (E)", "")).strip()`; dataset read with dtype=str, so an empty cell becomes "nan" in the prompt; a missing column gives "".

## 3. Input discovery
- `pd.read_excel(args.input_excel, sheet_name=args.sheet_name, dtype=str)`; one row = one BG.
- `find_column` (strip().casefold()) requires "prompt_engineering" and "Data_Folder_Path" (also in text mode) else `ValueError(f"Column '{expected}' is missing. Available: {list(df.columns)}")`.
- `is_pe_row = col.fillna("").astype(str).str.strip().str.casefold() == "yes"`; default keeps is_pe_row; `--exclude-prompt-engineering` keeps ~is_pe_row; `--all-rows` all. Empty → `ValueError("No rows found for processing.")`; `--max-rows` → `head(n).copy()`.
- PDF: `sorted(folder.rglob("*"))`, `suffix.casefold()` in extensions; none / not a dir → Processing_Status "SKIPPED: no supported PDF/image files", File_Count 0.
- Image `collect_image_doc_groups`: parent == root or parent.name.casefold()=="converted_pdf_images" → standalone 1-page group (doc_id=str(path), doc_name=name); else one group per parent (doc_id=str(parent), doc_name = parent.relative_to(root) parts joined "/", leading "converted_pdf_images" dropped if more than one part). Groups sorted by natural_sort_key(doc_id), pages by natural_sort_key(name); `natural_sort_key = [int(p) if p.isdigit() else p for p in re.split(r"(\d+)", str(text).casefold())]`. None → "SKIPPED: no supported image files", File_Count 0.
- Text A (`--text-input-dir`): `f"{sap}.txt"`, fallback `f"{tc}.txt"` (sap = SAP-Nummer, tc = Teamcenter); missing → f"SKIPPED: Text file {sap_nummer}.txt not found". Text B: `sorted(folder.rglob("*"))` .txt; ONLY files[0] is read, all names go to Files_Used/File_Count; none → "SKIPPED: no text files found".
- No resume: each run a new timestamped file, 17 output columns initialised pd.NA. `--evaluate-existing` reads sheet index 0 and regenerates the 3 evaluation sheets without LLM calls.

## 4. Preprocessing
### PDF runner
- pages via `fitz.open(path)` → len (1 if fitz missing/error); truncated copies in `TemporaryDirectory(prefix="prompt_dev_retry_")` named `f"{p.stem}_first_{n}_pages.pdf"` via `insert_pdf(original, from_page=0, to_page=min(n, len(original)) - 1)`.
- Stage 1 (before first call): any PDF > 100 pages or BG total > 100 → every PDF > 10 pages capped to 10.
- `request_is_too_large` (casefold substring): "413", "request entity too large", "toobigbody", "body buffer overflow", "maximum of 100 pdf pages", "too many total text bytes".
- Stage 2a: still too large and any PDF > 10 → cap to 10, retry once.
- Stage 2b: non-dropped PDFs with > 4 pages, sorted by ORIGINAL file size desc; per PDF step `range(min(curr,10) - 1, 3, -1)`, retry after every page, stop when not too large.
- Stage 3: all ≤ 4 and still too large → drop the PDF with the largest current effective size (temp copy if reduced); one final call if any file remains, else no call (response keeps the error).
### Image runner
- same 3 stages on groups (`orig_size` = sum of image bytes; Stage 1 caps groups to `pages[:10]`; 2b decrements 9→4 by orig_size desc; 3 drops the group with the largest current size).
- `request_is_too_large` 12 patterns: the 6 above (with "maximum of 100") plus "payload too large", "request payload size exceeds", "too many images", "maximum number of images", "image exceeds", "context_length_exceeded".
### Text
- `read_text(encoding="utf-8").strip()`, no truncation; UnicodeDecodeError → row "ERROR: ..."; too large = "413" or "request entity too large", no retry; file_paths=[].
### Connector layer
- Images (all families, `_read_and_optimize_file`, ext png/jpg/jpeg/bmp/webp): `Image.MAX_IMAGE_PIXELS = 300_000_000`; convert('RGB') if needed (alpha → black); `thumbnail((2048, 2048), LANCZOS)` if larger; always re-encode JPEG quality=85 → image/jpeg; cached per connector in `_optimized_cache[path]`; Pillow error → raw bytes with MIME_MAP/mimetypes.
- PDF Gemini: raw PDF base64 inline, no limits.
- PDF Claude: < 4.0 MB raw → document; ≥ 4 MB with fitz: add pages from 0 up to 10 while `len(b64encode(out.write())) <= 5.5*1024*1024` (drop the page that exceeds); if page 0 alone exceeds → page 0 at 150 DPI JPEG as image; fitz missing/error → raw PDF.
- PDF OpenAI/MaaS: first 4 pages at 150 DPI JPEG (`pix.tobytes("jpeg")`), no Pillow step; no fitz → skipped.

## 6.3 Order in the request
- Gemini: files first, then `{"text": user_prompt}`; `system_instruction` if system prompt.
- Claude: document/image blocks first, then text; `system` list.
- OpenAI: system message; user content = text FIRST, then image_url blocks.

## 7. Connector
- `create_connector`: import llm_connector_with_prompt_caching, fallback llm_connector. `LLMConnector(model_name, api_key, session_id=None)`.
- All modes call `ask_about_files(file_paths, question, system_prompt, generation_config)` (text: file_paths=[]; connector has no ask/send) → `analyze_documents`; afterwards `get_last_token_usage()` (dict or None).
- `_detect_family` (lower): "gemini" in → gemini; "claude" in → claude; startswith gpt/o1/o3 or "openai-"/"llama"/"glm"/"deepseek" in → openai; else `ValueError(f"Cannot determine model family from '{model_name}'. " "Supported prefixes: gemini-, claude-, gpt-, o1-, o3-, llama-, glm-, deepseek-")`.
### Gemini
- POST `{FARM_BASE}/google/v1/publishers/google/models/{model}:generateContent`; headers X-SESSION-ID (if truthy), genaiplatform-farm-subscription-key, Content-Type.
- payload: contents[user: inlineData parts…, text], system_instruction, generationConfig = generation_config AS-IS (no thinking params).
- extract: first part with "text" in candidates[0].content.parts; none → `f"(no text content, finishReason={reason})"`.
### Claude
- POST `{FARM_BASE}/google/v1/publishers/anthropic/models/{model}:rawPredict`; session: if none, `f"caching_session_{uuid.uuid4().hex[:12]}"`; headers X-SESSION-ID, Authorization `Bearer {api_key}`, Content-Type, X-Session-ID (always).
- payload: anthropic_version "vertex-2023-10-16", max_tokens, messages[user: blocks…, text], system `[{"type":"text","text":sp,"cache_control":{"type":"ephemeral"}}]`.
- max_tokens = min(int(gc.get("maxOutputTokens", 8192)), 32000); topP/candidateCount ignored.
- temperature sent ONLY if not None, not thinking model (startswith claude-opus-4 / claude-sonnet-4 / claude-sonnet-5) and float > 0.0. => with 0.0 Claude gets NO temperature (provider default).
- extract: first content block with "text"; else "(no text content)".
### OpenAI / MaaS
- `OpenAI(api_key="dummy-key", base_url, default_headers)`; "glm" or "-maas" in name → `{FARM_BASE}/google/v1/endpoints/{model_id}/openapi` (model_id = last "/" part); else `{FARM_BASE}/openai/deployments/{model}`; headers X-SESSION-ID, genaiplatform-farm-subscription-key.
- reasoning = startswith gpt-5/o1/o3/deepseek-r1; max_tokens = gc.get("maxOutputTokens", 4096) as max_completion_tokens (reasoning) or max_tokens; temperature sent if not None and not reasoning (0.0 IS sent); timeout 300; extra_query api-version "2024-08-01-preview" if "openai" in base_url.
- extract `choices[0].message.content.strip()`.
### 7.4 / 7.5
- no streaming; no API JSON mode / schema.
- Gemini/Claude `_http_post`: timeout 300; 4 attempts; retry {429,500,502,503,504}, ConnectionError, Timeout; wait 2**attempt (2,4,8 s). Never raises; returns strings: `f"HTTP error {code}: {json.dumps(err, ensure_ascii=False)}"` / `f"HTTP error {code}: {r.text}"` / `f"HTTP error {code}"` / `f"Error after 4 attempts: {e}"` / `f"Error: {e}"`. OpenAI: SDK default retries, `f"Error: {e}"`.
- usage dicts: gemini {provider, input_tokens promptTokenCount, output_tokens candidatesTokenCount, cached_tokens cachedContentTokenCount, thoughts_tokens thoughtsTokenCount, total_tokens totalTokenCount, raw_usage}; claude {provider, input_tokens, output_tokens, cache_creation_input_tokens, cached_tokens (cache_read_input_tokens), total_tokens = u.get("total_tokens", in+out+write+read), raw_usage}; openai_compatible {provider, input_tokens prompt_tokens, output_tokens completion_tokens, cached_tokens prompt_tokens_details.cached_tokens, reasoning_tokens completion_tokens_details.reasoning_tokens, total_tokens, raw_usage}. No cost calculation.

## 8. Calls
- generation_config = {"temperature": args.temperature, "topP": 0.95, "candidateCount": 1, "maxOutputTokens": args.max_output_tokens}.
- session_id = args.session_id or uuid4, one per run; a separate LLMConnector per row; ThreadPoolExecutor(max_workers) default 4; text 1 call per row; PDF/image 1 + reduction retries; no delay between rows.
- Models named in comments: gemini-2.5-pro, gemini-2.5-flash, gemini-2.5-flash-lite, claude-opus-4-8, claude-haiku-4-5@20251001, deepseek-ai/deepseek-r1-0528-maas, meta/llama-3.3-70b-instruct-maas, askbosch-prod-farm-openai-gpt-4o-2024-11-20, askbosch-prod-farm-openai-gpt-4o-mini-2024-07-18, gpt-5.5-2026-04-24.

## 9. Parsing
- `parse_json_response`: raw stripped; candidates [raw]; if raw starts with ``` add fence-stripped (image: `rf"^{fence}(?:json)?\s*|\s*{fence}$"`; PDF/text: `\\s*`, literal — bug, recovered by the next step); add raw[first "{" : last "}"+1]; first json.loads success: dict → SUCCESS, other → JSON_IS_NOT_OBJECT immediately; none → INVALID_JSON.
- keys (casefold, first match, else NA): Predicted_Label class_label, class; Reasoning reasoning, begruendung, begründung; Confidence_Percent confidence_percent, confidence, konfidenz (to_numeric coerce in evaluation); Possible_Classes_If_Ambiguous possible_classes_if_ambiguous, possible_classes, zweitwahl (+ alternative_classes in text); list → json.dumps(ensure_ascii=False), else str.
- `canonical_class_label`: clean ("" for None/NA else strip); alias lookup on casefold; else `re.sub(r"[^a-z0-9äöüß]+", " ", casefold)` collapsed → alias or "".
- `canonicalize_label_collection` (text L372, image L513, PDF L496): empty → set(); "umsetzeinheit/kombinierte einheit" in casefold → {"Umsetzeinheit"}; else `re.split(r"[\\n;,|]+", text)` — BUG: also splits on backslash and lowercase "n" (verified: "Lineareinheit; Gantry" → ['Li','earei','heit',' Ga','try']); only Greifer/Roboter survive.
- `parse_possible_classes`: empty or "na"/"n/a" → set(); "[...]" → ast.literal_eval list joined ", " → canonicalize_label_collection; else canonicalize_label_collection.
- no retry on invalid JSON / unknown label. Sheet1: too large after all retries → PDF/image "ERROR: HTTP 413/400 - Request too large even after page reduction and drop." / text "ERROR: HTTP 413 - Text content is too large.", JSON_Parse_Status REQUEST_TOO_LARGE; dict → SUCCESS; else "CHECK: invalid JSON response".
- evaluation: empty prediction → "NOT_EVALUABLE: no parsed prediction"; GT "" → "NOT_EVALUABLE: unknown Ground Truth"; prediction "" → "NOT_EVALUABLE: unknown prediction"; excluded from accuracy/F1 (Strict_Primary_Status in CORRECT/INCORRECT).

## 10. Excel
- `write_checkpoint`: Lock; temp `output_path.with_suffix(f".tmp{os.getpid()}{suffix}")`; all 4 sheets; os.replace; before tasks and after every row.
- Sheets: "Sheet1" (to_excel default name), "Prompt_Evaluation", "Confusion_Matrix", "Confidence_Analysis"; sheets 2-4 showGridLines False, recreated.
- Sheet1 column order: prompt_engineering, SAP-Nummer, Teamcenter, Benennung (E), Benennung (D), Ground Truth, Register, Weitere zulässige Ground Truth, Predicted_Label, Reasoning, Confidence_Percent, Possible_Classes_If_Ambiguous, Processing_Status, JSON_Parse_Status, Files_Used, Pages_Sent_Status, Session_ID; then the rest sorted() (Data_Folder_Path, File_Count, Prompt_Config, Prompt_File, Raw_Model_Response, Run_Model, Run_Timestamp, Temperature, Token_Usage_JSON, extra input columns interleaved). NA → empty.
- Files_Used " | ": name, f"{name} (Reduced to first {curr}/{orig} pages)", f"{name} (DROPPED)"; text A name / B all names.
- Pages_Sent_Status: text "Text Document Only"; PDF/image ("folders"/"folder" in image): "Full Document"; f"Pre-capped >10p PDFs to 10 pages ({', '.join(f'{n}->10p')})"; f"Reduced >10p PDFs to first 10 pages ({...})"; f"Step-down reduced ({', '.join(f'{n}:{curr}/{orig}p')})"; f"Dropped largest PDF ({name}); sent remaining files."; f"Dropped largest PDF ({name}); no other files remaining to send."; "Request too large, but no PDF found to drop."; "Failed to send (HTTP 413/400 - too large)".
- Skipped rows return early: Session_ID, Run_Model etc. blank. File_Count; Prompt_Config; Prompt_File str(path); Raw_Model_Response str(response); Run_Model; Run_Timestamp isoformat(seconds) at run start; Temperature; Token_Usage_JSON json.dumps(usage or {}, ensure_ascii=False).
- Format: freeze "A2"; auto_filter; header Font(color="FFFFFF", bold=True); fills "2F75B5" {Predicted_Label, Reasoning, Confidence_Percent, Possible_Classes_If_Ambiguous, JSON_Parse_Status, Processing_Status}, "7F8C8D" {Data_Folder_Path, Files_Used, Raw_Model_Response, Token_Usage_JSON, Prompt_File, Run_Timestamp, Session_ID}, "1F4E78" others. Widths: prompt_engineering 18, SAP-Nummer 16, Teamcenter 16, Benennung (E) 22, Benennung (D) 22, Ground Truth 26, Register 10, Weitere zulässige Ground Truth 30, Predicted_Label 24, Reasoning 55, Confidence_Percent 18, Possible_Classes_If_Ambiguous 32, Processing_Status 30, JSON_Parse_Status 20, Files_Used 55, Session_ID 38.
### 10.4 Prompt_Evaluation (in progress)
- rows with Processing_Status notna; evaluate-existing: missing Register → "E1", missing "Weitere zulässige Ground Truth" → "".
- accepted_labels = {canonical_primary}; if register == "M": add canonicalize_label_collection(Weitere zulässige Ground Truth) — the split bug applies here.

- Strict_Primary_Status: CORRECT if canonical_prediction == canonical_primary else INCORRECT (both non-empty; otherwise NOT_EVALUABLE: ...).
- Accepted_Set_Status: CORRECT if canonical_prediction in accepted_labels else INCORRECT (or NOT_EVALUABLE).
- M_Alternative_Reported: NA unless register == "M" and accepted_labels - {primary} non-empty; then bool(parsed_possible_classes & (accepted_labels - {canonical_prediction})).
- evaluable: Strict_Primary_Status in CORRECT/INCORRECT.
- Layout: A1:G1 merged "Prompt Development Evaluation" fill 1F4E78, Font(white, bold, size 14).
  - A3 "Run Information" (fill D9EAF7, bold); A4..B7: "Prompt configuration" | first selected Prompt_Config (or ""); "Model" | Run_Model (or ""); "Session ID (Caching)" | Session_ID (or "N/A"); "Selected BGs for evaluation" | len(selected).
  - D3 "Strict primary-label result (all cases)"; D4..E6: "Evaluable records" | n; "Strict correct predictions" | count (bold, fill C6EFCE); "Strict primary-label accuracy" | ratio (None if 0) "0.0%".
  - A9 "Regime-aware result"; A10..B20 (row 19 blank; ratios "0.0%", zero denominator "N/A", row 20 None when evaluable 0): "E1 cases" | f"{len(e1_evaluable)} / {len(e1_cases)}"; "E1 strict accuracy"; "E2 cases"; "E2 strict accuracy"; "M cases"; "M strict primary-label accuracy"; "M accepted-label-set accuracy"; "M cases with explicit alternative" | f"{len(m_with_alternatives)}"; "M alternative reported rate" | f"{m_alt_reported_count} / {len(m_with_alternatives)}" (or "N/A"); blank; "All cases accepted-label-set accuracy" | all_accepted_correct / evaluable_count.
  - A23 "Class-wise result (Strict primary-label)"; row 24 A..G (fill 2F75B5 white bold centred wrapped) ("Class", "Ground Truth rows", "Correct predictions", "Accuracy", "Precision", "Recall", "F1-Score"); rows 25..31 per CANONICAL_CLASS_ORDER; D = class_correct / len(class_cases) (denominator includes non-evaluable rows of that GT class; None if 0) "0.0%"; E..G from sklearn classification_report(labels=list(CANONICAL_CLASS_ORDER), output_dict=True, zero_division=0) on evaluable rows (None if none) "0.00".
  - A34 "Case-by-case comparison"; row 35 A..N: "SAP-Nummer", "Teamcenter", "Register", "Ground Truth Primary", "Weitere zulaessige Ground Truth", "Accepted Labels", "Predicted Label", "Strict Primary Status", "Accepted Set Status", "M Alternative Reported", "Possible Classes If Ambiguous", "Processing Status", "JSON Parse Status", "Confidence Percent"; rows 36+ Alignment(vertical="top", wrap_text=True); Accepted Labels = sorted, " | "; H CORRECT fill C6EFCE / INCORRECT FFC7CE; I CORRECT E2F0D9 / INCORRECT FFD9D9; N numeric format '0"%"'.
  - widths A..N [20, 20, 10, 30, 30, 30, 30, 22, 22, 24, 32, 24, 20, 20]; freeze "A36"; auto_filter f"A35:N{35 + len(case_frame)}" if rows.
### 10.5 Confusion_Matrix
- A1 "Confusion Matrix & Acceptance Summary" (1F4E78 white bold 14); no evaluable → A3 "No evaluable data available." and stop.
- A3 "1. Strict primary-label confusion matrix (all evaluable cases)" fill D9EAF7; A5 "GT \\ Predicted" (text GT \\ Predicted, two backslashes) bold; B5:H5 and A6:A12 class names fill 2F75B5 white bold (B5:H5 centred wrapped); B6:H12 pd.crosstab reindexed fill_value=0, centred; diagonal fill C6EFCE bold, off-diagonal F2F4F7.
- A16 "2. E1+E2 strict confusion matrix (unambiguous cases only)"; if Register in E1/E2 rows exist: A18 label, headers B18:H18 and A19:A25, counts B19:H25, same styling.
- K3 "3. M acceptance summary table" (D9EAF7); K4 "(ambiguous 'M' cases)" italic; if M evaluable, K6..L11: "Total evaluable M cases" | m_total; "Strict-primary correct" | m_strict_correct; "Accepted primary label" | m_accepted_primary; "Accepted alternative label" | ((Accepted_Set_Status == "CORRECT") & (Strict_Primary_Status == "INCORRECT")).sum(); "Not in accepted-label set" | (Accepted_Set_Status == "INCORRECT").sum(); "Accepted-label-set accuracy" | (m_accepted_primary + m_accepted_alt) / m_total "0.0%".
- columns A..T width 24.
### 10.6 Confidence_Analysis
- A1 "Confidence Analysis" (1F4E78 white bold 14); empty or no Confidence_Percent → A3 "No confidence data available.".
- distribution tables, headers ["Metric", "CORRECT Predictions", "INCORRECT Predictions"] (2F75B5 white bold); rows +2..+7 "Count", "Mean", "Std Dev" (pandas std ddof=1), "Min", "Median", "Max"; non-count '0.0"%"', NaN → None.
  - row 3 "1. Strict primary-label confidence distribution" (split by Strict_Primary_Status).
  - row 14 "2. M accepted-label-set confidence distribution" (Register M, split by Accepted_Set_Status).
- high-confidence errors (Confidence_Percent > 85, sorted desc), headers ["SAP-Nummer", "Register", "Ground Truth", "Predicted Label", "Confidence"], '0"%"'; none → "None found." at start_row + 2:
  - row 25 "3a. Strict high-confidence errors (>85%)"
  - row 40 "3b. M accepted-set high-confidence errors (>85%)" (fixed row: overwrites 3a when 3a has more than 13 rows).
- columns A..E width 28.
## 11. Logging
- output_dir/"logs"/f"prompt_dev_{%Y%m%d_%H%M%S}.log"; level INFO; format "%(asctime)s - %(levelname)s - %(message)s"; FileHandler(utf-8) + StreamHandler(sys.stdout), force=True.
- connector logs image compression sizes, raw sizes, Claude cache monitor (Input Tokens | Output Tokens | New Write | Cache Hit), PDF trimming, HTTP retries.
- Token_Usage_JSON holds only the LAST call of a row (oversized retries not summed); no cost calculation.
- tqdm(as_completed(futures), total=len(pending_tasks), desc="Classifying BGs") (silent without tqdm); final print f"\\nDone: {result_path.resolve()}" / f"\\nEvaluation sheet updated: {...}" (literal \\n).

## 12. Dependencies
- stdlib (__future__.annotations, argparse, ast, base64, concurrent.futures, datetime, io, json, logging, math, mimetypes, os, pathlib, re, sys, tempfile, threading, time, uuid); connector uses `str | None` at runtime without __future__ → Python >= 3.10.
- pandas (pd.NA, read_excel dtype=str, to_excel openpyxl, crosstab), openpyxl, scikit-learn (classification_report output_dict, zero_division=0): required in all runners.
- requests (connector, Gemini/Claude); Pillow lazily in `_read_and_optimize_file` (Image.Resampling.LANCZOS, Pillow >= 9.1).
- PyMuPDF (fitz): optional try/except; required for PDF page counting/truncation in the PDF script (`write_short_pdf` raises ImportError), OpenAI PDF→image and Claude >= 4 MB trimming; unused in image script.
- openai (SDK v1.x) optional, only for the openai family; python-dotenv and tqdm optional with no-op fallbacks.

## 13. Differences between the scripts (PDF | Image | Text)
- default --input-excel: Experiment_Dataset.xlsx | classification_experiment_dataset_v2.xlsx | classification_experiment_dataset_v2.xlsx
- default --max-output-tokens: 8192 | 4096 | 4096; extra CLI: – | – | --text-input-dir
- output file name: nachlauf_..._pdf_only | ..._image_only | ..._text_only
- user prompt: literal "\\n", "beigefügten technischen Dateien" | real newlines, same text | real newlines, text block, "bereitgestellten technischen Informationen"
- extensions .pdf | .png/.jpg/.jpeg | .txt; discovery sorted rglob | groups + natural_sort_key | SAP/Teamcenter or files[0]
- skip message: "SKIPPED: no supported PDF/image files" | "SKIPPED: no supported image files" | "SKIPPED: Text file {sap_nummer}.txt not found" (A) / "SKIPPED: no text files found" (B)
- too-large patterns: 6 | 12 | 2; reduction: 3-stage fitz+tempfile | 3-stage list slicing | none ("ERROR: HTTP 413 - Text content is too large.")
- connector call: ask_about_files(sent_files) | ask_about_files(sent_files) | ask_about_files([])
- code-fence regex: `\\s*` (double) | `\s*` (single) | `\\s*` (double)
- possible-class keys: 3 | 3 | 4 (+alternative_classes)
- File_Count: number of .pdf | number of original images | 1 (dir) or number of .txt
- Pages_Sent_Status default: "Full Document" | "Full Document" (folder wording) | "Text Document Only"
- script-specific imports: tempfile, fitz | tempfile, fitz (unused), math (unused) | none of these
- everything else (row filtering, canonicalisation, concurrency, checkpoint locking, all 4 sheet layouts) identical.

## Impact of the split bug (canonicalize_label_collection)
Affected (register M rows whose "Weitere zulässige Ground Truth" contains a class name with a lowercase n — Lineareinheit, Gantry, Umsetzeinheit, Rotationseinheit, Keine der verfügbaren Klassen; "Umsetzeinheit/Kombinierte Einheit" is special-cased and fine):
- Prompt_Evaluation: Accepted Labels, Accepted Set Status, M Alternative Reported (case table); row 16 "M accepted-label-set accuracy", row 17 "M cases with explicit alternative", row 18 "M alternative reported rate", row 20 "All cases accepted-label-set accuracy".
- Confusion_Matrix table 3 rows 9..11 (accepted alternative, not in set, accepted-label-set accuracy).
- Confidence_Analysis table 2 and 3b.
- parse_possible_classes (model's possible classes) also loses those names → M alternative reported.
Not affected: Strict_Primary_Status, strict accuracies (D6, rows 11/13/15), class-wise table, confusion matrices 1 and 2, Confidence table 1 and 3a.

## Answers from the user
- Both dataset files hold the same 129 BGs (115 + 14); labels differ slightly, but accuracy in the thesis is computed separately per R1/R2/R3, so the choice of file does not matter.
- Models mainly used: Gemini Pro, Gemini Flash, GPT and DeepSeek (no Claude) → the Claude temperature issue does not apply. GPT-5.x and deepseek-r1 count as reasoning models: no temperature is sent (provider default), max_completion_tokens instead of max_tokens.
- Thesis accuracies: R1, R2, R3 are different ground-truth versions; the accuracy per version is computed from the raw result table (Predicted_Label) outside the scripts' evaluation sheets. The script's evaluation sheets (and the label split bug in them) are therefore not the source of the thesis numbers.
- Text mode uses --text-input-dir (mode A): one folder with one txt per BG (`<SAP-Nummer>.txt`, fallback `<Teamcenter>.txt`) holding all its information → the files[0] issue of mode B does not apply.

## Open points for the user
- Class-wise Accuracy denominator includes non-evaluable rows; table 3b can overwrite 3a (> 13 rows); Token_Usage_JSON only the last call.
- Claude got no temperature at 0.0 (provider default); opus-4/sonnet-4/sonnet-5 never get one.
- Split bug in canonicalize_label_collection affects register-M alternative labels (and possible classes).
- PDF prompt sends literal "\n"; empty name cells become "nan".
- Which dataset file and models were actually used.

## Target evaluation format (supervisor's confusion matrix, photo 2026-12-12)
Replaces the scripts' sheets 2-4 (user: their calculation is suspect; the thesis uses R1/R2/R3 ground-truth versions).
- Columns = predicted class, abbreviated: MAS (Multi-Achs-System / Gantry), RU (Rotationseinheit), RO (Roboter), GR (Greifer), LU (Lineareinheit), CU (Combined unit = Umsetzeinheit / Kombinierte Einheit), NC (Keine der verfügbaren Klassen). Mapping to be confirmed.
- Rows = reference, in two blocks: UNAMBIGUOUS (one accepted class, same order) and AMBIGUOUS (one row per accepted-label set, e.g. {MAS, CU}, {RU, GR}, {LU, CU}).
- Values normalised per assembly: each assembly contributes 1 in total, split over the predicted classes (human: share of annotators; LLM: mean of N runs). Row sum = number of assemblies with that reference.
- Several classifiers side by side (e.g. Human experts, Gemini 2.5 Pro, Claude Haiku 4.5), header "mean of 10 runs, n = ...".
- Colours: correct = blue (dark on the unambiguous diagonal, light for accepted classes of ambiguous rows, even when the value is 0); misclassified = orange (dark from 1.0, light below 1.0); 0 outside accepted cells has no fill.
- Implied accuracy: a prediction is correct when it lies in the accepted-label set.
- Confirmed by the user: abbreviations MAS = Multi-Achs-System (Gantry), RU = Rotationseinheit, RO = Roboter, GR = Greifer, LU = Lineareinheit, CU = Umsetzeinheit / Kombinierte Einheit, NC = Keine der verfügbaren Klassen.
- Repeated runs: the thesis stability experiment ran every model 10 times; the program lets the user set the number of runs per model.
- No human-annotator block.
- Evaluation output: Excel (coloured) and image.

## Implementation plan
1. Batch classification (PDF / image / text): requests identical to the thesis scripts (own request builder replicating the thesis connector: no streaming, no response schema, same attachments, order, parameters, reduction stages, retries); output Sheet1 only, same columns and formatting; N runs per model (one Sheet1 per run, run number in the file name); resume of unfinished rows.
2. Ground-truth editor: import Experiment_Dataset.xlsx, editable table (Ground Truth, Weitere zulässige Ground Truth, Register) with class drop-downs, named versions (R1, R2, R3, ...), change log, export.
3. Evaluation: result tables (several runs, several models) × ground-truth version → accuracy (prediction in accepted set; strict as extra), the supervisor's matrix format (unambiguous / ambiguous blocks, normalised per assembly, mean of runs, models side by side), Excel with colours and PNG.

## Decisions (2026-12-12)
- All three modes send the user prompt with real line breaks (also PDF; the literal "\n" of the PDF script is not reproduced; the user expects no effect on results). No separate compatibility mode for this.
- All BGs have both Benennung values; an empty cell is sent as an empty string (not "nan").
- Everything else in the requests stays identical to the scripts.

## Implementation notes (batch_classification.py / batch_requests.py)
- Pages_Sent_Status (PDF script source checked 2026-12-12, `actual_pages_sent`): starts as "Full Document"; each stage OVERWRITES it — Stage 1 when it caps; Stage 2a only if the capped call is no longer too large (items `name->10p`); Stage 2b only on success (summary of every PDF with fewer pages than its original); Stage 3 always after dropping; "Request too large, but no PDF found to drop." when nothing is left (then overwritten by the final check); finally "Failed to send (HTTP 413/400 - too large)" if still too large and "Dropped largest" is not in the status. The image script works the same way (checked 2026-12-13: 11 matches, all plain assignments; folder wording; File_Count = total_orig_images).
- Request errors ("HTTP error ...", "Error: ...", "Error after ...") → Processing_Status "ERROR: <text>"; the scripts parsed an error body {"error": ...} as SUCCESS.
- requests merges X-SESSION-ID and X-Session-ID into one header (as in the scripts).
- Code-fence stripping uses the correct `\s*` in every mode (the double backslash of the PDF/text scripts never matched; the brace step gave the same result).
- canonicalize_label_collection splits on real separators only (not on "n" / backslash).

## Decisions (2026-12-13)
- Future datasets have no prompt_engineering BGs: all rows are classified by default; the prompt_engineering column is only needed for `--prompt-engineering-only` / `--exclude-prompt-engineering`.
- Empty Predicted_Label: after each run, rows without a label are sent again automatically, at most 2 extra rounds (`--retry-rounds`, column Retry_Round = round of the last request). Not sent again: "SKIPPED: ..." (no input files) and requests still too large after all reduction steps. `--resume` sends every row without a label.
- A parsed answer without class_label is "CHECK: answer has no class label" (the scripts wrote SUCCESS with an empty label).
- Rows still without a label are listed for the user with SAP-Nummer, Teamcenter, names, Data_Folder_Path, Processing_Status, Retry_Round: sheet "Missing_Labels" in the result file, console and log. Evaluation keeps the thesis rule (missing prediction is left out of that run, "fehlt" column) and warns before computing.

## Verification on the company PC
Pick about 10 BGs (`--max-rows` or a small dataset copy) including large PDFs and image folders, run the old script and the new tool with the same model, prompt and temperature 0, then compare:
- identical: File_Count, Files_Used, Pages_Sent_Status (deterministic);
- nearly identical: Predicted_Label (Gemini, temperature 0).

## Evaluation (implemented 2026-12-13, evaluation.py)
- Port of evaluate_r1.py + bootstrap_common.py; the parity test evaluates synthetic predictions for the real R1 Baugruppen with both and requires identical numbers (n, runs, mean, SD, BCa and percentile CI, mean per BG, macro P/R/F1, all 2000 bootstrap values), identical draws and identical confusion matrices.
- Ground truth: R1.md or Excel; prompt_engineering / Label-Konfiguration = yes rows are excluded (old ground truths); matching by SAP (spaces, Excel ".0", leading zeros), else Teamcenter.
- Result files: identification + Predicted_Label only; empty → left out of that run (check row with Data_Folder_Path and Processing_Status); unrecognised → wrong; duplicate → first row; prompt_engineering = yes rows skipped.
- Groups: Run_Model + Prompt_Config + mode (file name `_<mode>_only`), `--group-by`. Batches: files with the same Baugruppen (a file with a subset joins that batch, note); batch order largest first, runs sorted by file name.
- Strata of the shared draws: Baugruppen in exactly the same batches (over all groups) form one stratum, largest first, keys sorted; draws `default_rng(42).integers` per stratum (= thesis draws for 115 + 70). `--no-stratify`: one stratum. Draws file per GT + Baugruppen set, reused when it matches.
- Statistic: per run (merged run i of every batch) if all batches have the same run count and no Baugruppe is in two batches; else per BG (share of correct runs, mean over Baugruppen; macro values pooled over runs; SD empty). Per-batch results always per run.
- Confusion matrix: each Baugruppe counts 1, split over its runs (= mean per run; KM_) or summed (KMS_); figure in the supervisor's colours (dark blue unambiguous correct, light blue allowed, orange ≥ 1, light orange < 1).
- numpy added to requirements.txt (same random draws as the thesis); pandas only in requirements-dev.txt for the parity test.

## Evaluation page (2026-12-13)
- `/evaluation`, linked from the top bar. Ground-truth versions are JSON files in `AI_Bot_State/evaluation/ground_truth/` (rows + issues + log); import from R1.md/Excel, edit class / further allowed / excluded, save with log entries (time, BG, before, after, note), save as new version, delete (two clicks), export .md (R1.md columns) or .xlsx (+ sheet Changes).
- Evaluation: version + result paths + options (abbreviations DE/EN, matrix, statistic, stratify, grouping); "Check files" shows groups, batches, runs and empty predictions with folder; "Evaluate" writes `AI_Bot_State/evaluation/results/<time>_<version>/` and shows overview, SVG figure (PNG/SVG download in the browser, no new dependency), runs, stability, checks and file links. Draws are kept in `AI_Bot_State/evaluation/draws/` and reused.

## Batch classification page (2026-12-13)
- Tab "Batch classification" on `/evaluation`: form with every CLI option; `/api/batch/start|status|stop`; one job at a time (409 otherwise); background thread runs `run_batch` with the page's stop event; key and endpoint from the active `.env` (`batch_farm_settings`, read without changing the environment); log of the batch modules shown on the page and written to `<output>/logs/prompt_dev_<time>.log`.
- Stop: no new requests, running ones finish, cancelled rows stay open (no further runs); the result file can be continued (`resume`).
- Missing labels after the retry rounds are listed per run with SAP, Teamcenter, folder and status; "Evaluate these files" adds the result files to the evaluation tab.
- 2026-12-14: on the page the retry field is called "Max. Nachläufe (fehlende Antwort)" (en "Max. re-runs (missing answer)", zh "最多补跑轮数（缺回答的行）"; same as `--retry-rounds`), runs say "one result file each"; the row selection (prompt_engineering) was removed from the page, the page always uses all rows.
- 2026-12-15: OpenAI-compatible routing follows the Farm "Model Endpoint Reference" in both connectors (`farm_openai_base_url`): `-maas`/`-oss` → #3 `google/v1/endpoints/{id}/openapi`; `glm*`/`qwen*` → #6 vLLM `providers/bosch/msp/{id}/v1`; else #1 `openai/deployments/{name}` (with api-version). The thesis scripts sent glm to #3; GLM is now only on #6.
- 2026-12-15: endpoint, URL ID and request name now come from `farm_models.json` (`farm_models.resolve`); the name rules above remain the fallback for unlisted IDs, and `<endpoint>:<id>=<request name>` can be typed. Proxy order shared with the chat: `WORKBENCH_PROXY` (`direct` = none) → system proxy on localhost → Px on 127.0.0.1:3128 from the start → system/direct; 407 → Px kept.
- 2026-12-16: the prompt file is now a rule file (.txt/.md/.docx/.pdf, `rule_files.py`); files with `class_label` are sent unchanged (thesis parity), others get the answer format with the confirmed classes appended.

## Deliberate differences since 2026-12-22 (user: the program is for colleagues, better beats thesis parity)
- Pictures: white behind transparent PNGs, EXIF rotation applied, .bmp and .webp accepted in image mode.
- PDF pages: OpenAI-compatible models get the first 10 pages per PDF (was 4), 4 when the model refuses that. Any page limit of a model is written into Files_Used and Pages_Sent_Status (was "Full Document").
- Too large: over 100 pages the pages are shared out to 100 in total (was 10 per file), then at most 50, 25, 10 per file, then the old step-down; more than one biggest file can be dropped.
- Claude up to 4.6 gets temperature 0 (was left out, which means 1); 4.7 and later take none (`takes_temperature`; the page greys the field out and says so). For unknown models it is left out only when the model refuses it (asked once per program start, then remembered). The column Temperature then says "model default", also for reasoning models.
- Answers in several text parts are joined; an answer cut off at the output limit is named in Processing_Status.
- "413" inside an answer with a class label is not a "too large" error. Rows without input files are looked up again on resume. Typo BAUGUPPPE corrected.
- A connection closed twice while sending more than 5 MB counts as "too large" (some proxies do not answer 413). A size refused with 413 is not uploaded again during the same program start.
- OpenAI-compatible models: at most 50 pictures per request (Azure limit), shared out over all PDFs.
- Compression before leaving out pages (`pdf_compress.py`, own process): after a refused request large pictures inside PDFs are reduced to 150 dpi JPEG (text and lines unchanged), heavy pages become one picture with invisible text; image mode and OpenAI-compatible models get smaller pictures. For Claude, PDFs from 4 MB on are compressed before the first request, and as many pages as fit are kept (was at most 10). Pages_Sent_Status names compressed files.
- File names: `BG_Klassifikation_{rule file}_{model}_{pdf|image|text}_only[_runNN]_{time}.xlsx` for all three file types (was `prompt_development_…`, for PDF `nachlauf_prompt_development_…`), log `logs/batch_{time}.log` (was `prompt_dev_…`). Older files can still be evaluated and completed.
- 2026-12-31: a connection the local proxy closed after about 30 s without data is not sent again inside the request (the scripts: 4 attempts, the OpenAI SDK: 3); the re-run rounds (`--retry-rounds`) still apply. Requests above 5 MB keep the "too large" handling. Other passing GPT errors are retried as before (3 attempts, now in `batch_requests.py`).
