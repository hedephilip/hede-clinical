"""Check that the deck and the public documents still state what the repository holds.

Run after rebuilding the deck:  python tools/check_claims.py

It measures every number again (tools/repo_facts.py), then
  1. requires each headline number to appear in the built deck, and
  2. fails on any of the figures that were stale once and must not come back.

Exit code 0 means the deck and the documents agree with the code on this run.
"""
import sys
from pathlib import Path

from pptx import Presentation

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import repo_facts  # noqa: E402
import interview_notes  # noqa: E402

PUBLIC_DOCS = [ROOT / "README.md", ROOT / "entry" / "form-answers.md"] + sorted(
    (ROOT / "review" / "submission").glob("*.md")
)

# Figures that were true once and are not true now. A document that states one
# of them is out of date, whatever else it says.
STALE = [
    "0.07 ms",
    "0 of 254",
    "1 of 6 bands",
    "10 rules in total",
    "any integer is accepted",
    "25 of 26",
    "42 cases",
]


def deck_text() -> str:
    prs = Presentation(ROOT / "deck" / "Hede_pitch_deck.pptx")
    parts = []
    for slide in prs.slides:
        for shape in slide.shapes:
            if shape.has_text_frame:
                parts.append(shape.text_frame.text)
    return "\n".join(parts)


def main() -> int:
    f = repo_facts.facts()
    s, r, v, ov = f["suites"], f["rules"], f["vignettes"], f["overlap"]
    if not all(s.values()):
        print(f"FAIL a test suite did not pass: {s}")
        return 1
    if ov["overlaps"]:
        print(f"FAIL verbatim overlap check: {ov}")
        return 1
    if ov.get("skipped"):
        print("note: overlap check skipped, sources/ is not in the repository (CI)")
    n_int = len(interview_notes.load())

    expected_in_deck = {
        "rules signed": f"{r['signed']} of {r['total']} rules",
        "newborn rules": f"{r['by_id']['newborn-0-to-2m']} rules",
        "fever rules": f"{r['by_id']['fever-2m-to-5y']} rules",
        "adult rules": f"{r['by_id']['adult-16y-plus']} rules",
        "vignettes": f"{v['total']} / {v['total']}",
        "parity": s["parity"].replace("/", " / "),
        "partial sets": f"{int(s['parity_partial'].split('/')[0]):,} / {int(s['parity_partial'].split('/')[1]):,}",
        "agent tests": s["agent"].replace("/", " / "),
        "unit tests": f"{s['pytest_passed']} passed, {s['pytest_subtests']} subtests",
        "single file": f"{f['single_file_kb']} KB",
        "interviews": f"Interviews completed: {n_int} of {interview_notes.TARGET}",
    }
    if not ov.get("skipped"):
        expected_in_deck["overlap strings"] = f"{ov['overlaps']} of {ov['strings']} strings"

    text = deck_text()
    problems = 0
    for name, needle in expected_in_deck.items():
        if needle not in text:
            print(f"MISSING in deck: {name} -> {needle!r}")
            problems += 1

    for doc in PUBLIC_DOCS:
        body = doc.read_text(encoding="utf-8")
        for bad in STALE:
            if bad in body:
                print(f"STALE figure in {doc.relative_to(ROOT)}: {bad!r}")
                problems += 1

    print(f"claims: deck {len(expected_in_deck)} values checked, {len(PUBLIC_DOCS)} documents scanned, problems: {problems}")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
