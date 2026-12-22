# Hede — AI Agent Business Canvas

12 sections, 4 questions each, as printed in the championship guide. Answers at
commit `9c7abd1`, 22 December 2026. Sourced figures and planning assumptions are
labelled as such.

## 1. Problem

- **What specific problem does your agent solve?** It turns observations a frontline worker can make into a defensible referral decision, with the rule and page behind it.
- **Who experiences it, and how often?** Community health workers and midwives seeing 15–40 sick children a week; at each first contact they must separate treat from refer.
- **What does this cost in time or money?** A missed emergency costs a life; a needless referral costs a family a day's travel and a hospital bed. Neither has been measured by us yet.
- **What evidence confirms the problem exists?** 4.9 million under-five deaths in 2024, 2.3 million newborn (UN IGME, via WHO, 18 March 2026); a 2025 meta-analysis of 83 studies put generative AI diagnostic accuracy at 52.1%, below expert physicians (npj Digital Medicine 8:175).

## 2. Market opportunity

- **How large is the addressable market?** 7.6 million community health workers worldwide (IHME, 2023).
- **What evidence shows demand?** Need is evidenced (4.9 million deaths; existing IMCI training budgets). Purchase is not: no interviews, no signed pilot.
- **TAM, SAM, SOM?** TAM 7.6 million seats ≈ USD 152 million a year at an assumed USD 20 per seat; SAM ≈ 1.9 million seats (25% planning assumption for low- and lower-middle-income countries with unreliable connectivity); SOM ≈ 2,000 seats in three years.
- **Which segment first?** One Sabah district health office and one NGO clinical network.

## 3. Solution

- **What task does the agent complete end to end?** One triage decision: age → band → findings → classification, actions, citations, or a refusal.
- **Why an agent instead of an app or chatbot?** It chooses which question to ask next and when to stop, calls the rule engine as a tool, and refuses when the rules cannot settle the case — a form cannot decide it has enough.
- **What triggers it and what does it deliver?** Age entry; delivers a pink/yellow/green classification with actions, a rule id per answer, and a copyable decision record.
- **What already works in the prototype?** Three bands, 25 rules, offline install, single 84 KB file, 37 vignettes, parity 42/42 and 1,200/1,200 partial sets, agent 26/26.

## 4. Current solutions

- **How do users solve this today?** With the WHO IMCI chart booklet on paper or PDF, or by memory and habit.
- **What tools, processes or workarounds exist?** National IMCI training, wall charts, pocket cards; cloud symptom checkers; a few LLM triage demos on GitHub.
- **Where do they fall short?** Paper is slow to search and leaves no trail; checkers always answer and need connectivity; LLM demos cannot cite a row or refuse.
- **What would make users switch?** A cited answer in milliseconds that works with no signal, and a refusal they can trust.

## 5. Target audience

- **Who benefits directly?** The child and the household first; the health worker who must decide.
- **Who uses it, and who pays?** Health worker uses it; NGO programme or district health office pays; district medical officer decides.
- **Which communities are targeted?** Low-connectivity districts in Sabah, then low- and lower-middle-income countries.
- **How will you reach the first users?** Through one district health office and one NGO network, trained in person or by partner staff.

## 6. Ideal customer persona

- **Describe your ideal user and their daily tasks.** A community health worker, 25–45, phone-first, 15–40 sick-child contacts a week, no lab, alone.
- **What frustrations or constraints?** Shared phones, prepaid data, no signal, time pressure, judged on whether she refers in time.
- **How frequently would they use the agent?** Several times a week; in a busy week, several times a day.
- **What proof do you have from real users?** None yet. Six interviews are planned; the guide and consent script exist.

## 7. Key differentiators

- **What makes it hard to replace?** A clinician-signed, licence-cleared module library with an audit corpus — not the code, which is MIT and brief.
- **What unique data, workflow or capability?** Page-hashed citations, three-valued derived signs, the unevaluable-blocks-milder guard, and one engine swapping method per age band.
- **How is it better than alternatives?** It prints the row it decided from, refuses when a finding is missing, and runs with no network.
- **How will you demonstrate measurable value?** Missed-emergency and over-referral rates against clinician review, published in both directions.

## 8. Competitors

- **Direct and indirect competitors?** WHO IMCI paper charts; cloud symptom checkers; LLM triage projects on GitHub.
- **Their strengths and limitations?** Charts are correct but slow and without a trail; checkers are broad but connected; LLM demos are fluent but unauditable.
- **How do features, costs and outcomes compare?** See deck slide 8; the comparison is by published design, not a head-to-head test.
- **Sustainable competitive edge?** Signed rule packs plus a published error record — slow to copy, hard to fake.

## 9. Go-to-market plan

- **How will you acquire the first customers?** One district health office and one NGO, through existing IMCI training relationships.
- **Which channels and partnerships?** Professional networks, NGO programmes, district training sessions. No paid acquisition.
- **6–12 month launch plan?** Sign rules (months 1–3), pilot 20–30 users (4–6), measure honestly (7–9), procurement (10–12).
- **How will you measure adoption and retention?** Assessments per worker per week, share of interviews completed, refusals read and acted on, clinician spot-check of 20 records a month.

## 10. Commercial model

- **Who pays, for what unit, at what price?** NGO or district pays an annual per-seat institutional licence, priced by country income band; USD 20 per seat/year is an assumption.
- **What does one task cost, including retries?** USD 0.00 marginal: no model, no server, no API; 0.07 ms mean per decision.
- **How do usage and volume affect margin?** Cost does not scale with volume; the recurring cost is transcription and clinician review.
- **How will you fund or sustain it?** Services (rule-pack authoring, clinical certification) and sponsored deployments; grant funding for the pilot.

## 11. Operational and agent model

- **Which models, tools and data?** No model. Three local tools, three rule packs, hashed citations.
- **Workflow and approval points?** Route → ask → evaluate → guard → print; every output advisory; 0 of 25 rules signed, so every screen says not signed off.
- **How are user data and access protected?** No account, no storage, no telemetry; findings live in page memory.
- **What tests, failures and retests prove reliability?** 37 vignettes, parity 42/42, partial sets 1,200/1,200, agent 26/26, fuzz 4,500 sets 0 violations; failures fixed: overlapping row text, nested-loop guard, three-valued dehydration sign, speech control default.

## 12. Key partners and scale

- **Which partners or platforms are essential?** A named clinician reviewer; one district health office; one NGO; WHO as licensor or the source of a commercially licensable edition.
- **What dependencies and risks?** Source licences (2014 all rights reserved; others CC BY-NC-SA); no sign-off yet; solo founder; no pilot.
- **How will you handle more users and requests?** Static files on a CDN; cost is flat; growth is per module, each needing a clinician and a licence.
- **What resources and milestones come next?** Clinician signature, six interviews, one pilot, a licence decision, then the 5–15 band.
