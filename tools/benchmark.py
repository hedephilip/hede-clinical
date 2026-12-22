"""Measure what the deck and the summary report are required to report.

Prints and writes audit/benchmark.json:
  time_per_task       mean, p95, worst over every written vignette, repeated
  cost_per_task       USD, from the fact that nothing leaves the device
  determinism         same answers -> identical output, on every repetition
  coverage            rules, bands, vignettes, sign-off status
  human_approval      every output is advisory; nothing is auto-executed

Run:  python tools/benchmark.py
"""
import json
import platform
import statistics
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
import engine  # noqa: E402

CASE_FILES = ["tests/cases.json", "tests/cases-newborn.json", "tests/cases-adult.json"]
ROUNDS = 400  # every vignette, 400 times


def main() -> None:
    registry = engine.load_registry()
    implemented = [m for m in registry["modules"] if m.get("status") == "implemented"]

    samples_ns: list[int] = []
    per_case: dict[str, float] = {}
    mismatches = 0
    n_cases = 0

    for rel in CASE_FILES:
        data = json.loads((ROOT / rel).read_text(encoding="utf-8"))
        base, cases = data["base"], data["cases"]
        age = base.get("age_months", 0)
        entry = engine.pick_module(age)
        module = engine.load_module(entry["module_file"])

        for case in cases:
            answers = {**base, **case["set"]}
            first = json.dumps(engine.evaluate(module, answers), sort_keys=True)
            for _ in range(ROUNDS):
                t0 = time.perf_counter_ns()
                out = engine.evaluate(module, answers)
                t1 = time.perf_counter_ns()
                samples_ns.append(t1 - t0)
                if json.dumps(out, sort_keys=True) != first:
                    mismatches += 1
            per_case[case["name"]] = len(cases)
            n_cases += 1

    ms = sorted(s / 1e6 for s in samples_ns)
    p95 = ms[int(len(ms) * 0.95)]
    mean = statistics.fmean(ms)

    report = {
        "measured_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "host": f"{platform.system()} {platform.release()} · Python {platform.python_version()}",
        "rules": sum(len(json.loads((ROOT / "rules" / (m["module_file"] + ".json")).read_text(encoding="utf-8"))["rules"]) for m in implemented),
        "bands_implemented": len(implemented),
        "vignettes": n_cases,
        "samples": len(samples_ns),
        "rounds_per_vignette": ROUNDS,
        "time_per_task_ms": {"mean": round(mean, 5), "p95": round(p95, 5), "max": round(ms[-1], 5)},
        "determinism": {"outputs_compared": len(samples_ns), "mismatches": mismatches},
        "cost_per_task_usd": {
            "value": 0.0,
            "basis": "no network call, no model call, no server; compute is the reader's own device",
            "not_included": "device purchase, charging, clinician time",
        },
        "human_approval_share": {
            "value": 1.0,
            "basis": "every output is advisory; a health worker acts on it; nothing is auto-executed",
            "clinician_signoff": "0 of 25 rules signed",
        },
        "unknowns": [
            "time per task without the agent (paper chart lookup) has not been measured",
            "no patient outcomes measured",
        ],
    }

    (ROOT / "audit" / "benchmark.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"rules {report['rules']} | bands {report['bands_implemented']} | vignettes {n_cases}")
    print(f"time per task: mean {mean:.4f} ms | p95 {p95:.4f} ms | max {ms[-1]:.4f} ms over {len(samples_ns)} runs")
    print(f"determinism: {mismatches} mismatches over {len(samples_ns)} runs")
    print("cost per task: USD 0.00 (no network, no model, no server)")
    print("human approval share: 100% of outputs are advisory, 0% auto-executed")


if __name__ == "__main__":
    main()
