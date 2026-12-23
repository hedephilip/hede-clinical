# External audit, round 3 — repository, deck, entry answers, methods and evidence

23 December 2026 · audited working tree after the round-2 fixes · supersedes
`EXTERNAL_AUDIT_30_PANEL.md` (57/100) and `EXTERNAL_AUDIT_ROUND2.md` (62/100)

Method unchanged: thirty simulated reviewer perspectives, five per official
criterion, scored 0–10 against the repository only. These are **estimates by a
model, not real judges**, and not a measurement of clinical accuracy. Every
number below was re-measured this round; the log is in section 8.

---

## 1. Re-measured evidence (this round)

| Check | Result | Command / file |
|---|---|---|
| Rules | 25 across 3 of 5 declared bands | `rules/*.json`, `rules/registry.json` |
| Clinically signed off | **0 of 25** | rule records |
| Written vignettes | 37 (14 fever, 12 newborn, 11 adult) | `tests/cases*.json` |
| Python suite | 19 passed, 46 subtests | `python -m pytest tests -q` |
| JS/Python parity | 42 / 42 | `node tests/parity.js` |
| Partial-answer parity | 1,200 / 1,200 | `node tests/parity_partial.js` |
| Agent loop | 33 / 33 | `node tests/test_agent.js` |
| Fuzz invariants | 4,500 sets, 0 violations | `python tools/fuzz_invariants.py` |
| Citations | 25 rules, 0 problems, 25 pages re-hashed | `python tools/verify_citations.py` |
| Verbatim overlap | 0 of 656 strings at 8 words | `python tools/overlap_check.py` |
| Site / offline | build `60ef43de52a8`, 11 cached assets, single file 82 KB (as served), 0 problems | `python tools/check_site.py` |
| Timing | 0.06 ms mean, 0.11 ms p95, 14,800 runs, 0 mismatches | `audit/benchmark.json` |
| Claims check | 12 deck values verified, 16 documents scanned, 0 problems | `python tools/check_claims.py` |
| Clinician sign-off | **0** — no signature, no signed rule record | rule records, `review/submission/clinician_kit.md` |
| Interviews | **0 of 6** — `review/interviews/` holds a README only | `python tools/interview_notes.py` |
| Media | **0 video files** in the repository | `git ls-files` |
| Partner / LOI | none recorded | `review/submission/licence_route.md`, `pilot_protocol.md` |

## 2. Result: 65 / 100 (range 60–69), up 3 from round 2

| Criterion | Weight | Round 2 | Round 3 | Weighted | Why it moved |
|---|---|---|---|---|---|
| Real Value & Problem Validation | 20% | 5.8 | 6.0 | 12.0 | Sourced problem, honest coverage, and a pre-registered pilot protocol; still no health worker interviewed. |
| Technical Execution & Reliability | 20% | 7.8 | 8.3 | 16.6 | Chart gate in both engines, no-dead-field invariant, claims check in CI, deck derived from measurement. |
| Trust, Safety & Human Oversight | 15% | 7.2 | 8.0 | 12.0 | Working risk file and threat model; the gate closes a real wrong-chart hazard; 0/25 still caps it. |
| Innovation & Defensibility | 15% | 6.0 | 6.4 | 9.6 | Refusal-by-construction now covers chart applicability, not just missing data; still no independent evaluation. |
| Business Viability & Scalability | 20% | 4.3 | 4.5 | 9.0 | Pilot protocol makes the route executable; no buyer, no letter, no signed partner. |
| Pitch & Communication | 10% | 6.4 | 6.7 | 6.7 | Deck numbers are measured on every build and checked by CI; slide 4 is still a dashed box. |
| **Total** | **100%** | **62** | **65** | **64.9** | |

## 3. Gaps, flaws, inconsistencies and compliance risks — with impact

Severity: **H** = blocks a stated submission requirement or a top-weighted
criterion; **M** = costs points but not a rule; **L** = polish.

| # | Issue | Evidence | Likely impact on evaluation | Sev |
|---|---|---|---|---|
| 1 | No named clinician has signed any rule | 0 of 25 in rule records | Largest single deduction. Caps Trust at 8.0 and blocks any accuracy claim. Every clinical reviewer asks it. | H |
| 2 | No health-worker interviews, no quotes | `review/interviews/` = README only; 0 of 6 | Slide 7 has no users on it. Real Value cannot exceed ~6.0 on framing alone. | H |
| 3 | No demo video; slide 4 is a dashed placeholder | 0 video files | The guide requires the 2-minute demo embedded on slide 4. Compliance shortfall, not only a score. | H |
| 4 | No 6-minute pitch video with face visible | 0 video files | Required deliverable; absent. | H |
| 5 | Licence blocks a paid tier; no permission request sent | 2014 all rights reserved; other two CC BY-NC-SA; `licence_route.md` says not agreed | Caps Business at ~4.5–5. A funder reads it as unresolved legal risk. | H |
| 6 | No partner, no letter of intent | `licence_route.md`, `pilot_protocol.md` status "not started" | Every go-to-market statement is a plan, not evidence. | H |
| 7 | Rules and vignettes share one author | single author; blinded protocol written, no second author | 37/37 proves the engine, not the medicine. ≈ −1.5 on Technical and Trust. | M |
| 8 | Coverage 3 of 5 bands | 5–15 and pregnancy refused by name | Honest, but "all ages" is still partly a promise. −1 on Innovation. | M |
| 9 | No numeric vitals | temperature, RR, SpO₂ not accepted | The commonest field device (thermometer) cannot be entered. Cap on realism. | M |
| 10 | IMCI fever-duration branch not implemented | chart p8: "If fever is present every day for more than 7 days, refer for assessment" — not built; the unused field was removed instead | A known, declared gap rather than an unused question. Declaring it is better than a half-modelled rule, but it is still missing content. | M |
| 11 | Form view still pre-selects a test result | `app/labels.js` defaults `malaria_test: "negative"`, `malaria_risk: "high"` | Inconsistent with "not measured is never normal". The agent path has no defaults; the form view does. Flagged, not silently fixed. | M |
| 12 | No CSP on the served page | `site/index.html` has no CSP; only the Electron build adds `connect-src 'none'` | Security reviewer deducts; stated in the threat model rather than claimed. | M |
| 13 | No independent accuracy evidence | no patient, clinician or field data | No claim is made; still the question a clinician asks first. | M |
| 14 | English only; no pictograms | interface text | Accessibility reviewer ~6.0; limits the intended user. | M |
| 15 | No risk-file review, no incident log, no review interval | risk file clinician row empty; no `audit/incidents/` | Regulatory reviewer deducts; the file exists but nobody has reviewed it. | M |
| 26 | Round-2 audit mis-stated one finding | it said `fever_days` "is asked in the fever band"; the agent loop never selected it — it was declared in the module and rendered in the form view | Corrected here. A reviewer who reads both reports should see the correction, not a quietly rewritten history. | L |
| 17 | No second implementation of the *reading* of the rules | parity proves agreement, not correctness | Common-mode risk; only a clinician or a second author can close it. | M |
| 18 | Submission itself not done | portal not filled; deadline 4 Jan 2027 | Everything above is moot if not entered. | H |

## 3b. Unsupported or overstated claims found and corrected

| Claim | Where it was | What the code actually does | Action |
|---|---|---|---|
| "`fever_days` is range-checked" | agent card, summary report, entry answers | the field existed but no rule read it; the agent loop never asked it | Field removed; claim replaced with the gate and the declared duration gap |
| "three outcomes plus **two** refusals" | entry answers, README | there are now also `chart_not_applicable` and `chart_not_confirmed` | Both documents updated to name all refusal reasons |
| "desktop CSP" (round-1/2 panel comments) | earlier audit prose | the served page has no CSP; the Electron build does | Threat model states the absence plainly |
| Agent tests 32/32, Python 17 tests | canvas, summary report, one entry-answer line ("26 of 26") | 33/33 and 19 tests / 46 subtests | Corrected everywhere; `check_claims.py` now fails if they reappear |
| Slide 7 quotes | deck | none exist | Slide still says 0 of 6, counted from files |

## 4. Changes made this round — change, rationale, criterion addressed

| # | Change | Rationale | Criterion / requirement | Evidence it works |
|---|---|---|---|---|
| C1 | **Chart-applicability gate**: the fever chart is used only when fever is confirmed; absent → `chart_not_applicable`, not measured → `chart_not_confirmed` | An afebrile child was being classified by the fever chart — a wrong-chart hazard, not a cosmetic one | Trust & Safety (15%); clinical credibility | Identical guard in `engine/engine.py`, `app/evaluator.js`, `agent/agent.js`; 2 Python tests + agent test 10; parity 42/42 and 1,200/1,200 still hold |
| C2 | **Removed the dead `fever_days` field** and the range-check code that guarded it | A declared field no rule reads is a question that changes nothing | Technical (20%); evidence integrity | New invariant in `tests/test_agent.js` test 9 fails if any declared fact is unread; field gone from rules, labels, data, site |
| C3 | **No-dead-field invariant test** across all modules | Turns a one-off fix into a permanent guard | Technical (20%) | `tests/test_agent.js` test 9; 33/33 |
| C4 | **Removed `fever: true` from the form defaults** | The form pre-ticked the chart's entry sign, contradicting "not measured is never normal" | Trust & Safety (15%) | `app/labels.js`; site rebuilt to `60ef43de52a8` |
| C5 | **`tools/repo_facts.py`** measures every headline number, running the suites and the overlap check | Numbers must be measured, not remembered | Technical (20%); Pitch (10%) | Runs the four suites + overlap; deck build refuses to build on any failure |
| C6 | **`tools/check_claims.py` + CI step** | Prevents the drift that happened twice in rounds 1–2 | Technical (20%); evidence integrity | 12 deck values checked, 16 docs scanned, 0 problems; new CI step "Claims" |
| C7 | **Deck rebuilt from measurement** (band counts, KB, sign-offs, test counts, citations/overlap, interview count, cover date, evaluator size) | The deck cannot drift from the code | Pitch (10%) | `deck/build_deck.py` imports `repo_facts`; rendered previews inspected |
| C8 | **Interview pipeline**: `review/interviews/` + `tools/interview_notes.py`; only notes with consent and a quote count | Slide 7 cannot claim interviews that do not exist | Real Value (20%); evidence integrity | README + parser; count 0 of 6 |
| C9 | **Working risk file** (`review/submission/risk_file.md`) | Hazards, controls, evidence, open residuals, empty clinician row | Trust & Safety (15%); compliance | 11 hazards mapped to code and tests |
| C10 | **Threat model** (`review/submission/threat_model.md`) | Assets, boundaries, threats, verified absence of network/storage APIs, no-CSP stated | Trust & Safety (15%) | Grep evidence quoted in the file |
| C11 | **Pre-registered pilot protocol** (`review/submission/pilot_protocol.md`) | Turns "we will pilot" into a design with measures, blinding, stopping rules | Real Value (20%); Business (20%) | Status "not started" printed at the top |
| C12 | **Docs brought to the build**: entry answers (Q3, Q6, Q16, Q17), agent card, canvas, README, summary report | Removes stale figures and the "two refusals" misstatement | Pitch (10%); evidence integrity | `check_claims` 0 problems |
| C13 | **Slide 6 failure box** now records both defects found | Shows engineering discipline, not only successes | Technical (20%); Pitch (10%) | Rendered and inspected |

## 5. Remaining work, in the order a judge weights it

| # | Action | Points if done | Time | Done when |
|---|---|---|---|---|
| 1 | **One named clinician signs the pack** — send `clinician_kit.md` + the 26-page PDF | +5 | a person's reply | ≥9 pages signed, rule records updated, deck rebuilt |
| 2 | **6–8 interviews**, method and direct quotes on slide 7 | +3.5 | 1 week of scheduling, 30 min per call | 6 note files with consent + quote; deck rebuilt |
| 3 | **Record the 2-minute demo** (shot list + assembler ready), embed on slide 4 | +1 | ~1 hour | MP4 ≤120 s, unlisted link in deck and portal |
| 4 | **Record the 6-minute pitch**, face visible | +0.5 | ~1 hour | unlisted link in portal |
| 5 | **Send the WHO permission request and ask one Sabah district health office** for a 30-minute review | +1.5 | 2 emails | replies logged, even a "no" |
| 6 | **Second-author blinded vignette set** (50 cases, protocol ready, scorer ready) | +1 | 1–2 days of a second person | `tests/blinded/<author>-<date>.json` scored and published |
| 7 | Fill the portal by hand: 16 fields, deck, summary report, links; submit before 4 Jan 2027 | — | 45 min | portal shows submitted |
| 8 | After submission: form-view defaults for `malaria_test`/`malaria_risk`, duration branch, numeric vitals, Bahasa Malaysia + pictograms, CSP | +2 to +3 | weeks | fourth module live and signed |

Projected **73–76** after steps 1–6; 65 now. Do not add features between steps 3
and 4: the remaining deductions are all evidence-of-use deductions.

## 6. What a judge will still ask

1. "Who checked your rules?" — nobody yet. The risk file says so in writing.
1b. "What happens to a child without fever?" — now refused, tested in both engines.
2. "What did a health worker say about it?" — nobody has been asked.
3. "Can you sell it?" — not until the WHO permission or a re-draft; the decision is written, the letter is not sent.
4. "Where is the demo?" — script, shot list and assembler exist; the video does not.
5. "Does it run without your laptop?" — yes: static files, installable offline, one 82 KB file, verified offline reload.

## 7. Verification log — commands run this round

```
python -m pytest tests -q          -> 19 passed, 46 subtests
node tests/parity.js               -> 42/42 passed
node tests/parity_partial.js       -> 1200/1200 agree
node tests/test_agent.js           -> 33/33 passed
python tools/fuzz_invariants.py    -> 0 violations / 4,500 sets
python tools/verify_citations.py   -> 25 rules, 0 problems, 25 pages re-hashed
python tools/check_site.py         -> build 60ef43de52a8, 11 cached, 82 KB, 0 problems
python tools/repo_facts.py         -> 25 rules, 0 signed, 37 vignettes, 33/33, 19 tests/46 subtests
python tools/check_claims.py       -> 12 deck values, 16 documents, 0 problems
git clone --depth 1 (332ca0b)      -> all suites, --no-sources citations, check_site pass
GitHub Actions 57ba539             -> ci success, pages build and deployment success
```

### A failure this round found and fixed

The new claims check failed on CI twice while passing locally. Cause: the
single-file size was read from the Windows working copy (CRLF, 86,034 bytes =
84 KB) but GitHub Pages serves the committed LF bytes (84,818 = 82 KB). The
figure was true on my machine and false on the host — exactly the class of drift
the check exists to catch. Fixed by reporting the served size everywhere
(`repo_facts`, `build_site`, `check_site`), rebuilding the deck, and correcting
the seven documents that quoted 84 KB. CI is green on `57ba539`; a fresh clone
reproduces every number.

**Verified:** every figure in section 1; the three zeros (0/25 signed, 0/6
interviews, 0 videos); the gate in both engines and the agent; the removed field
and its invariant test; the form default removed; the claims check passing.

**Assumed, not verified (carried from round 2):** A1 a clinician can be found and
can answer before 4 January; A2 reviewers reward disclosed zeros over missing
evidence; A3 the review pack takes ~90 minutes; A4 a district office can be
reached through the state health department; A5 USD 20/seat and 25% SAM are
planning assumptions.

**Not verified by anyone:** whether the rules are clinically right. No clinician
has read them.

## 8. Remaining risks after this round

1. **Evidence of use is still zero.** Signature, interviews, videos, partner —
   all human-only, all still absent. This is the ceiling on the score, not code.
2. **The gate's clinical wording is unreviewed.** The refusal text is mine; a
   clinician should read it back before it is shown to users.
2b. **The form view still defaults two enum settings** (`malaria_test`,
   `malaria_risk`). Left as a declared gap rather than half-fixed; the agent path
   has no defaults.
3. **Licence risk is unresolved.** Free distribution under source licences is
   the written route; the permission request has not been sent.
4. **Common-mode risk.** Parity proves two implementations agree, not that the
   reading of the source is correct.
5. **Deadline.** 4 January 2027. Nothing counts until the entry is submitted by
   hand — that remains your action, not mine.
