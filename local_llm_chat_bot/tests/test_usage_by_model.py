"""Session usage per model: new input, cache write/read, output and cost kept apart."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from code_chat_agent import ProjectState  # noqa: E402
from release_safety import normalize_usage  # noqa: E402


class UsageByModel(unittest.TestCase):
    def test_claude_and_gemini_rows(self):
        aggregate: dict = {}
        claude = normalize_usage({"input_tokens": 1000, "cache_creation_input_tokens": 9000,
                                  "cache_read_input_tokens": 0, "output_tokens": 500})
        ProjectState._note_model_usage(aggregate, "claude-sonnet-5-5", claude,
                                       {"cost_usd": None, "known_cost_usd": 0.01, "unpriced_tokens": {"cache_write": 9000}})
        gemini = normalize_usage({"promptTokenCount": 4000, "cachedContentTokenCount": 1000,
                                  "candidatesTokenCount": 300, "totalTokenCount": 4300})
        ProjectState._note_model_usage(aggregate, "gemini-3.5-flash", gemini, {"cost_usd": 0.002})
        ProjectState._note_model_usage(aggregate, "gemini-3.5-flash", gemini, {"cost_usd": 0.002})
        rows = aggregate["by_model"]
        self.assertEqual({k: rows["claude-sonnet-5-5"][k] for k in ("requests", "uncached_input", "cache_write",
                                                                     "cache_read", "output", "unpriced_requests")},
                         {"requests": 1, "uncached_input": 1000, "cache_write": 9000, "cache_read": 0,
                          "output": 500, "unpriced_requests": 1})
        self.assertEqual(rows["claude-sonnet-5-5"]["unpriced_tokens"], {"cache_write": 9000})
        flash = rows["gemini-3.5-flash"]
        self.assertEqual((flash["requests"], flash["uncached_input"], flash["cache_read"], flash["output"]),
                         (2, 6000, 2000, 600))
        self.assertAlmostEqual(flash["known_cost_usd"], 0.004)
        self.assertEqual(flash["unpriced_requests"], 0)

    def test_missing_usage_is_counted(self):
        aggregate: dict = {}
        ProjectState._note_model_usage(aggregate, "glm-5.2", normalize_usage({}), None)
        row = aggregate["by_model"]["glm-5.2"]
        self.assertEqual((row["requests"], row["usage_missing_requests"], row["unpriced_requests"]), (1, 1, 1))


if __name__ == "__main__":
    unittest.main(verbosity=2)
