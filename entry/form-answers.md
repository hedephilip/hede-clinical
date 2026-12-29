# Entry form answers — Create AI Agents Championship (Hede)

Rewritten 23 December 2026 from the repository. Every number below is measured
from the repo (`python tools/repo_facts.py`) or read from a file; planning
assumptions are named as assumptions. Regenerate after any rule change.

---

## Tab 1 — AI Agent Concept and Solution

**1. AI Agent Business Description / Hook**

Hede is an offline clinical triage agent for frontline health workers who have no laboratory, no connectivity and often no clinician. It takes only the observations they can actually make, applies a small rule pack in which every rule cites a guideline page, and returns one of three answers: treat and review, refer urgently, or "cannot tell". It never invents a diagnosis, and it prints the rule it decided from. One system runs a different clinical method per age band — the newborn band, the fever band and the adult band each have their own source, danger signs and thresholds — behind one engine and one audit trail.

**2. Problem Statement**

4.9 million children died before their fifth birthday in 2024, including 2.3 million newborns (UN Inter-agency Group for Child Mortality Estimation, reported by WHO, 18 March 2026). The decision that matters happens at first contact: a health worker must separate a child who can be treated from a child who must be referred, with no laboratory and often no doctor. Existing tools fail at that point. Paper charts are correct but hard to navigate under pressure. Cloud symptom checkers need connectivity. Generative models are fluent but not auditable: a 2025 meta-analysis of 83 studies reported 52.1% diagnostic accuracy for generative AI and significantly worse performance than expert physicians. No ministry can ask one of them which rule produced the answer.

**3. Proposed AI Agent Business Solution**

A deterministic triage agent. It reads the age, routes to that age band, asks the findings the band needs one at a time, and returns three outcomes plus explicit refusals, never a disease guess it cannot support. Three safety properties are enforced in code and covered by tests: a missing answer is never read as a normal finding; a severe rule that cannot be evaluated blocks a milder answer; and a chart is applied only when its entry sign is confirmed, so the fever chart refuses a child without confirmed fever instead of classifying with a chart that does not apply. Every output prints rule id, source page and licence.

Three age bands are live, with 26 rules in total: birth to 2 months (9 rules, WHO IMCI sick young infant 2019), 2 months to under 5 years (11 rules, WHO IMCI Chart Booklet 2014), and 16 years and over (6 rules, WHO-ICRC Basic Emergency Care 2018). The child 5–15 band and the pregnancy overlay are declared and refused by name rather than approximated. It runs air-gapped on a phone, a mean of about 0.13 ms per decision over 16,000 runs (audit/benchmark.json), at zero marginal cost. Actions are protocol-level only: refer, or first dose as the chart directs. It never selects a drug or a dose.

**4. Existing Solutions**

Three groups. Paper and PDF guidelines: WHO IMCI charts are the standard and remain correct, but they assume a trained reader and are slow to search. Commercial symptom checkers and triage apps: cloud-connected, broad, aimed at well-resourced users, and always answer; one published evaluation reported symptom checkers gathered only 32% of relevant findings. LLM chat assistants and LLM triage projects: a GitHub search on 21 December 2026 returned 13 repositories matching "IMCI triage", all created in that year, typically relying on cloud or hybrid inference. They answer fluently but cannot cite a row, cannot refuse, and cannot be audited. None of the three groups can hand a district medical officer a decision trail.

**5. Ideal Customer Persona**

Primary user: a community health worker or midwife in a low-connectivity district, aged 25 to 45, phone-first, may carry a thermometer or pulse oximeter but no laboratory, often working alone, seeing 15 to 40 children a week, judged on whether she refers in time. Second user: the NGO clinical coordinator or district medical officer who is accountable for those decisions and needs an audit trail. Third: a ministry digital health unit. They choose tools on trust, cost and offline capability, not novelty; they cannot pay per query and cannot send patient data off the device.

---

## Tab 2 — Market Opportunity and Competitive Landscape

**6. AI Agent Functionality and Capabilities**

The agent asks one question at a time. It routes by age to one of the three implemented bands, then picks the next unanswered finding by how severe a rule it would unlock, and stops once the most severe rule that could still apply is settled — so a newborn with no movement reaches an urgent referral on one question. Any question may be answered "not measured", which never becomes a normal finding. Answers: age-based inputs per band. The fever band asks its gate question first — is fever present — and refuses if it is absent or not measured; if fever is confirmed it asks five general danger signs, stiff neck, measles now or within three months, mouth ulcers and their severity, eye signs, malaria risk setting, malaria test result, and another bacterial cause present. Output: a classification, a short action list, the rule ids that fired, their cited page and licence, and a decision record that can be copied or saved as plain text. Decisions are deterministic and fully specified by the rule pack, with no autonomy beyond it. One evaluation takes about 0.13 ms on a local device; no API call and no tokens, so marginal cost is zero. No external tools at runtime, no stored state.

**7. Target Market and Market Size**

TAM: every community health worker worldwide, 7.6 million (IHME global health workforce estimate for 2023, reported August 2026); at an assumed USD 20 per seat per year that is roughly USD 152 million a year. SAM: the subset in low- and lower-middle-income countries with unreliable connectivity; until we hold per-country data we use a planning assumption of 25 percent, about 1.9 million seats. SOM: first three years, one Malaysian district programme plus one NGO pilot, about 2,000 seats. The price is an assumption and is labelled as one; the workforce figure is sourced. The thing being sized is decision support, not device sales.

**8. Market Opportunity / Market Demand**

Demand is established as need, not yet as purchase. Ministries and NGOs already spend on IMCI training and printed charts, which is the budget line this supports. The unmet need is not the guideline, which exists, but its usable, auditable application at the point of first contact, by a worker who may be alone and offline. Scale indicators: 4.9 million under-five deaths in 2024, 7.6 million community health workers. What we do not have is a signed pilot, a letter of intent or a completed user interview, and we state that rather than imply demand we have not tested.

**9. Competitors**

(1) WHO IMCI chart booklet and its PDF — the incumbent, correct, free to read, poor to search, and its 2014 edition is all rights reserved. (2) Ada Health and WebMD symptom checkers — commercial, cloud-based, broad coverage, always answer, no row-level citation. (3) LLM-based triage projects on GitHub, metadata checked 21 December 2026 and code not read: Triageos/triageos (MIT, described as offline-first IMCI decision support, effectively a stub), Chisom-Umeh/ndu-triage (Apache-2.0, describes Firebase AI Logic hybrid inference), Ausamapta/Imci-triage (Swahili-first, no licence detected). Each answers; none we found publishes a rule-level audit trail or a tested refusal path.

**10. Key Differentiators and Unique Value Proposition**

Eight, in order: no generative model in the decision path; refusal as a first-class output, including a tested guard where an unevaluable severe rule blocks a milder answer; every answer prints rule id, source page and licence; one engine that swaps the clinical method per age band rather than applying one method to every age; zero network at runtime; zero marginal cost and local latency; a licence ledger with third-party sources excluded from the repository; coverage declared in a registry, currently three of five age bands implemented. The one-line position: everything else answers, Hede can decline and shows the row it decided from. The honest limit: the advantage today is mechanism, not evidence — 0 of 26 rules are clinically signed off and no patient has been tested.

---

## Tab 3 — Business Model and Commercial Strategy

**11. Go-to-Market Plan**

Twelve months, sequenced around a single constraint: the founder has limited mobility, so field work is done by partner staff. Months 1 to 3: clinical sign-off of all 26 rules across the three bands by one named clinician, then publication of the audit record. Months 4 to 6: one pilot with a community health worker network in Sabah, 20 to 30 users, paper-backed where phones are shared. Months 7 to 9: measure missed-emergency and over-referral rates against clinician review, publish the result whether or not it is flattering. Months 10 to 12: approach one NGO procurement channel and one ministry digital health unit with the pilot data. Channels: professional and NGO networks, no paid acquisition.

**12. Revenue Model**

Free individual tier: rule packs offline, no account, no data collected. Institutional licence: annual per-seat fee, priced by country income band, free at point of use in low-income settings, paid in middle- and high-income settings; this is the main line. Services: rule-pack authoring and clinical certification for institutions, priced per module. No per-query charge, because there is no server cost per query. No data monetisation of any kind. Profitability comes from near-zero marginal cost: the recurring cost is guideline transcription and clinician review, not compute. Price levels in section 7 are assumptions, not quotes. Open constraint recorded in the repository: the 2014 fever source is all rights reserved and the other two sources are CC BY-NC-SA, so a paid licence needs permission or re-drafting — a route-to-market decision is written and pending.

**13. Scalability and Future Development**

Scale by module, not by prompt. Each age band is a separate module with its own danger signs, thresholds and sources; three are built (newborn 2019, fever 2014, adult 2018) and each is transcribed from its own document. Next modules: child and adolescent 5 to 15 years, the pregnancy and postpartum overlay, then trauma from WHO-ICRC Basic Emergency Care. Every module requires three things before it ships: transcription checked against the page, clinician sign-off, licence clearance. Later features: thermometer and pulse oximeter readings only where the guideline gives a threshold; Bahasa Malaysia, English and Arabic interfaces; pictogram and spoken output for low literacy. The deterministic core does not change.

---

## Tab 4 — Technical Development and AI Architecture

**Checkbox: Development Approach** -> Full-Stack / Custom Development
**Checkbox: Technology Stack** -> Programming languages and frameworks
(Ticks reflect the build: HTML, CSS, JavaScript and Python. No LLM and no cloud infrastructure are used at runtime, so those options are left unticked deliberately.)

**14. AI Agent Architecture and Workflow**

Input: age, then the findings that band needs. Step 1, routing: age picks one band; an age outside a built band is refused by name. Step 2, question choice: the agent picks the unanswered finding that would unlock the most severe rule, and stops when the most severe reachable rule is settled. Step 3, validation: if a required fact is absent the result is "cannot tell", never a default. Step 4, derived facts: three-valued — a derived sign resolves only when the answers settle it, so an unknown stays unknown. Step 5, rule evaluation: each rule declares the facts it needs; a rule with a missing fact is recorded as unevaluable, not as false. Step 6, ranking: pink, then yellow, then green. Step 7, guard: if an unevaluable rule is more severe than the fired rule, the result becomes "cannot tell". Step 8, output: classification, actions, rule ids, source page, licence and sign-off status, plus a copyable decision record. No model, no network, no stored state.

**15. Data Sources and Integrations**

Three rule packs, each transcribed from one document: WHO IMCI Chart Booklet, March 2014, pages 5 and 8 (marked all rights reserved) for the fever band; WHO/UNICEF sick young infant chart booklet, 2019 (CC BY-NC-SA 3.0 IGO) for the newborn band; WHO-ICRC Basic Emergency Care, 2018 (CC BY-NC-SA 3.0 IGO) for the adult band. Transcriptions are paraphrased, citations are page pointers, the page text is hashed for drift detection, and the source PDFs are excluded from the repository. A provenance ledger records title, edition, ISBN, licence, pages read and permission status per document. At runtime: no API, no database, no analytics, no telemetry. Device readings are accepted only where a device exists and the guideline supplies a threshold.

**16. Testing, Performance and Reliability**

40 written vignettes cover the 26 rules and the refusal paths: 17 fever, 12 newborn, 11 adult. Invariants tested: a missing fact is not read as false; a more severe rule that cannot be evaluated blocks a milder answer; an age outside a band is refused; a chart whose entry sign is absent or unmeasured is refused; more information never weakens an answer. Python and JavaScript implementations agree on 45 of 45 cases and on 1,200 of 1,200 random partial-answer sets; the agent loop passes 39 of 39 tests; the Python suite runs 19 tests with 49 subtests; a fuzz run over 4,500 partial sets found 0 violations. Citations verify 25 of 26 rules with 0 problems, and an overlap check reports 0 of 672 strings at eight words. Measured on 23 December 2026: mean 0.13 ms per decision, p95 0.29 ms, 16,000 runs, 0 mismatches (audit/benchmark.json). Defects found during the build were fixed and recorded: 51 overlaps removed, a nested-loop guard rewritten, a three-valued dehydration sign corrected in the Python engine to match the browser, and an untreated "speech normal" control that read as abnormal and returned pink — renamed, inverted, two tests added. Not yet tested against patients, clinicians or field conditions; no accuracy claim is made, and the metrics that will be reported are missed-emergency rate and over-referral rate.

**17. Data Privacy, Security and Human Oversight**

No network, no account, no telemetry: input stays in the page and is gone when it closes. The threat model and the working risk file are in the repository (`review/submission/threat_model.md`, `risk_file.md`), including the hazards this build does not yet control. The served page carries a Content-Security-Policy in a meta tag (`default-src 'none'`, `connect-src 'none'`, scripts restricted to same-origin files plus a sha256 hash of its one inline registration script), generated by the build and checked by `tools/check_site.py`; the single-file copy has its own hash-only policy. The form view follows the agent path: every finding starts at "Not measured", with no pre-selected values. The site can be installed for offline use, and the service worker caches only its own static files. Human oversight is structural: every rule carries a clinical sign-off flag, the interface displays that flag, and the current build reports 0 of 26 signed off, so the banner reads "not clinically signed off" on every screen. Rules without sign-off may be shown for review but may not be used to advise. Every output is advisory — 100% of decisions need a health worker to act, 0% are auto-executed. The agent does not choose a drug or a dose; actions are protocol-level, such as refer urgently or start the first dose as the chart directs.
