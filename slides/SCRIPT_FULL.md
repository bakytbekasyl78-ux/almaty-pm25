# Defence script — FULL version (preparation and questions; about 21 minutes if read in full)

Deck: `slides/SDS311_Almaty_PM25.pptx`. **[click]** = press the clicker once: the next item appears (the clicks match the
animations in the deck). Every number comes from `results.json`. Speaking pace ~140 words a minute.

| Speaker | Slides | Part | Time |
|---|---|---|---|
| **Speaker 1** | 1-8 | The question, hypotheses, data, cleaning, our pandas pipeline | ~3:10 |
| **Speaker 2** | 9-16 | Findings: when, where, why (H1-H3) | ~3:10 |
| **Speaker 3** | 17-25 | The forecast model (H4), limitations, results, the site video, live demo | ~3:40 incl. video 1:36 |

Hand-overs are written into the text (the last sentence of each part names the next speaker's topic).

---

## Speaker 1 — the question and the data (slides 1-8)

### Slide 1 · Title (no clicks)
Good morning. We are **[group name]**, and our project is called **Almaty Air**.
Everyone in Almaty knows the winter view where the mountains simply disappear. We asked: when, where and why does the
city disappear into smog — and can we forecast it?
Behind us you see our data in one picture: **every day from April 2020 to December 2025 is one stripe**, coloured by the
PM2.5 level at the reference monitor. Green means within the WHO guideline, red means high, dark means no data. You can
already see the rhythm: red blocks every winter, green every summer.

### Slide 2 · Six winters, six smog seasons (1 click)
This chart is the **daily average PM2.5 at the reference monitor**. The horizontal axis is time, 2020 to 2026; the
vertical axis is micrograms per cubic metre. The dashed line near the bottom is the WHO daily guideline, 15.
Every winter the line shoots up — six winters, six smog seasons. The red dot is the worst day in our data:
**24 December 2020, 229 µg/m³**.
**[click]** That is about **fifteen times** the WHO daily guideline.

### Slide 3 · What is PM2.5 (3 clicks)
PM2.5 means particles of 2.5 micrometres or less. The big circle is a human hair, about 70 micrometres across, drawn to
scale. **[click]** The tiny amber dot is one PM2.5 particle — about thirty times thinner than a hair, small enough to
reach deep into the lungs.
The World Health Organization sets two limits: **[click]** 15 for a 24-hour average, **[click]** and 5 for the annual
average. We will compare everything with these two numbers.

### Slide 4 · Questions and hypotheses (4 clicks)
We asked four questions and wrote down a hypothesis for each before looking at the results.
**[click]** Q1, **when** is the air worst? Hypothesis 1: PM2.5 is much higher in the heating season.
**[click]** Q2, **where**? Hypothesis 2: some areas are consistently dirtier than others.
**[click]** Q3, **why**? Hypothesis 3: cold, still and dry days are the dirtiest.
**[click]** Q4, can we **predict** it? Hypothesis 4: today's level plus the weather forecast beats the simple rule
"tomorrow equals today". At the end we will show which hypotheses survived.

### Slide 5 · The data (3 clicks)
Our main dataset is **544,943 hourly PM2.5 readings** from OpenAQ, through a public Kaggle dataset with an MIT licence.
**[click]** They come from 146 stations, April 2020 to January 2026, and three sensor networks.
**[click]** For the weather we downloaded the Open-Meteo archive — temperature, humidity, wind, precipitation and pressure —
and joined it by date.
**[click]** The chart shows how many hourly readings each network has: grey is raw, amber is after cleaning. Most data comes
from Clarity, low-cost sensors. AirNow is the US reference monitor — few readings, but the most reliable sensor.
AirGradient are also low-cost sensors. Notice how much the Clarity bar shrinks after cleaning — we will see why in a moment.

### Slide 6 · A catch in the data (2 clicks)
This chart counts **how many stations have data in each month**. Look at the left: from 2020 until March 2024 the bars
are almost invisible — there is only **one station**, the AirNow monitor. From April 2024 suddenly 30 to 40 stations
appear, and in the last winter more than 100.
**[click]** So for Q1, "when", we use the long single-station series of the reference monitor.
**[click]** For Q2, "where", we use 2024 to 2026, when many places are measured at once.

### Slide 7 · Cleaning (4 clicks)
Real sensor data is messy, so we cleaned it in five steps. The funnel on the left shows how many readings remain.
**[click]** First, 13,990 readings had no value at all.
**[click]** Second — and biggest — **78,843 readings from stuck sensors**: the same value repeated for 12 hours or more.
A real sensor never reads exactly the same number for half a day, so this is a failure.
The code card shows how we found them in pandas, in three lines:
- `df.groupby("station_id").pm25.shift()` gives each row the previous hour's value **of the same station**;
  comparing with `!=` marks every row where the value changes — the start of a new run.
- `new_run.cumsum()` counts those starts, so every run of identical values gets its own number.
- `groupby(...).transform("size")` gives every row the length of its run; 12 or more means a stuck sensor.

**[click]** Third, 8,294 zeros or negative values. **[click]** Fourth, 2,119 values above 500.
The chart on the right shows why: it is the distribution of hourly values on a log scale, grey before and amber after
cleaning. The grey spike between 500 and 1000 does not follow the natural curve — it is an artefact, and it disappears.
In the end **441,697 readings** remain.

### Slide 8 · Our pandas pipeline (4 clicks)
This is our whole analysis as seven pandas steps; follow the arrows.
**[click]** Step 1, `pd.read_csv` with `parse_dates`, loads the data with real timestamps. Step 2, `dt.tz_convert`, turns
UTC into Almaty time — important, because "evening smog" only makes sense in local time.
**[click]** Step 3 is the cleaning we just saw.
**[click]** Step 4: `groupby(["station_id", "date"]).agg(...)` turns hours into **station-days** — the daily mean and the
number of hours; a day counts only with at least 18 hours. Step 5: `groupby("date")` turns station-days into city-days,
which need at least three stations.
**[click]** Step 6: `merge` joins the weather by date; `validate="many_to_one"` makes pandas check that each date has
exactly one weather row, so nothing is silently duplicated. Step 7 prepares the model: `reindex` onto a full calendar,
then `shift` and `rolling`, which my colleague will explain later.
Now **[Speaker 2]** will show you what the data told us.

---

## Speaker 2 — findings: when, where, why (slides 9-16)

### Slide 9 · Q1 — Winter is the smog season (4 clicks)
Question 1: when. The left chart is the **average PM2.5 for each calendar month** at the reference monitor; bar colour is
the air-quality level, and the dashed line is the WHO daily guideline. The right chart is the **share of days above that
guideline** in each month.
The pattern is clear: November to February are far above the line, May to September stay close to or below it.
**[click]** In the heating season, October to March, the average is **46.5**; the rest of the year **12.1**.
**[click]** **88 percent** of heating-season days break the WHO daily limit, against 20 percent in the warm season, and
**January is 6.9 times dirtier than July**.
**[click]** The code is two groupbys. `ref.groupby(ref.date.dt.month).pm25.mean()` groups the days by month number and
averages them. The second line, `(ref.pm25 > 15).groupby(...).mean()`, first turns each day into True or False — above
the limit or not — and the mean of True/False is exactly the share of days above the limit.
**[click]** Hypothesis 1 is **confirmed**.

### Slide 10 · Every year far above the guideline (2 clicks)
Now whole years. Each bar is the **annual average**; the dashed line at the bottom is the WHO annual guideline of 5.
**[click]** Every single year is between **24 and 44** — five to nine times the guideline. 2021 and 2022 have big data gaps,
138 and 147 days, so we do not claim a trend from them.
**[click]** The code is the same idea as before, grouping by `dt.year` instead of the month.

### Slide 11 · Every day of six years (2 clicks)
This heatmap shows **every day**: one row per year, one column per day of the year, colour is the daily level, dark is
missing. Winters glow red at both ends of each row, summers stay green in the middle.
**[click]** Over all days with data, **53 percent** are above the WHO daily guideline.
**[click]** The picture comes from one `pivot_table`: we add the year and the day-of-year as columns with `assign`, and
`pivot_table(index="year", columns="doy", values="pm25")` reshapes the long list of days into a year-by-day grid.

### Slide 12 · Cleanest at dawn, worst in the afternoon (4 clicks)
This chart shows the **average for each hour of the day**: red is the heating season, green the warm season, dashed is the
WHO line.
**[click]** The air is cleanest around 6 in the morning, and in winter the reference monitor peaks around 3 in the
afternoon. In summer the line stays flat and low.
**[click]** An honest note: the three networks disagree on the exact winter peak — AirNow 15:00, AirGradient 20:00,
Clarity 21:00 — so we claim the daily rhythm, not one exact hour.
**[click]** Something we did not expect: **no weekend effect** — the averages for the days of the week only range from 28.3
to 30.0.
**[click]** The code groups by two keys at once, season and hour: `groupby(["season", ts.dt.hour]).pm25.mean()`, and
`unstack(0)` turns the seasons into two columns — the two lines of the chart.

### Slide 13 · Q2 — Up to 3.9× between stations (3 clicks)
Question 2: where. For January and February 2025 we compared stations with at least 40 days of data. The chart shows the
**8 cleanest and 8 most polluted stations**; bar length is the mean, the dashed line is the WHO limit.
**[click]** The most polluted, Iliyski trakt, averaged **94.6**; the cleanest, Nurly street, **24.5** — a **3.9-fold**
difference inside one city.
**[click]** In pandas: `groupby("station_id").pm25_mean.agg(["mean", "size"])` gives each station its mean and its number
of days; `query("size >= 40")` keeps only stations with enough days, and `sort_values` ranks them.
**[click]** Hypothesis 2 is **confirmed**.

### Slide 14 · The north is dirtier than the south (4 clicks)
On the maps we noticed a pattern we had not planned to look for. Each dot is a station — horizontal axis longitude,
vertical axis latitude, colour is the mean level. Left: winter 2025; right: December 2025. In both, the dots at the bottom,
in the south near the mountain foothills, are yellow and orange; the north is red.
We tested it **inside one network** at a time, so differences between sensor brands cannot explain it.
**[click]** Clarity, 29 stations, winter 2025: Spearman correlation between latitude and station mean, **0.70**.
**[click]** AirGradient, 101 stations, the next winter: **0.65** — the same direction.
**[click]** The southern half of the stations had a median of **42.5**, the northern half **76.3**. The south lies higher on
the foothills; our data show the pattern, not its cause.
**[click]** The code: `spearmanr(f.lat, f.pm25)` from SciPy computes a rank correlation — 1 would mean "always dirtier
further north". The second line splits the stations at the median latitude and compares the two medians.

### Slide 15 · Compare like with like (3 clicks)
A warning about comparing places.
**[click]** The networks are **not calibrated against each other**: the median hourly reading of AirGradient is 54.8,
of Clarity 14.1 — the same city, four times different.
**[click]** So we compare each station with **the median of its own network on the same day**. That ratio is its local
factor. The map shows the factors in winter: green is cleaner than a typical place, red dirtier; 80 percent of stations
lie between 0.65 and 1.23.
**[click]** The key pandas function is `transform("median")`: unlike `agg`, it returns one value **for every row**, so each
reading gets its network's daily median next to it, and we can divide.

### Slide 16 · Q3 — Cold, dry days are the dirtiest (5 clicks)
Question 3: why. The left chart shows the **Spearman correlation** of each weather variable with daily PM2.5: grey bars for
all days, amber for the heating season only. A bar to the left means "more of this, less smog".
**[click]** Temperature has the strongest link: **−0.73** over the year and still **−0.57 inside winter**. The scatter on the
right shows it directly: each dot is a day, colder days on the left are much higher.
**[click]** In winter, snow and rain clean the air: **−0.45**.
**[click]** But wind speed barely matters in winter: **0.01**.
**[click]** The code: `merge(weather_daily, on="date", how="left")` attaches the weather to every day, and `spearmanr`
computes the rank correlation — we use ranks because a few extreme smog days would dominate an ordinary correlation.
**[click]** So hypothesis 3 is only **partly confirmed**: cold and dry, yes; still air, not in our data.
Now **[Speaker 3]** will show whether we can predict tomorrow's smog.

---

## Speaker 3 — the forecast, results and the site (slides 17-25)

### Slide 17 · Predicting tomorrow, honestly (4 clicks)
Question 4: prediction. The most important rule: **never test on data the model has seen**. So we split by time, never
shuffled: the model learns on 2020 to 2023,
**[click]** we choose its settings on 2024,
**[click]** and we look at 2025 **only once**, at the very end.
**[click]** The inputs are what we know today — PM2.5 today, yesterday, two days ago, the 7-day average, today's weather —
plus tomorrow's weather, which in real use comes from a forecast. The model is **gradient boosting** from scikit-learn:
100 small decision trees, each correcting the errors of the previous ones.
**[click]** The code card is where pandas protects us from mistakes:
- `reindex(pd.date_range(...))` puts the series on a **full calendar**, so a missing day becomes an empty row instead of
  disappearing;
- that is why `shift(1)` really gives **yesterday**, not just "the previous row";
- `rolling(7, min_periods=3).mean()` is the average of the last seven days, if at least three exist;
- and `shift(-1)` moves tomorrow's value onto today's row — that is the target we predict.

### Slide 18 · 25.5% better than "tomorrow = today" (5 clicks)
The bars show the **average error on the 2025 test year**, in micrograms. The simple rule "tomorrow equals today" is
wrong by **8.76** on average.
**[click]** Our model by **6.53** — **25.5 percent** smaller.
**[click]** R squared is **0.79**: the model explains about 80 percent of the day-to-day variation, against 0.59 for the
simple rule.
**[click]** For a practical yes/no question — will tomorrow be above the WHO limit? — it is right on **82.6 percent** of
days.
**[click]** And without tomorrow's weather the error is 7.23, so the weather forecast really adds information.
**[click]** Hypothesis 4 is **confirmed**.

### Slide 19 · It follows winter, but misses the peaks (1 click)
The left chart is the whole test year: white is what really happened, orange our forecast, the dashed grey line the simple
rule. The orange line follows the winter episodes closely. The right chart puts every day as a dot — real value on the
horizontal axis, forecast on the vertical; perfect forecasts would sit on the diagonal.
**[click]** Honestly: on the very worst days the dots fall below the diagonal — the model **underestimates the sharpest
peaks**, like most smog forecasts.

### Slide 20 · What the model relies on (3 clicks)
To open the "black box" we used **SHAP values**: for every test day they measure how much each input pushed the forecast
up or down; the bars show the average size of that push.
**[click]** First, **today's level and the last week**: smog is sticky — a smoggy day is usually followed by another.
**[click]** Then **temperature**: cold traps the smoke.
**[click]** Then air pressure and tomorrow's precipitation, which explain the changes from day to day.

### Slide 21 · A week ahead, for any place (2 clicks)
We then trained **one model for each horizon, from 1 to 7 days**. The chart shows the error on 2025 by horizon: our model in
amber, "same as today" in grey, the normal level for the date in blue.
**[click]** The error grows from **6.5** to about **8** over a week, but stays below both simple rules at every horizon.
Beyond seven days only the normal level makes sense. And when today's inputs come from the CAMS model estimate instead
of a sensor, the error is 7.8.
**[click]** Finally, the local factors from my colleague's part move the forecast from the reference monitor to any point
of the city.

### Slide 22 · Limitations (4 clicks)
We want to be honest about the limits of our work.
**[click]** Before April 2024 there is only one station, and 2021-2022 have big gaps.
**[click]** The three sensor networks are not calibrated against each other.
**[click]** Our weather and latitude results are **correlations, not proven causes**.
**[click]** And the models learned from archived weather but would be used with a forecast, so real use is slightly worse.

### Slide 23 · Our hypotheses, tested (4 clicks)
So, our scoreboard.
**[click]** H1, much worse in the heating season — **confirmed**: 46.5 against 12.1, 88 percent of winter days over the limit.
**[click]** H2, some areas dirtier — **confirmed**, up to 3.9 times, and we discovered the north–south pattern.
**[click]** H3, cold, still, dry weather — **partly**: cold and dry yes, wind no.
**[click]** H4, forecasting — **confirmed**: 25.5 percent better than "tomorrow equals today", up to a week ahead.
We turned all of this into a website. Let us show it to you.

### Slide 24 · Meet Almaty Air (video, 1:36)
*(The video starts by itself. Stay silent until it ends.)*

### Slide 25 · Scan and follow along
Please scan the QR code with your phone — we continue on the site together.
*(Switch to the browser.)* On the site you can drag the haze simulator, play the map through the months, and in the
forecast block pick a day and a place — the same model we just showed runs right in the browser.
Thank you — we are happy to take your questions.

---

## If time is short (cut these first)
- Slide 10 (annual) — say one sentence: "every year is 5 to 9 times the WHO annual guideline".
- Slide 15 — skip the code line.
- Slide 21 — skip the CAMS sentence.
