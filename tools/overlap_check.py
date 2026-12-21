"""Flag long verbatim overlap between our rule files and the source texts.

Usage: python tools/overlap_check.py [--shingle 8]
Exit code 1 if any shingle of N consecutive words from our files also appears in a source.
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def words(text: str) -> list[str]:
    text = re.sub(r"[^a-z0-9 ]+", " ", text.lower())
    return [w for w in text.split() if w]


def shingles(tokens: list[str], n: int) -> set[tuple[str, ...]]:
    return {tuple(tokens[i:i + n]) for i in range(max(0, len(tokens) - n + 1))}


def rule_strings(obj, out: list[str]):
    if isinstance(obj, str):
        out.append(obj)
    elif isinstance(obj, dict):
        for v in obj.values():
            rule_strings(v, out)
    elif isinstance(obj, list):
        for v in obj:
            rule_strings(v, out)
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--shingle", type=int, default=8)
    args = ap.parse_args()
    n = args.shingle

    src_index: dict[tuple[str, ...], set[str]] = {}
    for src in sorted((ROOT / "sources").glob("*.txt")):
        toks = words(src.read_text(encoding="utf-8", errors="ignore"))
        for sh in shingles(toks, n):
            src_index.setdefault(sh, set()).add(src.name)

    hits, checked = [], 0
    for rule_file in sorted((ROOT / "rules").glob("*.json")):
        data = json.loads(rule_file.read_text(encoding="utf-8"))
        for s in rule_strings(data, []):
            toks = words(s)
            checked += 1
            for sh in shingles(toks, n):
                if sh in src_index:
                    hits.append((rule_file.name, " ".join(sh), sorted(src_index[sh])))

    print(f"shingle size: {n} words | strings checked: {checked} | overlaps: {len(hits)}")
    for f, text, srcs in hits:
        print(f"  {f}: '{text}' <- {', '.join(srcs)}")
    return 1 if hits else 0


if __name__ == "__main__":
    raise SystemExit(main())
