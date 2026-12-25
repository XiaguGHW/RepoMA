#!/usr/bin/env python3
"""Baseline „nur Benennung“ (Name-only) mit Prompt P3 – ein Einzellauf je Modell über alle 185 BG.

Gleicher Ablauf wie die Text-Läufe: derselbe Connector (llm_connector_with_prompt_caching.py), dieselbe P3-Datei
als System-Prompt, keine Anhänge. Statt der Unterlagen erhält das Modell nur die Benennung (D und E) der Baugruppe.

Die Baugruppen (und ihre Benennungen) werden aus vorhandenen Ergebnisdateien übernommen (--names-from, z. B. ein
P3-Einzellauf auf 115 BG und einer auf 70 BG). So ist die BG-Menge identisch mit den übrigen Experimenten.
Zeilen mit prompt_engineering = yes (14 Vorversuchs-BG) werden übersprungen.

Ausgabe je Modell: name_only_P3_<Modell-ID>_<Zeitstempel>.xlsx (Blatt Sheet1), Spalten wie die übrigen Läufe
(SAP-Nummer, Teamcenter, Benennung (E/D), Predicted_Label, Reasoning, …, Token_Usage_JSON).

Aufruf (in 00_Skripte, siehe tools/commands.md):
  python run_name_only_p3.py --names-from "<Datei 115 BG>.xlsx" --names-from "<Datei 70 BG>.xlsx" --check
"""
from __future__ import annotations

import argparse
import importlib
import json
import logging
import os
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path
from typing import Any

import pandas as pd

try:
    from dotenv import load_dotenv
except ImportError:
    def load_dotenv(*_a: Any, **_k: Any) -> bool:
        return False

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

# Modell-IDs wie in den Dateinamen der bisherigen Läufe; bei Bedarf mit --model-id überschreiben.
MODELS: dict[str, dict[str, str]] = {
    "gemini-pro": {"display": "Gemini 2.5 Pro", "id": "gemini-2.5-pro"},
    "gemini-flash": {"display": "Gemini 2.5 Flash", "id": "gemini-2.5-flash"},
    "claude-haiku": {"display": "Claude Haiku 4.5", "id": "claude-haiku-4-5@20251001"},
    "claude-opus": {"display": "Claude Opus 4.8", "id": "claude-opus-4-8"},
    "gpt": {"display": "GPT-5.5", "id": "gpt-5.5-2026-04-24"},
    "deepseek": {"display": "DeepSeek-V4-Flash", "id": "deepseek-v4-flash-2026-04-23"},
}

# Kennung in der Modell-ID, um den passenden Eintrag im MODEL_REGISTRY des Original-Skripts zu finden
ID_PART = {"gemini-pro": "gemini-2.5-pro", "gemini-flash": "gemini-2.5-flash", "claude-haiku": "claude-haiku-4-5",
           "claude-opus": "claude-opus-4-8", "gpt": "gpt-5.5", "deepseek": "deepseek-v4-flash"}

# Wortlaut wie in run_raw_text_only_classification.py; nur die Eingabe (Benennung statt Rohtext) ist anders.
USER_TEMPLATE = (
    "Klassifiziere genau diese eine Baugruppe anhand des festen P3-Original-Prompts. "
    "Nutze ausschließlich die folgende Benennung. "
    "Es wurden keine Dateien angehängt.\n\n"
    "--- BEGIN BG NAME ---\n"
    "Benennung (D): {de}\n"
    "Benennung (E): {en}\n"
    "--- END BG NAME ---"
)


def load_original(name: str):
    """Original-Textskript als Modul laden (gleicher Ordner), für Modell-IDs, Endpunkte und P3-Pfad."""
    try:
        return importlib.import_module(name.removesuffix(".py"))
    except ImportError as e:
        print(f"Hinweis: {name} nicht geladen ({e}); es gelten die IDs in diesem Skript.")
        return None


def apply_registry(orig) -> None:
    reg = getattr(orig, "MODEL_REGISTRY", {}) if orig else {}
    for alias, part in ID_PART.items():
        hit = next((m for m in reg.values() if part in f"{m.get('id', '')} {m.get('api_model', '')}".lower()), None)
        if hit:
            MODELS[alias].update(id=hit["id"])
            if hit.get("api_model"):
                MODELS[alias]["api_model"] = hit["api_model"]
            if hit.get("openai_endpoint"):
                MODELS[alias]["endpoint"] = hit["openai_endpoint"]
        MODELS[alias]["quelle"] = "Original-Skript" if hit else "Standard in diesem Skript"


def preflight(aliases, conn_cls, stamp) -> list[str]:
    """Wie im Original: eine kurze Testanfrage je Modell. Modelle mit Fehler werden übersprungen."""
    ok = []
    for alias in aliases:
        m = MODELS[alias]
        try:
            res = str(make_connector(conn_cls, m, f"name_only_preflight_{alias}_{stamp}").ask_about_files(
                file_paths=[], question="Reply with exactly: OK", system_prompt=None,
                generation_config={"temperature": 0.0, "maxOutputTokens": 1000}))
        except Exception as e:  # noqa: BLE001
            res = f"Error: {e}"
        bad = res.strip().startswith(("Error:", "HTTP error", "Error after"))
        print(f"  {'FEHLER' if bad else 'ok':<7}{m['display']:<20} id={m['id']}  api_model={m.get('api_model', '–')}  "
              f"endpoint={m.get('endpoint', 'deployment')}  [{m.get('quelle', '')}]" + (f"\n          {res[:300]}" if bad else ""))
        if not bad:
            ok.append(alias)
    return ok


def make_connector(conn_cls, model, session):
    return conn_cls(model["id"], os.environ["BOSCH_FARM_SUBSCRIPTION_KEY"], session_id=session,
                    **({"api_model_name": model["api_model"]} if model.get("api_model") else {}),
                    **({"openai_endpoint": model["endpoint"]} if model.get("endpoint") else {}))


def clean(v: Any) -> str:
    if v is None:
        return ""
    s = str(v).strip()
    return "" if s.lower() in ("nan", "none", "[empty]") else s


def find_col(cols: list[str], *needles: str) -> str | None:
    for c in cols:
        lc = str(c).lower()
        if all(n in lc for n in needles):
            return c
    return None


def load_records(files: list[Path], sheet: str | None = None) -> list[dict[str, str]]:
    seen, out = set(), []
    for f in files:
        xl = pd.ExcelFile(f)
        sh = sheet if sheet in xl.sheet_names else ("Sheet1" if "Sheet1" in xl.sheet_names else xl.sheet_names[0])
        print(f"  {f.name}: Blatt '{sh}' (vorhanden: {xl.sheet_names})")
        df = pd.read_excel(f, sheet_name=sh, dtype=str)
        cols = list(df.columns)
        c_sap, c_tc = find_col(cols, "sap"), find_col(cols, "teamcenter")
        c_de, c_en = find_col(cols, "benennung", "(d"), find_col(cols, "benennung", "(e")
        c_pe = find_col(cols, "prompt", "engineer")
        if not (c_sap or c_tc) or not (c_de or c_en):
            raise ValueError(f"{f.name}: Spalten SAP/Teamcenter und Benennung (D/E) nicht gefunden: {cols}")
        n = 0
        for _, r in df.iterrows():
            if c_pe and clean(r[c_pe]).lower() == "yes":
                continue
            sap, tc = clean(r[c_sap]) if c_sap else "", clean(r[c_tc]) if c_tc else ""
            key = sap or tc
            if not key or key in seen:
                continue
            seen.add(key)
            out.append({"prompt_engineering": "no", "SAP-Nummer": sap, "Teamcenter": tc,
                        "Benennung (E)": clean(r[c_en]) if c_en else "",
                        "Benennung (D)": clean(r[c_de]) if c_de else ""})
            n += 1
        print(f"  {f.name}: {n} BG übernommen")
    return out


def extract_json(text: str) -> tuple[dict[str, Any] | None, str]:
    """Wie im Original-Textskript: reines / eingezäuntes JSON, sonst erstes gültiges JSON-Objekt."""
    t = str(text or "").strip()
    if t.startswith("```"):
        t = re.sub(r"^```(?:json)?\s*|\s*```$", "", t, flags=re.I | re.S).strip()
    dec = json.JSONDecoder()
    for m in re.finditer(r"\{", t):
        try:
            obj, _ = dec.raw_decode(t[m.start():])
        except json.JSONDecodeError:
            continue
        if isinstance(obj, dict):
            return obj, "OK"
    return None, "NO_JSON" if "{" not in t else "JSON_ERROR"


def pick(d: dict[str, Any] | None, *keys: str) -> str:
    if not d:
        return ""
    low = {str(k).lower(): v for k, v in d.items()}
    for k in keys:
        if k in low and low[k] not in (None, ""):
            v = low[k]
            return ", ".join(map(str, v)) if isinstance(v, list) else str(v)
    return ""


def classify(rec: dict[str, str], model: dict[str, str], prompt: str, args, conn_cls, session: str) -> dict[str, Any]:
    user = USER_TEMPLATE.format(de=rec["Benennung (D)"] or "–", en=rec["Benennung (E)"] or "–")
    gen = {"temperature": args.temperature, "topP": 0.95, "candidateCount": 1, "maxOutputTokens": args.max_output_tokens}
    raw, usage = "", {}
    for attempt in range(1, args.retries + 1):
        conn = make_connector(conn_cls, model, session)
        raw = conn.ask_about_files(file_paths=[], question=user, system_prompt=prompt, generation_config=gen)
        usage = conn.get_last_token_usage() or {}
        if not str(raw).startswith(("Error:", "HTTP error", "Error after")):
            break
        logging.warning("%s %s: Versuch %d fehlgeschlagen: %s", model["display"], rec["SAP-Nummer"] or rec["Teamcenter"], attempt, str(raw)[:200])
        time.sleep(5 * attempt)
    parsed, js = extract_json(raw)
    err = str(raw).startswith(("Error:", "HTTP error", "Error after"))
    return {
        **rec,
        "Predicted_Label": pick(parsed, "predicted_label", "class_label", "primary_class", "primary_type", "functional_class", "class", "label"),
        "Reasoning": pick(parsed, "reasoning", "rationale", "justification", "explanation"),
        "Confidence_Percent": pick(parsed, "confidence_percent", "confidence"),
        "Possible_Classes_If_Ambiguous": pick(parsed, "possible_classes_if_ambiguous", "possible_classes", "secondary_types", "alternative_classes"),
        "Processing_Status": "MODEL_CALL_ERROR" if err else ("SUCCESS" if parsed else js),
        "JSON_Parse_Status": js,
        "Input_Mode": "name_only",
        "Prompt_Config": "P3",
        "Prompt_File": str(args.prompt_file),
        "Temperature": args.temperature,
        "Raw_Model_Response": str(raw)[:32000],
        "Token_Usage_JSON": json.dumps(usage, ensure_ascii=False),
    }


def run_model(alias: str, records, prompt, args, conn_cls, stamp) -> Path:
    model = dict(MODELS[alias])
    if args.model_id:
        model["id"] = args.model_id
    if args.api_model:
        model["api_model"] = args.api_model
    if args.endpoint:
        model["endpoint"] = args.endpoint
    safe = re.sub(r"[^A-Za-z0-9.\-]+", "_", model["id"])
    out = args.output_dir / f"name_only_P3_{safe}_{stamp}.xlsx"
    out.parent.mkdir(parents=True, exist_ok=True)
    session = f"name_only_P3_{safe}_{stamp}"
    rows: list[dict[str, Any]] = []
    t0 = time.time()
    with ThreadPoolExecutor(max_workers=args.max_workers) as ex:
        futs = [ex.submit(classify, r, model, prompt, args, conn_cls, session) for r in records]
        for i, f in enumerate(as_completed(futs), 1):
            res = f.result()
            res.update({"Run_Model": model["id"], "Run_Timestamp": stamp})
            rows.append(res)
            if i % 20 == 0 or i == len(futs):
                pd.DataFrame(rows).to_excel(out, sheet_name="Sheet1", index=False)
                print(f"  {model['display']}: {i}/{len(futs)}")
    df = pd.DataFrame(rows)
    order = {(r["SAP-Nummer"] or r["Teamcenter"]): i for i, r in enumerate(records)}
    df["_o"] = [order.get(a or b, 0) for a, b in zip(df["SAP-Nummer"], df["Teamcenter"])]
    df = df.sort_values("_o").drop(columns="_o")
    df.to_excel(out, sheet_name="Sheet1", index=False)
    ok = (df["Processing_Status"] == "SUCCESS").sum()
    print(f"{model['display']}: {ok}/{len(df)} erfolgreich, {time.time() - t0:.0f} s -> {out}")
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--prompt-file", type=Path, default=None, help="P3-Datei; Standard: die des Original-Textskripts")
    ap.add_argument("--original", default="run_raw_text_only_classification", help="Original-Textskript im selben Ordner")
    ap.add_argument("--check", action="store_true", help="nur Testanfrage je Modell, keine Klassifikation")
    ap.add_argument("--names-from", "--input", dest="names_from", type=Path, action="append", required=True,
                    help="Eingabedatei(en) des Experiments (z. B. classification_experiment_dataset_v2.xlsx und "
                         "Experiment_Dataset_70BG.xlsx) oder Ergebnisdateien; benötigt nur SAP/Teamcenter und "
                         "Benennung (D/E). Ground-Truth-Spalten werden nicht gelesen. Mehrfach angeben.")
    ap.add_argument("--sheet", default=None, help="Blattname, falls nicht Sheet1/erstes Blatt")
    ap.add_argument("--models", nargs="+", choices=[*MODELS, "all"], default=["all"])
    ap.add_argument("--model-id", default=None, help="Modell-ID überschreiben (nur mit einem Modell)")
    ap.add_argument("--api-model", default=None)
    ap.add_argument("--endpoint", default=None, help="z. B. deployment / vertex (wie in den bisherigen Läufen)")
    ap.add_argument("--connector", default="llm_connector_with_prompt_caching", help="Modulname des Connectors (Datei im selben Ordner)")
    ap.add_argument("--temperature", type=float, default=0.0, help="wie in den bisherigen P3-Läufen (Spalte Temperature)")
    ap.add_argument("--max-workers", type=int, default=7)
    ap.add_argument("--max-output-tokens", type=int, default=4000)
    ap.add_argument("--retries", type=int, default=3)
    ap.add_argument("--max-bgs", type=int, default=None, help="Probelauf mit den ersten N BG")
    ap.add_argument("--output-dir", type=Path, default=Path("..") / "07_Name_only")
    args = ap.parse_args()

    load_dotenv(SCRIPT_DIR / ".env")
    load_dotenv(Path.cwd() / ".env")
    if not os.getenv("BOSCH_FARM_SUBSCRIPTION_KEY"):
        sys.exit("BOSCH_FARM_SUBSCRIPTION_KEY fehlt (.env oder Umgebung).")
    orig = load_original(args.original)
    apply_registry(orig)
    if args.prompt_file is None:
        args.prompt_file = getattr(orig, "FIXED_PROMPT_PATH", None)
        if args.prompt_file is None:
            sys.exit("P3-Datei nicht gefunden: bitte --prompt-file angeben.")
    if not args.prompt_file.is_file():
        sys.exit(f"P3-Datei nicht gefunden: {args.prompt_file} – bitte --prompt-file angeben.")
    print("P3-Prompt:", args.prompt_file)
    aliases = list(MODELS) if "all" in args.models else args.models
    if args.model_id and len(aliases) != 1:
        sys.exit("--model-id nur zusammen mit genau einem Modell.")
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    prompt = args.prompt_file.read_text(encoding="utf-8-sig").strip()
    if not prompt:
        sys.exit(f"Prompt-Datei leer: {args.prompt_file}")
    print("Baugruppen einlesen:")
    records = load_records(args.names_from, args.sheet)
    if args.max_bgs:
        records = records[: args.max_bgs]
    print(f"zusammen {len(records)} BG (Soll: 185)")
    conn_cls = getattr(importlib.import_module(args.connector), "LLMConnector")
    stamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    if len(aliases) == 1:
        MODELS[aliases[0]].update({k: v for k, v in (("id", args.model_id), ("api_model", args.api_model),
                                                     ("endpoint", args.endpoint)) if v})
    print("Testanfrage je Modell:")
    good = preflight(aliases, conn_cls, stamp)
    if args.check:
        return
    if len(good) < len(aliases):
        print("Übersprungen wegen Fehler:", ", ".join(MODELS[a]["display"] for a in aliases if a not in good))
    for alias in good:
        run_model(alias, records, prompt, args, conn_cls, stamp)


if __name__ == "__main__":
    main()
