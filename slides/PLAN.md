# Slide plan — Almaty Air (SDS 311 final defence)

**Length:** 24 slides for 10 minutes: 22 slides of talk (~22 s each, 7:00 in all), then the site video (1:36) and the QR slide,
after which the talk continues live on the website (and Q&A). One idea per slide; every number from `results.json`.
**Language on slides:** English. **Speakers:** four blocks (A-D) so the whole team speaks; names go in once known.
**Format:** PowerPoint (.pptx, 16:9) with Morph transitions and entrance animations on click; PDF and the
showcase video as offline backup. Fonts: Space Grotesk + Inter (as on the site), embedded fallbacks checked.
**Look:** the site's "night smog" theme — dark navy background, amber accent, AQI colours for data, real
screenshots of the site (captured at 2x), mountain silhouette motif that is clear at the start and the end.

**Charts and code from our analysis.** The findings and model slides show the charts we built in the notebook
(`notebooks/SDS311_Project_GroupName.ipynb`) — the same data and the same plotting code, re-drawn in the deck's dark
colours by `slides/figures.py` — and a small **pandas code card** (1-3 lines, monospace, appears on click) with the
function that produced the number on that slide. Site screenshots stay only where they show the product.

**Animation rules.** Morph carries one object from slide to slide (the mountains, the funnel, the map) so the deck
feels like one continuous camera move; inside a slide, items appear on click in the order the speaker names them
(fade + slight rise, 0.4 s); numbers that matter get a bigger "pop" entrance; nothing loops or moves on its own.

| Act | Slides | Time |
|---|---|---|
| 1. Hook and question | 1-4 | 1:25 |
| 2. Data | 5-8 | 1:40 |
| 3. Findings: when, where, why | 9-15 | 2:25 |
| 4. Forecast model | 16-20 | 1:45 |
| 5. Close, video, QR | 21-24 | 2:41 (video 1:36) |
| **Total** | **24** | **9:56** (4 s spare) |
| Then: live on the website | — | discussion / Q&A |

---

## Act 1 — Hook and question (speaker A)

**1. Title** · 0:20
- *On slide:* "Almaty Air — when, where and why the city disappears into smog" · SDS 311 Final Project · group name ·
  QR to the website (small, bottom right).
- *Visual:* the clean mountains frame from the site, full bleed.
- *Animation:* slow fade-in of the title over the mountains; QR appears last.

**2. Can you see them?** · 0:20
- *On slide:* "The mountains are there. Can you see them?" — two halves: a clean summer day (12 µg/m³) and the
  worst day on record (229 µg/m³).
- *Visual:* the site's haze simulator at 12 and at 229.
- *Animation:* Morph from slide 1: the clean picture slides left, the smog picture wipes in from the right.

**3. What is PM2.5** · 0:25
- *On slide:* particles smaller than 2.5 µm — about 30× thinner than a hair, deep into the lungs.
  WHO 2021 guideline: 15 µg/m³ per day, 5 µg/m³ per year.
- *Visual:* a hair cross-section with a tiny dot to scale; two guideline numbers as big tiles.
- *Animation:* the dot shrinks into place (Morph); guideline tiles pop in one by one.

**4. Four questions** · 0:20
- *On slide:* **When** is the air worst? · **Where** in the city? · **Why** — what weather drives it? ·
  **Can we predict** tomorrow (and the next week)?
- *Visual:* four numbered cards in the site's style.
- *Animation:* cards appear one per click; each card returns later as the section marker (Morph).

## Act 2 — Data (speaker A → B)

**5. The data** · 0:25
- *On slide:* OpenAQ measurements (Kaggle "Almaty air quality history", MIT licence) · **544,943** hourly readings ·
  **146** stations · 9 Apr 2020 → 8 Jan 2026 · three sensor networks (AirNow reference monitor, Clarity,
  AirGradient) · weather from Open-Meteo.
- *Visual:* three network logos-as-text chips; a small map of station dots.
- *Animation:* the big number counts in (Morph from a small "0"), then the chips.

**6. A catch in the data** · 0:20
- *On slide:* until April 2024 there is **one** station; from April 2024 — dozens.
- *Visual:* timeline 2020-2026: a single thin line, then a burst of lines in 2024.
- *Animation:* the timeline draws left to right; the burst appears on click.
- *Speaker note:* so "when" uses the long single-station series; "where" uses 2024-2026.

**7. Cleaning** · 0:30
- *On slide:* funnel **544,943 → 441,697** readings: missing 13,990 · stuck sensors (same value 12+ h) 78,843 ·
  zero or negative 8,294 · above 500 µg/m³ 2,119 · duplicates 0.
- *Visual:* a horizontal funnel, one band per step; beside it the notebook chart "Distribution of PM2.5: the 500-1000
  spike is removed".
- *Code card:* stuck sensors —
  `new_run = df.pm25 != df.groupby("station_id").pm25.shift()` · `run_len = df.groupby(new_run.cumsum()).pm25.transform("size")`
- *Animation:* each band narrows on click (Morph between build states), the removed count flies out to the side;
  the code card slides in when the speaker says "stuck sensors".

**8. Our pandas pipeline** · 0:25
- *On slide:* the path from raw rows to model-ready days, one pandas step per box:
  `pd.read_csv(parse_dates=…)` → `.dt.tz_convert("Asia/Almaty")` → clean (`shift` · `cumsum` · `transform`) →
  `groupby(["station_id", "date"]).agg(pm25=("pm25", "mean"), n_hours=("pm25", "size"))` (≥ 18 h) →
  `groupby("date").agg(...)` (≥ 3 stations) → `merge(weather, on="date", validate="many_to_one")` →
  `reindex(pd.date_range(...))` · `shift` · `rolling(7)` for the model.
- *Visual:* a horizontal flow of seven boxes with the row count under each (544,943 → 441,697 → station-days →
  1,468 reference days).
- *Animation:* boxes light up left to right on clicks; a dot "travels" along the flow (Morph).

## Act 3 — Findings (speaker B → C)

**9. When: winter** · 0:25
- *On slide:* heating season (Oct-Mar) **46.5** vs **12.1** µg/m³ the rest of the year ·
  **88%** of heating-season days above the WHO daily guideline (20% in the warm season).
- *Visual:* notebook chart "Average PM2.5 by month, AirNow station" + "Share of days above the WHO daily guideline";
  two big tiles on top (winter red, summer green). "January is 6.9× dirtier than July."
- *Code card:* `ref.groupby(ref.date.dt.month).pm25.mean()`
- *Animation:* Morph: the "When" card from slide 4 grows into the header; bars grow from the axis; tiles pop in.

**10. Every year above the guideline** · 0:20
- *On slide:* annual average 24-44 µg/m³ in every year 2020-2025 vs the WHO annual guideline of 5.
- *Visual:* notebook chart "Annual average vs WHO guideline".
- *Code card:* `ref.groupby(ref.date.dt.year).pm25.mean()`
- *Animation:* the WHO line draws first, then the yearly bars rise above it.

**11. Every day of the year** · 0:20
- *On slide:* **53%** of all days above the WHO daily guideline.
- *Visual:* notebook chart "Daily mean PM2.5, AirNow station (grey = no data)" — the year × day-of-year heatmap.
- *Code card:* `cal.pivot_table(index="year", columns="doy", values="pm25")`
- *Animation:* the heatmap slides in at an angle and settles (Morph).

**12. When: hours of the day** · 0:15
- *On slide:* cleanest around **06:00**, worst around **19:00** (all days) · the networks disagree on the exact peak
  hour in winter (AirNow 15:00, Clarity 21:00).
- *Visual:* notebook chart "Daily rhythm at the reference station" (heating vs warm season by hour).
- *Code card:* `hourly.groupby(["season", hourly.ts.dt.hour]).pm25.mean().unstack(0)`
- *Animation:* the two hour labels highlight in turn.

**13. Where: the map** · 0:25
- *On slide:* dirtiest station **94.6** vs cleanest **24.5** µg/m³ (winter 2025) — **3.9×**.
- *Visual:* notebook chart "8 cleanest and 8 most polluted stations, Jan-Feb 2025"; on click the site's 3D columns
  (January 2026) for the city-wide picture.
- *Code card:* `w.groupby("station_id").pm25_mean.agg(["mean", "size"]).query("size >= 40")`
- *Animation:* Morph from the "Where" card; bars grow; the 3D map cross-fades in on click.

**14. Where: compare like with like** · 0:15
- *On slide:* networks read differently (median AirGradient 54.8 vs Clarity 14.1) — so each station is compared with
  its own network on the same day ("local factor").
- *Visual:* notebook chart "Local factor, heating season" (stations coloured by factor on a map).
- *Code card:* `d["rel"] = d.pm25 / d.groupby(["provider", "date"]).pm25.transform("median")`
- *Animation:* the two medians appear, then the map of local factors.

**15. Why: weather** · 0:25
- *On slide:* colder days are dirtier: Spearman **−0.73** (all days), **−0.57** in winter ·
  snow and rain clean the air in winter: **−0.45** · wind matters little.
- *Visual:* notebook chart "Weather vs PM2.5 (reference station)" (Spearman bars, all days vs heating season) and
  "Colder days are more polluted" (scatter).
- *Code card:* `daily.merge(weather, on="date", how="left")` · `spearmanr(daily.pm25, daily.w_temp_c)`
- *Animation:* the "Why" card morphs into the header; temperature bar, then precipitation bar highlight.

## Act 4 — Forecast model (speaker C → D)

**16. The forecast set-up** · 0:25
- *On slide:* gradient boosting (scikit-learn) · features: PM2.5 today / yesterday / 7-day average, today's weather,
  tomorrow's weather, season · split by time: train 2020-2023, tune on 2024, test once on 2025.
- *Visual:* a timeline bar coloured train / validation / test.
- *Code card:* `full = d.reindex(pd.date_range(start, end, freq="D"))` · `X["pm25_lag1"] = p.shift(1)` ·
  `X["pm25_roll7"] = p.rolling(7, min_periods=3).mean()` · `y = p.shift(-1)`
- *Animation:* the three segments fill in order; the code card appears line by line.

**17. Results** · 0:25
- *On slide:* average error **6.53** µg/m³ vs **8.76** for "tomorrow = today" — **25.5%** better · R² **0.79** ·
  above/below the WHO limit called right on **82.6%** of days.
- *Visual:* two bars (persistence vs model) and the three numbers — the notebook's results table re-drawn.
- *Animation:* the model bar grows shorter than the baseline bar (Morph), numbers pop in.

**18. Honest look** · 0:15
- *On slide:* follows the winter episodes, underestimates the sharpest peaks.
- *Visual:* notebook chart "Forecast for the next day vs actual" + "Model B: predicted vs actual" (scatter).
- *Animation:* zoom into one January spike on click (Morph crop).

**19. What the model relies on** · 0:20
- *On slide:* SHAP: today's PM2.5 and the 7-day average first, then temperature, pressure and precipitation.
- *Visual:* notebook chart "What drives tomorrow's forecast? (model B, test days)" with the top three bars highlighted.
- *Animation:* highlights appear one by one.

**20. Any day, any place** · 0:20
- *On slide:* one model per horizon, 1-7 days: error grows from **6.5** to about **8** µg/m³ and stays below
  "same as today" and the normal level · beyond 7 days the site shows the normal level · inputs fill themselves:
  weather forecast + CAMS PM2.5 estimate (scaled; error **7.8** with these inputs) · local factor for any point.
- *Visual:* notebook chart "Forecast error grows with the horizon" (model vs persistence vs normal level) beside a
  phone-sized screenshot of the site's forecast block.
- *Animation:* the lines draw left to right; the screenshot slides up.

## Act 5 — Close, the site video, QR (speaker D)

**21. Limitations** · 0:20
- *On slide:* one station before April 2024 · networks not calibrated against each other · models trained with
  archived weather, used with a forecast · the site's "today" is a model estimate (CAMS), not a sensor.
- *Visual:* four plain lines with a small amber marker each.
- *Animation:* lines appear one per click.

**22. Answers** · 0:25
- *On slide:* **When:** winter, 88% of days over the limit · **Where:** up to 3.9× between stations ·
  **Why:** cold and still air, snow cleans it · **Predict:** 25.5% better than "tomorrow = today".
- *Visual:* the four question cards from slide 4, now with their answers.
- *Animation:* Morph from slide 4's layout; each answer fills its card on click.
- *Speaker note:* "We turned all of this into a website. Let us show it to you." → next slide.

**23. Meet Almaty Air (video)** · 1:36
- *On slide:* the showcase video full screen, plays automatically when the slide opens; speakers stay silent.
- *Content:* the site tour — haze simulator, when, calendar, map with 21 months and 3D columns, best hours, why,
  cigarettes, the forecast for your day and place, the mountains coming back.
- *Technical:* a presentation copy of the video (1920×1080, ~40 MB, embedded in the .pptx so it plays offline),
  cut just before the video's own QR card (the next slide takes over); sound on, volume checked in the room.
- *Animation:* the slide fades from black; the video starts with the slide (no click needed).

**24. Scan and follow along** · 0:20
- *On slide:* big QR to the website · "Scan — we continue on the site" · site URL and repository ·
  data sources (OpenAQ via Kaggle, Open-Meteo) · "Built with the help of Claude (Anthropic) as a coding assistant."
- *Visual:* the clean mountains (the same frame as slide 1 — the air has cleared), the QR card in the centre.
- *Animation:* Morph from the video's last frame (mountains) into the same picture with the QR rising in.
- *Then:* the presenter switches to the browser and the talk continues live on the website (the audience follows
  on their phones): pick a day and a place in the forecast, play the map, answer questions on the site.

---

## Backup (not shown unless asked)
- B5: our pandas toolkit on one page (every function above with where we used it)
- B1: cleaning rules in detail · B2: model parameters and the validation search · B3: CAMS vs AirNow comparison ·
  B4: offline screenshots of every site section (if there is no internet in the room) — the live part then runs on these and on the video.

## Assets to prepare
- Site screenshots at 2x: reuse `video/capture/` (mountains, haze 12/229, polar chart, calendar, map surface and 3D,
  best hours, SHAP, forecast) — already captured.
- `slides/figures.py`: the notebook's charts re-drawn from `data/processed` in the deck's dark style (cleaning
  distribution, monthly bars + share above WHO, annual vs WHO, calendar heatmap, daily rhythm, cleanest/most
  polluted stations, local factor map, weather Spearman + scatter, forecast vs actual, SHAP, horizon chart), plus
  new diagrams: cleaning funnel, station timeline, pandas pipeline, train/val/test bar, persistence vs model bars.
- Code cards: real lines from `src/pm25/*.py` (lightly shortened), set in a monospace font with syntax colours.
- QR: `slides/assets/qr_site.svg` / `qr_card.png`.
- Presentation copy of the video: `slides/assets/site_video_1080p.mp4` (from the final render, cut before its QR card).
- Speaker notes on every slide (what to say in ~25 s), and `slides/QA.md` with 15 likely questions and answers.
