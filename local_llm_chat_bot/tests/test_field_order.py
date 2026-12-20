"""The model is chosen before the rule file: it is the model that reads the rules."""
from pathlib import Path
import unittest

STATIC = Path(__file__).resolve().parents[1] / "static"


class ModelBeforeRules(unittest.TestCase):
    def test_batch_form_asks_for_the_model_first(self):
        html = (STATIC / "evaluation.html").read_text(encoding="utf-8")
        self.assertLess(html.index('<label id="t_b_model">'), html.index('<label id="t_b_prompt">'))

    def test_chat_rules_drawer_asks_for_the_model_first(self):
        js = (STATIC / "workbench.js").read_text(encoding="utf-8")
        self.assertLess(js.index('<label for="rulemodel">'), js.index('<label for="contextcodebookpath">'))


if __name__ == "__main__":
    unittest.main()
