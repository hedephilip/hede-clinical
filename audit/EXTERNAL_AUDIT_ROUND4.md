# External audit, round 4 — declared gaps closed

29 December 2026 · repository after the round-3 findings · additive to
`EXTERNAL_AUDIT_ROUND3.md` (65/100 simulated), which it does not rewrite.

No new simulated score is claimed here: the remaining deductions are still
evidence-of-use (clinical sign-off, interviews, videos, licence, partner), none
of which code can produce. What changed is that the four gaps round 3 listed as
"declared, left open" are now closed in the code, tested and measured.

## 1. Gaps closed this round

| # | Round-3 gap | What changed | Evidence |
|---|---|---|---|
| 11 | Form view pre-selected `malaria_test` / `malaria_risk` | `app/labels.js` defaults emptied; `app/index.html` renders every enum and boolean with an explicit **Not measured** default and maps empty to `null` | headless Chrome on `app/index.html`: both selects start empty; Evaluate returns `chart_not_confirmed`; agent test 11 |
| 10 | IMCI fever-duration branch not implemented | `fever_days` fact + rule **IMCI-FV-011** (fever every day > 7 days → refer for assessment, p.8, yellow) in `rules/imci-2014-fever-2m-to-5y.json`, both engines already support `gt`; label added; `app/data.js` rebuilt | 3 new cases in `tests/cases.json`; agent test 12; citations 26/26; overlap 0 of 672 |
| 12 | No CSP on the served page | `site/index.html` carries a meta CSP filled by `tools/build_site.py`: `default-src 'none'`, `script-src 'self' <sha256 of the inline script>`, `connect-src 'none'`, `worker-src 'self'`; the single file gets a hash-only policy | `tools/check_site.py` fails on placeholder, missing directive or unhashed script; headless Chrome: zero `securitypolicyviolation`, agent runs, SW activates, offline reload succeeds; `hede-offline.html` over `file://` also loads with zero violations |

## 2. A bug the new rule exposed, and the fix

`agent/agent.js` recorded "asked" only for non-integer questions. With the
first integer fact in the pack, answering **Not measured** to `fever_days`
re-asked the same question forever. `asked` is now recorded for every type;
agent test 12 covers the unmeasured path (ends `cannot_tell`, not yellow).

## 3. Re-measured this round

| Check | Result |
|---|---|
| Rules | 26 across 3 of 5 bands (9 + 11 + 6) |
| Signed off | 0 of 26 (unchanged) |
| Vignettes | 40 (17 fever, 12 newborn, 11 adult) |
| Python suite | 19 passed, 49 subtests |
| JS/Python parity | 45 / 45 |
| Partial-answer parity | 1,200 / 1,200 |
| Agent loop | 39 / 39 |
| Fuzz | 4,500 sets, 0 violations |
| Citations | 26 rules, 0 problems, 26 pages re-hashed |
| Verbatim overlap | 0 of 672 strings at 8 words |
| Site | build `ff74b7406d07`, 11 cached assets, single file 84 KB, CSP on both pages, 0 problems |
| Timing | 0.13 ms mean, 0.29 ms p95, 16,000 runs, 0 mismatches |
| Claims | deck 12 values, 16 documents scanned, 0 problems |

## 4. Still open (human-only, unchanged)

1. **0 of 26 clinician signatures** — caps Trust; no accuracy claim is made.
2. **0 of 6 interviews** — slide 7 still has no users on it.
3. **Pitch video not recorded** — update 29 December: the 2-minute demo is now produced (`docs/media/hede-demo-2min.mp4`, storyboard `review/submission/demo_video_storyboard.md`, builder `tools/video/build_demo_video.py`); the face-to-camera 6-minute pitch is still a script only.
4. **Licence unresolved, permission request not sent**; no partner or letter.
5. **One author** for rules and vignettes; parity proves agreement, not correctness.
6. **Declared and still not built**: numeric vitals (no built chart row gives a threshold to transcribe without inventing one), 5–15 band, pregnancy overlay, Bahasa Malaysia and pictograms, English only.
7. **Submission portal** — filled and submitted by hand before 4 January 2027.

Numbers above are measured by `tools/repo_facts.py`, `tools/check_site.py`,
`tools/check_claims.py`, `python -m pytest tests -q`, `node tests/parity.js`,
`node tests/parity_partial.js`, `node tests/test_agent.js`,
`python tools/fuzz_invariants.py`, `python tools/verify_citations.py`,
`python tools/overlap_check.py`, and the headless Chrome checks described in
section 1.
