# Demo shot list — record on this laptop

2:00, six takes, 1280×720. Checked 23 December 2026 against site build
`cd8ccae8956d`. Companion to `demo_video_script.md` (same words, same clocks).
Everything here is a click you can make in Chrome or Edge on the Surface.

## A. Before the first take (five minutes)

1. Browser: Chrome or Edge, new window (`Ctrl+N`), one tab. Close mail and chat.
2. Open <https://hedephilip.github.io/hede-clinical/>, wait 10 seconds so the service worker caches its 11 files.
3. **Test offline once, unrecorded**: Wi-Fi off → `F5` → the page must still load → Wi-Fi on. If it shows "No internet", close the tab, reopen the URL, wait 10 s, test again.
4. Zoom to 100 %: `Ctrl+0`.
5. Window: maximise, or drag to roughly 16:9 at least 1280 wide. Full screen (`F11`) is fine — the assembler letterboxes.
6. Silence: Notifications → Do not disturb; quit Teams / WhatsApp desktop / Outlook.
7. Recorder: **Xbox Game Bar**. `Win+Alt+R` starts and stops; files land in `Videos\Captures`. For silent screen takes set Game Bar → Settings → Capturing → audio off; you add voice afterwards (section D).
8. Confirm the build: open the judge demo once. If the on-screen banner still says "with the most abnormal option", the live site is the older build — hard reload (`Ctrl+F5`) and check again.
9. Narration goes on your phone or a second screen. Read slowly; a pause is better than a rush.

## B. Takes at a glance

| Take | File | Clock | Slot | Start URL | What happens |
|---|---|---|---|---|---|
| 1 | `T1.mp4` | 0:00–0:55 | 55 s | base URL | chip → question → "none" → PINK → decision record → Copy → trace |
| 2 | `T2.mp4` | 0:55–1:10 | 15 s | base URL + `#demo=unknown` | 15 "Not measured" → cannot tell |
| 3 | `T3.mp4` | 1:10–1:22 | 12 s | base URL + `#demo=unimplemented` | 10-year-old refused |
| 4 | `T4.mp4` | 1:22–1:40 | 18 s | base URL, then Wi-Fi off | reload from cache → chip → "none" → PINK, offline |
| — | `T5.png` | 1:40–1:52 | 12 s | no recording | copy `deck/preview-run3/Slide7.PNG` (slide 6, metrics) |
| — | `T6.png` | 1:52–2:00 | 8 s | no recording | copy `deck/preview-run3/Slide14.PNG` (closing) |

Put all six files in `C:\Users\Surface Pro 7 Plus\Videos\Captures` and name them exactly `T1.mp4` … `T4.mp4`, `T5.png`, `T6.png`.

## C. Take by take

### Take 1 — 55 s — "Pink on one question" (0:00–0:55)

Start: new tab at <https://hedephilip.github.io/hede-clinical/> (no hash).

| Clock | Do | Should be on screen |
|---|---|---|
| 0:00 | `Win+Alt+R`. Leave the home page still for 3 s. | "One system. A different clinical method for every age." |
| 0:03 | Move the cursor to **Newborn · 5 days** and click. | "Step 2 · Birth up to 2 months" with the question **Movement** and three options plus Not measured |
| 0:10 | Hold. Let the reader see the question. | same |
| 0:19 | Click **none**. | red card: **pink / Serious bacterial infection or very severe disease**, five actions, citation line `IMCI-NB-001 · WHO/UNICEF … 2019, p.5 · chart 1, PSBI row · CC BY-NC-SA 3.0 IGO`, meta row `asked 1 · sign-off no` |
| 0:32 | Hold on the card. | same |
| 0:37 | Click **Decision record** to open it; click **Copy** (button confirms). | the record text visible, Copy flashes |
| 0:45 | Click **How the agent got here · 3 tool calls** to open the trace; scroll a few lines. | trace rows with tool names |
| 0:53 | Stop `Win+Alt+R`. | — |

Say: "This is Hede, an offline triage agent for health workers with no signal. A five-day-old baby. The health worker can see only one thing: the baby is not moving. Hede asks one question." … "One finding. Serious bacterial infection: refer urgently, first dose of antibiotics. Rule IMCI-NB-001, page five of the 2019 sick young infant chart. No laboratory, no doctor, no network." … "It prints the rule, the page and the licence, and a decision record a supervisor can read. No model: the decision path is seven kilobytes of rules."

Retake if: a "judge demo" banner appears (you loaded a `#demo` URL instead of clicking), the cursor sits on the citation line, or the card is not PINK.

### Take 2 — 15 s — "Cannot tell" (0:55–1:10)

Start: new tab at <https://hedephilip.github.io/hede-clinical/#demo=unknown>. The page fills itself in and lands on the grey card within a second or two.

Should be on screen: banner "Demo: the findings were filled automatically to show the path. Nothing here is a real patient." · kicker "Step 3 · decision · judge demo" · tag **Cannot tell** · **Escalate — this build will not guess** · "Some findings were not measured. A missing finding is never read as a normal one." · cite `inputs_missing · band … · route: refer to a health worker` · chips "Movement: Not measured" and the rest · meta `asked 15`.

Say: "Now every finding is skipped. Hede does not default to normal: fifteen not measured, and it answers cannot tell."

Retake if: the card says anything but Cannot tell, or `asked` is not 15.

### Take 3 — 12 s — "Refused by name" (1:10–1:22)

Start: new tab at <https://hedephilip.github.io/hede-clinical/#demo=unimplemented>.

Should be on screen: tag **Refused** · **Not answered — referred to a health worker** · "Child and adolescent 5 to 15 years is declared but not implemented. I will not approximate it with another band's rules." · cite `band_not_implemented · no rule set was borrowed for this age`.

Say: "A ten-year-old is refused by name. That band is not built, and it will not borrow another band's rules."

### Take 4 — 18 s — "No signal" (1:22–1:40)

1. New tab at the base URL (online). Wait 3 s.
2. `Win+Alt+R`. Show the home page for 2 s.
3. Wi-Fi **off** (click the network icon in the taskbar → Wi-Fi off).
4. `F5`. The page must reload from the cache.
5. Click **Newborn · 5 days**, then click **none**.
6. Hold 2 s on the PINK card. Stop recording. Wi-Fi back on.

Say: "With Wi-Fi off it still runs: the page is cached on the device. Same question, same answer, no network."

Retake if: the browser shows its offline error page, or the chip does nothing (the worker was not installed — redo step A.3).

### Take 5 and Take 6 — no recording

Copy the two stills, already 1280×720:

```
copy C:\dev\hede-clinical\deck\preview-run3\Slide7.PNG  "%USERPROFILE%\Videos\Captures\T5.png"
copy C:\dev\hede-clinical\deck\preview-run3\Slide14.PNG "%USERPROFILE%\Videos\Captures\T6.png"
```

Say over T5: "Twenty-five rules, three age bands, under a tenth of a millisecond per decision, nothing per task. Every test and every failure we fixed is in the repository."

Say over T6: "It is not signed off by a clinician yet, and it says so. Try it: hedephilip.github.io, slash hede-clinical."

## D. Assemble (one command)

```
cd C:\dev\hede-clinical
pwsh -NoProfile -File .\tools\assemble_demo.ps1
```

It checks each take is long enough, trims to 55 / 15 / 12 / 18 / 12 / 8 s, scales and letterboxes to 1280×720, joins them, and writes `C:\Users\Surface Pro 7 Plus\Videos\Hede_demo_2min.mp4`. Tested: 120.0 s, 1280×720, 30 fps. If a take is short it stops with, for example, "T1 is 41.3s, needs 55s. Re-record it 13.7s longer."

Voice, plan B (easier than talking while clicking): record one voice pass in Voice Recorder or on your phone while watching the assembled silent video, save as `voice.m4a`, then:

```
pwsh -NoProfile -File .\tools\assemble_demo.ps1 -Voice "$env:USERPROFILE\Videos\voice.m4a"
```

If the voice runs past 2:00 the script warns and cuts at 2:00 — read the closing line earlier rather than faster.

## E. Afterwards

- Watch the 2:00 file once end to end with sound. Check the clock at each cut against section B.
- Upload to YouTube or Vimeo as **unlisted**, wait for processing, copy the link.
- Replace the dashed placeholder on slide 4 of `deck/Hede_pitch_deck.pptx` with the video, and put the link in the portal.
- Re-record only if a number on the slides changes (slide 6 and 7 are regenerated from the repo).

## F. If it goes wrong

| Symptom | Cause | Fix |
|---|---|---|
| "No internet" after `F5` with Wi-Fi off | worker never installed | online: reopen URL, wait 10 s, repeat A.3 |
| Age chip does nothing offline | page opened offline before it was cached | same fix |
| "judge demo" banner in Take 1 | started from a `#demo` link | start from the plain URL and click |
| Text looks soft | window recorded below 1280 wide | maximise the window before recording |
| Script stops: "T1 is … needs 55s" | take too short | re-record that take, leave 2 s of slack at the start |
| Voice drifts late | started the pass after the video was already playing | restart both together; offset in Clipchamp if needed |
