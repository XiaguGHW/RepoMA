"""farm_models.json decides endpoint, URL path and request name of every model."""

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import farm_models  # noqa: E402

B = "https://farm/api"


class FarmModelTable(unittest.TestCase):
    def test_table_entries_route_to_their_endpoint(self):
        cases = {
            "glm-5.2": ("openai", f"{B}/providers/bosch/msp/glm-5.2/v1", "zai-glm-52"),
            "qwen3.8-27b": ("openai", f"{B}/providers/bosch/msp/qwen3.8-27b/v1", "Qwen-38-27B"),
            "llama-3.3-70b-instruct": ("openai", f"{B}/openai/deployments/llama-3.3-70B-instruct",
                                       "llama-3.3-70B-instruct"),
            "deepseek-v4-pro-2026-04-23": ("openai", f"{B}/openai/deployments/deepseek-v4-pro-2026-04-23",
                                           "deepseek-v4-pro-2026-04-23"),
        }
        for model, (family, url, request) in cases.items():
            farm = farm_models.resolve(model)
            self.assertEqual((farm.family, farm.openai_base_url(B), farm.request_model), (family, url, request), model)
        self.assertTrue(farm_models.resolve("gpt-5.5-2026-04-24").wants_api_version)
        self.assertFalse(farm_models.resolve("glm-5.2").wants_api_version)
        self.assertEqual(farm_models.resolve("claude-haiku-5-5").family, "claude")
        self.assertEqual(farm_models.resolve("gemini-2.5-pro").family, "gemini")

    def test_menu_groups_by_maker(self):
        groups = {group["group"]: [model["id"] for model in group["models"]] for group in farm_models.menu()}
        self.assertEqual(list(groups), ["anthropic", "google", "openai", "open"])
        self.assertIn("claude-haiku-5-5", groups["anthropic"])
        self.assertIn("gemini-2.5-pro", groups["google"])
        self.assertIn("glm-5.2", groups["open"])
        every = [model for ids in groups.values() for model in ids]
        self.assertEqual(len(every), len(set(every)))
        self.assertNotIn("deepseek-r1-0528-maas", every)  # retired on the Farm

    def test_manual_entry_and_name_rules(self):
        farm = farm_models.resolve("vllm:glm-5.4=GLM-5.4")
        self.assertEqual((farm.endpoint, farm.path_id, farm.request_model), ("vllm", "glm-5.4", "GLM-5.4"))
        farm = farm_models.resolve("vertex-openai:llama-4-maas=meta/llama-4-maas")
        self.assertEqual(farm.openai_base_url(B), f"{B}/google/v1/endpoints/llama-4-maas/openapi")
        self.assertEqual(farm_models.resolve("gpt-9-preview").endpoint, "azure")
        self.assertEqual(farm_models.resolve("qwen9-1b").endpoint, "vllm")
        self.assertEqual(farm_models.resolve("gemini-9-flash").family, "gemini")
        with self.assertRaises(ValueError):
            farm_models.resolve("mistral-large")

    def test_edited_table_is_read_again_and_broken_table_is_empty(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "farm_models.json"
            path.write_text(json.dumps({"groups": [{"group": "open", "label": "Open", "models": [
                {"id": "glm-6", "label": "GLM-6", "endpoint": "vllm", "model": "GLM-6-Big"}]}]}), encoding="utf-8")
            self.assertEqual(farm_models.resolve("glm-6", path).request_model, "GLM-6-Big")
            path.write_text(json.dumps({"groups": [{"group": "open", "label": "Open", "models": [
                {"id": "glm-6", "label": "GLM-6", "endpoint": "vllm", "model": "GLM-6-Bigger"}]}]}),
                encoding="utf-8")
            os.utime(path, (1, 2_000_000_000))  # a new modification time, even on coarse file systems
            self.assertEqual(farm_models.resolve("glm-6", path).request_model, "GLM-6-Bigger")
            path.write_text("{broken", encoding="utf-8")
            os.utime(path, (1, 2_000_000_100))
            with self.assertLogs(level="WARNING"):
                self.assertEqual(farm_models.menu(path), [])
            self.assertEqual(farm_models.resolve("glm-6", path).request_model, "glm-6")  # name rule still works


if __name__ == "__main__":
    unittest.main(verbosity=2)
