"""Assemble docs/ — the static site GitHub Pages serves to judges.

docs/ is generated: index.html and app.js come from site/, the rule data,
labels, evaluator and agent come from the same files the desktop app uses.
Run after any rule or agent change.
"""
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"


def main() -> None:
    (DOCS / "clinical").mkdir(parents=True, exist_ok=True)

    for name in ("index.html", "app.js"):
        shutil.copyfile(ROOT / "site" / name, DOCS / name)

    for src, dst in {
        "app/data.js": "clinical/data.js",
        "app/labels.js": "clinical/labels.js",
        "app/evaluator.js": "clinical/evaluator.js",
        "agent/agent.js": "clinical/agent.js",
    }.items():
        shutil.copyfile(ROOT / src, DOCS / dst)

    (DOCS / ".nojekyll").write_text("", encoding="utf-8")

    files = [p for p in DOCS.rglob("*") if p.is_file()]
    total = sum(p.stat().st_size for p in files)
    print(f"docs/ built: {len(files)} files, {total / 1024:.0f} KB")


if __name__ == "__main__":
    main()
