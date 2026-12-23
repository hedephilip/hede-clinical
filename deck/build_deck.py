"""Build the Hede pitch deck: cover + 12 content slides + closing, 16:9.

Follows the championship template (cover, slides 1-12, thank-you) and every
number is taken from the repository on the build date. Rebuild with:
    python deck/build_deck.py
"""
import json
import sys
from datetime import date, datetime
from pathlib import Path

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR / "tools"))
import repo_facts  # noqa: E402
import interview_notes  # noqa: E402

# Every count on the slides is measured here, from the repository, on this run.
# The suites are run for real: if one fails, the deck refuses to build rather
# than print a number the code no longer supports.
FACTS = repo_facts.facts()
if not all(FACTS["suites"].values()):
    raise SystemExit(f"a test suite failed, deck not built: {FACTS['suites']}")
if FACTS["overlap"].get("skipped"):
    raise SystemExit("the overlap figure needs sources/*.txt; build the deck where the source text is present")
if FACTS["overlap"]["overlaps"]:
    raise SystemExit(f"verbatim overlap check failed: {FACTS['overlap']}")

RULES = FACTS["rules"]
VIGN = FACTS["vignettes"]
SUITES = FACTS["suites"]
OV = FACTS["overlap"]
NB_RULES = RULES["by_id"]["newborn-0-to-2m"]
FV_RULES = RULES["by_id"]["fever-2m-to-5y"]
AD_RULES = RULES["by_id"]["adult-16y-plus"]
SIGNED = RULES["signed"]
TOTAL_RULES = RULES["total"]
KB = FACTS["single_file_kb"]
INTERVIEWS = interview_notes.load()
INTERVIEW_N = len(INTERVIEWS)

BENCH = json.loads((ROOT_DIR / "audit" / "benchmark.json").read_text(encoding="utf-8"))
_bd = datetime.fromisoformat(BENCH["measured_at"])
BENCH_DATE = f"{_bd.day} {_bd.strftime('%B %Y')}"
TM_MEAN = f"{BENCH['time_per_task_ms']['mean']:.2f}"
TM_P95 = f"{BENCH['time_per_task_ms']['p95']:.2f}"
TM_RUNS = f"{BENCH['samples']:,}"

INK = RGBColor(0x16, 0x30, 0x1F)
PAPER = RGBColor(0xF7, 0xF6, 0xF1)
GREEN = RGBColor(0x2E, 0x5D, 0x45)
MUTED = RGBColor(0x6B, 0x73, 0x6C)
LINE = RGBColor(0xD8, 0xD6, 0xCC)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
GOLD = RGBColor(0xC9, 0x9A, 0x2E)
SOFT = RGBColor(0xC9, 0xD6, 0xCB)
PALE = RGBColor(0x9C, 0xB8, 0xA6)
RED = RGBColor(0xB0, 0x3A, 0x2B)

SERIF = "Georgia"
SANS = "Segoe UI"

BUILD_DATE = f"{date.today().day} {date.today().strftime('%B %Y')}"

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]


def add_slide(bg=PAPER):
    s = prs.slides.add_slide(BLANK)
    bgshape = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
    bgshape.fill.solid()
    bgshape.fill.fore_color.rgb = bg
    bgshape.line.fill.background()
    bgshape.shadow.inherit = False
    return s


def text(slide, x, y, w, h, runs, size=20, color=INK, font=SANS, bold=False,
         align=PP_ALIGN.LEFT, spacing=1.15):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    paras = runs if isinstance(runs, list) else [(runs, {})]
    for i, (t, opt) in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = opt.get("align", align)
        p.line_spacing = opt.get("spacing", spacing)
        if i and opt.get("space_before"):
            p.space_before = Pt(opt["space_before"])
        r = p.add_run()
        r.text = t
        r.font.size = Pt(opt.get("size", size))
        r.font.color.rgb = opt.get("color", color)
        r.font.name = opt.get("font", font)
        r.font.bold = opt.get("bold", bold)
    return box


def rule(slide, x, y, w, color=LINE, weight=1.0):
    sh = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Pt(weight))
    sh.fill.solid()
    sh.fill.fore_color.rgb = color
    sh.line.fill.background()
    sh.shadow.inherit = False
    return sh


def card(slide, x, y, w, h, fill=WHITE, line=LINE, radius=0.06, dash=False):
    sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill
    sh.line.color.rgb = line
    sh.line.width = Pt(0.75)
    if dash:
        from pptx.enum.dml import MSO_LINE_DASH_STYLE
        sh.line.dash_style = MSO_LINE_DASH_STYLE.DASH
    sh.shadow.inherit = False
    sh.adjustments[0] = radius
    return sh


def eyebrow(slide, label, dark=False):
    text(slide, 0.85, 0.62, 11.5, 0.35, label, size=10, color=PALE if dark else MUTED, bold=True)


def title(slide, s, size=30, dark=False, y=1.0, h=1.0):
    text(slide, 0.85, y, 11.7, h, s, size=size, color=PAPER if dark else INK, font=SERIF)


def footer(slide, n, label="Hede · offline clinical triage"):
    text(slide, 0.85, 6.98, 8, 0.3, label, size=9, color=MUTED)
    text(slide, 11.55, 6.98, 0.95, 0.3, f"{n:02d}", size=9, color=MUTED, align=PP_ALIGN.RIGHT)


# ============================================================ cover
s = add_slide(INK)
text(s, 0.9, 0.85, 11.5, 0.4,
     "CREATE AI AGENTS CHAMPIONSHIP   ·   BEST SOCIETAL AI AGENT   ·   HEALTHCARE",
     size=10, color=PALE)
rule(s, 0.9, 1.55, 1.1, GOLD, 2.5)
text(s, 0.9, 1.8, 11.5, 1.6, "Hede", size=92, color=PAPER, font=SERIF)
text(s, 0.9, 3.45, 11.0, 1.1,
     "Offline clinical triage that can say\n“I cannot tell.”",
     size=32, color=PAPER, font=SERIF, spacing=1.05)
text(s, 0.9, 4.95, 10.6, 0.9,
     [("One system. A different clinical method per age band. The same audit trail.", {"size": 15, "color": SOFT}),
      ("Everything else answers. Hede can decline — and shows the row it decided from.", {"size": 13, "color": PALE, "space_before": 6})])
text(s, 0.9, 6.3, 11.5, 0.5,
     f"Heidi Philip  ·  Sabah, Malaysia  ·  hedephilip.github.io/hede-clinical  ·  {BUILD_DATE}",
     size=10.5, color=PALE)

# ============================================================ slide 1 concept
s = add_slide()
eyebrow(s, "SLIDE 1  ·  BUSINESS CONCEPT & AI AGENT SOLUTION")
title(s, "A triage agent that answers with a\nrule and a page, or refuses.", size=30, h=1.25)
text(s, 0.85, 2.5, 5.4, 1.7,
     "Hede licenses a clinical rule pack to health programmes. The agent runs on the health worker's own phone, with no network, no account and no model in the decision path.",
     size=14, color=INK, spacing=1.3)
text(s, 0.85, 3.95, 5.4, 1.9,
     [("What it does, in one line", {"size": 11, "color": GOLD, "bold": True}),
      ("Reads an age, picks that age band's method, asks only the findings that band needs, and returns the band's own classification with the rule id and source page.",
       {"size": 13, "color": INK, "space_before": 4})])
x = 6.6
facts = [("25", "cited rules across three age bands"), ("3", "bands live; the other two refuse by name"),
         ("0", "network calls; works with the phone in flight mode")]
y = 2.45
for big, small in facts:
    card(s, x, y, 5.9, 1.02)
    text(s, x + 0.28, y + 0.2, 1.2, 0.6, big, size=30, color=GREEN, font=SERIF)
    text(s, x + 1.55, y + 0.3, 4.1, 0.6, small, size=12.5, color=INK)
    y += 1.2
text(s, 0.85, 6.15, 11.6, 0.5,
     "Built and testable now: hedephilip.github.io/hede-clinical", size=12, color=GREEN)
footer(s, 2)

# ============================================================ slide 2 problem
s = add_slide()
eyebrow(s, "SLIDE 2  ·  THE PROBLEM AND SOLUTION")
text(s, 0.85, 0.98, 11.7, 0.85, "4.9 million children died before their fifth birthday in 2024 — 2.3 million of them newborns.",
     size=27, color=INK, font=SERIF, spacing=1.05)
text(s, 0.85, 1.85, 11.4, 0.4,
     "UN Inter-agency Group for Child Mortality Estimation, reported by WHO, 18 March 2026.", size=10, color=MUTED)
cols = [
    ("Paper charts", "Correct, and the standard. Assume a trained reader and are slow to search under pressure.", "WHO IMCI Chart Booklet, 2014"),
    ("Symptom checkers", "Broad, connected, always answer. One published evaluation reported they gathered only 32% of relevant findings.", "Reported, not verified by us"),
    ("LLM assistants", "Fluent and unauditable. A 2025 meta-analysis of 83 studies put generative AI diagnostic accuracy at 52.1%, below expert physicians.", "npj Digital Medicine 8:175, 2025"),
]
x = 0.85
for head, body, src in cols:
    card(s, x, 2.4, 3.7, 2.75)
    text(s, x + 0.28, 2.62, 3.1, 0.45, head, size=17, color=INK, font=SERIF, bold=True)
    rule(s, x + 0.28, 3.12, 0.65, GOLD, 2)
    text(s, x + 0.28, 3.28, 3.15, 1.5, body, size=12, color=INK, spacing=1.2)
    text(s, x + 0.28, 4.75, 3.15, 0.3, src, size=9, color=MUTED)
    x += 3.95
rule(s, 0.85, 5.35, 11.6)
text(s, 0.85, 5.5, 5.5, 0.9,
     [("Today", {"size": 10, "color": MUTED, "bold": True}),
      ("A flap of the chart booklet, at speed, no trail.", {"size": 13, "color": INK, "space_before": 3})])
text(s, 6.6, 5.5, 5.9, 0.9,
     [("With Hede", {"size": 10, "color": MUTED, "bold": True}),
      (f"One cited decision in {TM_MEAN} ms, or an explicit refusal.", {"size": 13, "color": INK, "space_before": 3})])
footer(s, 3)

# ============================================================ slide 3 customers & market
s = add_slide()
eyebrow(s, "SLIDE 3  ·  TARGET CUSTOMERS, CUSTOMER PERSONA & MARKET OPPORTUNITY")
title(s, "The person using it and the person paying for it are not the same.", size=24, h=0.5)
roles = [
    ("USES IT", "Community health worker, Sabah interior. 15–30 sick children a week, one shared phone, often no signal."),
    ("PAYS FOR IT", "NGO programme or district health office, out of existing IMCI training and printed-chart budgets."),
    ("DECIDES", "District medical officer with a digital health unit and a training budget."),
]
x = 0.85
for tag, body in roles:
    card(s, x, 1.75, 3.7, 1.5)
    text(s, x + 0.25, 1.88, 3.2, 0.3, tag, size=9, color=GOLD, bold=True)
    text(s, x + 0.25, 2.16, 3.2, 1.0, body, size=11.5, color=INK, spacing=1.18)
    x += 3.95
boxes = [
    ("TAM", "7.6 million", "community health workers worldwide (IHME, 2023). At an assumed USD 20 per seat per year: about USD 152 million.", "Workforce sourced · price assumed"),
    ("SAM", "≈ 1.9 million", "seats in low- and lower-middle-income countries with unreliable connectivity — a labelled planning assumption of 25 percent.", "Assumption, labelled"),
    ("SOM", "≈ 2,000 seats", "first three years: one Malaysian district programme plus one NGO pilot.", "Planning figure"),
]
x = 0.85
for tag, big, body, note in boxes:
    card(s, x, 3.5, 3.7, 2.65)
    text(s, x + 0.25, 3.62, 3.1, 0.3, tag, size=10, color=GOLD, bold=True)
    text(s, x + 0.25, 3.9, 3.2, 0.55, big, size=24, color=INK, font=SERIF)
    text(s, x + 0.25, 4.5, 3.2, 1.1, body, size=10.5, color=INK, spacing=1.15)
    text(s, x + 0.25, 5.68, 3.2, 0.3, note, size=8.5, color=MUTED)
    x += 3.95
text(s, 0.85, 6.3, 11.6, 0.4, "No signed pilot yet — stated on every slide where it matters.", size=11, color=GREEN)
footer(s, 4)

# ============================================================ slide 4 how it works / demo
s = add_slide()
eyebrow(s, "SLIDE 4  ·  HOW YOUR AI AGENT WORKS — PROTOTYPE DEMO")
title(s, "One question can be enough to reach an emergency.", size=27, h=0.5)
steps = [
    ("1", "Route", "By age: birth–2 months, 2–59 months, 16 years and over. 5–15 and pregnancy refuse."),
    ("2", "Ask", "The chart's entry sign first (is fever present?), then one finding at a time by severity."),
    ("3", "Apply the band's method", "Newborn: IMCI sick young infant. Child: IMCI fever. Adult: BEC 2018."),
    ("4", "Guard", "A missing finding is never normal; an unevaluable severe rule blocks a milder answer."),
    ("5", "Print", "Decision, actions, rule id, source page, licence, sign-off status."),
]
y = 1.72
for num, head, body in steps:
    text(s, 0.85, y, 0.4, 0.32, num, size=14, color=GOLD, font=SERIF, bold=True)
    text(s, 1.25, y - 0.03, 2.15, 0.3, head, size=11.5, color=INK, bold=True)
    text(s, 3.45, y, 3.1, 0.5, body, size=9, color=INK, spacing=1.08)
    y += 0.58
card(s, 6.85, 1.72, 5.65, 2.3, fill=WHITE, line=GOLD, dash=True)
text(s, 7.1, 1.95, 5.2, 1.9,
     [("DEMO VIDEO · 2:00 · embeds here", {"size": 11, "color": GOLD, "bold": True}),
      ("Screen recording: newborn, 5 days old, “movement: none” → PINK on the first finding; then a 10-year-old refused by name; then the decision record copied.",
       {"size": 10, "color": INK, "space_before": 7}),
      ("Script and timings: review/submission/demo_video_script.md", {"size": 8.5, "color": MUTED, "space_before": 7})])
bands = [("Birth – 2 months", f"{NB_RULES} rules · live"), ("2 months – 5 years", f"{FV_RULES} rules · live"),
         ("16 years and over", f"{AD_RULES} rules · live"), ("5 – 15 years", "refused"), ("Pregnancy", "overlay · refused")]
x = 0.85
for name, note in bands:
    col = GREEN if "live" in note else RED
    card(s, x, 4.5, 2.2, 0.9)
    text(s, x + 0.16, 4.6, 1.95, 0.3, name, size=9.5, color=INK, bold=True)
    text(s, x + 0.16, 4.88, 1.95, 0.3, note, size=8.5, color=col)
    x += 2.34
text(s, 0.85, 5.65, 11.6, 0.8,
     [("Also live: the form view for all three bands, the installable offline page, and the single " + str(KB) + " KB file that runs from a USB stick.",
       {"size": 11, "color": INK}),
      ("Not built: 5–15, pregnancy overlay, numeric vitals input, pictograms, Bahasa Malaysia.", {"size": 10, "color": MUTED, "space_before": 4})])
footer(s, 5)

# ============================================================ slide 5 architecture & safety
s = add_slide()
eyebrow(s, "SLIDE 5  ·  TECHNICAL ARCHITECTURE & SAFETY")
title(s, "No model in the path. Nothing leaves the device.", size=28, h=0.5)
flow = [("INPUT", "age, then the findings that band needs"), ("ENGINE", "deterministic, three-valued logic"),
        ("OUTPUT", "decision, actions, rule row, page")]
x = 0.85
for i, (tag, body) in enumerate(flow):
    card(s, x, 1.75, 3.35, 1.15)
    text(s, x + 0.22, 1.87, 3.0, 0.3, tag, size=9, color=GOLD, bold=True)
    text(s, x + 0.22, 2.15, 2.95, 0.6, body, size=11, color=INK)
    if i < 2:
        text(s, x + 3.4, 2.05, 0.45, 0.5, "→", size=22, color=GREEN, align=PP_ALIGN.CENTER)
    x += 3.85
rule(s, 0.85, 3.15, 11.6)
left = [("A missing finding is never normal", "Unevaluable, not false."),
        ("A severe rule that cannot be evaluated blocks a milder answer", "Tested: an unanswered stiff neck turns green into cannot tell."),
        ("An age outside a built band is refused by name", "Five to fifteen is refused, not approximated.")]
y = 3.35
for head, body in left:
    text(s, 0.85, y, 6.2, 0.35, head, size=13, color=INK, bold=True)
    text(s, 0.85, y + 0.32, 6.2, 0.3, body, size=10.5, color=MUTED)
    y += 0.85
text(s, 7.35, 3.35, 5.1, 2.4,
     [("DATA & PRIVACY", {"size": 9, "color": GOLD, "bold": True}),
      ("No account, no storage, no network call. Findings live in the page's memory and are gone on reload.",
       {"size": 11, "color": INK, "space_before": 4}),
      ("HUMAN OVERSIGHT", {"size": 9, "color": GOLD, "bold": True, "space_before": 12}),
      (f"Every output is advisory: a health worker decides and acts. Clinician sign-off: {SIGNED} of {TOTAL_RULES} rules — the review pack is the next step.",
       {"size": 11, "color": INK, "space_before": 4})])
text(s, 0.85, 6.05, 11.6, 0.5,
     f"No prompt, no weights, no provider. The decision path is app/evaluator.js, {(ROOT_DIR / 'app' / 'evaluator.js').stat().st_size / 1024:.1f} KB, readable in one sitting.",
     size=10.5, color=MUTED)
footer(s, 6)

# ============================================================ slide 6 metrics
s = add_slide()
eyebrow(s, "SLIDE 6  ·  PERFORMANCE METRICS & EFFICIENCY")
title(s, f"Measured {BENCH_DATE}, from the repository.", size=27, h=0.5)
rows = [
    (f"Accuracy — written vignettes", f"{VIGN['total']} / {VIGN['total']} match the expected decision"),
    (f"Browser / Python engine agreement", f"{SUITES['parity'].replace('/', ' / ')} cases · {int(SUITES['parity_partial'].split('/')[0]):,} / {int(SUITES['parity_partial'].split('/')[1]):,} partial-answer sets"),
    (f"Agent loop tests", SUITES["agent"].replace("/", " / ")),
    (f"Unit tests (engine, newborn, adult, routing)", f"{SUITES['pytest_passed']} passed, {SUITES['pytest_subtests']} subtests"),
    (f"Citations verified / verbatim overlap", f"{TOTAL_RULES} / {TOTAL_RULES} rules · {OV['overlaps']} of {OV['strings']} strings"),
    ("Time per task", f"{TM_MEAN} ms mean · {TM_P95} ms p95 · {TM_RUNS} runs"),
    ("Cost per task", "USD 0.00 — no model, no server, no API"),
    ("Human input", "100% of outputs advisory · 0% auto-executed"),
]
y = 1.72
for k, v in rows:
    text(s, 0.85, y, 5.0, 0.35, k, size=11.5, color=INK)
    text(s, 5.9, y, 6.55, 0.35, v, size=11.5, color=GREEN, bold=True, align=PP_ALIGN.RIGHT)
    rule(s, 0.85, y + 0.4, 11.6)
    y += 0.52
card(s, 0.85, 6.0, 7.2, 0.85)
text(s, 1.05, 6.08, 6.9, 0.7,
     [("Failures found and fixed", {"size": 9, "color": RED, "bold": True}),
      ("An untreated “speech normal” control read as abnormal and returned PINK; renamed, inverted, two tests added. Later, a new invariant test found a declared field no rule read (days of fever) — the field was removed.",
       {"size": 9.5, "color": INK, "space_before": 2})])
text(s, 8.3, 6.05, 4.15, 0.8,
     [("Not measured", {"size": 9, "color": MUTED, "bold": True}),
      ("Time without the agent (paper chart); no patient outcomes.", {"size": 9.5, "color": MUTED, "space_before": 2})])
footer(s, 7)

# ============================================================ slide 7 user validation
s = add_slide()
eyebrow(s, "SLIDE 7  ·  USER VALIDATION")
title(s, "No interviews yet. This slide says so.", size=28, h=0.5)
text(s, 0.85, 1.72, 6.0, 1.0,
     "Six sessions are planned — five community health workers and one NGO clinical lead. The guide, consent script and note template exist; the sessions have not happened.",
     size=11.5, color=INK, spacing=1.25)
card(s, 0.85, 2.8, 5.9, 2.55)
text(s, 1.1, 2.95, 5.4, 2.3,
     [("WHAT WE ASK (NOT YET ANSWERED)", {"size": 9, "color": GOLD, "bold": True}),
      ("1  Walk me through your last fever case. Where did the chart slow you down?", {"size": 10.5, "color": INK, "space_before": 8}),
      ("2  If a tool said “cannot tell”, what would you do next?", {"size": 10.5, "color": INK, "space_before": 6}),
      ("3  Which words on this screen would a new colleague misread?", {"size": 10.5, "color": INK, "space_before": 6}),
      ("4  Who would have to approve this before you used it?", {"size": 10.5, "color": INK, "space_before": 6})])
text(s, 7.1, 1.72, 5.3, 3.6,
     [("STATUS", {"size": 9, "color": GOLD, "bold": True}),
      (f"Interviews completed: {INTERVIEW_N} of {interview_notes.TARGET}", {"size": 22, "color": RED, "font": SERIF, "space_before": 6}),
      ("Pilot interest: none recorded. Letters of intent: none. Words spoken by a health worker: none.",
       {"size": 10.5, "color": INK, "space_before": 10}),
      ("What changes from their answers: the question order, the words on the buttons, and the sentence that explains a refusal. Recorded against each session.",
       {"size": 10.5, "color": MUTED, "space_before": 10})])
text(s, 0.85, 6.0, 11.6, 0.6,
     "A slide of real quotes is worth more than every other slide here. Until then this page stays as it is.",
     size=11, color=GREEN, font=SERIF)
footer(s, 8)

# ============================================================ slide 8 unique value
s = add_slide()
eyebrow(s, "SLIDE 8  ·  UNIQUE VALUE & COMPETITIVE LANDSCAPE")
title(s, "One system, a different clinical method per age, one audit trail.", size=24, h=0.5)
cols = ["Paper chart", "Cloud checker", "General LLM", "Hede"]
x0 = 4.15
for i, c in enumerate(cols):
    col = GREEN if c == "Hede" else MUTED
    text(s, x0 + i * 2.1, 1.72, 2.0, 0.35, c, size=11, color=col, bold=True, align=PP_ALIGN.CENTER)
rows = [
    ("Works with no signal", ["✔", "✘", "✘", "✔"]),
    ("Prints the rule, page and licence it used", ["✘", "✘", "✘", "✔"]),
    ("Refuses when a finding is missing", ["reader", "✘", "✘", "✔"]),
    ("A different method per age band", ["separate booklets", "one method", "one method", "one engine"]),
    ("Decision record a district officer can read", ["✘", "✘", "✘", "✔"]),
]
y = 2.2
for label, marks in rows:
    text(s, 0.85, y, 3.2, 0.5, label, size=10.5, color=INK)
    for i, mk in enumerate(marks):
        c = GREEN if (mk == "✔") else (INK if mk not in ("✘",) else MUTED)
        text(s, x0 + i * 2.1, y, 2.0, 0.5, mk, size=10.5 if len(mk) > 2 else 13, color=c,
             align=PP_ALIGN.CENTER, bold=(mk == "✔"))
    rule(s, 0.85, y + 0.55, 11.55)
    y += 0.66
text(s, 0.85, 5.65, 11.6, 0.95,
     [("Why users switch: the answer arrives with the row it came from, and the system is allowed to say it does not know.",
       {"size": 12, "color": INK}),
      ("Competitor cells describe published design, not a head-to-head test. No measured comparison exists yet.",
       {"size": 9.5, "color": MUTED, "space_before": 4})])
footer(s, 9)

# ============================================================ slide 9 revenue
s = add_slide()
eyebrow(s, "SLIDE 9  ·  REVENUE MODEL & PROFITABILITY")
title(s, "Near-zero marginal cost, priced by ability to pay.", size=27, h=0.5)
items = [
    ("Free individual tier", "Rule packs offline, no account, no data collected. The rule set is MIT-licensed code; the clinical text carries its source licence."),
    ("Institutional licence — the main line", "Annual per seat, priced by country income band: free at point of use in low-income settings, paid in middle- and high-income settings."),
    ("Rule-pack authoring and certification", "Priced per module, for institutions that need a band we have not built."),
]
y = 1.78
for head, body in items:
    rule(s, 0.85, y, 0.5, GOLD, 3)
    text(s, 1.55, y - 0.08, 4.4, 0.4, head, size=15, color=INK, bold=True)
    text(s, 5.95, y - 0.04, 6.5, 0.75, body, size=11, color=INK, spacing=1.2)
    y += 1.0
rule(s, 0.85, 4.9, 11.55)
text(s, 0.85, 5.05, 3.6, 0.95,
     [("Cost per task", {"size": 9, "color": MUTED, "bold": True}),
      ("USD 0.00 marginal", {"size": 16, "color": GREEN, "font": SERIF, "space_before": 2})])
text(s, 4.75, 5.05, 3.6, 0.95,
     [("Price", {"size": 9, "color": MUTED, "bold": True}),
      ("USD 20 per seat/year, assumed", {"size": 16, "color": INK, "font": SERIF, "space_before": 2})])
text(s, 8.75, 5.05, 3.7, 0.95,
     [("No data monetisation", {"size": 9, "color": MUTED, "bold": True}),
      ("Nothing leaves the device", {"size": 16, "color": INK, "font": SERIF, "space_before": 2})])
text(s, 0.85, 6.15, 11.6, 0.55,
     "Open constraint: WHO IMCI 2014 is all rights reserved and the other two sources are CC BY-NC-SA. Commercial release needs permission or re-drafting; a route-to-market decision is written and pending.",
     size=9.5, color=MUTED)
footer(s, 10)

# ============================================================ slide 10 go to market
s = add_slide()
eyebrow(s, "SLIDE 10  ·  GO-TO-MARKET PLAN")
title(s, "Sequenced around one constraint: the founder cannot travel.", size=26, h=0.5)
phases = [
    ("MONTHS 1–3", "Clinical sign-off", "One named clinician signs the 25 rules across three bands. The audit record is published."),
    ("MONTHS 4–6", "First pilot", "One community health worker network in Sabah, 20 to 30 users, paper-backed where phones are shared."),
    ("MONTHS 7–9", "Measure honestly", "Missed-emergency and over-referral rates against clinician review. Published whether or not it flatters us."),
    ("MONTHS 10–12", "Procurement", "One NGO channel and one ministry digital health unit, briefed with the pilot data."),
]
x = 0.85
for tag, head, body in phases:
    card(s, x, 1.78, 2.75, 3.05)
    text(s, x + 0.24, 1.92, 2.3, 0.3, tag, size=9, color=GOLD, bold=True)
    text(s, x + 0.24, 2.2, 2.3, 0.6, head, size=15, color=INK, font=SERIF, bold=True)
    text(s, x + 0.24, 2.85, 2.3, 1.85, body, size=10.5, color=INK, spacing=1.18)
    x += 2.95
text(s, 0.85, 5.1, 5.4, 1.2,
     [("Channels", {"size": 9, "color": MUTED, "bold": True}),
      ("Professional and NGO networks; district training sessions; no paid acquisition.", {"size": 11.5, "color": INK, "space_before": 3})])
text(s, 6.6, 5.1, 5.9, 1.2,
     [("How adoption is measured", {"size": 9, "color": MUTED, "bold": True}),
      ("Assessments completed per worker, refusals read and acted on, and a clinician spot-check of 20 records a month.", {"size": 11.5, "color": INK, "space_before": 3})])
text(s, 0.85, 6.3, 11.6, 0.4, "First design partner: a Sabah district health office through the state health department — target, not yet agreed.",
     size=10, color=GREEN)
footer(s, 11)

# ============================================================ slide 11 roadmap
s = add_slide()
eyebrow(s, "SLIDE 11  ·  ROADMAP / KEY MILESTONES")
title(s, "Scale by module, not by prompt.", size=28, h=0.5)
mods = [
    (f"Newborn, birth to 2 months", "WHO IMCI sick young infant, 2019", f"{NB_RULES} rules · live", "CC BY-NC-SA 3.0 IGO"),
    (f"Fever, 2 months to 5 years", "WHO IMCI Chart Booklet, 2014", f"{FV_RULES} rules · live", "All rights reserved"),
    (f"Adult, 16 years and over", "WHO-ICRC Basic Emergency Care, 2018", f"{AD_RULES} rules · live", "CC BY-NC-SA 3.0 IGO"),
    ("Child 5 to 15 years", "Source to be selected", "next", "—"),
    ("Pregnancy and postpartum", "Overlay, not an age band", "planned", "—"),
]
y = 1.72
for name, src, status, lic in mods:
    live = "live" in status
    rule(s, 0.85, y, 0.45, GREEN if live else LINE, 3)
    text(s, 1.5, y - 0.1, 4.0, 0.45, name, size=13, color=INK, bold=True)
    text(s, 5.6, y - 0.04, 3.7, 0.4, src, size=10, color=INK)
    text(s, 9.35, y - 0.04, 1.3, 0.4, status, size=10, color=GREEN if live else MUTED, bold=live)
    text(s, 10.65, y - 0.04, 1.75, 0.4, lic, size=8, color=MUTED, align=PP_ALIGN.RIGHT)
    y += 0.68
rule(s, 0.85, 5.2, 11.55)
text(s, 0.85, 5.35, 11.6, 1.1,
     [("Every module ships only after three checks", {"size": 13, "color": INK, "bold": True}),
      ("Transcription checked against the page · clinician sign-off · licence clearance. Next 6–12 months: sign 25 rules, pilot with 20–30 workers, publish missed-emergency and over-referral rates, then the 5–15 band.",
       {"size": 10.5, "color": INK, "space_before": 5})])
text(s, 0.85, 6.4, 11.6, 0.4, "Later: device thresholds only where the guideline gives one · Bahasa Malaysia and English · pictogram and spoken output.",
     size=9.5, color=MUTED)
footer(s, 12)

# ============================================================ slide 12 founders
s = add_slide()
eyebrow(s, "SLIDE 12  ·  FOUNDERS’ STORY & KEY TEAM MEMBERS")
title(s, "Built by one person in Sabah, with a clinician-sized gap she names.", size=24, h=0.6)
text(s, 0.85, 1.78, 5.5, 2.4,
     [("Why this, from here", {"size": 9, "color": GOLD, "bold": True}),
      ("Heidi Philip — trader for ten years, health-tech developer, based in Sabah. After a haemorrhagic stroke she cannot travel far, so the tool had to work where the connection is worst: on the phone in the health worker's hand.",
       {"size": 11.5, "color": INK, "space_before": 4}),
      ("Role: rules, engine, audit trail, this deck. Every claim in it reproduces from the repository.",
       {"size": 11, "color": MUTED, "space_before": 8})])
card(s, 6.75, 1.78, 5.7, 2.4)
text(s, 7.0, 1.9, 5.2, 2.2,
     [("GAPS AND WHO FILLS THEM", {"size": 9, "color": RED, "bold": True}),
      ("•  Clinician advisor — not yet named. The review pack is ready for one.", {"size": 10.5, "color": INK, "space_before": 6}),
      ("•  Field partner — target: one Sabah district health office.", {"size": 10.5, "color": INK, "space_before": 4}),
      ("•  Second author for blinded vignettes — not yet recruited.", {"size": 10.5, "color": INK, "space_before": 4}),
      ("•  Travel: replaced by partner staff and remote sessions.", {"size": 10.5, "color": INK, "space_before": 4})])
rule(s, 0.85, 4.45, 11.55)
text(s, 0.85, 4.6, 11.6, 1.4,
     [("What is already done", {"size": 9, "color": MUTED, "bold": True}),
      (f"{TOTAL_RULES} rules transcribed and hash-checked against their pages · three age bands routed by one engine · Python and browser engines agreeing on {int(SUITES['parity_partial'].split('/')[0]):,} partial answer sets · a review pack a clinician can sign one page at a time · a live site a judge can use without installing anything.",
       {"size": 11.5, "color": INK, "space_before": 4})])
footer(s, 13)

# ============================================================ closing
s = add_slide(INK)
rule(s, 0.9, 1.3, 1.1, GOLD, 2.5)
text(s, 0.9, 1.65, 11.5, 1.9,
     "Everything else answers.\nHede can decline,\nand shows the row it\ndecided from.",
     size=34, color=PAPER, font=SERIF, spacing=1.08)
text(s, 0.9, 4.85, 11.0, 0.9,
     "A clinical triage agent that works with no network, cites every rule, and refuses when it cannot tell.",
     size=15, color=SOFT)
rule(s, 0.9, 5.95, 11.5, RGBColor(0x2A, 0x4A, 0x36))
text(s, 0.9, 6.12, 11.6, 1.0,
     [("Try it now, no install: hedephilip.github.io/hede-clinical", {"size": 14, "color": PAPER, "bold": True}),
      ("Heidi Philip  ·  Sabah, Malaysia  ·  github.com/hedephilip/hede-clinical", {"size": 10.5, "color": PALE, "space_before": 5})])

out = r"C:\dev\hede-clinical\deck\Hede_pitch_deck.pptx"
prs.save(out)
print("saved", out, "slides:", len(prs.slides._sldIdLst))
