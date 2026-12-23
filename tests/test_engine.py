import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
import engine  # noqa: E402


class TestFeverModule(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.module = engine.load_module("imci-2014-fever-2m-to-5y")
        data = json.loads((ROOT / "tests" / "cases.json").read_text(encoding="utf-8"))
        cls.base = data["base"]
        cls.cases = data["cases"]

    def _run(self, overrides):
        answers = dict(self.base)
        answers.update(overrides)
        return engine.evaluate(self.module, answers)

    def test_cases(self):
        for case in self.cases:
            with self.subTest(case=case["name"]):
                result = self._run(case["set"])
                self.assertEqual(result["decision"], case["expect"]["decision"], result)
                fired = case["expect"].get("fired_includes")
                if fired:
                    self.assertIn(fired, result["fired"])
                reason = case["expect"].get("reason")
                if reason:
                    self.assertEqual(result.get("reason"), reason, result)

    def test_every_rule_declares_source_and_page(self):
        for rule in self.module["rules"]:
            self.assertTrue(rule["source"]["page"] >= 1, rule["rule_id"])
            self.assertTrue(rule["source"]["row"], rule["rule_id"])
            self.assertIn(rule["severity"], {"pink", "yellow", "green"})

    def test_rule_ids_unique(self):
        ids = [r["rule_id"] for r in self.module["rules"]]
        self.assertEqual(len(ids), len(set(ids)))

    def test_missing_fact_is_not_false(self):
        answers = dict(self.base)
        answers.update({"malaria_test": "negative", "other_bacterial_cause": None})
        result = engine.evaluate(self.module, answers)
        self.assertEqual(result["decision"], "cannot_tell")

    def test_chart_refused_when_fever_not_measured(self):
        answers = dict(self.base)
        answers.pop("fever", None)
        result = engine.evaluate(self.module, answers)
        self.assertEqual(result["decision"], "refuse_out_of_scope")
        self.assertEqual(result["reason"], "chart_not_confirmed")

    def test_chart_refused_when_fever_absent(self):
        answers = dict(self.base)
        answers["fever"] = False
        result = engine.evaluate(self.module, answers)
        self.assertEqual(result["decision"], "refuse_out_of_scope")
        self.assertEqual(result["reason"], "chart_not_applicable")


if __name__ == "__main__":
    unittest.main(verbosity=2)
