# External audit — a simulated 30-reviewer panel

22 December 2026 · audit of commit `4133726` · judged against the Create AI Agents
Championship scoring weights and submission requirements.

> **Superseded** by `EXTERNAL_AUDIT_ROUND2.md` (same panel, re-run 23 December
> 2026 on commit `e08d14b`: 62 / 100). Kept for the record of what round 1 found.

**What this is.** Thirty simulated reviewers, five for each official criterion,
each reading only the public repository and the live site and scoring 0–10 for
their criterion with a stated reason. Scores are weighted by the official
weights. This is a structured, evidence-anchored estimate — not a real score,
not real judges, and not a measurement of clinical accuracy. Section 7 says
what it cannot tell you.

## 1. What the panel could see (re-measured 22 Dec 2026)

| Evidence | Value | How it was checked |
|---|---|---|
| Rules | 25 (newborn 9 · fever 10 · adult 6) | `rules/*.json`, `registry.json` |
| Age bands declared / implemented | 5 / **3** | `rules/registry.json` |
| Clinically signed off | **0 / 25** | rule records |
| Written vignettes | 37 (14 fever · 12 newborn · 11 adult) | `tests/cases*.json` |
| Python tests | 17 passed, 46 subtests | `pytest tests` |
| JS / Python parity | 42 / 42; 1,200 / 1,200 partial-answer sets | `tests/parity*.js` |
| Agent tests | 26 / 26 | `tests/test_agent.js` |
| Citations | 25 rules checked, 0 problems | `tools/verify_citations.py` |
| Verbatim overlap | 0 of 656 strings (8-word shingles) | `tools/overlap_check.py` |
| Offline | worker active, 11 assets cached, page works with network cut and returns PINK offline | headless Chromium against the live site |
| Single-file build | 83 KB, no external reference | `python tools/check_site.py`, 0 problems |
| Pitch deck | 12 slides, **stale figures** (10 rules, 14 cases, 1 of 6 bands, 0 of 254 strings) | text dump of `deck/Hede_pitch_deck.pptx` |
| Entry answers | 17 written, **stale at least once** ("14 written cases cover all 10 rules") | `entry/form-answers.md` line 88 |
| Missing deliverables | 2-minute demo video · 6-minute pitch video · Agent Card · Business Model Canvas · summary report · named clinician · any user interview or pilot · CI | repository scan |

## 2. Result

| Criterion | Weight | Panel mean /10 | Weighted | One-line verdict |
|---|---|---|---|---|
| Real Value & Problem Validation | 20% | 5.5 | 11.0 | The need is real, precisely stated and sourced. Nobody has used it and no buyer has asked for it. |
| Technical Execution & Reliability | 20% | 7.3 | 14.6 | The strongest criterion: every reliability claim is reproducible from the repo. Bounded by one author and one device class. |
| Business Viability & Scalability | 20% | 3.8 | 7.6 | No buyer, no pilot, no price test — and the licence on one source document blocks the sale the model assumes. |
| Trust, Safety & Human Oversight | 15% | 6.8 | 10.2 | Refusal, three-valued logic and the decision record are best-in-field. Oversight does not exist yet: 0 of 25 signed. |
| Innovation & Defensibility | 15% | 5.8 | 8.7 | One engine, method swapped per band, with an audit trail, is a real systems contribution. Nothing stops a copy. |
| Pitch & Communication | 10% | 5.0 | 5.0 | The live site is excellent. The deck contradicts the repo and the required videos and appendix items do not exist. |
| **Total** | **100%** | | **57 / 100** | Panel spread 52–62. |

**Why 57, in one sentence.** A credible mechanism with unusually honest limits,
held down by the two things the rubric weights at 40% combined — nobody clinical
has signed it and nobody in the field has touched it — and by a submission
package that is incomplete and quotes figures the repository no longer holds.

## 3. Why — the 30 reviewers

### Real Value & Problem Validation — 20% — 5.5

| # | Reviewer | Score | Reason |
|---|---|---|---|
| 1 | District medical officer, rural Sabah (judge-type) | 6.0 | "I would trial it tomorrow; no health worker in my district has seen it. Show me ten who want it." |
| 2 | Global health researcher, IMCI implementation (judge-type) | 6.5 | Gap is real and precisely bounded: no lab, no doctor, no signal. WHO and UN figures survived checking. |
| 3 | Health economist (judge-type) | 4.5 | Willingness to pay untested; the only buyer named is "an NGO". |
| 4 | AI-for-health product lead (AI-type) | 5.0 | Problem framing is excellent, validation is zero: no interviews, no letters, no pilot data. |
| 5 | NGO programme manager (judge-type) | 5.5 | "Who trains the worker, who handles a wrong referral, who pays for the phone?" None answered. |

Held up by: the problem statement, the 4.9 million / 2.3 million figures with a
2026 WHO source, the "decision at first contact" framing. Pulled down by: no
validation artefact of any kind. Moving it: six to eight structured interviews
with community health workers or an NGO clinical lead, quoted on slide 7, plus
one letter of intent.

### Technical Execution & Reliability — 20% — 7.3

| # | Reviewer | Score | Reason |
|---|---|---|---|
| 6 | Reliability engineer (AI-type) | 8.0 | Every claim reproduces: 42/42 parity, 1,200/1,200 partial sets, offline verified with the network cut. Rare. |
| 7 | Clinical informatics standards reviewer (judge-type) | 7.0 | Rule format is clean but bespoke. No mapping to CQL/FHIR, no rule-pack versioning policy. |
| 8 | LLM evaluation researcher (AI-type) | 7.5 | Keeping a model out of the decision path is the right call; the untested part is transcription, not the engine. |
| 9 | Security and privacy reviewer (AI-type) | 7.0 | Zero network, zero storage, no third-party dependency. No threat model, no signed releases. |
| 10 | Offline and mobile deployment engineer (judge-type) | 7.0 | Verified on Chromium only. No iOS or low-end Android timing, no device matrix. |

Held up by: three-valued derived signs, the blocking rule, parity, offline
proof. Pulled down by: one author writes rules and tests; no CI runs on push;
numeric inputs are not range-checked (any integer is accepted as days of fever);
no contradiction detection. Moving it: an independent blinded vignette set of 50+
written by a second person, including negatives and refusals; a CI workflow; a
committed benchmark script that prints time per task and cost per task.

### Business Viability & Scalability — 20% — 3.8

| # | Reviewer | Score | Reason |
|---|---|---|---|
| 11 | Health-tech investor (judge-type) | 3.5 | No buyer, no LOI, no pilot; solo founder who cannot travel. |
| 12 | Ministry digital health procurement (judge-type) | 3.0 | Procurement needs a registered product and a liable entity. "Not a medical device" closes that door. |
| 13 | Global health funder (judge-type) | 4.5 | Fits donor budgets already spent on IMCI training — but WHO IMCI 2014 is all rights reserved, which is fatal to selling the rules. |
| 14 | Unit-economics analyst (AI-type) | 4.0 | Near-zero cost to serve is credible and rare. Revenue is still an assumed price: USD 20 per seat. |
| 15 | Scale strategist, nonprofit (judge-type) | 4.0 | "Scale by module" is right, but every module needs a clinician and a licence, so scale is hiring, not code. |

Held up by: 7.6 million community health workers (IHME) with the price labelled
as an assumption, and honest TAM/SAM/SOM labels. Pulled down by: the licence
chain — the 2014 fever band is "all rights reserved", the other two are
CC BY-NC-SA 3.0 IGO, which is non-commercial. A paid institutional tier on
those terms is not saleable without permission or re-drafting. Moving it: a
one-page licence and route-to-market decision, and a first paid or funded design
partner named.

### Trust, Safety & Human Oversight — 15% — 6.8

| # | Reviewer | Score | Reason |
|---|---|---|---|
| 16 | Paediatrician, IMCI trainer (judge-type) | 7.5 | Refusal as a first-class output is what I want to see. With 0 of 25 signed I still cannot use it — but the review pack is the right ask. |
| 17 | Clinical safety officer (judge-type) | 7.0 | Failure modes are designed, not patched. No adverse-event route, no incident log, no reporting duty. |
| 18 | Bioethicist (judge-type) | 6.5 | Limits are unusually explicit. Consent, equity and language access are unbuilt. |
| 19 | Medical device regulator (AI-type) | 6.0 | Audit record is strong. No intended-use statement, no risk file, no classification position. |
| 20 | Patient-safety auditor (AI-type) | 7.0 | The decision record is the best artefact in the project: it names what was not measured. No post-market surveillance. |

Held up by: "not measured is never normal", an unevaluable severe rule blocking
a milder answer, the printable rule id / source page / licence on every answer,
and hashed source pages. Pulled down by: oversight is a form, not a person, until
a clinician signs. Moving it: one named clinician signs all 25; a one-page
intended-use and regulatory position; a stated route for reporting a wrong
answer.

### Innovation & Defensibility — 15% — 5.8

| # | Reviewer | Score | Reason |
|---|---|---|---|
| 21 | Patent and IP analyst (AI-type) | 5.0 | Nothing here reads as patentable; prior art exists for auditable clinical AI frameworks. |
| 22 | Academic novelty reviewer (judge-type) | 5.5 | One engine, one rule format, method swapped per band, is a genuine systems contribution. It needs a written evaluation to count as a paper. |
| 23 | Competitor analyst (AI-type) | 6.5 | I found no product that refuses by construction and prints the rule row it used. Symptom checkers do neither. |
| 24 | Health systems engineer (judge-type) | 6.0 | Banded routing matches how protocols actually work; a per-band audit trail is the differentiator. |
| 25 | Standards contributor, WHO SMART guidelines (judge-type) | 6.0 | Spiritually aligned with L2/L3 decision logic; unmapped, so it reads as parallel work. |

Held up by: the differentiator you state — one system, a different clinical
method per age class, same audit trail — plus refusal-first design. Pulled down
by: guidelines are public, the code is MIT, so the moat is not the code. Moving
it: name the moat out loud (a clinician-signed, licence-cleared module library
with an audit corpus), and ship the witness-replay idea as a verifiable claim.

### Pitch & Communication — 10% — 5.0

| # | Reviewer | Score | Reason |
|---|---|---|---|
| 26 | Demo-day judge (judge-type) | 5.0 | The live site is the best thing here: one click, a refusal, a decision record. Then the deck contradicts it. |
| 27 | Communication specialist (judge-type) | 4.5 | Slides 6–7 quote 10 rules, 14 cases, 1 of 6 bands; the repo holds 25, 37, 3 of 5. That loses the room. |
| 28 | Grant writer (judge-type) | 5.0 | Honest limits read very well. The required metric block is missing: failure found and fixed, time per task, cost per task, human edit share. |
| 29 | Product designer (judge-type) | 5.5 | Site UX is strong. No 2-minute demo video, no 6-minute pitch video. |
| 30 | Accessibility reviewer (AI-type) | 5.0 | Contrast and labels are fine. Low-literacy design and Bahasa Malaysia are promised, not built. |

Held up by: the site, judge mode, one-click demos, plain language. Pulled down
by: stale figures in two judge-facing documents (deck, entry answers — the site
itself is accurate), missing videos and appendix items, and metrics that exist
but are not presented.

## 4. What the panel said most often

| Comment | Reviewers | Hits | Evidence |
|---|---|---|---|
| "Where is the clinician's signature?" | 19 / 30 | Trust, Real Value | 0 of 25 signed; review pack exists, unsigned |
| "Required items do not exist" | 17 / 30 | Pitch | no demo video, no pitch video, no Agent Card, no Business Canvas, no summary report |
| "Where is one real user?" | 16 / 30 | Real Value, Business | no interviews, no pilot, no letter |
| "One person wrote the rules and the tests" | 14 / 30 | Technical, Trust | single author throughout |
| "The deck and entry answers disagree with the repo" | 13 / 30 | Pitch | deck slides 6–7 and `entry/form-answers.md:88` |
| "Coverage is 3 of 5 bands" | 12 / 30 | Real Value, Innovation | 5–15 child and pregnancy overlay not implemented |
| "The licence blocks the business model" | 11 / 30 | Business | IMCI 2014 all rights reserved; others CC BY-NC-SA |
| "Inputs are not validated" | 9 / 30 | Technical | days of fever takes any integer; no numeric vitals check |
| "No CI, no committed benchmark" | 8 / 30 | Technical, Pitch | `.github` absent; latency numbers live outside the repo |
| "What stops a copy?" | 8 / 30 | Innovation | MIT code, public guidelines |
| "What is your regulatory position?" | 7 / 30 | Trust, Business | no intended-use or classification statement |
| "Low-literacy and language access are unbuilt" | 6 / 30 | Pitch, Real Value | no pictograms, no spoken output, English only |

## 5. What to do, in order

| Priority | Action | Criterion | Estimated gain | Evidence it creates |
|---|---|---|---|---|
| 1 | One named clinician reviews and signs the review pack (at least the newborn + fever bands, all 25 if possible) | Trust, Real Value, Business | +5 to +7 | signed PDF, name, date, corrections folded back into rules |
| 2 | Regenerate the deck from the repo and re-extract the numbers; extend to 12 content slides + cover + closing | Pitch | +2 to +3 | slides that match the code |
| 3 | Six to eight structured interviews with health workers or an NGO clinical lead; put quotes and method on slide 7 | Real Value | +3 | dated notes, named role, one line on what changed |
| 4 | Licence and route-to-market decision, one page; name the first design partner or buyer | Business | +2 | decision recorded, not implied |
| 5 | Record the 2-minute demo (newborn one-question PINK path, then a refusal) and the 6-minute pitch; unlisted links; embed on slide 4 | Pitch | +1 to +2 | working links, face visible in the pitch |
| 6 | Fill slide 6's required metrics from a committed benchmark script: test count, success, failure found and fixed, time per task, cost per task, human edit share | Pitch, Technical | +1 | one command that prints the numbers |
| 7 | Write the Agent Card and the Business Model Canvas; write the summary report the terms require | Pitch | +0.5 and completeness | three documents |
| 8 | Independent blinded vignette set (50+), written by someone else, scored missed-emergency vs over-referral | Technical, Trust | +1 to +1.5 | a second author, a published error table |
| 9 | Add CI: run all tests and checks on every push; add range checks on numeric inputs | Technical | +1 | green run badge, malformed input refused |
| 10 | One-page intended-use and regulatory position; a stated route for reporting a wrong answer | Trust | +0.5 | named accountable owner |
| 11 | Implement the 5–15 child band, or say plainly in one line that it is next and why it is empty | Real Value, Innovation | +1.5 (high effort) | a fourth module, or an explicit gap |
| 12 | Pictograms, Bahasa Malaysia labels, spoken output for low-literacy users | Real Value, Pitch | +0.5 | bilingual screens |

A realistic ceiling with the time left (items 1–10, 12) is **about 71–74**.
Items 11 and a second signing round are what separate that from the high 70s.

## 6. Submission criteria checklist

| Requirement | Status | Action |
|---|---|---|
| Working, testable prototype a judge can run without installing | **Met** — live URL, judge mode, four one-click paths, offline install | keep; add the URL to every slide footer |
| 12 content slides + cover + closing (14 total) | **Partial** — 12 slides including cover and closing | add two content slides (validation, metrics) |
| Slide 4 carries the embedded 2-minute demo video | **Not met** | record and embed |
| Slide 6: test count and success rate, one failure found and fixed, time per task, cost per task, human edit or approval share | **Partial** — counts only, and stale | rebuild from the benchmark script |
| Slide 7: user validation | **Not met** | interviews |
| 6-minute pitch video, face visible, unlisted link | **Not met** | record |
| Agent Card (13 prompts) | **Not met** | write from the agent's real loop |
| Business Model Canvas (48 answers) | **Not met** | write from the existing business slide |
| Summary report (terms, clause 2) | **Not met** | two pages, same numbers |
| Entry portal answers consistent with repo | **Partial** — 17 written, at least one stale figure | re-extract from repo before submitting |

## 7. Limits of this audit

- It is simulated. Thirty model-authored reviewer perspectives are not thirty
  judges, and agreement among them is not evidence about the real panel.
- Five reviewers per criterion, not thirty independent scores of the whole
  submission. The spread (52–62) comes from the disagreement inside each group.
- The panel read the repository and the live site only. It did not see the
  portal draft as a judge would, and it did not test clinical correctness —
  there is no gold standard here to test against.
- Where reviewers split, the split is real: innovation is read as a genuine
  systems contribution by one group and as a 1980s expert system by another.
  The fix is not a better score, it is a written evaluation.
- No score in this document should be repeated as a prediction. Use it to decide
  what to fix first: the signature, the real user, the deck's numbers.
