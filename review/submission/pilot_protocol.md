# Hede — pilot protocol (pre-registered draft)

Version 0.1 · 23 December 2026 · **Status: not started. No partner has agreed.
No data has been collected.** This document exists so that the first pilot is
designed before anyone is recruited, and so that the measures cannot be chosen
after the results are seen.

## 1. Question

In the hands of community health workers who work without reliable connectivity,
does Hede change (a) the proportion of emergencies referred in time and (b) the
proportion of children referred who did not need referral, compared with the
paper IMCI chart the same workers use today — and does it survive an 8-week
district routine?

## 2. Setting and participants

- One district in Sabah, reached through the district health office.
- 20 to 30 community health workers or midwives who already use the IMCI charts.
- Written approval from the district health office; the founder does not travel
  (health constraint), so training and supervision are done by partner staff with
  the material in this repository.

## 3. Design

- **Pre-post, same workers, 8 weeks.** Four weeks of usual paper-chart practice,
  then one day of training, then four weeks with Hede on a phone that stays
  offline. A stepped-wedge design would be stronger and is the plan for a second
  site if the first is funded.
- Each assessment produces a Hede decision record (age, band, findings, decision,
  rule ids). Records carry no name, no address and no date of birth.
- **Reference standard:** two clinicians who did not see the Hede output
  independently label every sampled record as *emergency* or *not an emergency*
  from the same findings. Disagreements are resolved by a third clinician. The
  clinicians see the findings and the child's age, not the band's rule or the
  Hede classification.
- **Blinding:** the adjudicating clinicians are blind to arm. The analyst is not
  blind (the records show the arm); the analysis script is fixed in advance and
  committed before the data arrives.

## 4. Outcomes

Primary:

1. **Missed emergency rate** — emergencies (by adjudication) not referred, divided
   by all emergencies. Lower is better. A value above zero is an incident, not a
   result to report and move on from.
2. **Over-referral rate** — referrals that adjudication calls not an emergency,
   divided by all non-emergencies. Lower is better, but never at the cost of (1).

Secondary:

3. Time from first question to decision, measured from the timestamps the page
   records locally.
4. Refusal rate: proportion of assessments ending in `cannot_tell` or in a refusal
   from the chart gate (`chart_not_applicable`, `chart_not_confirmed`).
5. Weighted kappa between the two adjudicating clinicians.

## 5. Size, and why it is what it is

No power calculation is claimed, because there is no honest baseline rate for
missed emergencies in this setting that we hold. The target is **at least 200
assessments** across the 20–30 workers in four weeks, which is about two a day
per worker. That is enough to report counts with Wilson 95% intervals and to see
a missed-emergency rate above roughly 3%, not enough to compare two arms
statistically. It is presented as a feasibility and safety pilot, not as an
effectiveness trial. Stating the limit is part of the protocol.

## 6. Data handling

- Records stay on the device; nothing is uploaded. At the end of each week the
  worker writes out the decision records as plain text and hands them to the
  district supervisor; each record is a short text block, no identifiers.
- Paper only where phones are shared. One record per assessment, never one per
  child.
- Retained by the district for 12 months, then destroyed. The repository holds
  only aggregate counts, never a record.
- Wireless is off for the whole pilot; a phone with a data plan is not eligible.

## 7. Ethics and consent

- No patient-level identifiable data is collected, so the pilot is a service
  evaluation with anonymised records. If the district ethics committee decides
  otherwise, its decision governs.
- Health workers consent in writing after the one-day training; the consent script
  is the one in `review/submission/interview_kit.md`, adapted to the training day.
- Workers may stop using Hede at any time without giving a reason.

## 8. Stopping and escalation rules

1. **Any missed emergency attributed to a rule, a threshold or a refusal message**
   pauses that band the same week. The case is written up as an incident
   (`audit/incidents/`), the rule is amended with the source page, and the band
   restarts only after the clinician who signs the pack has seen the incident.
2. Two or more incidents in one band end the pilot for that band.
3. Lost or shared records of more than 5% of assessments end the pilot: the
   paper trail cannot be trusted to support the analysis.
4. No change to a rule during the pilot without recording the date and the reason
   in the incident log.

## 9. Analysis (fixed in advance)

- Missed emergency rate = 1 − (referred ÷ adjudicated emergencies), per band and
  overall, with Wilson 95% intervals.
- Over-referral rate = (referred − adjudicated emergencies) ÷ (assessments −
  adjudicated emergencies).
- Refusals reported as counts by reason, never merged with misses.
- Time per task: median and p95 from local timestamps, not the benchmark numbers.
- Any record where the Hede decision and the adjudicator disagree on severity is
  listed in full in the appendix.

## 10. What would make the pilot a success — and what would not

Success is a complete record, a report published whatever the direction, and at
least one rule change traceable to a real case. A pilot that reports only
"positive feedback" would be a failure of the protocol.

## 11. What is needed before it can start

| Step | Owner | Status |
|---|---|---|
| Named clinician signs the 25 rules | Heidi Philip to send the pack | not started |
| District health office agrees scope and supervision | Heidi Philip to ask | not started |
| Ethics position confirmed in writing | district | not started |
| Device check (one low-end Android, one older iPhone, offline only) | partner staff | not started |
| Analysis script committed before data arrives | Heidi Philip | not started |
