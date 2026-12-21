import json
import pathlib

p = pathlib.Path(__file__).resolve().parents[1] / "rules" / "imci-2014-fever-2m-to-5y.json"
d = json.loads(p.read_text(encoding="utf-8"))
rows = {
    "IMCI-FV-001": "p8 fever chart, pink row, first condition",
    "IMCI-FV-002": "p8 fever chart, pink row, second condition",
    "IMCI-FV-003": "p8 measles table, pink row",
    "IMCI-FV-004": "p8 measles table, yellow row",
    "IMCI-FV-005": "p8 measles table, green row",
    "IMCI-FV-006": "p8 fever chart, yellow row, test positive",
    "IMCI-FV-007": "p8 fever chart, green row, test negative",
    "IMCI-FV-008": "p8 fever chart, green row, no malaria risk",
    "IMCI-FV-009": "p8 footnote 3, high-risk arm",
    "IMCI-FV-010": "p8 footnote 3, low-risk arm",
}
for r in d["rules"]:
    r["source"]["row"] = rows[r["rule_id"]]
p.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print("rows replaced:", len(d["rules"]))
