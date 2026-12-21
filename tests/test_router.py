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
        cls.base = json.loads((ROOT / "tests" / "cases.json").read_text(encoding="utf-8"))["base"]
        cls.registry = engine.load_registry()

    def answers(self, age):
        a = dict(self.base)
        a["age_months"] = age
        return a

    def test_implemented_band_routes_and_answers(self):
        res = engine.route(self.answers(30))
        self.assertEqual(res["decision"], "green")
        self.assertIn("2 months", res["band"])

    def test_newborn_band_is_refused_not_approximated(self):
        res = engine.route(self.answers(1))
        self.assertEqual(res["decision"], "refuse_out_of_scope")
        self.assertIn("newborn", res["reason"])

    def test_unimplemented_bands_are_refused(self):
        for age in (72, 300, 800):
            with self.subTest(age=age):
                res = engine.route(self.answers(age))
                self.assertEqual(res["decision"], "refuse_out_of_scope")
                self.assertIn("not implemented", res["reason"])

    def test_every_band_in_registry_is_reachable(self):
        bands = engine.load_registry()["modules"]
        for m in bands:
            lo, hi = m["age_band"]
            with self.subTest(band=m["id"]):
                picked = engine.pick_module(lo, self.registry)
                self.assertIsNotNone(picked)

    def test_missing_age(self):
        a = dict(self.base)
        a.pop("age_months", None)
        self.assertEqual(engine.route(a)["decision"], "cannot_tell")


if __name__ == "__main__":
    unittest.main(verbosity=2)
