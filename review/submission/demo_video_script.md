# Demo video script — 2:00, 280 spoken words

Screen recording of the live site at 1280×720, no cuts that hide the work.
Record in one take if possible; if a step is slowed or trimmed, label it on
screen. The same file is embedded on slide 4 of the deck and played inside the
pitch video at 0:00–2:00.

Deep links used below (open before recording, no typing on camera):
`https://hedephilip.github.io/hede-clinical/#age=5days`
then `#demo=unknown`, then `#demo=unimplemented`.

| Time | On screen | Voice |
|---|---|---|
| 0:00–0:22 | Home page, cursor on "5 days" chip, then the first question appears | "This is Hede, an offline triage agent for health workers with no signal. A five-day-old baby, and the health worker can see only one thing: the baby is not moving. Hede asks one question." |
| 0:22–0:46 | Answer "Movement: none" → PINK card, citation line `IMCI-NB-001 · WHO/UNICEF 2019 p5`, decision record opens | "One finding. Serious bacterial infection, refer urgently, first dose of antibiotics. Rule IMCI-NB-001, page five of the 2019 sick young infant chart. No laboratory, no doctor, no network." |
| 0:46–1:16 | Click "New assessment", age 5 days, skip every question → grey CANNOT TELL card; then open `#demo=unimplemented` (10-year-old) | "Now every finding is skipped. Hede does not default to normal. It returns cannot tell, because one danger-sign rule was left unevaluated. And a ten-year-old is refused by name: that age band is not built, and Hede will not borrow another band's rules." |
| 1:16–1:40 | Open "Decision record" → Copy; scroll the trace showing three tool calls; then open the offline copy by turning Wi-Fi off and reloading | "It prints the rule, the page and the licence, and a decision record a supervisor can read. No model runs here: the decision path is seven kilobytes of rules. With the phone in flight mode it still works — the page is cached on the device." |
| 1:40–1:52 | Slide: 25 rules, 3 bands, 0.07 ms, $0.00 per task; 37 vignettes | "Twenty-five rules across three age bands, a mean 0.07 milliseconds per decision, nothing per task. Every test and every failure we fixed is in the repository." |
| 1:52–2:00 | Closing frame: URL and repository, "0 of 25 rules signed off — stated on every screen" | "It is not signed off by a clinician yet, and it says so. Try it: hedephilip.github.io, slash hede-clinical." |

## Recording checklist

- 1280×720, browser at 100% zoom, no bookmarks bar, no notifications, no personal tabs.
- Set the machine to airplane mode before the 1:16 mark; do not simulate it.
- The demo is labelled automatic on screen by the site itself; do not hide that.
- Speak the rule id and page number exactly as shown. If the number changes in a later build, re-record.
- Export MP4 (H.264), under 2:00 by a second or two, no music under the voice.
- Upload unlisted to YouTube or Vimeo, then paste the link on slide 4 and in the portal.

## Words to avoid

"Accurate", "clinically validated", "diagnoses", "replaces the chart". Hede
returns a cited classification and refuses when it cannot tell.
