"""Hash every page of every downloaded source so a citation can be verified later."""
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "sources"
OUT = ROOT / "audit" / "page-hashes.json"

DOC_MAP = {
    "imci-2014-chartbooklet": "imci-2014-chartbooklet.txt",
    "imci-2019-sick-young-infant": "imci-2019-sick-young-infant.txt",
    "bec-2018": "bec-2018.txt",
}


def norm(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def pages_of(txt: str):
    parts = re.split(r"===== PAGE (\d+) =====", txt)
    # parts: [prefix, num, body, num, body, ...]
    for i in range(1, len(parts), 2):
        yield int(parts[i]), parts[i + 1]


def main():
    out = {"note": "sha256 of whitespace-normalised page text, computed at transcription time", "pages": []}
    for doc_id, fname in DOC_MAP.items():
        path = SRC / fname
        if not path.exists():
            print("missing", fname)
            continue
        for num, body in pages_of(path.read_text(encoding="utf-8", errors="ignore")):
            h = hashlib.sha256(norm(body).encode("utf-8")).hexdigest()
            out["pages"].append({"doc_id": doc_id, "page": num, "sha256": h, "chars": len(norm(body))})
    OUT.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(f"hashed {len(out['pages'])} pages -> {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
