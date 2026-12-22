"""Fuzz two invariants on the Python engine with random partial answers:
   1. green/yellow is never returned while a stricter rule is unevaluable
   2. supplying more information never weakens the answer
"""
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
import engine  # noqa: E402

RANK = {"pink": 0, "yellow": 1, "green": 2}
SEV = {"pink": 0, "yellow": 1, "green": 2, "cannot_tell": 3, "refuse_out_of_scope": 4}
rng = random.Random(7)


def rand_value(f):
    if f["type"] == "boolean":
        return rng.choice([True, False])
    if f["type"] == "enum":
        return rng.choice(f["values"])
    return rng.choice([0, 1, 3, 5, 30])


violations = 0
checked = 0
weakens = 0

for mod_file in sorted((ROOT / "rules").glob("*.json")):
    if mod_file.name == "registry.json":
        continue
    module = json.loads(mod_file.read_text(encoding="utf-8"))
    facts = module["facts"]
    for _ in range(1500):
        answers = {}
        for f in facts:
            if rng.random() < 0.55:
                answers[f["name"]] = rand_value(f)
        answers.setdefault("age_days", 5)
        answers.setdefault("age_months", 30)

        res = engine.evaluate(module, answers)
        checked += 1
        dec = res["decision"]
        if dec in ("yellow", "green"):
            for u in res.get("unevaluable", []):
                r = next(x for x in module["rules"] if x["rule_id"] == u["rule_id"])
                if RANK[r["severity"]] < RANK[dec]:
                    violations += 1

        # add one more fact
        missing = [f for f in facts if f["name"] not in answers]
        if missing and dec in ("pink", "yellow", "green"):
            f = rng.choice(missing)
            answers2 = dict(answers)
            answers2[f["name"]] = rand_value(f)
            res2 = engine.evaluate(module, answers2)
            if SEV[res2["decision"]] > SEV[dec]:
                weakens += 1
                if weakens <= 3:
                    print("WEAKENS", module["module"], dec, "->", res2["decision"], "added", f["name"], answers)

print(f"checked {checked} random partial answer sets")
print(f"stricter-rule-unevaluable violations: {violations}")
print(f"more-information-weakens-answer cases: {weakens}")
