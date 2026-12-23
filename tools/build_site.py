"""Assemble docs/ — the static site GitHub Pages serves, plus its offline copies.

docs/ is generated: index.html and app.js come from site/, the rule data,
labels, evaluator and agent come from the same files the desktop app uses.
Run after any rule or agent change.

What this produces:
  docs/index.html          the served page; registers the service worker
  docs/app.js              UI
  docs/clinical/*.js       rules, labels, evaluator, agent (shared with desktop)
  docs/manifest.json, docs/icons/*   installable app metadata
  docs/sw.js               generated worker; VERSION changes when any asset does
  docs/hede-offline.html   one self-contained file: no server, no network, file://
  docs/.nojekyll
"""
import hashlib
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
DOCS = ROOT / "docs"

SCRIPTS = [
    "clinical/data.js",
    "clinical/labels.js",
    "clinical/evaluator.js",
    "clinical/agent.js",
    "app.js",
]

CACHED = [
    "./",
    "./index.html",
    *["./" + s for s in SCRIPTS],
    "./manifest.json",
    "./icons/icon-192.png",
    "./icons/icon-512.png",
    "./icons/apple-touch-icon.png",
]


TEXTUAL = {".html", ".js", ".json", ".css", ".txt", ".webmanifest"}


def asset_bytes(p: Path) -> bytes:
    """Newline-normalised bytes, so a Windows build and a Linux checkout hash the same."""
    b = p.read_bytes()
    if p.suffix.lower() in TEXTUAL:
        b = b.replace(b"\r\n", b"\n")
    return b


def version_of() -> str:
    h = hashlib.sha256()
    for rel in CACHED:
        name = rel[2:] or "index.html"
        p = DOCS / name
        h.update(rel.encode())
        h.update(asset_bytes(p))
    return h.hexdigest()[:12]


def single_file(build: str) -> str:
    html = (DOCS / "index.html").read_text(encoding="utf-8")
    for line in (
        '<link rel="manifest" href="manifest.json">',
        '<link rel="icon" type="image/png" sizes="192x192" href="icons/icon-192.png">',
        '<link rel="apple-touch-icon" href="icons/apple-touch-icon.png">',
    ):
        html = html.replace(line + "\n", "")
    html = html.replace('href="./"', 'href="./hede-offline.html"')
    for rel in SCRIPTS:
        tag = f'<script src="{rel}"></script>'
        if tag not in html:
            raise SystemExit(f"missing script tag in docs/index.html: {rel}")
        code = (DOCS / rel).read_text(encoding="utf-8")
        if "</script" in code.lower():
            raise SystemExit(f"{rel} contains a literal closing script tag; cannot inline")
        html = html.replace(tag, "<script>\n" + code.rstrip() + "\n</script>")
    stamp = f'<meta name="hede-build" content="{build}">\n'
    html = html.replace("<style>", stamp + "<style>", 1)
    return html


def main() -> None:
    (DOCS / "clinical").mkdir(parents=True, exist_ok=True)
    (DOCS / "icons").mkdir(parents=True, exist_ok=True)

    for name in ("index.html", "app.js"):
        shutil.copyfile(SITE / name, DOCS / name)

    for src, dst in {
        "app/data.js": "clinical/data.js",
        "app/labels.js": "clinical/labels.js",
        "app/evaluator.js": "clinical/evaluator.js",
        "agent/agent.js": "clinical/agent.js",
    }.items():
        shutil.copyfile(ROOT / src, DOCS / dst)

    shutil.copyfile(SITE / "manifest.json", DOCS / "manifest.json")
    json.loads((DOCS / "manifest.json").read_text(encoding="utf-8"))
    for icon in (SITE / "icons").glob("*.png"):
        shutil.copyfile(icon, DOCS / "icons" / icon.name)

    (DOCS / ".nojekyll").write_text("", encoding="utf-8")

    build = version_of()
    worker = (SITE / "sw.js").read_text(encoding="utf-8")
    worker = worker.replace("__VERSION__", build).replace(
        "__ASSETS__", json.dumps(CACHED, indent=2)
    )
    (DOCS / "sw.js").write_text(worker, encoding="utf-8")

    offline = single_file(build)
    (DOCS / "hede-offline.html").write_text(offline, encoding="utf-8")

    files = [p for p in DOCS.rglob("*") if p.is_file()]
    total = sum(p.stat().st_size for p in files)
    one = (DOCS / "hede-offline.html").read_bytes().replace(b"\r\n", b"\n")
    print(f"docs/ built: {len(files)} files, {total / 1024:.0f} KB, build {build}")
    print(f"single file: docs/hede-offline.html {len(one) // 1024} KB")


if __name__ == "__main__":
    main()
