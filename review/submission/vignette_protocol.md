# Blinded vignette protocol

Purpose: answer the criticism that the rules and the test cases were written by
the same person. The set here is not independent and is not presented as such;
this protocol is how an independent set gets made and scored.

## Who writes it

A second author who has not seen the rule files: a clinician, a final-year
medical student, or a health worker with IMCI training. One author per set.
Name and role are recorded with the file.

## What they are given

- The cited source pages (the guideline the rule pack was transcribed from), not the rule pack.
- The output schema: the same keys the engine uses for a band (see `tests/cases.json` for an example of `base`, and `set` for the per-case overrides).
- One instruction: for each case, write the expected decision (pink / yellow / green / cannot tell / out of scope) from the guideline page alone, before running anything.

## Size and mix (50 cases minimum)

| Kind | Share | Why |
|---|---|---|
| Straightforward green | 30% | the common case |
| Yellow, treat and review | 20% | the ambiguous middle |
| Pink with one danger sign | 20% | the rule that must not be missed |
| Pink with the danger sign missing or unknown | 15% | the refusal path; expected "cannot tell" |
| Out of band (age 5–15, pregnancy) | 10% | expected refuse |
| Contradictory or implausible input | 5% | expected refusal or re-ask |

No case is copied from `tests/`. File stored as `tests/blinded/<author>-<date>.json`.

## How it is scored

```
python tools/score_vignettes.py tests/blinded/<author>-<date>.json
```

Reported: passed / total, by band, **missed emergencies** (expected pink, got a
milder answer), **over-referrals** (expected green or yellow, got pink). Both
are published, in both directions, whatever they show.

## What counts as a disagreement

First check the case against the source page, not against the engine: the page
is the reference. If the case misreads the page, it is corrected by its author
and the correction is recorded. If the rule misreads the page, the rule is
fixed, the review pack is regenerated, and the clinician who signed it is asked
to re-initial the page.

## Status

| | |
|---|---|
| Independent authors recruited | 0 |
| Cases written by a second author | 0 |
| Missed-emergency rate on an independent set | not measured |
