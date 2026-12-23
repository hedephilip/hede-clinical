"""Check the built site: offline layer is complete and consistent.

Run after tools/build_site.py. Exits non-zero on any problem.
  - sw.js VERSION matches a fresh hash of the cached assets
  - every cached asset exists in docs/
  - manifest is valid JSON and every icon exists at its declared size
  - index.html links the manifest and registers the worker
  - hede-offline.html holds every script inline and no external file reference
"""
import hashlib
import json
import re
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"

problems: list[str] = []


def png_size(path: Path) -> tuple[int, int]:
    head = path.read_bytes()[:24]
    if head[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG")
    return struct.unpack(">II", head[16:24])


def main() -> int:
    html = (DOCS / "index.html").read_text(encoding="utf-8")
    sw = (DOCS / "sw.js").read_text(encoding="utf-8")

    m = re.search(r'const VERSION = "([0-9a-f]{12})";', sw)
    assets = re.search(r"const ASSETS = (\[.*?\]);", sw, re.S)
    if not m or not assets:
        problems.append("sw.js: VERSION or ASSETS not generated")
        print("\n".join(problems))
        return 1
    version = m.group(1)
    cached = json.loads(assets.group(1))

    h = hashlib.sha256()
    for rel in cached:
        name = rel[2:] or "index.html"
        p = DOCS / name
        if not p.exists():
            problems.append(f"cached asset missing: {name}")
            continue
        h.update(rel.encode())
        b = p.read_bytes()
        if p.suffix.lower() in {".html", ".js", ".json", ".css", ".txt", ".webmanifest"}:
            b = b.replace(b"\r\n", b"\n")
        h.update(b)
    if h.hexdigest()[:12] != version:
        problems.append(f"sw.js VERSION {version} is stale; rebuild docs/")

    if "./index.html" not in cached or "./clinical/data.js" not in cached:
        problems.append("cache list is missing the page or the rules")

    manifest = json.loads((DOCS / "manifest.json").read_text(encoding="utf-8"))
    for field in ("name", "short_name", "start_url", "display", "icons"):
        if field not in manifest:
            problems.append(f"manifest missing {field}")
    for icon in manifest.get("icons", []):
        p = DOCS / icon["src"]
        if not p.exists():
            problems.append(f"manifest icon missing: {icon['src']}")
            continue
        w, _ = png_size(p)
        if f"{w}x{icon['sizes'].split('x')[0]}" != icon["sizes"]:
            problems.append(f"icon {icon['src']} is {w}px, manifest says {icon['sizes']}")

    for needle in ('rel="manifest"', "sw.js", 'rel="apple-touch-icon"'):
        if needle not in html:
            problems.append(f"index.html does not reference {needle}")

    offline = (DOCS / "hede-offline.html").read_text(encoding="utf-8")
    if "<script src=" in offline:
        problems.append("hede-offline.html still loads an external script")
    for needle in ("HEDE_DATA", "HEDE_LABELS", "HedeAgent", "function"):
        if needle not in offline:
            problems.append(f"hede-offline.html looks incomplete: no {needle}")
    refs = re.findall(r'(?:src|href)="(?!https:|#|data:|mailto:)([^"]+)"', offline)
    refs = [r for r in refs if r not in ("hede-offline.html", "./hede-offline.html")]
    if refs:
        problems.append(f"hede-offline.html references local files: {sorted(set(refs))}")

    size = len((DOCS / "hede-offline.html").read_bytes().replace(b"\r\n", b"\n"))
    print(
        f"site check: build {version} | {len(cached)} cached assets | "
        f"single file {size // 1024} KB | problems: {len(problems)}"
    )
    for p in problems:
        print("  -", p)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
