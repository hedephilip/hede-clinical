# Hede — offline clinical triage

[![ci](https://github.com/hedephilip/hede-clinical/actions/workflows/ci.yml/badge.svg)](https://github.com/hedephilip/hede-clinical/actions/workflows/ci.yml)

Three age bands of an age-banded triage system. Deterministic rules, cited to a source page, with an audit trail. No model in the decision path, no network at runtime.

## Status

| | |
|---|---|
| Modules implemented | 3 — newborn, fever, adult (16+, incl. older adults) |
| Modules not implemented | child 5–15 y; pregnancy/postpartum overlay |
| Rules | 26 (9 + 11 + 6) |
| Sources | IMCI 2014 p.8; young infant booklet 2019 pp.5–7; BEC 2018 pp.26–28 |
| Transcription verified | 26 / 26 |
| Clinically signed off | **0 / 26** |
| Tested on patients | no |

**Not a diagnosis. Not a dosing engine. Not for clinical use until a named clinician signs off each rule.**

## Layout

```
rules/imci-2014-fever-2m-to-5y.json   fever band, 11 rules
rules/imci-2019-newborn-0-to-2m.json  newborn band, 9 rules
rules/bec-2018-adult-16y-plus.json   adult band, 6 rules
rules/registry.json                    the age bands; three are implemented
engine/engine.py                       deterministic evaluator (Python)
agent/agent.js + index.html            the triage agent: asks, decides, records
app/index.html + evaluator.js          form-based offline page, opens with no network
app/data.js                            generated from the rule files (tools/build_app.py)
app/labels.js                          labels shared by both interfaces
schema/rule-record.schema.json         shape of a rule record
audit/provenance-ledger.json           source documents, licence, what was read
audit/page-hashes.json                 sha256 of every source page at transcription time
audit/AUDITS.md                        three audit passes, with defects found
review/Hede_clinical_review_pack.pdf   one page per rule, with sign-off boxes
tools/overlap_check.py                 flags verbatim overlap with source text
tools/verify_citations.py              fails if a rule drifts from its cited page
tests/                                 cases, python tests, JS parity, agent tests
site/ + tools/build_site.py            the served page and its two offline copies
tools/check_site.py                    fails if the offline layer is incomplete
tools/make_icons.py                    draws the install icons
tools/benchmark.py                     time, cost, determinism -> audit/benchmark.json
tools/fuzz_invariants.py               two invariants over 4,500 random partial sets
tools/score_vignettes.py               scores any vignette set; missed vs over-referral
tools/repo_facts.py                    measures every number the deck and docs state
tools/check_claims.py                  fails if the deck or a public doc disagrees with the code
tools/interview_notes.py               counts interviews from review/interviews/*.md
.github/workflows/ci.yml               runs every check on push
deck/build_deck.py                     builds the 14-slide pitch deck
review/submission/                     Agent Card, canvas, summary, scripts, kits
```

## The agent

`agent/index.html` is the interface the competition entry is about. It is an
agent, not a form: it reads the age, routes to one band, then chooses which
question to ask next, weighing each unanswered finding by how serious a rule it
would unlock. It stops the moment the most severe rule that could still apply is
settled, so a newborn with no movement is finished on one question.

There is no language model in it. The runtime is offline, and the clinical
output has to be reproducible from the answers alone. What the agent adds is the
loop, the stopping rule, and an explicit list of what it refused to decide.

- Free-text age: `5 days`, `2 weeks`, `6 months`, `35 years`, `newborn`.
- Any question can be answered **Not measured**. That never becomes a normal finding.
- A chart is applied only when its entry sign is confirmed: the fever band asks whether fever is present and refuses if it is absent or not measured (`chart_not_applicable`, `chart_not_confirmed`), instead of classifying with a chart that does not apply.
- Unimplemented bands are refused by name, not approximated with another band.
- Every result can be copied or saved as a plain-text decision record, including
  the rule IDs, the source page, the licence, and the notes on what was skipped.
- Demo links: `agent/index.html#age=5days` and `#age=5days&demo=worst`, which
  fills the most abnormal option to show the fastest emergency path.

## The desktop app

The same agent is the main screen of the Hede desktop app (Electron, at
`C:\dev\HedeApp`). `tools/build_desktop.py` installs it:

```powershell
python tools\build_desktop.py --target "C:/dev/_hede_work/app/src/renderer"
python tools\build_desktop.py --target "C:/dev/HedeApp/resources/app/src/renderer"
"C:\dev\HedeApp\Hede.exe" --smoke      # prints SMOKE_RESULT, checks the page loads clean
```

It copies the data, evaluator and agent into `renderer/clinical/`, rewrites
`renderer/index.html` to load them instead of an inline script, and adds a
`connect-src 'none'` CSP. Run it after any rule change; the desktop copy is
never edited by hand.

The app's older local-model assistant is still there as `renderer/assistant.html`,
reachable from the link under the header and marked as not used for any clinical
decision. Its conversations, settings and Ollama wiring are untouched.

`sources/` is not in this repo. The source PDFs are third-party copyrighted documents.

## Run it

```powershell
python tests\test_engine.py          # 6 tests, 14 cases
python tests\test_newborn.py         # newborn band
python tests\test_adult.py           # adult band
python tests\test_router.py          # age-band routing
node tests\parity.js                 # 45 cases through the JS evaluator
node tests\parity_partial.js         # JS vs Python on 1200 partial answer sets
node tests\test_agent.js             # agent loop, stopping rule, refusals
python tools\overlap_check.py        # verbatim overlap check against local sources
python tools\verify_citations.py     # every rule still matches its cited page
python tools\build_app.py            # rebuild app\data.js from the rules
```

Open `agent/index.html` for the agent, or `app/index.html` for the form view. Both work with the network off. The form view has no defaults: every finding, booleans included, starts at "Not measured".

## Engine behaviour

Three outcomes only: **pink** (urgent referral), **yellow** (treat and review), **green** (treat and review), plus refusals — `cannot_tell` and `refuse_out_of_scope` (age outside a band, band declared but not implemented, or a module's chart gate not met).

- A missing fact is never read as false.
- A derived sign is three-valued. It resolves only when the answers so far settle it; until then the rule that needs it is unevaluable, not negative.
- A more severe rule that cannot be evaluated blocks a milder answer.
- An age outside the module's band is refused, not answered.
- A chart is applied only when its entry sign is confirmed (the fever band's gate is `fever`).
- The fever band asks the chart's duration instruction (`fever_days`): more than seven days of fever every day fires IMCI-FV-011 (refer for assessment); an unmeasured duration blocks a green answer.
- The served page and the single-file copy carry a Content-Security-Policy with sha256 hashes for their inline scripts; `connect-src 'none'`.

## Licence

The source document (WHO IMCI Chart Booklet, 2014) is marked *all rights reserved*. The rule text here is a paraphrased transcription of the decision structure; citations are page pointers, not quotations. `tools/overlap_check.py` reports no 8-word overlap with the source text. Short classification labels and action fragments follow the source wording and would need re-drafting or permission before commercial release. This repository redistributes no part of the source document.

## Public site (judges)

GitHub Pages serves `docs/` at <https://hedephilip.github.io/hede-clinical/>.
`python tools/build_site.py` rebuilds it from `site/` plus the same rule files the
desktop app uses; `docs/` is generated and never edited by hand.

The page is the agent itself, not a description of it. **Judge mode** runs four
paths in one click: a sick newborn reaching an emergency on the first finding, a
febrile child with danger signs, a 10-year-old refused because no band is
implemented, and a newborn where nothing was measured (cannot tell, not green).
Those runs are labelled as demos on screen.

Deep links: `#demo=newborn-pink`, `#demo=fever-worst`, `#demo=unimplemented`,
`#demo=unknown`, `#age=5days`, `#drawer=judge`.

## Running with no computer of yours

Nothing runs on a server, so no machine has to stay on. GitHub Pages only hands
over 14 small files; the rules, the engine and the agent are the same files the
desktop app uses, and they run in the browser of the device in front of the
health worker. The author's laptop is not involved at any point, and the host
never computes an answer.

| Situation | What to use | What it needs |
|---|---|---|
| Signal available, nothing installed | <https://hedephilip.github.io/hede-clinical/> | one visit, then cached |
| Signal today, none tomorrow | the same URL, installed from the browser menu | one visit, then no network |
| No network at all, or no hosting at all | `docs/hede-offline.html`, one 84 KB file | a phone, a USB stick or an SD card |

- `site/sw.js` becomes `docs/sw.js`: network first, cache second. An online
  visit always picks up changed rules; an offline visit answers from the copy on
  the device. `VERSION` is a hash of every cached asset, so any rule change
  produces a new worker and the old cache is dropped.
- `docs/hede-offline.html` is generated with the five scripts inlined and no
  external file reference; it opens over `file://`. Copy it to a phone, open it
  once, and it keeps working with the phone in flight mode.
- `python tools/check_site.py` checks the worker version against the files, the
  cache list, the manifest and icon sizes, and that the single file is complete.
  A headless browser run confirmed the worker installs (11 assets cached), that
  the page reloads with the network cut, and that the sick-newborn demo still
  returns PINK offline.
- Honest limit: with no electricity at all, nothing electronic runs. The
  fallback is paper — `review/Hede_clinical_review_pack.pdf` is every rule,
  printable, one page each.
- GitHub can also run a scheduled workflow (`.github/workflows`, `schedule:`),
  but that is a batch job: it can re-run the tests nightly or rebuild `docs/`, it
  cannot answer a request, and it stops after 60 days of repository inactivity.
  Pages stays a file host. Nothing here needs it.

## Submission package

`review/submission/` holds what the championship asks for beyond the prototype:
Agent Card (13 prompts), AI Agent Business Canvas (12 × 4), summary report,
clinician sign-off kit, interview kit, 2-minute demo script and its recordable
shot list, 6-minute pitch script, blinded vignette protocol, the licence and route-to-market
decision, a working risk file, a threat model, and a pre-registered pilot protocol
that has not started. `deck/Hede_pitch_deck.pptx` is cover + 12 content slides +
closing, rebuilt from the repository with `python deck/build_deck.py`: the build
runs the test suites and the overlap check and refuses to build if any fails, and
`python tools/check_claims.py` fails if the deck or a public document states a
figure the code no longer supports. Interview notes live in `review/interviews/`
and slide 7 counts them from the files, so "0 of 6" can only change when a note
with consent and a quote exists.

The 2-minute demo video is produced from the built site and 3D scenes: `docs/media/hede-demo-2min.mp4` (120 s, 1280x720, 2.3 MB), storyboard in `review/submission/demo_video_storyboard.md`. The 6-minute face-to-camera pitch still needs a person, not a script, and the repository says so wherever
it counts them: clinician sign-off (0 of 26), user interviews (0 of 6), and the
recorded videos (scripts only). The deck and the entry answers are regenerated
from the repo, so their numbers match `audit/benchmark.json` on the build date.

## Licence

MIT for the code (`LICENSE`). `NOTICE.md` records the cited WHO documents and the
limits of what is paraphrased.
