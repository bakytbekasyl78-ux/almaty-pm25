# Slide plan — Almaty Air (SDS 311 final defence) · as built

**Deck:** `slides/SDS311_Almaty_PM25.pptx` — 25 slides + 4 hidden backup slides, 16:9, PowerPoint (Morph needs 2019 / 365).
**What it is about:** our notebook — the questions, the hypotheses, the findings, our charts and our pandas code.
No website screenshots and no website design: the site appears only in the video (slide 24), then the QR slide.
**Numbers:** all from `results.json`. **Charts:** the notebook's charts re-drawn in the deck's colours (`slides/figures.py`).
**Speakers:** three — Speaker 1 = slides 1-8, Speaker 2 = 9-16, Speaker 3 = 17-25; the full text is in `slides/SCRIPT.md`.

**Design ("lab notebook"):** deep ink background with a faint dot grid, amber accent, Cambria serif headlines + Calibri
text + Courier New code, square panels, an amber section tag, a Q1-Q4 tracker in the corner of every findings slide,
rubber-stamp verdicts for the hypotheses (H1-H4), and the "smog stripes" motif (one stripe per day, 2020-2025).
**Motion:** Morph between all slides (title, tag, tracker and stripes glide); items appear on click (fade + rise, 0.6 s)
in speaking order; the video starts by itself.

| # | Slide | Time | Chart / code |
|---|---|---|---|
| 1 | Title · smog stripes | 0:20 | stripes (every day 2020-2025) |
| 2 | Six winters, six smog seasons · 229 µg/m³ on 24 Dec 2020 (≈15× WHO) | 0:20 | daily series |
| 3 | What is PM2.5 · WHO 15 / 5 | 0:25 | hair vs particle to scale |
| 4 | Questions and hypotheses H1-H4 | 0:20 | — |
| 5 | The data · 544,943 readings, 146 stations, 3 networks | 0:25 | readings per network, raw vs cleaned |
| 6 | One station for four years, then dozens | 0:20 | stations per month |
| 7 | Cleaning 544,943 → 441,697 | 0:30 | distribution before/after · code: shift · cumsum · transform |
| 8 | Our pandas pipeline (7 steps, snake layout) | 0:25 | read_csv → tz_convert → clean → groupby.agg → merge → reindex/shift/rolling |
| 9 | Q1 Winter is the smog season · **H1 confirmed** | 0:25 | monthly mean + share above WHO · groupby(month) |
| 10 | Q1 Every year far above the WHO guideline | 0:15 | annual vs WHO · groupby(year) |
| 11 | Q1 Every day of six years · 53% of days above WHO | 0:15 | calendar heatmap · pivot_table |
| 12 | Q1 Cleanest at dawn, worst in the afternoon · no weekend effect | 0:15 | daily rhythm · groupby([season, hour]) |
| 13 | Q2 Up to 3.9× between stations · **H2 confirmed** | 0:20 | cleanest / most polluted stations · groupby(station).agg |
| 14 | Q2 The north breathes dirtier air than the south (ρ = 0.70 / 0.65 within one network) | 0:25 | station maps · spearmanr, median split |
| 15 | Q2 Compare like with like (local factor) | 0:15 | local factor map · groupby([provider, date]).transform("median") |
| 16 | Q3 Cold, dry days are the dirtiest · **H3 partly** | 0:25 | Spearman bars + scatter · merge + spearmanr |
| 17 | Q4 Predicting tomorrow, honestly (train / validate / test) | 0:25 | reindex · shift · rolling · shift(-1) |
| 18 | Q4 25.5% better than "tomorrow = today" · **H4 confirmed** | 0:25 | persistence vs model bars |
| 19 | Q4 It follows winter, but misses the peaks | 0:15 | forecast vs actual + scatter |
| 20 | Q4 What the model relies on | 0:20 | SHAP |
| 21 | Q4 A week ahead, for any place | 0:15 | horizon chart + local factors |
| 22 | Limitations | 0:20 | — |
| 23 | Our hypotheses, tested (scoreboard) | 0:25 | — |
| 24 | Meet Almaty Air — the site video (plays by itself) | 1:36 | — |
| 25 | Scan and follow along → continue live on the site | 0:20 | QR |
| | **Total** | **~10:00** | then live on the site and Q&A |

**Backup (hidden):** B1 cleaning rules · B2 model details · B3 CAMS vs the reference monitor · B4 our pandas toolkit.

**Build:** `.venv/bin/python slides/figures.py && .venv/bin/python slides/prep_assets.py && node slides/build_deck.js && .venv/bin/python slides/finish_deck.py`
