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
import base64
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


def script_hashes(html: str) -> list[str]:
    """sha256 of every inline <script> body, as CSP source expressions."""
    out = []
    for body in re.findall(r"<script>(.*?)</script>", html, re.S):
        digest = base64.b64encode(hashlib.sha256(body.encode("utf-8")).digest()).decode("ascii")
        out.append("'sha256-" + digest + "'")
    return out


def csp_for(html: str, served: bool) -> str:
    """A policy that allows the page's own hashed inline code and nothing else.

    served: the multi-file page loads its scripts from 'self' and registers a
    service worker. The single file inlines everything, so it lists a hash per
    script and allows no other source at all.
    """
    script_src = " ".join(script_hashes(html))
    if served:
        script_src = "'self' " + script_src
    parts = [
        "default-src 'none'",
        "script-src " + script_src,
        "style-src 'unsafe-inline'",
        "img-src 'self' data:",
        "connect-src 'none'",
        "base-uri 'none'",
        "form-action 'none'",
        "object-src 'none'",
    ]
    if served:
        parts += ["worker-src 'self'", "manifest-src 'self'"]
    return "; ".join(parts)


def apply_csp(html: str, served: bool) -> str:
    if "__HEDE_CSP__" not in html:
        raise SystemExit("site/index.html has no __HEDE_CSP__ placeholder")
    return html.replace("__HEDE_CSP__", csp_for(html, served), 1)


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
    policy = csp_for(html, served=False)
    html = re.sub(
        r'(<meta http-equiv="Content-Security-Policy" content=")[^"]*(">)',
        lambda m: m.group(1) + policy + m.group(2),
        html,
        count=1,
    )
    return html


def main() -> None:
    (DOCS / "clinical").mkdir(parents=True, exist_ok=True)
    (DOCS / "icons").mkdir(parents=True, exist_ok=True)

    for name in ("index.html", "app.js"):
        shutil.copyfile(SITE / name, DOCS / name)

    served = (DOCS / "index.html").read_text(encoding="utf-8")
    (DOCS / "index.html").write_text(apply_csp(served, served=True), encoding="utf-8")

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
