import json
import pathlib

p = pathlib.Path(__file__).resolve().parents[1] / "rules" / "bec-2018-adult-16y-plus.json"
d = json.loads(p.read_text(encoding="utf-8"))

for f in d["facts"]:
    if f["name"] == "speech_normal":
        f["name"] = "speech_abnormal"

for der in d.get("derived", []):
    for group in ("all", "any"):
        for c in der.get("expr", {}).get(group, []):
            if c["fact"] == "speech_normal":
                c["fact"] = "speech_abnormal"
                c["is"] = True

p.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

c = pathlib.Path(__file__).resolve().parents[1] / "tests" / "cases-adult.json"
t = json.loads(c.read_text(encoding="utf-8"))
t["base"]["speech_abnormal"] = t["base"].pop("speech_normal", False)
for case in t["cases"]:
    if "speech_normal" in case.get("set", {}):
        case["set"]["speech_abnormal"] = case["set"].pop("speech_normal")
c.write_text(json.dumps(t, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print("renamed speech_normal -> speech_abnormal in module and cases")
