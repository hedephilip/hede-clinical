# Hede — risk file (working document)

Version 0.1 · 23 December 2026 · repository state on this date
Prepared by: Heidi Philip (developer). Reviewed by: **no clinician has reviewed
this file yet** — see the sign-off block at the end.

This is a working hazard analysis written in the structure of ISO 14971 so that a
clinical reviewer or a regulator can follow the reasoning. It is **not** a
regulatory submission, it does not claim conformity with ISO 14971, and no
classification determination has been sought. Hede is not a medical device in the
build it is today: it has no clinical sign-off, it is distributed for review, and
the intended-use statement (`review/submission/intended_use.md`) says so on every
screen.

## 1. Intended use in one paragraph

A deterministic rule engine that reads an age, asks the findings one age band
needs, and returns that band's classification, actions, rule id, source page and
licence — or refuses. It supports a health worker's decision; it never substitutes
for one, never selects a drug or a dose, and makes no accuracy claim.

## 2. Hazards, controls and what proves each control

Severity is the harm if the hazardous situation reaches a patient (S1 minor,
S2 serious harm, S3 death or permanent disability). "Residual" is the state after
the control in this build. Every residual is open until a clinician signs the
rule concerned; none is closed.

| # | Hazardous situation | Harm | Sev | Control in this build | Evidence it works | Residual |
|---|---|---|---|---|---|---|
| H1 | The fever chart is applied to a child who does not have fever, or whose fever was not measured | Wrong chart; a missed emergency or a false reassurance | S2 | The fever module declares a gate: the chart is used only when `fever` is confirmed true. Absent and not-measured are refused (`chart_not_confirmed`), false is refused (`chart_not_applicable`) | `tests/test_engine.py` two gate tests; `tests/test_agent.js` test 10; `app/evaluator.js` mirrors `engine/engine.py` | Open: the refusal wording has not been read by a clinician; no other IMCI chart exists for the afebrile child |
| H2 | A finding was not measured and is treated as normal | Milder decision than the patient warrants | S3 | Rules declare `requires`; a missing fact makes the rule unevaluable, never false; derived signs are three-valued; answer "Not measured" is stored as null | 40 vignettes incl. unknown paths; `tests/test_engine.py::test_missing_fact_is_not_false`; fuzz over 4,500 sets | Open: the rule set has not been checked by a clinician |
| H3 | A severe rule cannot be evaluated while a milder rule fires | The severe condition is hidden behind a green answer | S3 | Guard: an unevaluable rule more severe than the fired rule turns the answer into `cannot_tell` | Fuzz: 0 stricter-rule-unevaluable violations in 4,500 sets; vignette "stiff neck unknown" | Open: guard thresholds (which rules outrank which) are unverified clinically |
| H4 | A rule is transcribed wrongly from its source | Wrong classification or wrong action | S3 | Rule records carry document, edition, page, row, licence; page text is hashed (`audit/page-hashes.json`); wording paraphrased; 0 verbatim 8-word overlaps | `python tools/verify_citations.py` 26 rules, 0 problems; `python tools/overlap_check.py` 0 of 672 | **Open and untreated:** transcription has not been compared against the page by a second person |
| H5 | A rule for an age band that is not built is borrowed from a neighbouring band | Wrong method applied | S3 | Routing refuses 5–15 years and the pregnancy overlay by name (`band_not_implemented`) | `tests/test_agent.js` routing tests; registry declares 5 bands, 3 implemented | Open: the two refused bands leave a real coverage gap the user must handle |
| H6 | The tool appears to choose a drug or a dose | Wrong dose given | S3 | No rule selects a drug or a dose; actions are protocol-level ("give the first dose as the chart directs") | Rule text audited: no dose strings in `rules/*.json` (actions reference the chart) | Open: a health worker may still read an action as a prescription; advisory banner is the only control |
| H7 | Automation bias: the health worker trusts the screen over the patient | Delayed referral | S2 | Every screen says not clinically signed off; the decision record prints "clinical sign-off: NO - review only"; 100% of outputs are advisory, 0% auto-executed | Banner text in `site/app.js`; record in `agent/agent.js`; benchmark human-approval field | Open: no usability study; mitigation is a notice, not a training |
| H8 | A source guideline is revised or withdrawn | Advice follows a superseded edition | S2 | Edition and ISBN fixed per rule; page text hashed for drift; provenance ledger records licence and permission status | `audit/provenance-ledger.json`; verify_citations re-hashes 25 pages | Open: no review interval is defined yet (proposed: at each sign-off, then annually) |
| H9 | Patient data leaves the device or persists | Privacy harm | S2 | No network call, no storage, no account, no telemetry; inputs live in page memory; the only `fetch` in the runtime code is the service worker's same-origin request for its own static files | Grep of `app/`, `agent/`, `site/` for `fetch`, `XMLHttpRequest`, `localStorage`, `indexedDB`: one hit, `site/sw.js` same-origin GET; offline reload test in README | Closed for this build; any future sync feature reopens it |
| H10 | A low-literacy user misreads an English label | Wrong answer entered | S2 | Plain labels, "Not measured" present on every question | Interface review, not a study | **Open and untreated:** no pictograms, no Bahasa Malaysia |
| H11 | A defect in the evaluator gives a wrong answer silently | Any of the above | S3 | Two independent implementations (Python, JavaScript) must agree; deterministic; benchmark checks repeatability | Parity 45/45 cases and 1,200/1,200 partial sets; 0 mismatches in 16,000 benchmark runs | Partly closed: shared reading of the same rule format remains a common-mode risk |

## 3. Severity and probability

No probability figures are claimed. The build has no field data, so any
probability would be invented. The table records severity and whether the
control is tested, which is what can be evidenced today.

## 4. Fail-safe behaviour

- Every failure path ends in an outcome a health worker can act on: `cannot_tell`
  or a refusal, both of which route to a person.
- There is no default "normal" anywhere: a missing value is null, not false.
- A refusal never names a rule that was not applied.

## 5. What would close the open residuals

1. A named clinician reads the 25 rule records against the cited pages and signs
   or amends each (`review/submission/clinician_kit.md`).
2. The gate refusals, the `cannot_tell` wording and the English labels are read
   back by that clinician and by two health workers (the interview kit).
3. A pilot with the measures in `review/submission/pilot_protocol.md` records
   missed-emergency and over-referral rates; any missed emergency traced to a rule
   opens an incident.
4. Translation and pictograms for H10, with back-translation checked by a
   clinician.

## 6. Sign-off block

| Role | Name | Date | Signature |
|---|---|---|---|
| Developer (prepared by) | Heidi Philip | 23 December 2026 | — |
| Clinician reviewer | *not yet named* | — | — |
| Second reviewer (optional) | — | — | — |

Until the clinician row is filled, this file describes a review prototype and
must not be used to justify clinical use.

