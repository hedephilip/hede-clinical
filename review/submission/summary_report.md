# Hede — summary report

Create AI Agents Championship · 23 December 2026
Live: <https://hedephilip.github.io/hede-clinical/>

## What it is

Hede is an offline, deterministic clinical triage agent for frontline health
workers. One system runs a different clinical method per age band, behind one
engine and one audit trail. It reads an age, asks the findings that band needs,
and returns that band's classification and actions with the rule id, source page
and licence — or refuses, and says why.

Three bands are live with 26 rules: birth to 2 months (WHO IMCI sick young
infant, 2019, 9 rules), 2 months to under 5 years (WHO IMCI Chart Booklet,
2014, 11 rules), 16 years and over (WHO-ICRC Basic Emergency Care, 2018, 6
rules). The child 5–15 band and the pregnancy overlay are declared and refused
by name, never approximated with another band's rules.

## What is measured

| Claim | Value | Command |
|---|---|---|
| Rules | 25 across 3 bands | `rules/registry.json` |
| Clinically signed off | **0 / 25** | rule records |
| Written vignettes | 37, all pass | `pytest tests`, `node tests/parity.js` |
| Browser / Python parity | 42 / 42; 1,200 / 1,200 partial sets | `node tests/parity_partial.js` |
| Agent tests | 33 / 33 | `node tests/test_agent.js` |
| Fuzz invariants | 4,500 partial sets, 0 violations | `python tools/fuzz_invariants.py` |
| Citations | 25 / 25 verified, 0 problems | `python tools/verify_citations.py` |
| Verbatim overlap | 0 of 672 strings at 8 words | `python tools/overlap_check.py` |
| Time per task | 0.13 ms mean, 0.29 ms p95, 16,000 runs (23 Dec run) | `python tools/benchmark.py` |
| Cost per task | USD 0.00 marginal | `audit/benchmark.json` |
| Human approval | 100% advisory, 0% auto-executed | `audit/benchmark.json` |
| Offline | installable; verified with the network cut | headless run recorded in README |

## Safety design

- A missing finding is never read as a normal one; the rule that needs it is unevaluable.
- A derived sign is three-valued and resolves only when the answers settle it.
- An unevaluable rule more severe than the fired rule turns the answer into "cannot tell".
- An age outside a built band is refused, not answered.
- A chart is applied only when its entry sign is confirmed: the fever chart refuses a child without fever, or with fever not measured, rather than classifying with a chart that does not apply.
- Every answer prints rule id, page, edition, licence and sign-off status.

## What is not true yet

- No clinician has signed a rule (0 of 25). The 26-page review pack is ready.
- No health worker has been interviewed; the guide and consent script are ready (0 of 6).
- No patient or field test; no accuracy claim is made.
- Rules and vignettes were written by one person; a blinded vignette protocol is written, a second author is not yet recruited.
- Only three of five bands; numeric vitals are not accepted; English only.
- The IMCI fever-duration branch (fever every day for more than 7 days: refer for assessment) is implemented as IMCI-FV-011. An unmeasured duration blocks a green fever answer rather than being read as short.

## One failure found and fixed

An untreated "speech normal" control read as abnormal by default and returned
PINK. The control was renamed `speech_abnormal`, the condition inverted, and two
cases added. Earlier: 51 verbatim overlaps removed, a nested-loop guard
rewritten, and the Python engine corrected to agree with the browser on a
three-valued dehydration sign.

## Business in one paragraph

Institutional licence per seat, priced by country income band; services for
rule-pack authoring and certification; no per-query charge, no data
monetisation. TAM 7.6 million community health workers (IHME, 2023) at an
assumed USD 20 per seat — about USD 152 million a year. First market: one Sabah
district programme plus one NGO pilot. Open constraint: the 2014 source is all
rights reserved and the other two are CC BY-NC-SA; the licence decision is in
`review/submission/licence_route.md`.

## What is in the submission

- Working prototype: live URL above, no install; judge mode runs four paths.
- Pitch deck: `deck/Hede_pitch_deck.pptx`, cover + 12 slides + closing.
- Demo video script (2:00): `review/submission/demo_video_script.md`.
- Pitch video script (6:00): `review/submission/pitch_video_script.md`.
- Agent Card: `review/submission/agent_card.md`.
- Business Canvas: `review/submission/business_canvas.md`.
- External audit of the project: `audit/EXTERNAL_AUDIT_ROUND3.md` (65/100 simulated; earlier rounds kept as records: `EXTERNAL_AUDIT_ROUND2.md` 62/100, `EXTERNAL_AUDIT_30_PANEL.md` 57/100).
- Intended use and regulatory position: `review/submission/intended_use.md`.
- Clinician review pack: `review/Hede_clinical_review_pack.pdf`.
- Risk file and threat model: `review/submission/risk_file.md`, `review/submission/threat_model.md`.
- Pilot protocol (pre-registered draft, not started): `review/submission/pilot_protocol.md`.
- Claims check that fails when the deck disagrees with the code: `python tools/check_claims.py`.
