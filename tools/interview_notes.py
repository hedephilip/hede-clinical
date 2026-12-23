"""Count the health-worker interviews from the note files themselves.

The deck and the claim checks read this instead of a typed number, so the
"0 of 6" on slide 7 can only change when a note file with consent and a quote
exists in review/interviews/. Format:

    role: community health worker
    setting: Kota Kinabalu district
    date: 2026-12-28
    consent: yes
    quote: "I would not trust a green answer without a temperature."
    change: the green wording was rewritten; the question order was not changed
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TARGET = 6


def load(root: Path = ROOT) -> list:
    out = []
    folder = root / "review" / "interviews"
    if not folder.exists():
        return out
    for p in sorted(folder.glob("session-*.md")):
        meta = {}
        for line in p.read_text(encoding="utf-8").splitlines():
            if ":" in line and not line.startswith("#"):
                k, v = line.split(":", 1)
                meta[k.strip().lower()] = v.strip()
        consent = meta.get("consent", "").lower() in ("yes", "y", "true")
        if consent and meta.get("quote"):
            out.append({
                "file": p.name,
                "role": meta.get("role", "health worker"),
                "setting": meta.get("setting", ""),
                "date": meta.get("date", ""),
                "quote": meta.get("quote", "").strip('"'),
                "change": meta.get("change", ""),
            })
    return out


if __name__ == "__main__":
    sessions = load()
    print(f"interviews with consent and a quote: {len(sessions)} of {TARGET}")
    for s in sessions:
        print(f"  {s['date']}  {s['role']}  \"{s['quote'][:70]}\"")
