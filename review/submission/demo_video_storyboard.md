# Hede — 2:00 demo video: script, storyboard and production plan

Final plan used to produce `docs/media/hede-demo-2min.mp4`. 1280×720, 25 fps,
H.264 + AAC, exactly 120.0 s. Voice: recorded actor-style narration
(Gemini TTS voice Charon, English), one speaker throughout. No claim in the narration exceeds the repository: 26 rules,
3 of 5 bands, 0 of 26 signed, 84 KB single file, 0.13 ms mean.

## Structure — seven scenes, 120 seconds

| # | Clock | Len | Scene | Visual direction | Narration (cue start) |
|---|---|---|---|---|---|
| 1 | 0:00–0:06 | 6 s | **Title — depth stack** | 3D scene: dark green stage, perspective floor grid, "HEDE" built from five stacked text layers (extrusion) rotating slowly on Y, gold accent line, three floating cards in Z-space: treat and review / refer urgently / cannot tell | "This is Hede: an offline triage agent for health workers with no signal." (0.6) |
| 2 | 0:06–0:51 | 45 s | **Live: newborn, 5 days** | Real screen capture of the built site: home → chip "Newborn · 5 days" → question "Movement" → answer "none" → PINK card citing IMCI-NB-001 p.5 → decision record opened and copied → agent trace | 6.5 "A five-day-old baby…" · 14 "Hede asks one question…" · 24 "Rule IMCI-NB-001…" · 33 "It prints the rule…" · 41 "No model. No network…" |
| 3 | 0:51–1:03 | 12 s | **Live: nothing measured** | Real capture `#demo=unknown`: fifteen findings Not measured → grey "Cannot tell" card | 51.5 "Every finding skipped…" |
| 4 | 1:03–1:13 | 10 s | **Live: a band that is not built** | Real capture `#demo=unimplemented`: 10-year-old → "Refused — Not answered, referred to a health worker" | 63.5 "A ten-year-old is refused by name…" |
| 5 | 1:13–1:29 | 16 s | **Live: network off** | Real capture: page cached, browser offline, reload from cache, chip → none → PINK again | 73.5 "With the network off it still runs…" |
| 6 | 1:29–1:43 | 14 s | **3D metrics floor** | 3D scene: three extruded columns rising from the grid (26 rules, 3 bands, 0.13 ms), gold counter roll-up, red panel "0 of 26 signed", 84 KB and no-network panels in Z-space; slow dolly across the grid | 89.5 "Twenty-six rules, three age bands…" · 98 "Zero of twenty-six rules are signed…" |
| 7 | 1:43–2:00 | 17 s | **Close — the refusal is the product** | 3D scene: stacked cards fan out in Z (PINK / CANNOT TELL / REFUSED), settle to one line "It can decline, and shows the row it decided from."; URL rises in gold; small line "Not clinically signed off — and it says so." | 105 "It is not a diagnosis. It is a cited classification that can decline. Try it: hedephilip dot github dot io, slash hede clinical." |

## Scene structure and dialogue

There is no two-person dialogue: the agent is a deterministic rule engine, not a
chat persona, so inventing a conversation would misrepresent it. The only
"speaker" is the narrator; the product's own words (classification, actions,
rule id, page, licence, sign-off flag) appear on screen verbatim from the
repository and are the visual counterpart of the narration.

## Voice design

- One voice, male, warm documentary register (Gemini TTS voice Charon), measured pace, no announcer cadence.
- Short sentences, no superlatives, no "accurate", "diagnoses", "replaces the chart".
- Numbers spoken as words where ambiguity is possible ("I M C I, N B, zero zero one").
- Every cue is a separate synthesized file placed at its start time on a
  16 kHz mono bed and padded to the 120 s master; no cue overlaps another.

## Visual direction and 3D elements

- Palette taken from the site and deck: ink `#16301F`, green `#2E5D45`, paper
  `#F7F6F1`, gold `#C99A2E`, red `#B03A2B`.
- 3D scenes are CSS 3D (`perspective`, `rotateX/Y`, `translateZ`, layered
  shadows) rendered in a real browser at 1280×720 and captured in real time;
  no AI-generated imagery, so every glyph and figure is the repository's own.
- The live scenes are unretouched screen recordings of the built site; the
  judge-demo cards state on screen that the findings were filled automatically.
- Motion: slow dolly and parallax, 4–6 s per move, nothing faster than the narration.

## Audio

- Voice bed: Gemini TTS WAVs, mono 16 kHz, placed per cue, loudness-normalised (I=-16 LUFS, TP=-1.5 dB), then encoded AAC 128 kb/s.
- No music bed: the brief is a clinical safety tool; a music track would add no
  information and risks masking the numbers.

## Encoding and delivery

- Master: 1280×720, 25 fps, H.264 High, CRF 26, preset slow, yuv420p, AAC 128 kb/s mono, `+faststart`.
- Target: under 12 MB for 120 s (about 0.7 Mb/s), suitable for an unlisted link
  or a portal upload; no unnecessary storage.
- Published at `docs/media/hede-demo-2min.mp4`, served by GitHub Pages at
  `https://hedephilip.github.io/hede-clinical/media/hede-demo-2min.mp4`.

## Production notes and honesty

- Takes: real site recorded with Playwright (headless Chrome) against the built
  `docs/` build `ff74b7406d07`; the network-off take uses the browser's offline
  mode after the service worker has cached the page.
- 3D scenes: `tools/video/scenes.html` rendered with Playwright video recording.
- Narration: Gemini TTS voice Charon, one WAV per cue, resampled to 16 kHz mono
  and placed at its start time; the voice is synthetic and is described as such here.
- Assembly: `tools/video/build_demo_video.py` (trim, scale, concat, audio bed,
  encode, duration and size assertions). No clip is edited to hide work.
