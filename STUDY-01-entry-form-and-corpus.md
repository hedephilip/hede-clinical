# Study 01 — What the entry form actually demands, and what the clinical corpus actually is

Date: 21 Dec 2026. Sources: entry form read in the user's logged-in Chrome (Awards Platform); guideline pages fetched this session. Status labels: **[V]** verified this session, **[K]** known but not re-verified this turn, **[?]** not checked, treat as unconfirmed.

---

## Part 1 — Entry form anatomy [V]

- Host: `create-ai-agents-championship.awardsplatform.com` (Award Force). Page title `Edit entry | My entries | Create AI Agents Championship`.
- Form name: `Create AI Agents Championship Submission Form`. Entry already exists: `Hede`.
- Global notices: **"All questions must be answered, unless marked optional."** and **"Only English will be accepted. Any other language will result if the entry being void."**
- No character/word counters, no maxlength, no file-size limits displayed.

**Eight tabs**

| # | Tab | Slug |
|---|---|---|
| 1 | Start here | kNgmVBYP |
| 2 | Participant Information | pGOdpdrk |
| 3 | AI Agent Concept and Solution | OdVBMaYy |
| 4 | Market Opportunity and Competitive Landscape | wzKEraPy |
| 5 | Business Model and Commercial Strategy | DvMWWEeb |
| 6 | Technical Development and AI Architecture | WVpwMpxJ |
| 7 | Submission Materials | LaGonVrG |
| 8 | Terms & Conditions | JYdKOmyy |

**Already filled:** Category; AI Agent Business Name = Hede; award category = Best Societal AI Agent; Industry = Healthcare & Life Sciences; Main Contact = HEIDI PHILIP; email; based = International Participant; team members = 1.

**Empty, required:** 42 Team Members cells (7 columns x 6 rows); 21 rich-text answers across tabs 3-6; both checkbox groups; Video Pitch option; Pitch Deck file; T&C checkbox.

**The 21 written answers, in order**

Tab 3 — AI Agent Concept and Solution (5): Business Description / Hook (2-3 sentences); Problem Statement; Proposed Solution; Existing Solutions; Ideal Customer Persona.

Tab 4 — Market Opportunity and Competitive Landscape (5): Functionality and Capabilities (incl. "How long does it take to perform 1 action? How much does it cost for the AI agent to do 1 action?"); Target Market and Market Size (explicitly asks for **TAM / SAM / SOM**); Market Opportunity / Demand; Competitors (**"Who are your three main competitors?"**); Key Differentiators / USP.

Tab 5 — Business Model and Commercial Strategy (3): Go-to-Market Plan (next 12 months); **Revenue Model** (subscription, pay-per-use, licensing, commission...); Scalability and Future Development.

Tab 6 — Technical Development and AI Architecture (2 checkbox groups + 4 answers): Development Approach (Full-Stack/Custom, Low-Code, No-Code, Hybrid); Technology Stack; Architecture and Workflow; Data Sources and Integrations; Testing, Performance and Reliability; Data Privacy, Security and Human Oversight.

Tab 7 — Submission Materials: Video Pitch + Demo Video (required, `Direct Upload` or `Via Link/URL`); Pitch Deck (required, `.ppt`/`.pptx`); Prototype Link (optional — **"Ensure that the link is accessible for evaluation till the announcement of the Semi-finals (29th Jan)"**); Prototype Login Credentials (optional); Technical Documentation (optional, PDF).

Tab 8 — T&C: same 12 clauses plus the "without any restriction" acknowledgment, verbatim as pasted.

**Read-across.** This is a startup business-case form, not a clinical one. Four of the 21 answers (TAM/SAM/SOM, three named competitors, revenue model, GTM) have no answer today and cannot be invented — they need research or an explicit, defensible "not applicable / pre-revenue" position. The only clinical-quality question is "Testing, Performance and Reliability".

---

## Part 2 — Clinical corpus, by function not by title

**Tier A — triage and danger signs, written for a non-physician user**
- WHO IMCI Chart Booklet, March 2014, 80 pp, ISBN 978 92 4 150682 3 [V] — assessments, classifications, treatment charts for under-5.
- WHO IMCI: management of the sick young infant aged up to 2 months (2019) [K] — separate young-infant charts, distinct danger signs.
- WHO-ICRC Basic Emergency Care: approach to the acutely ill and injured (2018) [V] — systematic first assessment for time-sensitive conditions, adults and children.
- ETAT (Emergency Triage Assessment and Treatment) for children — referenced by the BEC page [K].

**Tier B — treatment protocols for resource-limited settings**
- MSF Clinical Guidelines: Diagnosis and Treatment Manual (site live at medicalguidelines.msf.org; the direct PDF link tried returned 404) [V partial] — dispensary/primary-hospital level.
- WHO Pocket Book of Hospital Care for Children, 2nd ed. [K].
- National standard treatment guidelines (e.g. South Africa IMCI 2022 chart booklet surfaced in search) [V partial].

**Tier C — structured, digital-ready representation**
- WHO SMART Guidelines: `github.com/WorldHealthOrganization/smart-base` (L2 DAK content + L3 FHIR), `smart-dak-srv` (surveillance DAK), authoring SOP at smart.who.int [V] — the pattern for rule-as-data with citations.

**Tier D — dosing reference**
- WHO Model List of Essential Medicines (adult + children) [K].

**Tier E — later modules**
- mhGAP (mental health in primary care), maternal/newborn care guides, nutrition/MUAC protocols [K].

---

## Part 3 — Licence position (the practical blocker) [V on one document]

The IMDb-style assumption that WHO material is freely reusable is wrong. The IMCI 2014 chart booklet page states:

> **Copyright: World Health Organization 2014 - All rights reserved**

So every document must be checked individually: some WHO products are CC BY-NC-SA 3.0 IGO, this one is all rights reserved. Consequences:

1. A rule transcribed from an all-rights-reserved chart cannot be redistributed inside a product without permission.
2. NC licences collide with the form's Revenue Model question — a commercial answer needs permission or a clean-room rewrite derived from guidance rather than copied text.
3. Licence clearance per document is therefore a prerequisite of the rule base, not an afterthought: title, edition, ISBN, licence line, permission status.

---

## Part 4 — What no guideline will give us

- No guideline supplies a lay-person symptom-to-diagnosis algorithm. All of them assume a trained user who can examine.
- No guideline sanctions prescribing by an unsupervised family member; IMCI's target user is a first-level health worker.
- No guideline fixes a device threshold for an uncalibrated phone-only reading.
So the clinical content is an **adaptation** with a named clinical owner, and its public claims stay inside triage-and-route.

---

## Part 5 — Reading queue

1. IMCI 2014 + sick young infant 2019 (the under-5 demo slice)
2. WHO-ICRC BEC 2018 (triage across ages)
3. ETAT
4. MSF guidelines (treatment, conflict settings)
5. WHO EML / EMLc (dosing)
6. WHO DAK / smart-base (structure)
7. mhGAP, maternal care, nutrition — later modules

---

## Part 6 — Decisions this study leaves open

- Entry decision (a standing note from 3 Dec says no prizes; the form is now being filled).
- Whether the repo is public before 4 Jan — clause 10 warranty wording.
- Which slice the demo shows (proposal: child under 5 with fever).
- Who is the named clinical reviewer.
