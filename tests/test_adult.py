import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
import engine  # noqa: E402


class TestAdultModule(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.module = engine.load_module("bec-2018-adult-16y-plus")
        data = json.loads((ROOT / "tests" / "cases-adult.json").read_text(encoding="utf-8"))
        cls.base = data["base"]
        cls.cases = data["cases"]

    def _run(self, overrides):
        answers = dict(self.base)
        answers.update(overrides)
        return engine.evaluate(self.module, answers)

    def test_cases(self):
        for case in self.cases:
            with self.subTest(case=case["name"]):
                res = self._run(case["set"])
                self.assertEqual(res["decision"], case["expect"]["decision"], res)
                fired = case["expect"].get("fired_includes")
                if fired:
                    self.assertIn(fired, res["fired"])
                reason = case["expect"].get("reason")
                if reason:
                    self.assertEqual(res.get("reason"), reason, res)

    def test_band_runs_to_the_oldest_age(self):
        self.assertEqual(self.module["age_band"]["max_months"], 1200)

    def test_rule_ids_unique_and_unsigned(self):
        ids = [r["rule_id"] for r in self.module["rules"]]
        self.assertEqual(len(ids), len(set(ids)))
        for r in self.module["rules"]:
            self.assertEqual(r["clinical_signoff"], False)


if __name__ == "__main__":
    unittest.main(verbosity=2)
