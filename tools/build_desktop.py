"""Install the clinical triage agent as the Hede desktop app's main screen.

Copies the rule data, evaluator and agent into <renderer>/clinical/, then
rewrites <renderer>/index.html so it loads them instead of an inline script.

Usage:
  python tools/build_desktop.py --target "C:/dev/_hede_work/app/src/renderer"
  python tools/build_desktop.py --target "C:/dev/HedeApp/resources/app/src/renderer"

Run it again after changing a rule file or the agent: nothing is hand-edited in
the desktop copy.
"""
import argparse
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

COPY = {
    "app/data.js": "clinical/data.js",
    "app/labels.js": "clinical/labels.js",
    "app/evaluator.js": "clinical/evaluator.js",
    "agent/agent.js": "clinical/agent.js",
}

NAV = ('<nav style="display:flex;gap:10px;align-items:center;font-size:12.5px;margin:0 0 12px">'
       '<a href="assistant.html" style="color:#2e5d45">Local model assistant →</a>'
       '<span style="color:#7b8379">not used for any clinical decision</span></nav>')

CSP = ("<meta http-equiv=\"Content-Security-Policy\" "
       "content=\"default-src 'none'; script-src 'self'; style-src 'self' 'unsafe-inline'; "
       "img-src 'self' data:; connect-src 'none'\">")


def build(renderer: Path) -> None:
    renderer.mkdir(parents=True, exist_ok=True)
    (renderer / "clinical").mkdir(exist_ok=True)

    for src, dst in COPY.items():
        shutil.copyfile(ROOT / src, renderer / dst)

    html = (ROOT / "agent" / "index.html").read_text(encoding="utf-8")

    blocks = re.findall(r"<script>\n(.*?)\n</script>", html, flags=re.S)
    if not blocks:
        raise SystemExit("no inline script found in agent/index.html")
    ui = blocks[-1]
    (renderer / "clinical" / "ui.js").write_text(ui + "\n", encoding="utf-8")

    tags = ('<script src="clinical/data.js"></script>\n'
            '<script src="clinical/labels.js"></script>\n'
            '<script src="clinical/evaluator.js"></script>\n'
            '<script src="clinical/agent.js"></script>\n'
            '<script src="clinical/ui.js"></script>')

    # the web page loads its modules from ../app and agent/; in the desktop
    # renderer they live under clinical/, so drop the web paths first
    html = re.sub(r'<script src="\.\./app/[a-z]+\.js"></script>\n?', "", html)
    html = html.replace('<script src="agent.js"></script>\n', "")

    html = html.replace("<script>\n" + ui + "\n</script>", tags)
    if "clinical/ui.js" not in html:
        raise SystemExit("failed to replace the inline script")

    html = html.replace("</header>", "</header>\n  " + NAV, 1)
    html = html.replace("<title>Hede agent — offline triage</title>",
                        "<title>Hede — offline clinical triage</title>")
    html = html.replace("<h1>Hede agent</h1>", "<h1>Hede triage</h1>")
    if "Content-Security-Policy" not in html:
        html = html.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n' + CSP, 1)

    (renderer / "index.html").write_text(html, encoding="utf-8")
    print(f"installed into {renderer}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--target", action="append", required=True)
    for t in ap.parse_args().target:
        build(Path(t))
