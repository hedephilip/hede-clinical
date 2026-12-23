# Intended use and regulatory position — one page

23 December 2026. A statement of intent, not a legal opinion; a regulatory
adviser should confirm before any clinical deployment.

## What Hede is for

A triage aid that helps a frontline health worker decide whether a child or an
adult needs urgent referral, using only observations they can make without a
laboratory. It returns a classification, an action list and the rule it used.

## What Hede is not for

- Not a diagnosis, and not a replacement for examination or clinical judgement.
- Not for choosing a drug or a dose. Actions are protocol-level: refer urgently, or first dose as the chart directs.
- Not for ages 5–15 years, not for pregnancy, and not for any finding the rule pack does not hold. In each case it refuses and says why.
- Not for use where a clinician is present and the guideline can be consulted directly.

## Who it is for

Community health workers, midwives and clinical officers working alone or in
low-connectivity settings. Every output is advisory; a health worker decides
and acts, and the record shows which rule was applied.

## Status of the rules

25 rules across three age bands, each transcribed from a named WHO document and
hash-checked against its page. **Clinician sign-off: 0 of 25.** Every screen
states that the rules are not clinically signed off. No patient testing has been
done and no accuracy claim is made.

## Regulatory position

- Hede is **not marketed or supplied as a medical device**. It is a reference and review aid, published with its source pages cited.
- If a health programme deploys it to influence referral decisions, the position is intended to be reviewed before use, with the programme's own clinical governance in the lead. Depending on the jurisdiction that may make it a regulated decision-support tool; that determination has not been made.
- No personal data is processed on a server. There is no account, no storage and no telemetry; findings stay in the page's memory.
- The source documents keep their own licences; the route to any paid tier is set out in `licence_route.md`.

## Reporting a wrong answer

There is no in-product reporting button yet. Until there is one, the route is
the repository issue tracker:

1. Open an issue titled `wrong answer: <rule id>` with the age band, the findings entered, the answer shown and the page it cited.
2. The rule is checked against the cited page first. If the rule or its transcription is wrong, the rule is removed from advice, corrected, the review pack is regenerated, and the clinician who signed it is asked to re-initial the page.
3. If the rule matches the page, the question asked is reviewed instead — a missing finding or a mislabelled option is the more common cause.

## Open items before a first pilot

- [ ] A named clinician signs the review pack (0 of 25 signed).
- [ ] Six to eight health-worker interviews, notes and changes recorded (0 of 6).
- [ ] A named clinical advisor and a named field partner (neither agreed yet).
- [ ] A written answer on the licence position, or a decision to stay on the free distribution route.
