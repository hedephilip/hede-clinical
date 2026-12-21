# What makes this different — measured against what is shipping now

Written 21 Dec 2026 for the entry form tabs: Concept, Market, Business Model, Technical Architecture.

## 1. The current state of the art, as far as we have looked

| Observation | Source | Status |
|---|---|---|
| Generative AI on diagnostic tasks: **52.1% overall accuracy across 83 studies**; no significant difference vs physicians overall (p = 0.10); significantly worse than expert physicians (p = 0.007) | Takita et al., *npj Digital Medicine* 8:175 (2025), abstract read this session | verified |
| Symptom checkers gather a low share of relevant findings (recall 0.32, 2,280/7,112) | ScienceDirect article, search snippet only | reported, not verified |
| Four 2026 GitHub repos in "IMCI triage": Swahili-first assistant, Greek refugee-clinic PWA, Firebase-AI-Logic/Gemini co-pilot, a stub | GitHub search metadata, 4 of 13 read | verified metadata only, code not read |

The dominant pattern in the agent space is: a general-purpose model, a cloud call, a subscription, and an answer every time. Those systems optimise for fluency and coverage. Their failure mode is a confident wrong sentence.

## 1b. The structural difference — one system, different method per age band

This is the part that is not a feature anyone copies in a week. **One system, different methods, every age.**

WHO's charts are banded, but each band is a separate document: IMCI covers the child under five, its 2019 update covers the sick young infant, adult care lives in another publication entirely, and a health worker has to know which booklet applies before they can start. LLM assistants are the opposite failure: one method — a language model — applied to every age, with no band-specific danger signs, thresholds or sources. Hede keeps one engine, one rule format, one output shape, and swaps the *method* behind it. Newborn danger signs, child classifications, adult thresholds, pregnancy checks are separate modules, each with its own cited source, its own band, its own severity ranking. A district medical officer gets the same audit trail whatever age is in front of them.

Coverage is declared, not implied: `rules/registry.json` names all six bands and says which are implemented. As of 21 Dec 2026 that is **one of six** — fever, 2 months to under 5. The design covers all ages; the build does not yet. Saying that plainly is part of the claim, not an apology for it.

## 2. Where this system differs — seven further points

| # | Difference | How it is true here | What it does not claim |
|---|---|---|---|
| 1 | **No generative model in the decision path** | 10 deterministic rules; `engine/engine.py` has no model call, no network | Not that the rules are correct — only that a wrong answer is traceable to a specific rule, not invented |
| 2 | **Refusal is a first-class output** | `cannot_tell`, `refuse_out_of_scope`, and a guard where an unevaluable severe rule blocks a milder answer; tested (`stiff_neck: null` → cannot_tell) | Not that refusals are calibrated — they are conservative by construction |
| 3 | **Every answer prints its source** | rule id, document, edition, page, licence row rendered on screen | Not endorsement by WHO; the source is cited, not reproduced |
| 4 | **Zero network at runtime** | `app/index.html` loads only two local scripts; no fetch, no key, no API | Not that the device is secure — only that nothing leaves it |
| 5 | **Per-action cost is zero and latency is local** | deterministic evaluation, no tokens | Not a total-cost claim — clinical review and data collection still cost |
| 6 | **Licence ledger, source excluded from the repo** | `audit/provenance-ledger.json`; `sources/` gitignored; 0-word overlap check at 8-gram | Not that the licence question is closed — short labels remain |
| 7 | **Coverage is declared, not implied** | `rules/registry.json` lists six bands, one implemented | Not a full system: 1 of 6 modules |

## 3. The one-sentence difference

Everything else in this space answers; this one can decline, and shows the row it decided from.

## 4. What is still missing before "better" means better for a patient

- No clinical sign-off on any rule (0 / 10) and no validation against recorded cases.
- One module only; five age bands unimplemented.
- No dosing, no device thresholds, no newborn module.
- No field partner or deployment.

Until those exist, the advantage is **mechanism**, not **evidence** — and the form's "Testing, Performance and Reliability" answer must say exactly that.
