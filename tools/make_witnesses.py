"""Generate a firing witness and a boundary flip for every rule.

A witness is a complete set of findings that makes a rule fire. The flip is the
smallest change that makes it stop firing. Together they are the rule's evidence
that its boundary is where it claims to be: if someone edits a threshold, the
witness replay fails.
"""
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
import engine  # noqa: E402

AGE = {"newborn-0-to-2m": {"age_days": 5, "age_months": 0},
       "fever-2m-to-5y": {"age_days": 913, "age_months": 30},
       "adult-16y-plus": {"age_days": 12775, "age_months": 420}}

rng = random.Random(4242)


def leaves(module, name, seen=None):
    facts = {f["name"] for f in module["facts"]}
    if name in facts:
        return [name]
    seen = seen or set()
    if name in seen:
        return []
    seen.add(name)
    d = next((x for x in module.get("derived", []) if x["name"] == name), None)
    if not d:
        return []
    deps = []
    if "expr" in d:
        for c in d["expr"].get("all", []) + d["expr"].get("any", []):
            deps.append(c["fact"])
    elif "count_of" in d:
        deps = list(d["count_of"])
    elif "any_of" in d:
        deps = list(d["any_of"])
    out = []
    for dep in deps:
        for leaf in leaves(module, dep, seen):
            if leaf not in out:
                out.append(leaf)
    return out


def values_of(f):
    if f["type"] == "boolean":
        return [True, False]
    if f["type"] == "enum":
        return list(f["values"])
    return [0, 1, 2, 5, 10]


def rand_assignment(module):
    a = dict(AGE[module["module"]])
    for f in module["facts"]:
        if f["name"].startswith("age_"):
            continue
        a[f["name"]] = rng.choice(values_of(f))
    return a


def fires(module, answers, rule_id):
    return rule_id in engine.evaluate(module, answers).get("fired", [])


def satisfying_value(cond, f):
    """A value of a leaf fact that moves its condition toward true."""
    if "is" in cond:
        return cond["is"]
    if "in" in cond:
        return cond["in"][0]
    vals = values_of(f) if f["type"] != "integer" else [0, 1, 2, 5, 10]
    if "gte" in cond:
        return max(vals[0], cond["gte"]) if vals and vals[0] >= cond["gte"] else next((v for v in vals if v >= cond["gte"]), vals[-1])
    if "gt" in cond:
        return next((v for v in vals if v > cond["gt"]), vals[-1])
    if "lte" in cond:
        return next((v for v in vals if v <= cond["lte"]), vals[0])
    if "lt" in cond:
        return next((v for v in vals if v < cond["lt"]), vals[0])
    return vals[0]


def find_firing(module, rule):
    by_name = {f["name"]: f for f in module["facts"]}
    when = rule["when"]
    conds = list(when.get("all", []))
    for attempt in range(400):
        a = rand_assignment(module)
        if when.get("any"):
            a = dict(AGE[module["module"]])
            for f in module["facts"]:
                if not f["name"].startswith("age_"):
                    a[f["name"]] = rng.choice(values_of(f))
        for step in range(200):
            if fires(module, a, rule["rule_id"]):
                return a, attempt, step
            open_conds = conds + list(when.get("any", []))
            cond = rng.choice(open_conds)
            ls = leaves(module, cond["fact"])
            if not ls:
                break
            leaf = rng.choice(ls)
            f = by_name.get(leaf)
            if f is None:
                break
            a[leaf] = rng.choice(values_of(f))
        # nudge toward satisfaction before giving up on this attempt
        for cond in conds:
            ls = leaves(module, cond["fact"])
            if ls and ls[0] in by_name:
                a[ls[0]] = satisfying_value(cond, by_name[ls[0]])
    return None, None, None


def minimise(module, rule, positive):
    """Strip every finding the rule does not need, so a single flip can break it."""
    by_name = {f["name"]: f for f in module["facts"]}
    a = dict(positive)
    changed = True
    while changed:
        changed = False
        for name, f in by_name.items():
            if name.startswith("age_"):
                continue
            for v in values_of(f):
                if v == a[name]:
                    continue
                trial = dict(a)
                trial[name] = v
                if fires(module, trial, rule["rule_id"]):
                    a = trial
                    changed = True
                    break
    return a


def find_flip(module, rule, positive):
    by_name = {f["name"]: f for f in module["facts"]}
    candidates = []
    for cond in rule["when"].get("all", []) + rule["when"].get("any", []):
        for leaf in leaves(module, cond["fact"]):
            if leaf not in candidates:
                candidates.append(leaf)
    for leaf in candidates:
        f = by_name.get(leaf)
        if not f:
            continue
        for v in values_of(f):
            if v == positive.get(leaf):
                continue
            trial = dict(positive)
            trial[leaf] = v
            if not fires(module, trial, rule["rule_id"]):
                return {"answers": trial, "flip": leaf, "from": positive.get(leaf), "to": v}
    return None


def main():
    out = []
    for path in sorted((ROOT / "rules").glob("*.json")):
        if path.name == "registry.json":
            continue
        module = json.loads(path.read_text(encoding="utf-8"))
        for rule in module["rules"]:
            pos, attempt, step = find_firing(module, rule)
            if pos is None:
                print("NO WITNESS", rule["rule_id"])
                continue
            pos = minimise(module, rule, pos)
            neg = find_flip(module, rule, pos)
            out.append({
                "rule_id": rule["rule_id"],
                "module": module["module"],
                "positive": pos,
                "negative": neg,
                "found_at": {"attempt": attempt, "step": step},
            })
    dest = ROOT / "audit" / "witnesses.json"
    dest.write_text(json.dumps(out, indent=1), encoding="utf-8")
    missing = [w["rule_id"] for w in out if not w["negative"]]
    print(f"witnesses: {len(out)} rules, flips: {len(out) - len(missing)}, no flip: {missing}")


if __name__ == "__main__":
    main()
