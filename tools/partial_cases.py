"""Generate partial-answer cases and record what the Python engine decides.
The JS evaluator must agree case by case; see tests/parity_partial.js."""
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
import engine  # noqa: E402

rng = random.Random(20261221)
out = []

for mod_file in sorted((ROOT / "rules").glob("*.json")):
    if mod_file.name == "registry.json":
        continue
    module = json.loads(mod_file.read_text(encoding="utf-8"))
    facts = module["facts"]
    for i in range(400):
        answers = {}
        for f in facts:
            if rng.random() > 0.6:
                continue
            t = f["type"]
            if t == "boolean":
                answers[f["name"]] = rng.choice([True, False])
            elif t == "enum":
                answers[f["name"]] = rng.choice(f["values"])
            else:
                answers[f["name"]] = rng.choice([0, 3, 5, 10])
        answers.setdefault("age_days", 5)
        answers.setdefault("age_months", 30)
        res = engine.evaluate(module, answers)
        out.append({
            "module": module["module"],
            "answers": answers,
            "decision": res["decision"],
            "fired": res.get("fired", []),
        })

path = ROOT / "tests" / "partial-cases.json"
path.write_text(json.dumps(out, indent=1), encoding="utf-8")
print(f"wrote {len(out)} partial cases from the python engine")
