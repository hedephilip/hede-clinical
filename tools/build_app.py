"""Assemble app/data.js from the rule files and registry, so the offline page carries the same data."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
registry = json.loads((ROOT / "rules" / "registry.json").read_text(encoding="utf-8"))
modules = {}
for f in sorted((ROOT / "rules").glob("*.json")):
    if f.name == "registry.json":
        continue
    m = json.loads(f.read_text(encoding="utf-8"))
    modules[m["module"]] = m

out = ROOT / "app" / "data.js"
out.write_text(
    "window.HEDE_DATA = " + json.dumps({"registry": registry, "modules": modules}, ensure_ascii=False) + ";\n",
    encoding="utf-8",
)
print(f"wrote {out} ({out.stat().st_size:,} bytes): {len(modules)} modules, "
      f"{sum(len(m['rules']) for m in modules.values())} rules")
