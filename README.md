# Hede — offline clinical triage

Three age bands of an age-banded triage system. Deterministic rules, cited to a source page, with an audit trail. No model in the decision path, no network at runtime.

## Status

| | |
|---|---|
| Modules implemented | 3 — newborn, fever, adult (16+, incl. older adults) |
| Modules not implemented | child 5–15 y; pregnancy/postpartum overlay |
| Rules | 25 (9 + 10 + 6) |
| Sources | IMCI 2014 p.8; young infant booklet 2019 pp.5–7; BEC 2018 pp.26–28 |
| Transcription verified | 25 / 25 |
| Clinically signed off | **0 / 25** |
| Tested on patients | no |

**Not a diagnosis. Not a dosing engine. Not for clinical use until a named clinician signs off each rule.**

## Layout

```
rules/imci-2014-fever-2m-to-5y.json   fever band, 10 rules
rules/imci-2019-newborn-0-to-2m.json  newborn band, 9 rules
rules/bec-2018-adult-16y-plus.json   adult band, 6 rules
rules/imci-2019-newborn-0-to-2m.json  newborn band, 9 rules
rules/registry.json                    the six age bands; two are implemented
engine/engine.py                       deterministic evaluator (Python)
app/index.html + evaluator.js          offline page, opens with no network
app/module.js                          generated from the rule file (tools/build_app.py)
schema/rule-record.schema.json         shape of a rule record
audit/provenance-ledger.json           source documents, licence, what was read
audit/AUDITS.md                        three audit passes, with defects found
tools/overlap_check.py                 flags verbatim overlap with source text
tests/                                 cases.json, python tests, JS parity runner
```

`sources/` is not in this repo. The source PDFs are third-party copyrighted documents.

## Run it

```powershell
python tests\test_engine.py          # 4 tests, 14 cases
node tests\parity.js                 # Python/JS agreement
python tools\overlap_check.py        # verbatim overlap check against local sources
python tools\build_app.py            # rebuild app\module.js from the rules
```

Open `app/index.html` in Chrome. It works with the network off.

## Engine behaviour

Three outcomes only: **pink** (urgent referral), **yellow** (treat and review), **green** (treat and review), plus two refusals — `cannot_tell` and `refuse_out_of_scope`.

- A missing fact is never read as false.
- A more severe rule that cannot be evaluated blocks a milder answer.
- An age outside the module's band is refused, not answered.

## Licence

The source document (WHO IMCI Chart Booklet, 2014) is marked *all rights reserved*. The rule text here is a paraphrased transcription of the decision structure; citations are page pointers, not quotations. `tools/overlap_check.py` reports no 8-word overlap with the source text. Short classification labels and action fragments follow the source wording and would need re-drafting or permission before commercial release. This repository redistributes no part of the source document.
