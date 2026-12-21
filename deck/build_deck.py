"""Build the Hede pitch deck from entry/form-answers.md. 12 slides, 16:9."""
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

INK = RGBColor(0x16, 0x30, 0x1F)
PAPER = RGBColor(0xF7, 0xF6, 0xF1)
GREEN = RGBColor(0x2E, 0x5D, 0x45)
MUTED = RGBColor(0x6B, 0x73, 0x6C)
LINE = RGBColor(0xD8, 0xD6, 0xCC)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
GOLD = RGBColor(0xC9, 0x9A, 0x2E)

SERIF = "Georgia"
SANS = "Segoe UI"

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
         align=PP_ALIGN.LEFT, spacing=1.15, anchor=MSO_ANCHOR.TOP):
    """runs: str or list of (text, dict) paragraphs; dict may set size/color/bold/font/space_before."""
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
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


def card(slide, x, y, w, h, fill=WHITE, line=LINE, radius=0.06):
    sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill
    sh.line.color.rgb = line
    sh.line.width = Pt(0.75)
    sh.shadow.inherit = False
    sh.adjustments[0] = radius
    return sh


def footer(slide, n, label="Hede · offline clinical triage"):
    text(slide, 0.85, 6.95, 8, 0.3, label, size=10, color=MUTED)
    text(slide, 11.6, 6.95, 0.9, 0.3, f"{n:02d}", size=10, color=MUTED, align=PP_ALIGN.RIGHT)


# ---------------------------------------------------------------- 1 title
s = add_slide(INK)
text(s, 0.9, 0.85, 11.5, 0.4,
     "CREATE AI AGENTS CHAMPIONSHIP   ·   BEST SOCIETAL AI AGENT   ·   HEALTHCARE",
     size=11, color=RGBColor(0x9C, 0xB8, 0xA6))
rule(s, 0.9, 1.55, 1.1, GOLD, 2.5)
text(s, 0.9, 1.85, 11.5, 1.6, "Hede", size=96, color=PAPER, font=SERIF)
text(s, 0.9, 3.55, 11.0, 1.1,
     "Offline clinical triage that can say\n“I cannot tell.”",
     size=34, color=PAPER, font=SERIF, spacing=1.05)
text(s, 0.9, 5.05, 9.4, 0.9,
     [("Everything else answers. Hede can decline — and shows the row it decided from.", {"size": 16, "color": RGBColor(0xC9, 0xD6, 0xCB)})])
text(s, 0.9, 6.35, 11.5, 0.5,
     "Heidi Philip  ·  Sabah, Malaysia  ·  github.com/hedephilip/hede-clinical  ·  21 December 2026",
     size=11, color=RGBColor(0x9C, 0xB8, 0xA6))

# ---------------------------------------------------------------- 2 number
s = add_slide()
text(s, 0.85, 0.75, 11.5, 0.4, "THE DECISION THAT MATTERS", size=11, color=MUTED, bold=True)
text(s, 0.85, 1.35, 11.8, 1.5, "4.9 million", size=88, color=GREEN, font=SERIF)
text(s, 0.85, 2.95, 10.8, 0.9,
     "children died before their fifth birthday in 2024 — including 2.3 million newborns.",
     size=26, color=INK, font=SERIF)
rule(s, 0.85, 4.05, 11.6)
text(s, 0.85, 4.3, 11.4, 1.5,
     [("UN Inter-agency Group for Child Mortality Estimation, reported by WHO, 18 March 2026.", {"size": 12, "color": MUTED}),
      ("The decision that separates a child who can be treated from one who must be referred happens at first contact — with no laboratory, and often no doctor.", {"size": 19, "color": INK, "space_before": 16})])
footer(s, 2)

# ---------------------------------------------------------------- 3 why tools fail
s = add_slide()
text(s, 0.85, 0.75, 11.5, 0.4, "WHY TODAY’S TOOLS FAIL AT THAT DECISION", size=11, color=MUTED, bold=True)
cols = [
    ("Paper charts", "Correct, and the standard. But they assume a trained reader and are slow to search under pressure.", "WHO IMCI Chart Booklet, 2014"),
    ("Symptom checkers", "Broad, connected, always answer. One published evaluation reported they gathered only 32% of relevant findings.", "Reported, not verified by us"),
    ("LLM assistants", "Fluent and unauditable. A 2025 meta-analysis of 83 studies put generative AI diagnostic accuracy at 52.1%, significantly below expert physicians.", "npj Digital Medicine 8:175, 2025"),
]
x = 0.85
for head, body, src in cols:
    card(s, x, 1.35, 3.7, 3.55)
    text(s, x + 0.3, 1.62, 3.1, 0.5, head, size=19, color=INK, font=SERIF, bold=True)
    rule(s, x + 0.3, 2.22, 0.7, GOLD, 2)
    text(s, x + 0.3, 2.4, 3.1, 1.9, body, size=14, color=INK, spacing=1.25)
    text(s, x + 0.3, 4.35, 3.1, 0.4, src, size=10, color=MUTED)
    x += 3.95
text(s, 0.85, 5.15, 11.6, 0.9,
     "None of the three can hand a district medical officer a decision trail.", size=22, color=GREEN, font=SERIF)
footer(s, 3)

# ---------------------------------------------------------------- 4 what it does
s = add_slide()
text(s, 0.85, 0.75, 11.5, 0.4, "WHAT HEDE RETURNS", size=11, color=MUTED, bold=True)
text(s, 0.85, 1.2, 11.6, 0.9, "Three outcomes. Two refusals. One printed rule.",
     size=34, color=INK, font=SERIF)
chips = [("TREAT AND REVIEW", GREEN), ("REFER URGENTLY", RGBColor(0xB0, 0x3A, 0x2B)),
         ("CANNOT TELL", RGBColor(0x4A, 0x50, 0x4A)), ("OUT OF SCOPE", RGBColor(0x4A, 0x50, 0x4A))]
x = 0.85
for label, col in chips:
    sh = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(2.45), Inches(2.75), Inches(0.95))
    sh.fill.solid(); sh.fill.fore_color.rgb = col; sh.line.fill.background(); sh.shadow.inherit = False
    sh.adjustments[0] = 0.18
    tf = sh.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = label
    r.font.size = Pt(12); r.font.bold = True; r.font.name = SANS; r.font.color.rgb = WHITE
    x += 2.95
text(s, 0.85, 3.75, 11.6, 1.0,
     "It never invents a diagnosis. Every answer prints the rule id, source page and licence — so a clinician can disagree with one row instead of distrusting the whole system.",
     size=18, color=INK, spacing=1.3)
rule(s, 0.85, 4.95, 11.6)
text(s, 0.85, 5.2, 5.3, 1.2,
     [("First module", {"size": 11, "color": MUTED, "bold": True}),
      ("Fever, child 2 months to under 5 · 10 rules", {"size": 16, "color": INK, "space_before": 6})])
text(s, 6.6, 5.2, 5.9, 1.2,
     [("Runs", {"size": 11, "color": MUTED, "bold": True}),
      ("Air-gapped on any phone · milliseconds · zero marginal cost", {"size": 16, "color": INK, "space_before": 6})])
footer(s, 4)

# ---------------------------------------------------------------- 5 workflow
s = add_slide()
text(s, 0.85, 0.75, 11.5, 0.4, "HOW IT WORKS", size=11, color=MUTED, bold=True)
text(s, 0.85, 1.2, 11.6, 0.7, "Six steps, no model in the path", size=32, color=INK, font=SERIF)
steps = [
    ("1", "Validate", "Every required fact present? If not: cannot tell. Never a default."),
    ("2", "Derive", "Any general danger sign is the OR of five observed signs."),
    ("3", "Evaluate", "Each rule declares the facts it needs. A missing fact makes it unevaluable, not false."),
    ("4", "Rank", "Pink, then yellow, then green."),
    ("5", "Guard", "An unevaluable severe rule blocks a milder answer."),
    ("6", "Print", "Classification, actions, rule ids, source page, licence, sign-off status."),
]
y = 2.05
for num, head, body in steps:
    text(s, 0.85, y - 0.02, 0.5, 0.5, num, size=18, color=GOLD, font=SERIF, bold=True)
    text(s, 1.4, y, 2.1, 0.4, head, size=18, color=INK, bold=True)
    text(s, 3.6, y + 0.02, 8.8, 0.4, body, size=14, color=INK)
    rule(s, 0.85, y + 0.52, 11.55)
    y += 0.72
text(s, 0.85, 6.45, 11.6, 0.4, "No network, no stored state, no model call.", size=13, color=MUTED)
footer(s, 5)

# ---------------------------------------------------------------- 6 safety properties
s = add_slide(INK)
text(s, 0.85, 0.75, 11.5, 0.4, "SAFETY IS IN THE CODE, NOT THE PROMPT", size=11, color=RGBColor(0x9C, 0xB8, 0xA6), bold=True)
props = [
    ("A missing answer is never a normal finding.", "The engine refuses rather than defaulting to false."),
    ("A severe rule that cannot be evaluated blocks a milder answer.", "Tested: an unanswered stiff neck turns a green finding into cannot tell."),
    ("Out-of-band age is refused, not answered.", "One month and sixty months both return out of scope."),
]
y = 1.55
for head, body in props:
    rule(s, 0.85, y, 0.55, GOLD, 3)
    text(s, 1.65, y - 0.06, 10.9, 0.5, head, size=24, color=PAPER, font=SERIF)
    text(s, 1.65, y + 0.5, 10.9, 0.45, body, size=14, color=RGBColor(0xC9, 0xD6, 0xCB))
    y += 1.25
text(s, 0.85, 5.55, 11.6, 0.9,
     "14 written cases  ·  Python and JavaScript agree 14 of 14  ·  0 of 254 strings overlap the source at eight words",
     size=15, color=RGBColor(0x9C, 0xB8, 0xA6))
footer(s, 6, "Hede · refusal is a feature")

# ---------------------------------------------------------------- 7 honest status
s = add_slide()
text(s, 0.85, 0.75, 11.5, 0.4, "WHAT IS TRUE TODAY", size=11, color=MUTED, bold=True)
text(s, 0.85, 1.15, 11.6, 0.6, "We claim mechanism, not evidence.", size=32, color=INK, font=SERIF)
rows = [
    ("Rules transcribed from a cited page", "10 / 10 verified"),
    ("Rules clinically signed off", "0 / 10"),
    ("Age-band modules implemented", "1 of 6"),
    ("Written test cases", "14, all passing"),
    ("Python / JavaScript agreement", "14 / 14"),
    ("Verbatim overlap with source text", "0 of 254 strings"),
    ("Tested on patients or in the field", "No"),
]
y = 1.95
for k, v in rows:
    text(s, 0.85, y, 7.6, 0.4, k, size=15, color=INK)
    text(s, 8.6, y, 3.8, 0.4, v, size=15, color=RGBColor(0xB0, 0x3A, 0x2B) if v in ("0 / 10", "No") else GREEN, bold=True, align=PP_ALIGN.RIGHT)
    rule(s, 0.85, y + 0.44, 11.55)
    y += 0.58
text(s, 0.85, 6.1, 11.6, 0.6,
     "No accuracy claim is made. The metrics we will report are missed-emergency rate and over-referral rate.",
     size=14, color=MUTED)
footer(s, 7)

# ---------------------------------------------------------------- 8 market
s = add_slide()
text(s, 0.85, 0.75, 11.5, 0.4, "MARKET", size=11, color=MUTED, bold=True)
text(s, 0.85, 1.15, 11.6, 0.6, "Sized from a sourced workforce, not a guess", size=30, color=INK, font=SERIF)
boxes = [
    ("TAM", "7.6 million", "community health workers worldwide (IHME, 2023). At an assumed USD 20 per seat per year: about USD 152 million a year.", "Workforce figure sourced · price is an assumption"),
    ("SAM", "≈ 1.9 million", "seats in low- and lower-middle-income countries with unreliable connectivity. A planning assumption of 25 percent of the global figure, until per-country data exists.", "Assumption, labelled"),
    ("SOM", "≈ 2,000 seats", "first three years: one Malaysian district programme plus one NGO pilot.", "Planning figure"),
]
x = 0.85
for tag, big, body, note in boxes:
    card(s, x, 1.95, 3.7, 3.3)
    text(s, x + 0.28, 2.12, 3.1, 0.35, tag, size=11, color=GOLD, bold=True)
    text(s, x + 0.28, 2.45, 3.2, 0.6, big, size=27, color=INK, font=SERIF)
    text(s, x + 0.28, 3.12, 3.15, 1.5, body, size=13, color=INK, spacing=1.2)
    text(s, x + 0.28, 4.72, 3.15, 0.4, note, size=10, color=MUTED)
    x += 3.95
text(s, 0.85, 5.5, 11.6, 0.6,
     "We size decision support, not device sales. What we do not have is a signed pilot — and we say so.",
     size=15, color=GREEN)
footer(s, 8)

# ---------------------------------------------------------------- 9 business model
s = add_slide()
text(s, 0.85, 0.75, 11.5, 0.4, "BUSINESS MODEL", size=11, color=MUTED, bold=True)
text(s, 0.85, 1.15, 11.6, 0.6, "Near-zero marginal cost, priced by ability to pay", size=30, color=INK, font=SERIF)
items = [
    ("Free individual tier", "Rule packs offline, no account, no data collected."),
    ("Institutional licence", "Annual per seat, priced by country income band: free at point of use in low-income settings, paid in middle- and high-income settings. The main line."),
    ("Rule-pack authoring and clinical certification", "Priced per module, for institutions."),
]
y = 1.95
for head, body in items:
    rule(s, 0.85, y, 0.5, GOLD, 3)
    text(s, 1.55, y - 0.06, 4.3, 0.5, head, size=17, color=INK, bold=True)
    text(s, 5.95, y - 0.02, 6.5, 0.7, body, size=14, color=INK, spacing=1.2)
    y += 1.0
rule(s, 0.85, 5.05, 11.55)
text(s, 0.85, 5.25, 5.3, 1.0,
     [("No per-query charge", {"size": 17, "color": INK, "bold": True}),
      ("There is no server cost per query to recover.", {"size": 13, "color": MUTED, "space_before": 4})])
text(s, 6.6, 5.25, 5.9, 1.0,
     [("No data monetisation", {"size": 17, "color": INK, "bold": True}),
      ("Nothing leaves the device, so there is nothing to sell.", {"size": 13, "color": MUTED, "space_before": 4})])
footer(s, 9)

# ---------------------------------------------------------------- 10 last 12 months plan
s = add_slide()
text(s, 0.85, 0.75, 11.5, 0.4, "TWELVE MONTHS", size=11, color=MUTED, bold=True)
text(s, 0.85, 1.15, 11.6, 0.5, "Sequenced around one constraint: the founder cannot travel", size=28, color=INK, font=SERIF)
phases = [
    ("MONTHS 1–3", "Clinical sign-off", "One named clinician signs the ten fever rules. The audit record is published."),
    ("MONTHS 4–6", "First pilot", "One community health worker network in Sabah, 20 to 30 users, paper-backed where phones are shared."),
    ("MONTHS 7–9", "Measure honestly", "Missed-emergency and over-referral rates against clinician review. Published whether or not it flatters us."),
    ("MONTHS 10–12", "Procurement", "One NGO channel and one ministry digital health unit, briefed with the pilot data."),
]
x = 0.85
for tag, head, body in phases:
    card(s, x, 1.95, 2.75, 3.4)
    text(s, x + 0.25, 2.12, 2.3, 0.3, tag, size=10, color=GOLD, bold=True)
    text(s, x + 0.25, 2.45, 2.3, 0.7, head, size=17, color=INK, font=SERIF, bold=True)
    text(s, x + 0.25, 3.2, 2.28, 1.9, body, size=12.5, color=INK, spacing=1.2)
    x += 2.95
text(s, 0.85, 5.6, 11.6, 0.6, "Channels: professional and NGO networks. No paid acquisition.", size=15, color=GREEN)
footer(s, 10)

# ---------------------------------------------------------------- 11 roadmap
s = add_slide()
text(s, 0.85, 0.75, 11.5, 0.4, "ROADMAP", size=11, color=MUTED, bold=True)
text(s, 0.85, 1.15, 11.6, 0.6, "Scale by module, not by prompt", size=30, color=INK, font=SERIF)
mods = [
    ("Newborn", "WHO IMCI sick young infant, 2019", "CC BY-NC-SA 3.0 IGO"),
    ("Trauma", "WHO-ICRC Basic Emergency Care, 2018", "CC BY-NC-SA 3.0 IGO"),
    ("Child through older adult", "Band-specific danger signs and thresholds", "Sources to be selected"),
]
y = 1.95
for name, src, lic in mods:
    rule(s, 0.85, y, 0.5, GOLD, 3)
    text(s, 1.55, y - 0.08, 5.0, 0.6, name, size=17, color=INK, bold=True)
    text(s, 6.7, y - 0.04, 3.5, 0.4, src, size=13, color=INK)
    text(s, 10.3, y - 0.02, 2.1, 0.4, lic, size=10, color=MUTED, align=PP_ALIGN.RIGHT)
    y += 0.9
rule(s, 0.85, 4.65, 11.55)
text(s, 0.85, 4.85, 11.6, 1.3,
     [("Every module ships only after three checks", {"size": 16, "color": INK, "bold": True}),
      ("Transcription checked against the page · clinician sign-off · licence clearance. A module that fails any of the three is refused, not softened.", {"size": 14, "color": INK, "space_before": 6})])
text(s, 0.85, 6.05, 11.6, 0.5, "Later: device thresholds only where the guideline gives one · Bahasa Malaysia, English and Arabic · pictogram and spoken output.", size=13, color=MUTED)
footer(s, 11)

# ---------------------------------------------------------------- 12 close
s = add_slide(INK)
rule(s, 0.9, 1.35, 1.1, GOLD, 2.5)
text(s, 0.9, 1.7, 11.5, 1.9,
     "Everything else answers.\nHede can decline,\nand shows the row it\ndecided from.",
     size=38, color=PAPER, font=SERIF, spacing=1.08)
text(s, 0.9, 5.0, 11.0, 0.9,
     "A clinical triage agent that works with no network, cites every rule, and refuses when it cannot tell.",
     size=17, color=RGBColor(0xC9, 0xD6, 0xCB))
rule(s, 0.9, 6.05, 11.5, RGBColor(0x2A, 0x4A, 0x36))
text(s, 0.9, 6.25, 11.5, 0.5,
     "Heidi Philip  ·  Sabah, Malaysia  ·  github.com/hedephilip/hede-clinical",
     size=12, color=RGBColor(0x9C, 0xB8, 0xA6))

out = r"C:\dev\hede-clinical\deck\Hede_pitch_deck.pptx"
prs.save(out)
print("saved", out, "slides:", len(prs.slides.__iter__.__self__._sldIdLst))
