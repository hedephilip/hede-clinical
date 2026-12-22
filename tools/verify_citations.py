"""Verify every rule against its cited source page.

Fails when:
  - the rule's ISBN is not in the provenance ledger,
  - the cited page has no recorded hash,
  - the page text no longer hashes to the recorded value (source drifted or wrong page),
  - the rule is marked transcription_verified but its page was not read.
Exit code 1 on any failure.
"""
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LEDGER = json.loads((ROOT / "audit" / "provenance-ledger.json").read_text(encoding="utf-8"))
HASHES = json.loads((ROOT / "audit" / "page-hashes.json").read_text(encoding="utf-8"))
SRC = ROOT / "sources"

DOC_TXT = {
    "imci-2014-chartbooklet": "imci-2014-chartbooklet.txt",
    "imci-2019-sick-young-infant": "imci-2019-sick-young-infant.txt",
    "bec-2018": "bec-2018.txt",
}


def norm(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def page_text(doc_id: str, page: int):
    path = SRC / DOC_TXT[doc_id]
    if not path.exists():
        return None
    parts = re.split(r"===== PAGE (\d+) =====", path.read_text(encoding="utf-8", errors="ignore"))
    for i in range(1, len(parts), 2):
        if int(parts[i]) == page:
            return norm(parts[i + 1])
    return None


def main() -> int:
    # --no-sources: the source PDFs are not in the repository, so a machine
    # without them (CI) checks the ledger and the recorded hashes only.
    no_sources = "--no-sources" in sys.argv[1:]
    by_isbn = {d.get("isbn"): d for d in LEDGER["documents"] if d.get("isbn")}
    hash_index = {(p["doc_id"], p["page"]): p["sha256"] for p in HASHES["pages"]}
    problems, checked, skipped = [], 0, 0

    for rule_file in sorted((ROOT / "rules").glob("*.json")):
        data = json.loads(rule_file.read_text(encoding="utf-8"))
        if "rules" not in data:
            continue
        for rule in data["rules"]:
            checked += 1
            src = rule["source"]
            doc = by_isbn.get(src.get("isbn"))
            if not doc:
                problems.append(f"{rule['rule_id']}: isbn {src.get('isbn')} not in ledger")
                continue
            key = (doc["doc_id"], src["page"])
            recorded = hash_index.get(key)
            if not recorded:
                problems.append(f"{rule['rule_id']}: no hash for {key}")
                continue
            text = page_text(doc["doc_id"], src["page"])
            if text is None:
                if no_sources:
                    skipped += 1
                    continue
                problems.append(f"{rule['rule_id']}: page {src['page']} not in local copy")
                continue
            if hashlib.sha256(text.encode("utf-8")).hexdigest() != recorded:
                problems.append(f"{rule['rule_id']}: page hash mismatch for {key}")
            if rule["transcription_verified"] and not doc.get("pages_read"):
                problems.append(f"{rule['rule_id']}: marked verified but ledger has no pages_read")

    print(f"rules checked: {checked} | problems: {len(problems)} | pages re-hashed: {checked - skipped}")
    if skipped:
        print(f"  note: {skipped} pages not re-hashed (sources/ absent, --no-sources); run without the flag locally")
    for p in problems:
        print("  " + p)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
