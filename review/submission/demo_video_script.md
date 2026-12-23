# Demo video script — 2:00, eight shots in six takes

Screen recording of the live site at 1280×720, no cuts that hide the work.
Click-by-click instructions, expected on-screen text and retake cues are in
`demo_shot_list.md`. Deep links used: `#demo=unknown`, `#demo=unimplemented`
after the live, hand-clicked run.

| Take | Clock | Slot | On screen | Voice |
|---|---|---|---|---|
| 1 | 0:00–0:19 | 19 s | Home page; click **Newborn · 5 days**; the Movement question appears | "This is Hede, an offline triage agent for health workers with no signal. A five-day-old baby. The health worker can see only one thing: the baby is not moving. Hede asks one question." |
| 1 | 0:19–0:43 | 24 s | Click **none** → PINK card; citation `IMCI-NB-001 · WHO/UNICEF 2019, p.5`; meta `asked 1` | "One finding. Serious bacterial infection: refer urgently, first dose of antibiotics. Rule IMCI-NB-001, page five of the 2019 sick young infant chart. No laboratory, no doctor, no network." |
| 1 | 0:43–0:55 | 12 s | Open **Decision record**, click **Copy**, open **How the agent got here · 3 tool calls** | "It prints the rule, the page and the licence, and a decision record a supervisor can read. No model: the decision path is seven kilobytes of rules." |
| 2 | 0:55–1:10 | 15 s | `#demo=unknown`: fifteen findings filled as Not measured → grey **Cannot tell** card | "Now every finding is skipped. Hede does not default to normal: fifteen not measured, and it answers cannot tell." |
| 3 | 1:10–1:22 | 12 s | `#demo=unimplemented`: **Refused** — "Not answered — referred to a health worker" | "A ten-year-old is refused by name. That band is not built, and it will not borrow another band's rules." |
| 4 | 1:22–1:40 | 18 s | Wi-Fi off, `F5`, page reloads from cache; chip → **none** → PINK again | "With Wi-Fi off it still runs: the page is cached on the device. Same question, same answer, no network." |
| 5 | 1:40–1:52 | 12 s | Still: slide 6, metrics | "Twenty-five rules, three age bands, under a tenth of a millisecond per decision, nothing per task. Every test and every failure we fixed is in the repository." |
| 6 | 1:52–2:00 | 8 s | Still: closing slide | "It is not signed off by a clinician yet, and it says so. Try it: hedephilip.github.io, slash hede-clinical." |

Narration is 188 words, about 80 seconds of speech inside 120 seconds of video:
the pauses are where the screen does the talking.

## Recording checklist

- 1280×720, browser at 100 % zoom, no bookmarks bar, no notifications, one tab.
- Turn Wi-Fi off for real at 1:22; do not simulate it.
- The two demo cards say on screen that the findings were filled automatically. Do not hide that; it is why the hand-clicked run comes first.
- Speak the rule id and page number exactly as shown. If the number changes in a later build, re-record.
- Export MP4 (H.264), 1280×720, **120.0 s**; `tools/assemble_demo.ps1` does the trim, the scale and the join, and refuses a take that is too short.
- Upload unlisted to YouTube or Vimeo, then paste the link on slide 4 and in the portal.

## Words to avoid

"Accurate", "clinically validated", "diagnoses", "replaces the chart". Hede
returns a cited classification and refuses when it cannot tell.
