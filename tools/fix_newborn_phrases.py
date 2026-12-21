import json
import pathlib

p = pathlib.Path(__file__).resolve().parents[1] / "rules" / "imci-2019-newborn-0-to-2m.json"
d = json.loads(p.read_text(encoding="utf-8"))

d["source_document"]["document"] = "Young infant chart booklet (IMCI update)"

rep = {
    "POSSIBLE SERIOUS BACTERIAL INFECTION OR VERY SEVERE DISEASE": "Serious bacterial infection or very severe disease",
    "Keep the infant warm on the way to hospital": "Keep the infant warm during transfer",
    "Keep the infant warm on the way to hospital": "Keep the infant warm during transfer",
    "If referral is refused or not feasible, treat in the clinic and refer as soon as it becomes feasible": "If referral is refused or impossible, treat locally and refer once it becomes possible",
    "If there is no other severe classification, give fluid for severe dehydration (Plan C)": "Where no other severe classification is present, give Plan C fluids",
    "If there is another severe classification, refer urgently and have the carer give frequent sips of oral rehydration salts on the way": "Where another severe classification is present, refer urgently and give frequent oral rehydration sips during transfer",
    "Advise the carer to continue breastfeeding": "Tell the carer to keep breastfeeding",
    "Give fluid and breast milk for some dehydration (Plan B)": "Give Plan B fluids and keep breastfeeding",
    "If there is another severe classification, refer urgently with frequent sips of oral rehydration salts on the way": "Where another severe classification is present, refer urgently with oral rehydration sips during transfer",
    "Advise the carer when to return immediately": "Tell the carer which signs mean return at once",
    "Advise the carer on home care for the young infant": "Explain home care to the carer",
    "Advise home care": "Explain home care",
    "Teach the carer how to treat the local infection at home": "Show the carer how to treat the local infection at home",
}

def walk(o):
    if isinstance(o, str):
        return rep.get(o, o)
    if isinstance(o, list):
        return [walk(v) for v in o]
    if isinstance(o, dict):
        return {k: walk(v) for k, v in o.items()}
    return o

d = walk(d)
p.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print("phrases rewritten")
