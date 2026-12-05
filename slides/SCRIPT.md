# Defence script — three speakers, timed for 10 minutes (English)

Deck: `slides/SDS311_Almaty_PM25.pptx`. **[click]** = press the clicker once (the clicks match the animations in the
deck). About 7 minutes of talk + the 1:36 video. Every chart is explained in one or two sentences — what the axes show
and what to look at — and every code card in one sentence. The longer explanations for questions are in
`SCRIPT_FULL.md`. Numbers from `results.json`.

| Speaker | Slides | Part | Talk |
|---|---|---|---|
| **Speaker 1** | 1-8 | Question, hypotheses, data, cleaning, pandas pipeline | ~2:20 |
| **Speaker 2** | 9-16 | Findings: when, where, why | ~2:40 |
| **Speaker 3** | 17-25 | Forecast, limitations, hypotheses, video, live site | ~2:10 + video 1:36 |

---

## Speaker 1 — question and data (slides 1-8)

**1 · Title.** Good morning, we are [group name]. Our project, Almaty Air, asks when, where and why the city disappears
into smog, and whether we can forecast it. Behind us is every day of six years as one stripe, coloured by the PM2.5 level:
red winters, green summers.

**2 · Six winters.** This is the daily average at the reference monitor over time; the dashed line is the WHO daily limit
of 15. Every winter it shoots up. The worst day, 24 December 2020, reached 229 — **[click]** about fifteen times the limit.

**3 · PM2.5.** PM2.5 are particles under 2.5 micrometres — **[click]** this dot, next to a hair drawn to scale. They reach
deep into the lungs. The WHO limits are **[click]** 15 for a day **[click]** and 5 for a year.

**4 · Questions.** We asked four questions, each with a hypothesis: **[click]** when — worse in the heating season;
**[click]** where — some areas consistently dirtier; **[click]** why — cold, still, dry days; **[click]** and can we
beat the rule "tomorrow equals today".

**5 · Data.** We used 544,943 hourly readings from OpenAQ via Kaggle, **[click]** from 146 stations and three networks,
2020 to 2026, **[click]** plus Open-Meteo weather. **[click]** The chart shows readings per network, grey raw and amber
cleaned: most come from low-cost Clarity sensors; AirNow is the reference monitor.

**6 · A catch.** This chart counts stations per month: until April 2024 there is only one. **[click]** So "when" uses
that long single series, **[click]** and "where" uses 2024 to 2026.

**7 · Cleaning.** We removed **[click]** 13,990 empty values, **[click]** and 78,843 readings from stuck sensors — the
same value for 12 hours or more. In the code, `shift` compares each hour with the previous hour of the same station,
`cumsum` numbers the runs, and `transform("size")` gives each row its run length. **[click]** Then 8,294 zeros
**[click]** and 2,119 values above 500 — on the right, the fake spike between 500 and 1000 disappears. 441,697 remain.

**8 · Pipeline.** Our whole analysis is seven pandas steps. **[click]** `read_csv` loads, `tz_convert` switches to Almaty
time. **[click]** Then cleaning. **[click]** `groupby` with `agg` turns hours into station-days and then city-days.
**[click]** `merge` adds the weather — `validate` checks one weather row per date — and `reindex`, `shift` and
`rolling` build the model inputs. [Speaker 2] will show what we found.

---

## Speaker 2 — findings (slides 9-16)

**9 · Winter.** Left: the average for each month, with the WHO line; right: the share of days above it. **[click]**
The heating season averages 46.5, the rest of the year 12.1. **[click]** 88 percent of winter days break the limit;
January is 6.9 times dirtier than July. **[click]** The code groups days by month; the mean of "above 15, true or false"
is the share of bad days. **[click]** Hypothesis 1: confirmed.

**10 · Every year.** Each bar is one year against the WHO annual line of 5. **[click]** Every year is 24 to 44 — five to
nine times the limit. **[click]** Same groupby, by year.

**11 · Every day.** One row per year, one column per day, colour is the level. **[click]** 53 percent of all days are
above the limit. **[click]** One `pivot_table` reshapes the days into this year-by-day grid.

**12 · Hours.** The average for each hour: red winter, green summer. **[click]** Cleanest around 6 a.m., winter peak around
3 p.m. at the monitor. **[click]** The networks disagree on the exact hour, so we claim only the rhythm. **[click]** And
no weekend effect. **[click]** The code groups by season and hour together; `unstack` makes the two lines.

**13 · Where.** The 8 cleanest and 8 dirtiest stations in winter 2025. **[click]** 94.6 against 24.5 — 3.9 times.
**[click]** `groupby` per station gives the mean and the number of days; `query` keeps stations with 40 days or more.
**[click]** Hypothesis 2: confirmed.

**14 · North and south.** Each dot is a station by longitude and latitude, coloured by level: the south, near the
foothills, is cleaner. Inside one network, the correlation with latitude is **[click]** 0.70 in winter 2025 **[click]**
and 0.65 the next winter. **[click]** The southern half: 42.5, the northern half: 76.3. A pattern, not a proven cause.
**[click]** `spearmanr` computes the rank correlation; the second line compares the two halves.

**15 · Like with like.** **[click]** The networks read very differently — medians 54.8 and 14.1. **[click]** So each
station is compared with its own network on the same day — its local factor, shown on the map. **[click]**
`transform("median")` puts that daily median on every row, so we can divide.

**16 · Why.** Spearman correlation of each weather variable with PM2.5; bars to the left mean less smog. **[click]**
Temperature: −0.73, and −0.57 even inside winter — the scatter shows colder days higher. **[click]** Snow and rain in
winter: −0.45. **[click]** Wind: almost zero. **[click]** We `merge` weather by date and use `spearmanr`, ranks, so
extreme days don't dominate. **[click]** Hypothesis 3: partly. [Speaker 3] will show the forecast.

---

## Speaker 3 — forecast, results, the site (slides 17-25)

**17 · Set-up.** We split by time: train on 2020–2023, **[click]** tune on 2024, **[click]** test once on 2025.
**[click]** Inputs: today's and recent PM2.5 plus today's and tomorrow's weather; the model is gradient boosting.
**[click]** In the code, `reindex` puts the data on a full calendar so `shift(1)` is really yesterday, `rolling(7)`
is the weekly average, and `shift(-1)` makes tomorrow the target.

**18 · Results.** Bars: the average error on 2025. "Tomorrow equals today" misses by 8.76; **[click]** our model by 6.53 —
25.5 percent better. **[click]** R squared 0.79. **[click]** 82.6 percent of days correctly called above or below the
limit. **[click]** Without tomorrow's weather: 7.23. **[click]** Hypothesis 4: confirmed.

**19 · Honest look.** Left, the whole test year: white real, orange forecast. Right, each day as a dot against the
diagonal. **[click]** It follows the winters but underestimates the sharpest peaks.

**20 · Why the model works.** SHAP shows how much each input moves the forecast. **[click]** Today and the last week —
smog is sticky; **[click]** temperature; **[click]** then pressure and precipitation.

**21 · A week ahead.** One model per horizon: the error grows from 6.5 to about 8 and stays below both simple rules.
**[click]** **[click]** Local factors move the forecast to any point of the city.

**22 · Limitations.** **[click]** One station before 2024; **[click]** uncalibrated networks; **[click]** correlations,
not causes; **[click]** trained on archived weather, used with a forecast.

**23 · Hypotheses.** **[click]** H1 confirmed, **[click]** H2 confirmed — plus the north–south pattern, **[click]**
H3 partly, **[click]** H4 confirmed. We turned all of this into a website — let us show it.

**24 · Video** *(plays by itself, 1:36 — stay silent)*

**25 · QR.** Please scan the code — we continue on the site. *(Switch to the browser: the forecast — pick a day and a
place; then the map.)* Thank you, we are happy to take your questions.
