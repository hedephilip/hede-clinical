# Interview notes

This folder is empty on purpose: no health worker has been interviewed yet, so
`tools/interview_notes.py` counts zero and slide 7 of the deck says "0 of 6".

## How a session is recorded

1. Hold the session using `review/submission/interview_kit.md` (consent script,
   six questions, note template, 30 minutes).
2. Save one file per session as `review/interviews/session-01.md`, `session-02.md`, and so on.
3. A session is counted only when `consent: yes` and a `quote:` are present, so a
   note without permission to quote never reaches the deck by accident.

## File template

```
role: community health worker
setting: Kota Kinabalu district
date: 2026-12-28
consent: yes
quote: "I would not trust a green answer without a temperature."
change: the green wording was rewritten; the question order was not changed
```

- Keep the quote verbatim, in the language it was said. Translate only beside it.
- `change:` is one line: what the session caused, or `no change` if it caused none.
- One file per person. Do not merge two workers into one note.
- Do not record names, phone numbers or anything identifying a patient.

## What the deck does with them

`python deck/build_deck.py` runs `tools/interview_notes.py`; slide 7 shows the
count against the target of six. Until a note exists the slide states that the
sessions have not happened. Quotes are added to the slide by hand once the
sessions are recorded — the parser supplies the count, not the layout.

Check the count at any time with:

```
python tools/interview_notes.py
```
