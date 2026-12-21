import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
import engine  # noqa: E402


class TestRouter(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fever = json.loads((ROOT / "tests" / "cases.json").read_text(encoding="utf-8"))["base"]
        cls.newborn = json.loads((ROOT / "tests" / "cases-newborn.json").read_text(encoding="utf-8"))["base"]
        cls.adult = json.loads((ROOT / "tests" / "cases-adult.json").read_text(encoding="utf-8"))["base"]
        cls.registry = engine.load_registry()

    def test_age_30_routes_to_fever_band(self):
        a = dict(self.fever); a["age_months"] = 30
        res = engine.route(a)
        self.assertEqual(res["decision"], "green")
        self.assertIn("Fever", res["band"])

    def test_age_one_month_routes_to_newborn_band(self):
        res = engine.route(dict(self.newborn))
        self.assertEqual(res["decision"], "green")
        self.assertIn("Birth", res["band"])

    def test_unimplemented_band_is_refused(self):
        for age in (72, 150):
            with self.subTest(age=age):
                a = dict(self.fever); a["age_months"] = age
                res = engine.route(a)
                self.assertEqual(res["decision"], "refuse_out_of_scope")
                self.assertIn("not implemented", res["reason"])

    def test_adult_and_senior_ages_route_to_adult_band(self):
        for age in (300, 800):
            with self.subTest(age=age):
                a = dict(self.adult); a["age_months"] = age
                res = engine.route(a)
                self.assertEqual(res["decision"], "green")
                self.assertIn("Adult", res["band"])

    def test_newborn_signs_do_not_leak_into_the_fever_band(self):
        # A one-month-old given only fever-module answers must not receive a fever answer.
        a = dict(self.fever); a["age_months"] = 1
        res = engine.route(a)
        self.assertNotEqual(res["decision"], "green")

    def test_every_band_in_registry_is_reachable(self):
        for m in self.registry["modules"]:
            with self.subTest(band=m["id"]):
                self.assertIsNotNone(engine.pick_module(m["age_band"][0], self.registry))

    def test_missing_age(self):
        a = dict(self.fever); a.pop("age_months", None)
        self.assertEqual(engine.route(a)["decision"], "cannot_tell")


if __name__ == "__main__":
    unittest.main(verbosity=2)
