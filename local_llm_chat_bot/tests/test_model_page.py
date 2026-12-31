"""A saved Docupedia "Model Endpoint Reference" page adds models to the menus (layout as on 2026-12-09)."""
import json
import os
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import farm_models  # noqa: E402
import model_page  # noqa: E402

MATRIX = """<h2 id="matrix">Model Endpoint Availability Matrix</h2>
<table class="confluenceTable"><tbody>
<tr><th>Creator</th><th>Model</th><th>#1 Azure OpenAI</th><th>#2 Vertex AI</th></tr>
<tr><td rowspan="2">Anthropic</td><td>Claude Opus 5.5 <strong>(New)</strong></td><td>-</td><td>ok</td></tr>
<tr><td>Claude Sonnet 4.6</td><td>-</td><td>ok</td></tr></tbody></table>"""

PAGE = """<html><body><div class="page-metadata">Created by Somebody, last updated on 2026, Dec 09 &bull; 13 minute read</div>
<h2>Supported Endpoints</h2>
<table class="confluenceTable"><tr><th>#</th><th>Endpoint</th><th>API Path <code>{api_path}</code></th></tr>
<tr><td>1</td><td>Azure OpenAI API</td><td><code>openai/deployments/{deployment_name}/chat/completions</code></td></tr></table>
""" + MATRIX + """
<h2>Model Endpoint Specifications</h2>
<h3>Endpoint #1: Azure OpenAI API</h3>
<p><strong>Available Models on Endpoint #1</strong></p>
<table class="confluenceTable"><tbody>
<tr><th>Creator</th><th>Model</th><th>Model Version</th><th>Deployment Name <code>{deployment_name}</code></th><th>Provider Documentation</th></tr>
<tr><td rowspan="2">DeepSeek</td><td>DeepSeek-V4-Pro</td><td>2026-04-23</td><td><code>deepseek-v4-pro-2026-04-23</code></td><td><a href="#">Docs</a></td></tr>
<tr><td>DeepSeek-V4-Flash</td><td>2026-04-23</td><td><code>deepseek-v4-flash-2026-04-23</code></td><td>Docs</td></tr>
<tr><td>Meta</td><td>Llama 3.3 70B</td><td>5</td><td><code>llama-3.3-70B-instruct</code></td><td>Docs</td></tr>
<tr><td rowspan="4">OpenAI</td><td>GPT-6 Luna <strong>(New)</strong></td><td>2026-09-22</td><td><code>gpt-6-luna-2026-09-22</code></td><td>Docs</td></tr>
<tr><td>GPT Image 2</td><td>1</td><td><code>gpt-image-2</code></td><td>Docs</td></tr>
<tr><td>text-embedding-3-small</td><td>1</td><td><code>text-embedding-3-small</code></td><td>Docs</td></tr>
<tr><td>Whisper</td><td>1</td><td><code>whisper</code></td><td>Docs</td></tr>
</tbody></table>
<h3>Endpoint #2: Vertex AI API</h3>
<h4>Available Models on Endpoint #2</h4>
<table class="confluenceTable"><tbody>
<tr><th>Creator</th><th>Model</th><th>Publisher <code>{publisher}</code></th><th>Model ID <code>{model_id}</code></th><th>Provider Documentation</th><th>Retirement Date</th></tr>
<tr><td rowspan="2">Anthropic</td><td>Claude Opus 5.5 <strong>(New)</strong></td><td><code>anthropic</code></td><td><code>claude-opus-5-5</code></td><td>Docs</td><td>N/A</td></tr>
<tr><td>Claude Opus 4.6</td><td><code>anthropic</code></td><td><code>claude-opus-4-6</code></td><td>Docs</td><td>2026-01-31</td></tr>
<tr><td rowspan="2">Google</td><td>Gemini 4 Hydrogen<br/><strong>(New)</strong></td><td><code>google</code></td><td><code>gemini-4-hydrogen</code></td><td>Docs</td><td>N/A</td></tr>
<tr><td>Gemini Embedding 2</td><td><code>google</code></td><td><code>gemini-embedding-2</code></td><td>Docs</td><td>N/A</td></tr>
</tbody></table>
<h3>Endpoint #3: Vertex AI (OpenAI-compatible) API</h3>
<h4>Available Models on Endpoint #3</h4>
<table class="confluenceTable"><tbody>
<tr><th>Creator</th><th>Model</th><th>Model ID <code>{model_id}</code></th><th>Model <code>"model"</code></th><th>Provider Documentation</th></tr>
<tr><td rowspan="2">Google</td><td>Gemini 4 Hydrogen (New)</td><td><code>gemini-4-hydrogen</code></td><td><code>google/gemini-4-hydrogen</code></td><td>Docs</td></tr>
<tr><td>Gemini 3.5 Flash-Lite</td><td><code>gemini-3.5-flash-<br/>lite</code></td><td><code>google/gemini-3.5-flash-lite</code></td><td>Docs</td></tr>
</tbody></table>
<h3>Endpoint #4: Vertex AI (Azure OpenAI-compatible) API</h3>
<h4>Available Models on Endpoint #4</h4>
<table class="confluenceTable"><tbody>
<tr><th>Creator</th><th>Model</th><th>Model ID <code>{model_id}</code></th><th>Model <code>"model"</code></th></tr>
<tr><td>Google</td><td>Gemini 9 Only Four</td><td><code>gemini-9-only-four</code></td><td><code>google/gemini-9-only-four</code></td></tr>
</tbody></table>
<h3>Endpoint #5: Azure Mistral Document AI API</h3>
<h4>Available Models on Endpoint #5</h4>
<table class="confluenceTable"><tbody>
<tr><th>Creator</th><th>Model</th><th>Provider Documentation</th><th>Retirement Date</th></tr>
<tr><td>Mistral AI</td><td>Mistral Document AI 2512</td><td>Docs</td><td>N/A</td></tr>
</tbody></table>
<h3>Endpoint #6: vLLM (OpenAI-compatible) API</h3>
<h4>Available Models on Endpoint #6</h4>
<table class="confluenceTable"><tbody>
<tr><th>Creator</th><th>Model</th><th>Model ID <code>{model_id}</code></th><th>Model <code>"model"</code></th><th>Provider Documentation</th></tr>
<tr><td rowspan="2">z.AI</td><td>GLM-5.3-Flash <strong>(New)</strong></td><td><code>glm-5.3-flash</code></td><td><code>GLM-5.3-Flash</code></td><td>MSP</td></tr>
<tr><td>GLM-5.2</td><td><code>glm-5.2</code></td><td><code>zai-glm-52</code></td><td>MSP</td></tr>
<tr><td>DeepSeek</td><td>DeepSeek-V4-Flash</td><td><code>deepseek-v4-flash</code></td><td><code>DeepSeek-V4-Flash-0731</code></td><td>MSP</td></tr>
<tr><td>Qwen</td><td>Qwen3.8-27B</td><td><code>qwen3.8-27b</code></td><td><code>Qwen-38-27B</code></td><td>MSP</td></tr>
</tbody></table>
<h2>Retired Model Endpoints</h2>
<table class="confluenceTable"><tbody>
<tr><th>Creator</th><th>Model</th><th>Model ID <code>{model_id}</code></th><th>Retirement Date</th></tr>
<tr><td>Google</td><td>Gemini 1.0 Old</td><td><code>gemini-1.0-old</code></td><td>2025-01-01</td></tr>
</tbody></table></body></html>"""


class ModelPage(unittest.TestCase):
    def models(self, html=PAGE):
        models, updated = model_page.parse_endpoint_html(html, today=date(2026, 12, 19))
        return {m["id"]: m for m in models}, updated

    def test_reads_the_chat_models_of_the_four_endpoints(self):
        models, updated = self.models()
        self.assertEqual(updated, "2026-12-09")
        self.assertEqual(set(models), {"deepseek-v4-pro-2026-04-23", "deepseek-v4-flash-2026-04-23",
                                       "llama-3.3-70b-instruct", "gpt-6-luna-2026-09-22", "claude-opus-5-5",
                                       "gemini-4-hydrogen", "gemini-3.5-flash-lite", "glm-5.3-flash", "glm-5.2",
                                       "qwen3.8-27b"})
        # skipped: matrix, embeddings/images/speech, retired, #4, #5, the Retired section
        self.assertEqual(models["claude-opus-5-5"], {"id": "claude-opus-5-5", "label": "Claude Opus 5.5",
                                                     "endpoint": "vertex", "publisher": "anthropic",
                                                     "group": "anthropic"})
        self.assertEqual(models["gemini-4-hydrogen"]["endpoint"], "vertex")  # #2 before #3
        self.assertEqual(models["gemini-4-hydrogen"]["label"], "Gemini 4 Hydrogen")
        self.assertEqual(models["gemini-3.5-flash-lite"]["model"], "google/gemini-3.5-flash-lite")
        self.assertEqual(models["llama-3.3-70b-instruct"]["path_id"], "llama-3.3-70B-instruct")
        self.assertEqual(models["llama-3.3-70b-instruct"]["group"], "open")
        self.assertEqual(models["gpt-6-luna-2026-09-22"]["group"], "openai")
        self.assertEqual(models["glm-5.2"]["model"], "zai-glm-52")
        self.assertEqual(models["glm-5.3-flash"]["model"], "GLM-5.3-Flash")
        self.assertEqual((models["glm-5.2"]["endpoint"], models["glm-5.2"]["group"]), ("vllm", "open"))
        self.assertNotIn("deepseek-v4-flash", models)  # same model on #1 and #6: #1 wins, one menu entry

    def test_header_rows_inside_a_table_and_mistral_are_no_models(self):
        header = ('<tr><th>Creator</th><th>Model</th><th>Publisher <code>{publisher}</code></th>'
                  '<th>Model ID <code>{model_id}</code></th><th>Provider Documentation</th><th>Retirement Date</th></tr>')
        last = "<tr><td>Gemini Embedding 2</td>"
        self.assertIn(last, PAGE)
        before, after = PAGE.split(last)
        row, rest = after.split("</tr>", 1)
        html = (before + last + row + "</tr>" + header
                + '<tr><td rowspan="2">Mistral AI</td><td>Codestral 2</td><td>mistralai</td><td>codestral-2</td><td>Docs</td><td>N/A</td></tr>'
                + '<tr><td>Mistral Small 3.1 (25.03)</td><td>mistralai</td><td>mistral-small-2503</td><td>Docs</td><td>N/A</td></tr>'
                + header.replace("<th>Creator</th><th>Model</th>", "<th>Model</th><th>Creator</th>")
                + '<tr><td>Gemini 4 Neon</td><td>Google</td><td>google</td><td>gemini-4-neon</td><td>Docs</td><td>N/A</td></tr>'
                + rest)
        models, _ = self.models(html)
        self.assertEqual(set(models) - set(self.models()[0]), {"gemini-4-neon"})
        self.assertEqual(models["gemini-4-neon"]["label"], "Gemini 4 Neon")
        self.assertNotIn("Model", [m["label"] for m in models.values()])

    def test_a_model_retired_on_one_endpoint_uses_its_id_on_the_other(self):
        """DeepSeek-V4-Flash: retired on #6 (2026-12-14), still in use on #1 under another ID."""
        folder = Path(tempfile.mkdtemp())
        table = folder / "farm_models.json"
        table.write_text(json.dumps({"groups": [{"group": "open", "label": "Open models", "models": [
            {"id": "deepseek-v4-flash", "label": "DeepSeek-V4-Flash", "endpoint": "vllm",
             "model": "DeepSeek-V4-Flash-0731"}]}]}), encoding="utf-8")

        def flash():
            return [m["id"] for g in farm_models.menu(table) for m in g["models"] if m["label"] == "DeepSeek-V4-Flash"]
        page = folder / "Model Endpoint Reference.html"
        page.write_text(PAGE, encoding="utf-8")
        self.assertEqual(flash(), ["deepseek-v4-flash"])  # in use on both: the table's entry stays, once
        section = PAGE.index("Available Models on Endpoint #6")
        old = "<td><code>DeepSeek-V4-Flash-0731</code></td><td>MSP</td></tr>"
        self.assertIn(old, PAGE[section:])
        tail = PAGE[section:].replace("<th>Provider Documentation</th></tr>",
                                      "<th>Provider Documentation</th><th>Retirement Date</th></tr>", 1)
        page.write_text(PAGE[:section] + tail.replace(old, old[:-5] + "<td>2026-01-14</td></tr>"), encoding="utf-8")
        os.utime(page, (page.stat().st_atime, page.stat().st_mtime + 5))
        self.assertEqual(flash(), ["deepseek-v4-flash-2026-04-23"])
        entry = farm_models.resolve("deepseek-v4-flash-2026-04-23", table)
        self.assertEqual((entry.endpoint, entry.path_id), ("azure", "deepseek-v4-flash-2026-04-23"))

    def test_retirement_dates_as_written_on_the_page(self):
        today = date(2026, 12, 20)
        for text in ("No retirement date announced", "N/A", "October 13, 2027 or later", "July 21, 2027 or later",
                     "Not sooner than September 22, 2027.", "Not sooner than December 24, 2026.",
                     "Not sooner than December 1, 2026.", "2027-01-31", "January 31, 2027", ""):
            self.assertFalse(model_page._retired(text, today), text)
        for text in ("2026-01-31", "January 31, 2026", "Dec 19, 2026", "November 3 2026"):
            self.assertTrue(model_page._retired(text, today), text)

    def test_without_headings_the_columns_decide(self):
        html = PAGE.replace("<h4>Available Models on Endpoint #", "<h4>Models #")
        models, _ = self.models(html)
        self.assertEqual(models["glm-5.2"]["endpoint"], "vllm")
        self.assertEqual(models["claude-opus-5-5"]["endpoint"], "vertex")
        self.assertEqual(models["gemini-3.5-flash-lite"]["endpoint"], "vertex-openai")

    def test_the_page_decides_the_menu_and_typed_ids_still_work(self):
        folder = Path(tempfile.mkdtemp())
        table = folder / "farm_models.json"
        table.write_text(json.dumps({"updated": "2026-12-15", "groups": [
            {"group": "anthropic", "label": "Anthropic (Claude)", "models": [
                {"id": "claude-opus-5-5", "label": "Claude Opus 5.5 (thesis)", "endpoint": "vertex", "publisher": "anthropic"}]},
            {"group": "google", "label": "Google (Gemini)", "models": [
                {"id": "gemini-2.5-pro", "label": "Gemini 2.5 Pro", "endpoint": "vertex", "publisher": "google"}]},
            {"group": "open", "label": "Open models", "models": [
                {"id": "glm-5.2", "label": "GLM-5.2", "endpoint": "vllm", "model": "GLM-5.2-own"},
                {"id": "qwen-own", "label": "Qwen3.8-27B", "endpoint": "vllm"}]}]}), encoding="utf-8")
        self.assertEqual(farm_models.load_table(table)["page_source"], {"kind": "bundled"})
        page = folder / "\u2689 Model Endpoint Reference - Bosch Model Farm (BMF) - Docupedia II.html"
        page.write_text(PAGE, encoding="utf-8")
        (folder / "Pricing - Bosch Model Farm.html").write_text("<table><tr><th>Model</th><th>Input Price</th></tr></table>",
                                                               encoding="utf-8")
        data = farm_models.load_table(table)
        self.assertEqual(data["page_source"]["kind"], "page")
        self.assertEqual(data["page_source"]["date"], "2026-12-09")
        self.assertEqual(data["page_source"]["added"], data["page_source"]["models"] - 2)  # by ID
        self.assertEqual(farm_models.resolve("claude-opus-5-5", table).label, "Claude Opus 5.5 (thesis)")
        self.assertEqual(farm_models.resolve("glm-5.2", table).request_model, "GLM-5.2-own")  # listed stays
        glm = farm_models.resolve("glm-5.3-flash", table)
        self.assertEqual((glm.endpoint, glm.path_id, glm.request_model), ("vllm", "glm-5.3-flash", "GLM-5.3-Flash"))
        llama = farm_models.resolve("llama-3.3-70b-instruct", table)
        self.assertEqual((llama.endpoint, llama.path_id), ("azure", "llama-3.3-70B-instruct"))
        flash = farm_models.resolve("gemini-3.5-flash-lite", table)
        self.assertEqual(flash.openai_base_url("https://farm/api"),
                         "https://farm/api/google/v1/endpoints/gemini-3.5-flash-lite/openapi")
        self.assertEqual(data["page_source"]["hidden"], 2)
        menu = {g["group"]: [m["id"] for m in g["models"]] for g in farm_models.menu(table)}
        self.assertNotIn("gemini-2.5-pro", menu["google"])  # not on the page: hidden from the menus
        old = farm_models.resolve("gemini-2.5-pro", table)  # ... but a typed ID still works
        self.assertEqual((old.endpoint, old.publisher), ("vertex", "google"))
        self.assertIn("gpt-6-luna-2026-09-22", menu["openai"])  # a new group from the page
        self.assertEqual(menu["anthropic"][0], "claude-opus-5-5")
        self.assertIn("qwen3.8-27b", menu["open"])  # the page's ID replaces ...
        self.assertNotIn("qwen-own", menu["open"])  # ... one that is not on the page: still one entry
        # A broken or foreign page leaves the table as it is.
        page.write_text("<html>Available Models on Endpoint #1 model id</html>", encoding="utf-8")
        os.utime(page, (page.stat().st_atime, page.stat().st_mtime + 5))
        data = farm_models.load_table(table)
        self.assertEqual(data["page_source"]["kind"], "bundled")
        self.assertIn("0 models", data["page_source"]["page_error"])
        self.assertEqual(len(farm_models.listed_models(table)), 4)
        self.assertIn("gemini-2.5-pro", [m["id"] for g in farm_models.menu(table) for m in g["models"]])


if __name__ == "__main__":
    unittest.main()
