import json
import pathlib

p = pathlib.Path(__file__).resolve().parents[1] / "tests" / "cases-newborn.json"
d = json.loads(p.read_text(encoding="utf-8"))

for c in d["cases"]:
    if c["name"] == "diarrhoea with unknown skin pinch":
        c["expect"] = {"decision": "green", "fired_includes": "IMCI-NB-004"}
        c["note"] = ("two of the three dehydration signs are known absent, so the third "
                     "unknown cannot reach the two-sign threshold; the count is sound")

if not any(c["name"] == "one dehydration sign and one unknown still block" for c in d["cases"]):
    d["cases"].append({
        "name": "one dehydration sign and one unknown still block",
        "set": {"diarrhoea": True, "restless_irritable": True, "sunken_eyes": None, "skin_pinch": "normal"},
        "expect": {"decision": "cannot_tell", "reason": "more_severe_rule_unevaluable"},
        "note": "restless present, sunken not measured: two signs are still possible",
    })

p.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print("cases:", len(d["cases"]))
