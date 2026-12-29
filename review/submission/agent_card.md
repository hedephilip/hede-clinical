# Hede — AI Agent Card

13 prompts from the championship template. Answers describe the build at commit
`9c7abd1`, 22 December 2026. Every number is re-measurable from the repository.

## 1. Defined task

Complete one triage decision for one patient at first contact: read the age,
route to that age band's clinical method, ask only the findings the band needs,
and return the band's own classification and actions with the rule id, source
page and licence — or refuse, saying why. It does not diagnose, prescribe or
dose.

## 2. Trigger

A health worker opens the page (or installs it once, then opens it offline),
enters an age in days, weeks, months or years, and answers the first question.
Deep links can start a run directly: `#age=5days`, `#demo=newborn-pink`.

## 3. Workflow

1. Parse the age and route to one of three implemented bands (birth–2 months, 2–59 months, 16 years and over). An age in the 5–15 band or a pregnancy overlay is refused by name.
2. Choose the next question by severity-weighted unlock score: the finding that would settle the most severe rule first. Stop as soon as the most severe reachable rule is settled.
3. Evaluate the rule pack: every rule declares the facts it needs. A missing fact makes the rule unevaluable, never false.
4. Apply the guard: an unevaluable rule more severe than the fired rule turns the answer into "cannot tell".
5. Print the decision, actions, rule ids, source page, licence and sign-off status, plus a copyable decision record and the tool trace.

## 4. Tools and integrations

- Three tools, all local: `route_band` (age in, band out), `evaluate_rules` (rule pack plus answers), `cite` (rule id to page, edition, licence).
- No language model, no API, no database, no analytics. The decision path is `app/evaluator.js`, 7.5 KB.
- The installable site adds a service worker that caches its own static files for offline use. It makes no outbound request.

## 5. Data sources

- Three rule packs transcribed from three WHO documents: newborn (IMCI sick young infant, 2019, 9 rules), fever (IMCI Chart Booklet, 2014, 11 rules), adult (WHO-ICRC Basic Emergency Care, 2018, 6 rules).
- Every rule carries document, edition, ISBN, page, row and licence. Page text is hashed; `tools/verify_citations.py` fails if a page drifts.
- No patient database. Nothing is read from or written to storage.

## 6. Shape

One agent, three tools, one band module loaded per run. The band's own method
(its danger signs, thresholds and sources) replaces another band's; the engine,
the question loop and the output shape do not change. No sub-agents, no
chaining, no planner beyond the scoring rule in step 2.

## 7. Human approval points

- Every output is advisory: 100% of decisions require a health worker to act; 0% are auto-executed.
- Every rule displays its sign-off flag. Current state: 0 of 26 signed off, so every screen states "not clinically signed off".
- A rule without sign-off may be shown for review but may not be used to advise. The next gate is a named clinician signing the 26-page review pack.
- The agent never selects a drug or a dose; actions are protocol-level (refer urgently, first dose as the chart directs).

## 8. When unsure or it fails

- Missing finding: `cannot_tell` with reason `inputs_missing`; an unevaluable severe rule yields `cannot_tell` with `more_severe_rule_unevaluable`.
- Age outside a built band: `refuse_out_of_scope`, with the band named when it exists but is not implemented.
- A chart whose entry sign is absent or not measured is refused: the fever chart returns `refuse_out_of_scope` with reason `chart_not_applicable` or `chart_not_confirmed` instead of classifying with a chart that does not apply.
- No network error path exists, because no network call exists.

## 9. Data handling

Findings live in page memory and are gone on reload. No account, no storage, no
telemetry, no cookies. The service worker holds only the site's own static
files. A decision record is generated in the browser and saved only if the
health worker chooses to copy or download it.

## 10. Cost per task

- Model usage: USD 0.00 — no model is called.
- Tools and hosting: USD 0.00 per task — GitHub Pages serves static files; the compute is the reader's device.
- Total marginal cost: USD 0.00. Measured time: 0.13 ms mean, 0.29 ms p95 over 16,000 runs (`python tools/benchmark.py`, 23 December 2026 run).
- Not included: device purchase, charging, and clinician time.

## 11. Built and planned

**Built:** age routing across three bands; 26 rules; question-selection loop; three-valued derived signs; the unevaluable-blocks-milder guard; a chart gate that refuses the fever chart unless fever is confirmed; decision record; form view; installable offline site; single 84 KB file; hash-backed citations; 40 vignettes; Python and browser parity; agent tests (39/39); benchmark script; CI.

**Planned:** clinician sign-off (0 of 25); child 5–15 band; pregnancy overlay; user interviews; numeric vitals with contradiction checks; pictograms; Bahasa Malaysia; a second author for blinded vignettes.

## 12. Limitations

- No clinical sign-off, no patient testing, no field pilot: no accuracy claim is made.
- Rules and vignettes were written by the same person, so the tests prove the engine, not the medicine.
- Three of five declared bands; 5–15 and pregnancy are refused, not approximated.
- The IMCI chart's fever-duration branch is implemented as IMCI-FV-011 (fever every day for more than seven days: refer for assessment, page 8). While the duration is unmeasured it blocks a green fever answer, because the chart's instruction cannot be evaluated without it.
- Numeric vitals (temperature, respiratory rate, SpO₂) are not accepted; thresholds were deliberately not transcribed where the PDF text layer corrupts numerals.
- One device class verified (Chromium); no iOS or low-end Android timing.
- Licence constraint: the 2014 fever source is all rights reserved; the other two are CC BY-NC-SA. Commercial release needs permission or re-drafting.

## 13. Links

- Live, installable, no install needed: <https://hedephilip.github.io/hede-clinical/>
- Repository, tests, audit trail: <https://github.com/hedephilip/hede-clinical>
- Clinician review pack: `review/Hede_clinical_review_pack.pdf`
- External audit: `audit/EXTERNAL_AUDIT_30_PANEL.md`
- Benchmark: `audit/benchmark.json`
