"""Build app/module.js from the rule file so the offline app carries the same data."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
module = json.loads((ROOT / "rules" / "imci-2014-fever-2m-to-5y.json").read_text(encoding="utf-8"))
out = ROOT / "app" / "module.js"
out.write_text("window.HEDE_MODULE = " + json.dumps(module, ensure_ascii=False) + ";\n", encoding="utf-8")
print(f"wrote {out} ({out.stat().st_size:,} bytes), rules: {len(module['rules'])}")
