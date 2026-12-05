# Almaty Air — showcase video storyboard

**Brief.** Non-interactive video that shows the live website and its features. English on-screen text, numbers only from
`results.json`. Draft 1280×720 / 30 fps (low quality) → user review → final 2560×1440 / 60 fps only after approval.
Ends on the QR card. Music + sound design (no silence requested).

**Thread.** *The mountains disappear and come back.* The video opens on clear Alatau peaks; smog rises and erases
them; each scene then answers one question the haze raises — **when**, **where**, **why**, **what it costs you**,
**what tomorrow brings** — and the finale clears the air again into the QR code. The haze level is the hero: it rises
through the winter scenes and clears at the end (mirrors the site's background, which warms through the winter
sections).

**Look.** Night-smog palette of the site (#060a13, amber #f5a524, AQI colours). Real captured website states shown as
floating glass browser panes in 2.5D (flat panes separated in depth, no fake thickness), camera on long eased arcs,
particles of PM2.5 drifting in the foreground and background at different speeds (parallax), Space Grotesk titles with
per-word/letter motion, motion blur from 2× temporal supersampling, depth of field = blur on far panes.

**Tempo.** 100 BPM (beat 0.6 s, bar 2.4 s). Scene cuts sit on bar lines; clicks and reveals on beats.

| # | Time (s) | Scene |
|---|---|---|
| 1 | 0.0–4.8 | Clear mountains → smog rises |
| 2 | 4.8–9.6 | The slider: 12 → 229 µg/m³ |
| 3 | 9.6–16.8 | When: KPIs + "a year in one breath" |
| 4 | 16.8–21.6 | The smog calendar |
| 5 | 21.6–31.2 | Where: smog surface → 3D columns |
| 6 | 31.2–36.0 | Why: best hours + SHAP |
| 7 | 36.0–40.8 | Feel it: cigarettes |
| 8 | 40.8–50.4 | Your day, your place: forecast |
| 9 | 50.4–58.8 | Clear air → QR |

## Scenes (3–5 options each, chosen one in bold)

**1. Opening (0–4.8).** a) **The real hero canvas captured at clean air; camera drifts up the valley while the haze
level rises frame by frame until the peaks vanish; title words "The mountains are there." land on beats, then "Can you
see them?" in amber as the last peak fades** — causal, introduces the hero (haze). b) Black screen, particles gather into
the word PM2.5. c) Map fly-over from above. d) Calendar squares stacking into a mountain silhouette. *Chosen a: it is the
site's own image and states the question.*
Camera: slow push-in + upward tilt (scale 1.12→1.0, y drift). Sound: pad swells, low riser; soft "air" whoosh as haze
peaks.

**2. The slider (4.8–9.6).** a) Pane flies in from depth; cursor grabs the hero slider and drags it right; real frames
show the number climbing 12→229 and chips changing; camera follows the thumb. b) Split screen clean vs smog. c) Number
counter only. d) **a + the pane tilts from 2.5D side angle into front view as the drag ends, chip "Extreme" pulses** —
shows interaction with weight. *Chosen d.* Text: "Drag the air." → "229 µg/m³ — the worst day on record". Sound: click on
grab, rising filtered tone with the drag, soft thump on release (beat).

**3. When (9.6–16.8).** a) **KPI pane slides in close (foreground), the polar chart pane behind it (mid-ground) and the
calendar pane far back (blurred) — camera arcs left→right revealing depth; KPI numbers counted up in our own overlay
typography: 88% / 46.5 / 26%; then focus pulls to the polar chart with "January: 6.9× dirtier than July"**. b) Each KPI
full-screen in sequence. c) Numbers as particles. d) A rotating carousel of cards. *Chosen a: depth + one camera move.*
Sound: hi-hats enter; tick per counter digit (soft); kick on bar.

**4. Calendar (16.8–21.6).** a) Calendar pane rotates flat (rotateX) like a table top, camera glides along the year,
winter squares glowing; text "88% of heating-season days break the WHO limit". b) Squares fall individually. c) Zoom on
one January week. d) **a, with the camera's travel ending on the January block, then a whip-pan to the right (motion
blur) into the map** — motivated transition. *Chosen d.* Sound: shimmer; whoosh on whip-pan.

**5. Where (21.6–31.2).** a) **Map pane full frame; real captured months play (Apr 2024 → Jan 2026) so the smog surface
breathes over the city; title "Where?" then stat "Iliyski trakt 94.6 vs Nurly street 24.5 µg/m³ — 3.9×"; on a bar line
the cursor clicks "3D columns" and the captured camera tilt plays — towers rise**. b) Map only in 3D. c) Two cities
split. d) Station list. *Chosen a: shows both map modes, the interaction and the result.* Sound: build — bass enters; click
+ rising "towers" sweep.

**6. Why (31.2–36.0).** a) **Two panes side by side at an angle (best hours left, SHAP right) — camera dollies between
them; words "Cold." "Still." "Sticky." stamp on beats next to the matching bars**. b) Single SHAP pane. c) Weather icons
animation. d) Typography only. *Chosen a.* Sound: three soft hits on the three words.

**7. Feel it (36.0–40.8).** a) **Cigarette pane; captured frames as the slider moves to the winter average; the row of
cigarettes lights up; big overlay "≈ 2.1 cigarettes a day" for an average winter day**. b) Smoke particles. c) Lungs icon.
*Chosen a: concrete and on the site.* Sound: lighter-like soft click + crackle tail (subtle), music drops to pad (breath).

**8. Your day, your place (40.8–50.4).** a) **Forecast pane enters from depth; cursor clicks "Mon", then a point on the
map; real captured states update the gauge and the result card; headline "Pick a day. Pick a place." then "The model does
the rest."; stat "26% smaller error than 'tomorrow = today'"**. b) Phone mock-up. c) Only the gauge. d) Timeline of 7 days.
*Chosen a: the main feature, causal clicks.* Sound: music returns full; clicks on beats; gauge sweep tone.

**9. Clear air → QR (50.4–58.8).** a) **Camera pulls back from the forecast pane; haze clears, the mountains of scene 1
return sharp (captured clean frame), the QR card rises from the valley into the centre and holds 4+ s readable; "Scan to
explore" + URL**. b) Logo sting. c) Credits roll. *Chosen a: closes the thread (mountains visible again).* Sound: resolve
chord, bell on QR landing, tail fade.

## Risks and checks
- Captured canvases (hero haze, map) must look alive: capture real frame sequences, not single stills.
- Cursor hotspot must match the real control positions → recorded bounding boxes during capture.
- Readability: every text holds ≥ 1.5 s; QR holds ≥ 4 s at the end; check in the decoded MP4.
- Sync: scene cuts on bar lines (multiples of 2.4 s); verify in the decoded file.

## Final timing: cut to the music (HyperFrames catalog track, 120 BPM, bar = 2 s)

The track ("dark mysterious cinematic ambient, building to hopeful and uplifting orchestral theme", 83 s) has
sections A 0-8 · B 8-16 · C 16-31.5 (build) · D 31.5-64.5 (drums from 32 s) · break 64.5-72 (near silence) ·
final hit 72 s, decay to 79 s. The scenes follow it; the break is where the air clears:

| # | Time (s) | Scene | Music |
|---|---|---|---|
| 1 | 0-8 | Clear mountains, title words on the beats | opening hit, quiet |
| 2 | 8-16 | Pull back to the browser, cursor drags 12 → 229 | quiet, tension |
| 3 | 16-24 | When: KPIs, year chart, "January is 6.9×…" | build |
| 4 | 24-32 | Calendar table-top glide, whip-pan at 31.5 | build peak |
| 5 | 32-42 | Where: months of smog surface, click "3D columns" at 40.05 | drums enter at 32 |
| 6 | 42-48 | Why: three statements on 42 / 44 / 46 | strong hits 44, 46 |
| 7 | 48-54 | Feel it: cigarette slider to the winter average | full |
| 8 | 54-64.5 | Your day, your place: clicks at 56.05 and 59.05 | full |
| 9 | 64.5-72 | The air clears, the mountains return | break, near silence |
| 10 | 72-80 | QR card lands on the final hit, holds 7 s | final hit, decay |

## Version 2 (after review): 96 s, more reading time

Music: the catalog track with its drum section extended by 8 bars (40-56 s repeated, cut on a beat), so the break
moves to 80.5 s and the final hit to 88 s. Every caption now stays at least ~3.5 s.

| # | Time (s) | Scene | Captions (on screen) |
|---|---|---|---|
| 1 | 0-8 | Clean mountains, full frame (site text hidden, sharp) | The mountains are there. / Can you see them? |
| 2 | 8-17.6 | Pull back into the browser; cursor drags 12 → 229 | Slide from a clean day to the worst day. · Worst day on record: 229 µg/m³ |
| 3 | 17.6-25 | When: two KPI cards, year chart | Every winter, the city disappears. · January is 6.9× dirtier than July |
| 4 | 25-32 | Calendar glide, whip-pan on the drop | 88% of heating-season days break the WHO 24-hour guideline |
| 5 | 32-44.6 | Where: July → October → January, click 3D at 42.05 | Summer is clean. Winter is not. · 94.6 vs 24.5 µg/m³ · 3.9× · Every column is a station |
| 6 | 44.4-50.4 | Best hours, the chips light up | In winter the air is cleanest at dawn |
| 7 | 50.4-58 | Why: each statement lights its SHAP bar | Smog is sticky. / Cold traps it. / Snow and rain wash it out. |
| 8 | 58-64.4 | Feel it: cigarette slider to the winter average | An average winter day ≈ 2.1 cigarettes |
| 9 | 64-80.5 | Forecast: day click 66.55, place click 70.05, close-up on the answer | Pick a day. Pick a place. The model does the rest. · 1 to 7 days ahead · 26% smaller error |
| 10 | 80.5-88 | The air clears in the musical break, mountains return | The mountains are there. |
| 11 | 88-96 | QR lands on the final hit; credits line | SDS 311 Final Project · Data: OpenAQ via Kaggle, Open-Meteo |

Technical changes: site captured under Playwright's virtual clock (exact 30 fps sequences: haze, 3D tilt, gauge),
at device scale 2 with 40 px of air around every crop; the smog layer sits behind the panes; film grain against
banding; pre-blurred dust sprites; parallel rendering; effects rotate two takes each.

## Version 3 (after review): 104 s

- Where: all 21 months (April 2024 → January 2026) fly by in 3.8 s with a month ticker; the remark "Summer is clean.
  Winter is not." comes after the scroll; the 3D columns (January 2026, 103 stations) get 5 s with a slow orbit.
- When: the two KPI cards alone and sharp (re-captured without the third card and the scroll cue), then the year
  chart replaces them — no overlapping panes.
- Sharpness: panes are no longer promoted to cached bitmaps (no blurry scaling), less blur at rest, 1080p draft.
- Music: after 56 s the drum section (from 32 s) plays again, cut on a bar; break at 88.5 s, final hit at 96 s.
