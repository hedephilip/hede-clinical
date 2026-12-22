"""Score a vignette set against the engine and report it the way a clinic would.

Default: the 37 author-written vignettes in tests/. Point it at any file with the
same shape ({"base": {...}, "cases": [{"name", "set", "expect": {"decision"}}]})
to score a set written by someone else — see review/submission/vignette_protocol.md.

Reports: passed / total, by band, missed emergencies (expected pink, got a
milder answer) and over-referrals (expected green or yellow, got pink).

Run: python tools/score_vignettes.py [files...]
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
import engine  # noqa: E402

RANK = {"pink": 0, "yellow": 1, "green": 2}


def main() -> int:
    files = sys.argv[1:] or [
        "tests/cases.json",
        "tests/cases-newborn.json",
        "tests/cases-adult.json",
    ]
    total = passed = missed = over = 0
    by_band: dict[str, list[int]] = {}
    failures = []

    for rel in files:
        data = json.loads((ROOT / rel).read_text(encoding="utf-8"))
        base, cases = data["base"], data["cases"]
        band = str(base.get("age_months", "?"))
        # Score each file against the module its base age sits in, as the unit
        # tests do; a case may then set an out-of-band age and expect a refusal.
        entry = engine.pick_module(base.get("age_months", 0))
        module = engine.load_module(entry["module_file"]) if entry else None
        for case in cases:
            answers = {**base, **case["set"]}
            result = engine.evaluate(module, answers) if module else engine.route(answers)
            want = case["expect"]["decision"]
            got = result["decision"]
            total += 1
            ok = got == want
            fired = case["expect"].get("fired_includes")
            if ok and fired and fired not in (result.get("fired") or []):
                ok = False
            row = by_band.setdefault(band, [0, 0])
            row[1] += 1
            if ok:
                passed += 1
                row[0] += 1
            else:
                failures.append((case["name"], want, got))
                if want == "pink" and got != "pink":
                    missed += 1
                if want in ("green", "yellow") and got == "pink":
                    over += 1

    print(f"vignettes: {passed}/{total} passed")
    for band, (p, t) in sorted(by_band.items()):
        print(f"  age_months {band}: {p}/{t}")
    print(f"  missed emergencies (expected pink, got milder): {missed}")
    print(f"  over-referrals (expected green or yellow, got pink): {over}")
    for name, want, got in failures[:10]:
        print(f"  FAIL {name}: expected {want}, got {got}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
