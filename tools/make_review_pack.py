"""Build a printable clinician review pack: one page per rule, with sign-off columns."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RULES = sorted(p for p in (ROOT / "rules").glob("*.json") if p.name != "registry.json")
OUT = ROOT / "review" / "Hede_clinical_review_pack.html"

SEV_COLOUR = {"pink": "#b03a2b", "yellow": "#b07d16", "green": "#2e7d4f"}


def cond_text(c):
    f = c["fact"].replace("_", " ")
    if "is" in c:
        return f"{f} is {str(c['is']).lower()}"
    if "in" in c:
        return f"{f} is one of: {', '.join(str(v).replace('_', ' ') for v in c['in'])}"
    for op, word in (("gte", ">="), ("lte", "<="), ("lt", "<"), ("gt", ">")):
        if op in c:
            return f"{f} {word} {c[op]}"
    return f


def derived_text(d):
    if "expr" in d:
        e = d["expr"]
        bits = []
        if "all" in e:
            bits.append("all of: " + "; ".join(cond_text(c) for c in e["all"]))
        if "any" in e:
            bits.append("any of: " + "; ".join(cond_text(c) for c in e["any"]))
        return " ".join(bits)
    if "count_of" in d:
        return f"at least {d['at_least']} of: " + "; ".join(x.replace('_', ' ') for x in d["count_of"])
    if "any_of" in d:
        return "any of: " + "; ".join(x.replace('_', ' ') for x in d["any_of"])
    return ""


def referenced(when, requires):
    names = []
    for group in ("all", "any"):
        for c in when.get(group, []):
            names.append(c["fact"])
    names.extend(requires)
    seen, ordered = set(), []
    for n in names:
        if n not in seen:
            seen.add(n)
            ordered.append(n)
    return ordered


head = """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<title>Hede clinical review pack</title>
<style>
@page { size: A4; margin: 16mm 14mm; }
body { font-family: Georgia, 'Times New Roman', serif; color: #1c2420; font-size: 11pt; line-height: 1.4; margin: 0; }
.page { page-break-after: always; padding: 0 0 6mm; }
.page:last-child { page-break-after: auto; }
.kicker { font-family: 'Segoe UI', Arial, sans-serif; font-size: 8pt; letter-spacing: .08em; text-transform: uppercase; color: #5c665e; }
h1 { font-size: 20pt; margin: 4mm 0 2mm; font-weight: normal; }
h2 { font-size: 15pt; margin: 2mm 0 1mm; font-weight: normal; }
.ruleid { font-family: 'Segoe UI', Arial, sans-serif; font-size: 9pt; color: #5c665e; }
.sev { display: inline-block; font-family: 'Segoe UI', Arial, sans-serif; font-size: 9pt; color: #fff; padding: 1mm 3mm; border-radius: 2mm; }
.cls { font-size: 13pt; margin: 3mm 0 1mm; }
table { width: 100%; border-collapse: collapse; margin: 3mm 0; }
td, th { text-align: left; vertical-align: top; border-bottom: 0.3pt solid #c9c7bd; padding: 1.6mm 1mm; font-size: 10pt; }
th { font-family: 'Segoe UI', Arial, sans-serif; font-size: 8pt; text-transform: uppercase; letter-spacing: .06em; color: #5c665e; border-bottom: 0.8pt solid #1c2420; }
.box { border: 0.8pt solid #1c2420; padding: 3mm 4mm; margin-top: 5mm; }
.tick { font-family: 'Segoe UI', Arial, sans-serif; font-size: 10pt; margin-right: 10mm; display: inline-block; }
.line { border-bottom: 0.3pt solid #9a9a90; display: inline-block; min-width: 55mm; }
.small { font-size: 9pt; color: #5c665e; }
.note { background: #f4f2ea; padding: 2.5mm 3mm; font-size: 9.5pt; margin: 2mm 0; }
ul { margin: 1mm 0 0 5mm; padding: 0; }
li { margin: 0.6mm 0; }
</style></head><body>
"""

cover = """<div class="page">
<div class="kicker">Hede — offline clinical triage</div>
<h1>Clinical review pack</h1>
<p>Every rule below is transcribed from a guideline page and marked <em>clinical_signoff: false</em>. Nothing here may be used to advise a health worker until a named clinician has read the cited page and marked the sign-off box.</p>
<table>
<tr><th>Modules</th><th>Rules</th><th>Signed off</th><th>Transcription verified</th></tr>
<tr><td id="mods"></td><td id="n"></td><td>0</td><td>all</td></tr>
</table>
<h2>How to review one rule</h2>
<ul>
<li>Open the source page cited in the row. A page hash is recorded for it, so the page you read is the page transcribed.</li>
<li>Compare the conditions and the action against that page. Tick <strong>agree</strong>, <strong>disagree</strong> or <strong>amend</strong>.</li>
<li>If you disagree, write the corrected wording on the line. Disagreements are logged, not silently fixed.</li>
<li>Initial and date the box. A rule with no box ticked stays unsigned and the system refuses to advise from it.</li>
</ul>
<div class="note">This pack is a review instrument, not a clinical claim. The engine returns one of three outcomes and two refusals; it never diagnoses and it never prescribes a dose.</div>
<div class="small" style="margin-top:6mm">Generated from rules/*.json. Coverage: newborn 0–2 months, fever 2 months to under 5 years, adult 16 years and over.</div>
</div>
"""

pages, counts, modules = [], 0, []
for rf in RULES:
    data = json.loads(rf.read_text(encoding="utf-8"))
    modules.append(data["module"])
    derived = {d["name"]: d for d in data.get("derived", [])}
    for r in data["rules"]:
        counts += 1
        sev = r["severity"]
        colour = SEV_COLOUR[sev]
        when = r["when"]
        conds = []
        for group in ("all", "any"):
            for c in when.get(group, []):
                conds.append((group, c))
        rows = "".join(
            f"<tr><td style='width:22mm' class='small'>{g.upper()}</td><td>{cond_text(c)}</td></tr>"
            for g, c in conds
        )
        defs = []
        for name in referenced(when, r["requires"]):
            if name in derived:
                defs.append(f"<li><strong>{name.replace('_',' ')}</strong> — {derived_text(derived[name])}</li>")
        defs_html = f"<div class='note'><strong>Derived signs used above</strong><ul>{''.join(defs)}</ul></div>" if defs else ""
        actions = "".join(f"<li>{a}</li>" for a in r["actions"])
        s = r["source"]
        pages.append(f"""<div class="page">
<div class="kicker">{data['module']} &nbsp;·&nbsp; rule {counts} of {sum(len(json.loads(p.read_text(encoding='utf-8'))['rules']) for p in RULES)}</div>
<div class="ruleid">{r['rule_id']}</div>
<h2>{r['title']}</h2>
<div><span class="sev" style="background:{colour}">{sev.upper()}</span> <span class="cls">{r['classification']}</span></div>
<table><tr><th>Group</th><th>Condition</th></tr>{rows}</table>
{defs_html}
<table><tr><th>Actions the system will show</th></tr><tr><td><ul>{actions}</ul></td></tr></table>
<table><tr><th>Source</th><th>Page</th><th>Row</th><th>Licence</th></tr>
<tr><td>{s['document']} {s['edition']}</td><td>{s['page']}</td><td>{s['row']}</td><td>{s['licence']}</td></tr></table>
<div class="box">
<div class="tick">&#9744; agree</div><div class="tick">&#9744; disagree</div><div class="tick">&#9744; amend</div>
<p class="small" style="margin-top:3mm">Correction: <span class="line"></span></p>
<p class="small">Reviewer initials <span class="line" style="min-width:25mm"></span> &nbsp; Date <span class="line" style="min-width:25mm"></span></p>
</div>
</div>""")

cover = cover.replace('<td id="mods"></td>', "<td>" + ", ".join(sorted(set(modules))) + "</td>")
cover = cover.replace('<td id="n"></td>', f"<td>{counts}</td>")
OUT.parent.mkdir(exist_ok=True)
OUT.write_text(head + cover + "".join(pages) + "</body></html>", encoding="utf-8")
print(f"wrote {OUT} — {counts} rules, {counts + 1} pages")
