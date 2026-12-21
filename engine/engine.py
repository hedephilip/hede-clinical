"""Hede clinical rule engine — deterministic, offline, no model in the decision path.

Input: a module file (rules/*.json) and a dict of facts.
Output: a decision record. Three possible outcomes only: pink, yellow, green, or an
explicit refusal ("cannot tell" / "out of scope"). A missing fact never counts as false.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RULES_DIR = ROOT / "rules"
SEVERITY_RANK = {"pink": 0, "yellow": 1, "green": 2}


class OutOfScope(Exception):
    pass


def load_module(name: str) -> dict:
    return json.loads((RULES_DIR / f"{name}.json").read_text(encoding="utf-8"))


def _eval_condition(cond: dict, facts: dict) -> bool:
    fact = cond["fact"]
    if fact not in facts or facts[fact] is None:
        raise KeyError(fact)
    value = facts[fact]
    if "is" in cond:
        return value == cond["is"]
    if "in" in cond:
        return value in cond["in"]
    if "gte" in cond:
        return value >= cond["gte"]
    if "lte" in cond:
        return value <= cond["lte"]
    if "lt" in cond:
        return value < cond["lt"]
    if "gt" in cond:
        return value > cond["gt"]
    raise ValueError(f"unsupported condition operator: {cond}")


def _with_derived(module: dict, facts: dict) -> dict:
    enriched = dict(facts)
    for rule in module.get("derived", []):
        if "expr" in rule:
            expr = rule["expr"]
            conds = list(expr.get("all", [])) + list(expr.get("any", []))
            if all(c["fact"] in enriched and enriched[c["fact"]] is not None for c in conds):
                ok = True
                if "all" in expr:
                    ok = ok and all(_eval_condition(c, enriched) for c in expr["all"])
                if "any" in expr:
                    ok = ok and any(_eval_condition(c, enriched) for c in expr["any"])
                enriched[rule["name"]] = ok
            continue
        if "count_of" in rule:
            names = rule["count_of"]
            if all(n in enriched and enriched[n] is not None for n in names):
                found = sum(1 for n in names if enriched[n] is True)
                enriched[rule["name"]] = found >= rule["at_least"]
            continue
        names = rule["any_of"]
        if all(n in enriched and enriched[n] is not None for n in names):
            enriched[rule["name"]] = any(bool(enriched[n]) for n in names)
    return enriched


def _rule_fires(rule: dict, facts: dict) -> bool:
    when = rule["when"]
    if "all" in when and not all(_eval_condition(c, facts) for c in when["all"]):
        return False
    if "any" in when and not any(_eval_condition(c, facts) for c in when["any"]):
        return False
    return True


def _evaluable(rule: dict, facts: dict) -> bool:
    return all(name in facts and facts[name] is not None for name in rule["requires"])


def evaluate(module: dict, answers: dict) -> dict:
    band = module["age_band"]
    band_days = module.get("age_band_days")
    if band_days:
        age = answers.get("age_days")
        if age is None:
            return {"decision": "cannot_tell", "reason": "age_missing", "fired": [], "unevaluable": []}
        if not (band_days["min_days"] <= age <= band_days["max_days"]):
            return {
                "decision": "refuse_out_of_scope",
                "reason": f"age {age} days outside this module ({band_days['min_days']}-{band_days['max_days']} days)",
                "fired": [], "unevaluable": [], "route": "escalate",
            }
    else:
        age = answers.get("age_months")
        if age is None:
            return {"decision": "cannot_tell", "reason": "age_missing", "fired": [], "unevaluable": []}
        if not (band["min_months"] <= age <= band["max_months"]):
            return {
                "decision": "refuse_out_of_scope",
                "reason": f"age {age} months outside this module ({band['min_months']}-{band['max_months']} months)",
                "fired": [], "unevaluable": [], "route": "escalate",
            }

    facts = _with_derived(module, answers)
    fired, unevaluable = [], []
    for rule in module["rules"]:
        if not _evaluable(rule, facts):
            missing = [n for n in rule["requires"] if facts.get(n) is None]
            unevaluable.append({"rule_id": rule["rule_id"], "missing": missing})
            continue
        if _rule_fires(rule, facts):
            fired.append(rule)

    if not fired:
        return {
            "decision": "cannot_tell",
            "reason": "no_rule_fired" if not unevaluable else "inputs_missing",
            "fired": [],
            "unevaluable": unevaluable,
            "route": "escalate",
        }

    fired.sort(key=lambda r: (SEVERITY_RANK[r["severity"]], r["rule_id"]))
    top = fired[0]["severity"]

    # Safety guard: a more severe rule we could not evaluate outranks a milder finding we could.
    uneval_ids = {u["rule_id"] for u in unevaluable}
    for rule in module["rules"]:
        if rule["rule_id"] in uneval_ids and SEVERITY_RANK[rule["severity"]] < SEVERITY_RANK[top]:
            return {
                "decision": "cannot_tell",
                "reason": "more_severe_rule_unevaluable",
                "blocking": sorted(uneval_ids),
                "fired": [r["rule_id"] for r in fired],
                "unevaluable": unevaluable,
                "route": "escalate",
            }

    return {
        "decision": top,
        "classifications": [
            {
                "rule_id": r["rule_id"],
                "classification": r["classification"],
                "severity": r["severity"],
                "actions": r["actions"],
                "source": r["source"],
            }
            for r in fired
        ],
        "fired": [r["rule_id"] for r in fired],
        "unevaluable": unevaluable,
        "route": "urgent_referral" if top == "pink" else "treat_and_review",
        "clinical_signoff": all(r["clinical_signoff"] for r in fired),
    }


REGISTRY_PATH = RULES_DIR / "registry.json"

# Module ids whose band is narrower than another module's band, so they take precedence
# when both match an age. Pregnancy, for example, sits inside the adult range.
PRIORITY = ["newborn-0-to-2m", "fever-2m-to-5y", "child-5-to-15y", "pregnancy-postpartum", "older-adult", "adult-16y-plus"]


def load_registry() -> dict:
    return json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))


def pick_module(age_months: int, registry: dict | None = None) -> dict | None:
    """One system, one entry point: choose the band by age, narrow bands first."""
    registry = registry or load_registry()
    by_id = {m["id"]: m for m in registry["modules"]}
    for module_id in PRIORITY:
        m = by_id.get(module_id)
        if m and m["age_band"][0] <= age_months <= m["age_band"][1]:
            return m
    return None


def route(answers: dict) -> dict:
    """Age in, module out. A band that exists but is not implemented is refused, not approximated."""
    age = answers.get("age_months")
    if age is None and answers.get("age_days") is not None:
        age = int(answers["age_days"]) // 30
    if age is None:
        return {"decision": "cannot_tell", "reason": "age_missing", "fired": [], "unevaluable": []}
    chosen = pick_module(int(age))
    if chosen is None:
        return {"decision": "refuse_out_of_scope", "reason": "no_band_for_this_age", "route": "escalate", "fired": [], "unevaluable": []}
    if chosen["status"] != "implemented":
        return {
            "decision": "refuse_out_of_scope",
            "reason": f"band '{chosen['id']}' is declared but not implemented",
            "band": chosen["label"],
            "route": "escalate",
            "fired": [],
            "unevaluable": [],
        }
    result = evaluate(load_module(chosen.get("module_file") or chosen["id"]), answers)
    result["band"] = chosen["label"]
    return result


if __name__ == "__main__":
    import sys

    payload = json.loads(sys.argv[1]) if len(sys.argv) > 1 else {}
    print(json.dumps(route(payload), indent=2))
