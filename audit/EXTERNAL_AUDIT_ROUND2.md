# External audit, round 2 — simulated 30-reviewer panel

23 December 2026 · audited code state `e08d14b` (+ intended-use page `bedbc39`) ·
supersedes `EXTERNAL_AUDIT_30_PANEL.md` (round 1: 57 / 100) ·
**superseded by `EXTERNAL_AUDIT_ROUND3.md` (65 / 100)**. Kept unchanged as the
round-2 record. Correction: gap #9 below says `fever_days` "is asked in the fever
band"; the agent loop never selected it — it was declared in the module and
rendered in the form view. Round 3 removed the field and wired the chart gate.

Same method as round 1: thirty simulated reviewers, five per official criterion,
each reading only the repository and the live site. Scores are estimates anchored
on evidence, not measurements, and not real judges. This round re-ran every check
instead of trusting the last report; the verification log is in section 8.

## 1. What moved since round 1

| Item | Round 1 | Now (verified) |
|---|---|---|
| Pitch deck | 12 slides, stale figures (10 rules, 14 cases, 1 of 6 bands, 0 of 254) | 14 slides: cover + 12 content + closing; slide 6 reads time from `audit/benchmark.json` ("0.06 ms mean · 0.11 ms p95 · 14,800 runs"); slide 7 states "0 of 6 interviews" |
| Entry answers | 17 fields written, at least one stale figure on line 88 | 17 fields rewritten from the repo; "25 rules", "37 vignettes", "0 of 25 signed" |
| Submission appendix | absent | Agent Card (13 prompts), Business Canvas (48 answers), summary report, licence decision, clinician kit, interview kit, demo + pitch scripts, shot list, vignette protocol, intended use |
| Benchmark | latency in a scratch file | `tools/benchmark.py` → `audit/benchmark.json`; deck slide 6 formatted from that JSON |
| Numeric inputs | any integer accepted as days of fever | 0–30, whole numbers only; out-of-range answer rejected before storage; agent tests 26 → 32 |
| Vignette scoring | pass/fail only | `tools/score_vignettes.py` reports missed emergencies and over-referrals per band |
| CI | none | `.github/workflows/ci.yml`; **red on its first three runs**, green on `e08d14b` (run 51222419711) |
| Numbers drift | three places disagreed with the repo | all 0.07 ms / 26-of-26 mentions corrected in the same round; deck formatting now derived from the JSON |
| Clinician sign-off / interviews / videos / partner | 0 | **still 0** |

## 2. Re-measured evidence

| Check | Result | How |
|---|---|---|
| Rules / bands | 25 rules · 3 of 5 declared bands live · 0 of 25 signed | `rules/registry.json` |
| Vignettes | 37 (14 fever, 12 newborn, 11 adult) | `tests/cases*.json` |
| Python tests | 17 passed, 46 subtests | `pytest tests -q` |
| JS parity | 42 / 42 | `node tests/parity.js` |
| Partial-answer parity | 1,200 / 1,200 | `node tests/parity_partial.js` |
| Agent tests | 32 / 32 | `node tests/test_agent.js` |
| Fuzz invariants | 4,500 sets, 0 stricter-rule violations, 0 weaker-with-more-information | `python tools/fuzz_invariants.py` |
| Citations | 25 rules, 0 problems, 25 pages re-hashed | `python tools/verify_citations.py` |
| Site | build `50aaaf5858b4`, 11 cached assets, single file 84 KB, 0 problems | `python tools/check_site.py` |
| Timing | 0.06 ms mean, 0.11 ms p95, 1.27 ms max, 14,800 runs, 0 mismatches | `python tools/benchmark.py` |
| CI | all 12 steps green on `e08d14b` | GitHub Actions API |
| Fresh clone | tests, parity, agent, `--no-sources` citations, site check all pass | `git clone --depth 1` to a clean folder |
| Live build | worker `50aaaf5858b4`, new demo banner served | fetch of live `sw.js`, `app.js` |
| Media in repo | 0 video files; slide 4 still a dashed placeholder | `git ls-files` |

## 3. Result: 62 / 100 (range 57–67), up 5 from round 1

| Criterion | Weight | Round 1 | Round 2 | Weighted | Verdict |
|---|---|---|---|---|---|
| Real Value & Problem Validation | 20% | 5.5 | 5.8 | 11.6 | Framing and honesty are now matched by usable kits; still no health worker has been asked. |
| Technical Execution & Reliability | 20% | 7.3 | 7.8 | 15.6 | Green CI, benchmark, fuzz and range checks; every slide number regenerates. One author, one device class. |
| Business Viability & Scalability | 20% | 3.8 | 4.3 | 8.6 | Licence decision is written and coherent; no buyer, no letter, no signed partner. |
| Trust, Safety & Human Oversight | 15% | 6.8 | 7.2 | 10.8 | Sign-off protocol, intended use and wrong-answer route exist; the signature does not. |
| Innovation & Defensibility | 15% | 5.8 | 6.0 | 9.0 | The moat is stated; still not measured independently. |
| Pitch & Communication | 10% | 5.0 | 6.4 | 6.4 | Deck finally matches the site and template; slide 7 is empty and the demo box is still dashed. |
| **Total** | **100%** | **57** | **62** | **62.0** | |

## 4. The 30 reviewers, round 2

### Real Value & Problem Validation — 5.8

| # | Reviewer | Score | Reason |
|---|---|---|---|
| 1 | District medical officer, Sabah (judge) | 6.0 | "Entry answers now say plainly what this is. Still no health worker in my district has seen it." |
| 2 | IMCI implementation researcher (judge) | 6.8 | Problem statement, sourced figures and declared coverage all check out against the repo. |
| 3 | Health economist (judge) | 4.8 | Cost per task measured at USD 0.00; willingness to pay untested, buyer unnamed. |
| 4 | AI-for-health product lead (AI) | 5.5 | Deck matches repo now. Slide 7 is an empty validation slide — the largest single deduction here. |
| 5 | NGO programme manager (judge) | 5.9 | The interview guide and consent script are usable; a plan is not evidence. |

### Technical Execution & Reliability — 7.8

| # | Reviewer | Score | Reason |
|---|---|---|---|
| 6 | Reliability engineer (AI) | 8.2 | Green CI and a clean clone reproduce every number on slide 6. Rare discipline for a solo build. |
| 7 | Clinical informatics reviewer (judge) | 7.5 | Rule format still bespoke; no CQL or FHIR mapping. Scorer and range checks are real engineering. |
| 8 | LLM evaluation researcher (AI) | 8.0 | Deterministic core, three-valued logic, invariants fuzzed over 4,500 sets. Transcription remains the untested part. |
| 9 | Security and privacy reviewer (AI) | 7.6 | Zero network, zero storage, static-only cache, desktop CSP; no threat model document. |
| 10 | Offline deployment engineer (judge) | 7.7 | Offline install, 84 KB single file, tested take assembler; one device class, no low-end timing. |

### Business Viability & Scalability — 4.3

| # | Reviewer | Score | Reason |
|---|---|---|---|
| 11 | Health-tech investor (judge) | 3.8 | No letter of intent, no pilot. The licence decision is at least written and coherent. |
| 12 | Ministry procurement (judge) | 3.6 | No registered entity or product; intended use honestly says it is not a device. |
| 13 | Global health funder (judge) | 4.7 | Free distribution under source licences plus paid authoring/certification is a credible route. Permission request not sent. |
| 14 | Unit-economics analyst (AI) | 4.5 | Cost measured at zero; price still an assumption at USD 20 per seat. |
| 15 | Nonprofit scale strategist (judge) | 4.9 | Scale-by-module is honest about its own bottleneck: a clinician and a licence per module. |

### Trust, Safety & Human Oversight — 7.2

| # | Reviewer | Score | Reason |
|---|---|---|---|
| 16 | Paediatrician, IMCI trainer (judge) | 7.8 | Review pack one page per rule, sign-off JSON and a wrong-answer route written down. Only the signature is missing. |
| 17 | Clinical safety officer (judge) | 7.4 | Adverse-event route exists as an issue template; no in-product reporting, no incident log. |
| 18 | Bioethicist (judge) | 7.0 | Equity and language access still unbuilt; disclosure is exceptional. |
| 19 | Medical device regulator (AI) | 6.8 | Intended-use page is real progress; no risk file, no classification determination. |
| 20 | Patient-safety auditor (AI) | 7.0 | Decision record names what was not measured; no post-market data yet. |

### Innovation & Defensibility — 6.0

| # | Reviewer | Score | Reason |
|---|---|---|---|
| 21 | Patent and IP analyst (AI) | 5.4 | Nothing patentable; the moat is a clinician-signed module library, which does not exist yet. |
| 22 | Academic novelty reviewer (judge) | 5.8 | Benchmark and vignette protocol make a paper possible; no independent evaluation yet. |
| 23 | Competitor analyst (AI) | 6.6 | Still no product found that refuses by construction and prints the row it used. |
| 24 | Health systems engineer (judge) | 6.2 | Banded routing is how protocols work; per-band audit trail remains the differentiator. |
| 25 | Standards contributor, WHO SMART (judge) | 6.0 | Spiritually aligned with L2/L3; unmapped, so it reads as parallel work. |

### Pitch & Communication — 6.4

| # | Reviewer | Score | Reason |
|---|---|---|---|
| 26 | Demo-day judge (judge) | 6.4 | Deck finally matches the site; judge mode is a pleasure. Slide 4 is a dashed box, not a video. |
| 27 | Communication specialist (judge) | 6.6 | Correct numbers, 14 slides in template order. Two of six slots are stills, no recorded demo. |
| 28 | Grant writer (judge) | 6.2 | Slide 6 answers the required metric block; slide 7 has no quotes, no sample size. |
| 29 | Product designer (judge) | 6.9 | Shot list and assembler make the video an hour's work; the placeholder is the only hole. |
| 30 | Accessibility reviewer (AI) | 6.0 | Contrast and labels pass; low-literacy design and Bahasa Malaysia promised, unbuilt. |

## 5. Gaps, risks and weaknesses — with impact

Severity: **H** = blocks a stated submission requirement or a top-weighted
criterion; **M** = costs points but not a rule; **L** = polish.

| # | Issue | Evidence (verified) | Likely impact on the audit | Sev |
|---|---|---|---|---|
| 1 | No clinician has signed | 0 of 25 in the rule records | −5 points; caps Trust at 7.2; invited question from every clinical reviewer | H |
| 2 | Slide 7 is empty of users | 0 of 6; `interview_kit.md` only | −3 points; RV cannot pass 6.0 on framing alone | H |
| 3 | No demo video; slide 4 placeholder | 0 video files in repo | guide requires the 2-min demo embedded; shortfall is a compliance failure, worth −1.5 | H |
| 4 | Licence blocks a paid tier | 2014 all rights reserved; other two CC BY-NC-SA; no permission request sent | caps Business at 4.7; a funder reads it as unresolved legal risk | H |
| 5 | No partner, no letter | `licence_route.md` says "not yet agreed" | Business stays below 5; every Go-to-market claim is a plan only | H |
| 6 | Rules and vignettes share one author | single author; no second-author set | 37/37 proves the engine, not the medicine; ≈ −1.5 on TE and Trust | M |
| 7 | CI was red until this round | three failed runs before `e08d14b` | none now; any judge who looked yesterday saw a red badge | M |
| 8 | Coverage 3 of 5 bands | 5–15 and pregnancy refused | honest, but the all-ages promise is still a promise; −1 on Innovation | M |
| 9 | `fever_days` is collected but no rule reads it | verified: absent from all rule conditions and derived facts | small credibility nit on close reading; a dead question in the biggest band | M |
| 10 | No numeric vitals | temperature, respiratory rate, SpO₂ not accepted; the only numeric finding is days of fever, and no rule reads it | cap on realism; the tool cannot take a thermometer reading, which is the commonest device a health worker carries | M |
| 11 | No independent accuracy evidence | no patient data, no outcome data | no claim is made; still the biggest question a clinician asks | M |
| 12 | No language or literacy layer | English only, no pictograms | accessibility reviewer at 6.0; limits the intended user | M |
| 13 | No regulatory file | intended-use page only | Trust capped at 6.8 for the regulator | M |
| 14 | Submission itself not done | portal, videos, uploads | deadline 4 Jan 2027; everything above is moot if not entered | H |

Risks that are not gaps: no data leaves the device, so no privacy exposure to
report; no dependency supply chain at runtime; the two demo paths say on screen
that they are demos.

## 6. Plan, in the order a judge weights it

The three items you asked me to confirm are steps 1, 2 and 3. Step 2 is the only
one already done.

| # | Action | Why this order | Points if done | Time | Done when |
|---|---|---|---|---|---|
| 1 | **One named clinician signs the pack.** Send `clinician_kit.md`: cover note, the 26-page PDF, 90 minutes, one age band is enough to start | highest weight per unit effort; unblocks Trust, Value and Business at once | +5 | waiting time on a person | a signature and initials on ≥9 pages, rule JSON updated, slide 6 rebuilt |
| 2 | **Regenerated 14-slide deck and entry answers from the repo** — done and verified | removes the "deck contradicts repo" objection and the stale-figure deduction | already in the 62 | — | deck reads `audit/benchmark.json`; entry answers match |
| 3 | **Six to eight health-worker interviews**, method and direct quotes on slide 7. Kit has consent script, six questions, note template, synthesis table | turns slide 7 from a deduction into the strongest slide | +3.5 | 1 week of scheduling, 30 min per call | 6 notes in, ≥3 quotes cleared, ≥1 change committed |
| 4 | **Record the 2-minute demo** — shot list, script, assembler tested; then unlisted link on slide 4 | a stated submission requirement, not only a score | +1 | ~1 hour | MP4 ≤120 s, link in deck and portal |
| 5 | **Name the partner and send the licence letter** — WHO permission request; ask one Sabah district health office for a 30-minute review | converts two assumptions into either facts or explicit "not yet" | +1.5 | 2 emails | replies recorded, response logged even if a "no" |
| 6 | **Record the 6-minute pitch** from `pitch_video_script.md`; face to camera at the open, each slide change and the close | required deliverable | +0.5 | ~1 hour | unlisted link in portal |
| 7 | **Second-author blinded vignette set** — 50 cases, protocol ready, `score_vignettes.py` prints missed emergencies and over-referrals | the only way to answer "who checked your rules?" | +1 | 1–2 days of a second person's time | `tests/blinded/<author>-<date>.json` scored and published |
| 8 | **Delete or wire `fever_days`** — it is asked in the fever band and no rule reads it | ten-minute fix; closes a real "why is this here" question | +0.2 | 10 min | question removed from labels and facts, or a rule uses it |
| 9 | **Fill the portal**: 16 fields from `entry/form-answers.md`, upload deck, summary report, links; submit by hand | nothing else counts until this happens | — | 45 min | portal shows submitted |
| 10 | After submission: 5–15 band, numeric vitals with contradiction checks, Bahasa Malaysia + pictograms | worth 2–3 points but not doable safely before 4 Jan | +2 to +3 | weeks | fourth module live and signed |

Do not start step 10 before step 9. Do not add features to chase points between
step 3 and 4: the remaining deductions are all evidence-of-use deductions.

**Projected score after steps 1, 3, 4, 5, 6, 7: 73–76** (from 62). After step 2
alone it stays 62.

## 7. Exact changes required before submission

1. In the portal: replace the older 10-rule / 14-case text with `entry/form-answers.md` as rewritten; tick Development Approach = Full-Stack/Custom, Technology Stack = languages and frameworks; leave LLM and cloud infra unticked, with the one-line reason already in the answers.
2. Slide 4: delete the dashed box, insert the recorded MP4 or its unlisted link.
3. Slide 6: rebuild after the signature and interviews so "0 of 25" and "0 of 6" become real counts; `python deck/build_deck.py` re-reads `audit/benchmark.json`.
4. Slide 7: method (who, how many, how long), then three short direct quotes with role and date, then the change each one caused.
5. Sign-off: update each signed rule's `clinical_signoff` JSON field with name, role, date and whether amended; regenerate the review pack if any rule was amended.
6. Videos: unlisted, accessible until the closing date, face visible in the 6-minute pitch.
7. Keep the 0s visible until the evidence exists. A reviewer who catches an inflated number stops reading the rest.

## 8. Verification log — what was run, not read

Commands executed this round, with results:

```
pytest tests -q                  -> 17 passed, 46 subtests
node tests/parity.js             -> 42/42 passed
node tests/test_agent.js         -> 32/32 passed
node tests/parity_partial.js     -> 1200/1200 agree
python tools/verify_citations.py -> 25 rules, 0 problems, 25 pages re-hashed
python tools/check_site.py       -> build 50aaaf5858b4, 11 cached, 84 KB, 0 problems
python tools/fuzz_invariants.py  -> 0 violations, 0 weakened answers / 4,500 sets
python tools/benchmark.py        -> 0.06 ms mean, 0.11 ms p95, 14,800 runs, 0 mismatches
git clone --depth 1 -> pytest, parity, agent, verify --no-sources, check_site -> all pass
GitHub Actions run 51222419711   -> ci success, all 12 steps (earlier 3 runs failed at check_site)
```

**Verified:** every figure in section 2; the three zero states (0/25, 0/6, no
media); the dead `fever_days`; the CI failure and its cause (Windows CRLF bytes
hashed against a Linux checkout, fixed by normalising newlines before hashing).

**Assumed, not verified:**

- A1 — that a named clinician can be found and can answer before 4 January. No contact has been made.
- A2 — that reviewers reward disclosed zeros more than they punish the missing evidence. This is the panel's judgement, not a rule of the rubric.
- A3 — that the review pack takes about 90 minutes for a clinician to sign. Estimate, never timed.
- A4 — that a district health office can be reached through the state health department. Untested assumption about a route, not a fact.
- A5 — USD 20 per seat pricing, 25 % SAM share. Planning assumptions, labelled in the deck.

**Not verified by anyone:** whether the rules are clinically right. The panel read
code, not patients; no clinician has checked the transcription, which is exactly
what step 1 exists for.
