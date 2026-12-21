# Audit log — three passes

Date: 21 Dec 2026. Scope: the `fever-2m-to-5y` module and the engine that runs it.
Each pass was run against the artefacts on disk; the command output is quoted.

---

## Pass 1 — sources and transcription (before writing rules)

**What was read:** IMCI Chart Booklet 2014, PDF pages 5 (general danger signs) and 8 (fever and measles tables), plus the page 9 header for cross-check. Text extracted with `pypdf` into `sources/imci-2014-chartbooklet.txt`.

**Checked:**
- Age band header on page 5 reads "SICK CHILD AGE 2 MONTHS UP TO 5 YEARS" — matches the module band 2–59 months.
- The fever chart's classifications read: VERY SEVERE FEBRILE DISEASE, MALARIA, FEVER: NO MALARIA, FEVER. The measles table: SEVERE COMPLICATED MEASLES, MEASLES WITH EYE OR MOUTH COMPLICATIONS, MEASLES. All seven appear in the rule file.
- The pink fever row has two alternative entries (general danger sign; stiff neck) → split into rules 001 and 002 rather than merged, so the decision record shows which one fired.

**Defects found and how they were handled:**

1. **The PDF text layer corrupts some numerals.** Temperature cut-offs and the paracetamol-for-high-fever line render as control characters, e.g. `\u0016\u001a\u0011\u0018&C` where a temperature would be. **Handling:** no numeric temperature threshold is transcribed; the module treats "fever" as reported by history, and the paracetamol action is omitted. This is a recorded gap, not a silent fix.
2. **First rules draft copied the chart row text into `source.row`.** The overlap check reported **51 eight-word matches**. **Handling:** rows replaced with own pointers (`p8 fever chart, pink row, condition one`), and the check re-run: **0 overlaps at 8 words**. Residual at 6 words: short clinical phrases such as "first dose of an appropriate antibiotic" and "treat to prevent low blood sugar".

---

## Pass 2 — engine logic (after building, before claiming it works)

Invariants asserted in `tests/test_engine.py` and `tests/parity.js`:

| Invariant | Test | Result |
|---|---|---|
| A missing fact is not read as false | `malaria_test: null` → cannot_tell (`inputs_missing`) | pass |
| A more severe rule that cannot be evaluated blocks a milder answer | `stiff_neck: null` → cannot_tell (`more_severe_rule_unevaluable`) | pass |
| Age outside the band is refused, not answered | 1 month, 60 months → `refuse_out_of_scope` | pass |
| Severity ordering pink > yellow > green | danger sign, stiff neck, measles cases | pass |
| Rule ids unique; every rule cites page and row | inventory check | pass |
| Python and browser engines agree | 14/14 cases identical | pass |

**Defect found:** the first version of the "more severe rule unevaluable" guard built a blocking set inside a nested loop and could mis-handle more than one unevaluable rule. Replaced with a direct severity-rank comparison. Tests green after the change.

**Command output (final):**
```
Ran 4 tests in 0.002s — OK
14/14 passed            (node tests/parity.js)
shingle size: 8 words | strings checked: 254 | overlaps: 0
rules 10 | pages [8] | transcription_verified 10 | clinical_signoff 0
```

**Known limits of the engine:**
- It loads one module. `rules/registry.json` lists five other bands as `not_implemented`; that file is documentation — the engine routes only by the loaded module's own band, so the other bands are refused because they fall outside 2–59 months, not because the registry was consulted.
- No module has been run against real patients or a written case series. The 14 test cases were written by the same author as the rules.

---

## Pass 3 — claims, licence, capability

| Claim | Status | Evidence |
|---|---|---|
| Rules transcribe the 2014 IMCI fever chart structure | supported | page 8 text read this session |
| Rules are ready for clinical use | **not supported** | all 10 carry `clinical_signoff: false`; no clinician has reviewed them |
| Rule text is free of long verbatim copying | supported at 8 words; residual below 8 | overlap check 0/254 |
| The module covers children under 2 months | **false** | out of band, refused |
| The module covers adults | **false** | out of band, refused |
| The module uses device readings | **false** | no numeric thresholds transcribed; fever is history-based |
| The source may be redistributed | **false** | WHO 2014 chart booklet: all rights reserved |

**Licence position recorded:** the source document is all rights reserved. The rule text is paraphrased, no 8-word run matches, and citations are pointers rather than quotations. Residual exposure is the short classification labels and instruction fragments under 8 words. Before any commercial release this needs either written permission from WHO or a re-draft of those strings. The ledger is at `audit/provenance-ledger.json`.

**What this build is not:** not a diagnosis, not a dosing engine, not validated, not signed off, and not a complete system. It is one module, with its transcription auditable and its refusals working.
