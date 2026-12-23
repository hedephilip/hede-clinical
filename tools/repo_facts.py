"""One place that measures the numbers the deck and the public documents state.

Every value here is computed from a file in this repository, or from running a
test suite, on the moment the script runs. Nothing is remembered between runs,
so a claim cannot outlive the code that produced it.

    python tools/repo_facts.py            print the table
    python tools/repo_facts.py --json     machine-readable
"""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def rules() -> dict:
    modules, total = {}, 0
    for f in sorted((ROOT / "rules").glob("*.json")):
        if f.name == "registry.json":
            continue
        m = _load(f)
        modules[m["module"]] = m
        total += len(m["rules"])
    registry = _load(ROOT / "rules" / "registry.json")
    signed = sum(1 for m in modules.values() for r in m["rules"] if r.get("clinical_signoff") is True)
    return {
        "total": total,
        "by_id": {k: len(v["rules"]) for k, v in modules.items()},
        "bands_declared": len(registry["modules"]),
        "bands_implemented": sum(1 for b in registry["modules"] if b.get("status") == "implemented"),
        "signed": signed,
    }


def vignettes() -> dict:
    out = {}
    for name, path in (("fever", "cases.json"), ("newborn", "cases-newborn.json"), ("adult", "cases-adult.json")):
        d = _load(ROOT / "tests" / path)
        out[name] = len(d["cases"])
    out["total"] = sum(out.values())
    return out


def benchmark() -> dict:
    b = _load(ROOT / "audit" / "benchmark.json")
    return {
        "date": b["measured_at"][:10],
        "mean_ms": b["time_per_task_ms"]["mean"],
        "p95_ms": b["time_per_task_ms"]["p95"],
        "runs": b["samples"],
        "mismatches": b.get("determinism_mismatches", 0),
    }


def single_file_kb() -> int:
    """Size of the file as served (LF bytes), so Windows and Linux agree.

    A Windows working copy stores CRLF and is about 1 KB larger; the served
    file is LF. Reporting the working-copy size made CI fail on a figure that
    was true locally and false on the host.
    """
    b = (ROOT / "docs" / "hede-offline.html").read_bytes()
    return len(b.replace(b"\r\n", b"\n")) // 1024


def _run(cmd, pattern, cwd=ROOT):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, shell=False)
    text = (r.stdout or "") + (r.stderr or "")
    m = re.search(pattern, text)
    return (m.group(1) if m else None), r.returncode


def suites() -> dict:
    """Run the suites and capture their own counts; None means the suite failed."""
    r = subprocess.run([sys.executable, "-m", "pytest", "tests", "-q"], cwd=ROOT, capture_output=True, text=True)
    text = (r.stdout or "") + (r.stderr or "")
    py = re.search(r"(\d+) passed", text)
    sub = re.search(r"(\d+) subtests? passed", text)
    parity, p_rc = _run(["node", "tests/parity.js"], r"(\d+/\d+) passed")
    partial, pp_rc = _run(["node", "tests/parity_partial.js"], r"(\d+/\d+) partial cases agree")
    agent, a_rc = _run(["node", "tests/test_agent.js"], r"(\d+/\d+) passed")
    return {
        "pytest_passed": int(py.group(1)) if r.returncode == 0 and py else None,
        "pytest_subtests": int(sub.group(1)) if sub else None,
        "parity": parity if p_rc == 0 else None,
        "parity_partial": partial if pp_rc == 0 else None,
        "agent": agent if a_rc == 0 else None,
    }


def overlap() -> dict:
    """Verbatim overlap check: 8-word shingles shared with the source wording.

    Needs the source text, which is not in the repository. Where sources/ is
    absent (CI), this is skipped and reported as skipped, never as zero overlaps.
    """
    if not list((ROOT / "sources").glob("*.txt")):
        return {"strings": None, "overlaps": None, "ok": False, "skipped": True}
    r = subprocess.run([sys.executable, "tools/overlap_check.py"], cwd=ROOT, capture_output=True, text=True)
    text = (r.stdout or "") + (r.stderr or "")
    n = re.search(r"strings checked:\s*(\d+)", text)
    o = re.search(r"overlaps:\s*(\d+)", text)
    return {"strings": int(n.group(1)) if n else None, "overlaps": int(o.group(1)) if o else None,
            "ok": r.returncode == 0}


def facts(run_suites: bool = True) -> dict:
    f = {"rules": rules(), "vignettes": vignettes(), "benchmark": benchmark(),
         "single_file_kb": single_file_kb(), "overlap": overlap()}
    if run_suites:
        f["suites"] = suites()
    return f


def main() -> None:
    f = facts()
    if "--json" in sys.argv:
        print(json.dumps(f, indent=2))
        return
    r, v, b, s = f["rules"], f["vignettes"], f["benchmark"], f.get("suites", {})
    print(f"rules              {r['total']} across {r['bands_implemented']} of {r['bands_declared']} bands, {r['signed']} signed off")
    print(f"vignettes          {v['total']} (fever {v['fever']}, newborn {v['newborn']}, adult {v['adult']})")
    print(f"pytest             {s.get('pytest_passed')} passed, {s.get('pytest_subtests')} subtests")
    print(f"parity             {s.get('parity')} cases, {s.get('parity_partial')} partial sets")
    print(f"agent              {s.get('agent')}")
    print(f"benchmark          {b['mean_ms']:.2f} ms mean, {b['p95_ms']:.2f} ms p95, {b['runs']:,} runs, {b['mismatches']} mismatches")
    print(f"single file        {f['single_file_kb']} KB")


if __name__ == "__main__":
    main()
