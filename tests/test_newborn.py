import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
import engine  # noqa: E402


class TestNewbornModule(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.module = engine.load_module("imci-2019-newborn-0-to-2m")
        data = json.loads((ROOT / "tests" / "cases-newborn.json").read_text(encoding="utf-8"))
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

    def test_age_band_days_declared(self):
        self.assertEqual(self.module["age_band_days"]["max_days"], 59)

    def test_rule_ids_unique_and_cited(self):
        ids = [r["rule_id"] for r in self.module["rules"]]
        self.assertEqual(len(ids), len(set(ids)))
        for r in self.module["rules"]:
            self.assertGreaterEqual(r["source"]["page"], 1)
            self.assertTrue(r["source"]["row"])
            self.assertEqual(r["clinical_signoff"], False)


if __name__ == "__main__":
    unittest.main(verbosity=2)
