# Clinician sign-off kit

What is needed to move "0 of 25 signed off" to a number a judge can trust. The
code reports the count from each rule's `clinical_signoff` field; nothing here
changes until a real clinician has signed.

## What the reviewer is asked to do

1. Read `review/Hede_clinical_review_pack.pdf` (26 pages: cover + one page per rule).
2. For each rule, tick **Agree / Disagree / Amend**, write any correction in the line provided.
3. Initial and date each page. Sign the cover.
4. Return the PDF (or a scan) by email.

Time asked: about 90 minutes for all 25 rules; the reviewer may sign one band at
a time (newborn 9, fever 10, adult 6).

## What the signature covers

- The rule fires on the findings it lists, under the stated condition.
- The classification and the action list are what the cited guideline says for that row.
- The rule text is a fair paraphrase of that page, not a misreading.

It does **not** cover the software, the interface wording, or whether the system
is fit for clinical use. Those stay out of scope and are stated as such.

## Cover note to send (English)

> Subject: Hede — request to review 25 triage rules against their cited WHO pages
>
> Dear Dr ______,
>
> I have built an offline triage aid that returns a cited decision from the WHO
> IMCI sick young infant (2019) and IMCI Chart Booklet (2014) charts and the
> WHO-ICRC Basic Emergency Care (2018) ABCDE table. It is deterministic, makes
> no diagnosis and chooses no drug or dose.
>
> It currently states on every screen that none of its 25 rules has been
> reviewed by a clinician. I would like that to change, and I am asking you.
>
> Attached is a 26-page pack: one page per rule, with the rule's condition,
> classification, actions and the page it was transcribed from. Could you tick
> agree, disagree or amend on each page and initial it? About 90 minutes in
> total, or one age band at a time if that is easier.
>
> If you disagree with a rule it is removed from advice until corrected — it will
> not be softened or kept with a caveat.
>
> Heidi Philip

## Return record (what gets recorded, and where)

For each signed rule, update `rules/<module>.json`:

```json
"clinical_signoff": {"signed": true, "reviewer": "<full name>", "role": "<role>", "date": "YYYY-MM-DD", "amended": false}
```

Then, and only then:

- `rules/registry.json` counts are refreshed from the rule records,
- the site's "0 / 25" badge and the deck's slide 6 are rebuilt from the repo,
- the signed page is committed next to the email, so the claim is auditable.

An "amend" answer means: correct the rule, re-run tests, regenerate the review
pack, send the corrected page back to the same reviewer. The rule is not marked
signed until the corrected version is initialled.

## Status

| | Count |
|---|---|
| Rules ready for review | 25 |
| Reviewers approached | 0 |
| Reviewers agreed | 0 |
| Rules signed | 0 |
