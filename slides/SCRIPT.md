# Defence script — three speakers, timed for 10 minutes (English)

**Idea:** 20% of the words carry 80% of the story. Each slide has **one message** (in italics) — say it plainly, point at
the one thing that proves it, move on. Details go to the Q&A (answers in `QA.md`, `SCRIPT_FULL.md`).
**[click]** = press the clicker once (matches the animations; several clicks in a row can be pressed while talking).
About 800 spoken words: ~7 minutes at a calm 115 words a minute, + the 1:36 video + hand-overs ≈ 9 minutes,
leaving ~1 minute of reserve for nerves and for switching to the browser. Rehearse once with a timer.

**Thread:** *the mountains disappear every winter → when, where, why → we can forecast it → try it on our site.*

| Speaker | Slides | Part | Talk |
|---|---|---|---|
| **Speaker 1** | 1-8 | The problem, the questions, the data | ~2:30 (283 words) |
| **Speaker 2** | 9-16 | What we found | ~2:20 (271 words) |
| **Speaker 3** | 17-25 | The forecast, the verdict, the site | ~2:10 (249 words) + video 1:36 |

---

## Speaker 1 — the problem and the data

**1 · Title** — *a real, visible problem.*
Good morning, we are [group name]. In Almaty there are winter days when the mountains simply disappear. Behind us is
every day of six years — one stripe per day, red means polluted. Every winter turns red. That is our project.

**2 · Six winters** — *it happens every year, and it gets extreme.*
This line is the daily pollution: every winter it explodes. On the worst day, in December 2020, it was **[click]**
fifteen times above the safe limit.

**3 · PM2.5** — *tiny, harmful, with a clear safe limit.*
So what is PM2.5? It is particles smaller than 2.5 micrometres — **[click]** this small next to a human hair. They go
straight into the lungs. The World Health Organization's safe limit for a day is **[click]** 15, for a year
**[click]** just 5. Remember the 15.

**4 · Questions** — *four questions, four guesses.*
We asked four questions, each with a guess: **[click]** when — we guessed winter; **[click]** where — some districts
always worse; **[click]** why — cold, calm weather; **[click]** and can we predict tomorrow better than "same as today"?

**5 · Data** — *a big, real dataset.*
We used over half a million hourly measurements **[click]** from 146 stations over six years, **[click]** plus daily
weather. **[click]** Most come from cheap sensors, one from a professional reference monitor.

**6 · A catch** — *we used what the data allows.*
For the first four years there is only one station. **[click]** So "when" uses that long history, **[click]** and
"where" uses the last two years, with dozens of sensors.

**7 · Cleaning** — *one reading in five was broken.*
We didn't trust raw data. **[click]** Some readings were empty, **[click]** but the biggest problem was frozen sensors
repeating the same number for hours — three lines of pandas find them. **[click]** **[click]** We also removed
impossible values — on the right you can see a fake spike disappear. In total one reading in five went out, and
441,697 stayed.

**8 · Pipeline** — *one reproducible pipeline.*
**[click]** **[click]** **[click]** **[click]** The whole analysis is seven pandas steps in one notebook — from raw hours
to daily city averages with weather — and it runs in thirty seconds. Now [Speaker 2] will show what we found.

---

## Speaker 2 — what we found

**9 · When** — *winter is four times worse.*
November to February tower over the safe line. **[click]** Winter averages 46.5 — almost four times the summer.
**[click]** Nine winter days out of ten are unsafe. **[click]** Two lines of pandas: group by month, average.
**[click]** Guess one: confirmed.

**10 · Every year** — *there is no clean year.*
**[click]** Every year is five to nine times above the annual limit. **[click]**

**11 · Every day** — *more than half of all days are unsafe.*
Every square is one day. **[click]** More than half of all days in six years were unsafe. **[click]**

**12 · Hours** — *mornings are the best time to be outside.*
This is the average for each hour of the day. **[click]** The air is cleanest early in the morning and worst from
the afternoon on. **[click]** The exact peak hour differs between sensor brands — we can explain that in the Q&A.
**[click]** And weekends are no better than weekdays. **[click]**

**13 · Where** — *your district matters — up to four times.*
These are the eight cleanest and eight dirtiest stations last winter. **[click]** The dirtiest averaged 94.6, the
cleanest 24.5 — nearly four times more pollution in the same city.
**[click]** **[click]** Guess two: confirmed.

**14 · North and south** — *our own discovery.*
And something we found ourselves: the south, near the mountains, is clean; the north is red. The correlation with
latitude is **[click]** 0.70 in one winter **[click]** and 0.65 in the next — **[click]** the north is almost twice as
polluted. We compared sensors of the same
brand, so it is not a measurement trick. **[click]** Why it happens is a question for future work.

**15 · Like with like** — *we compared fairly.*
**[click]** Sensor brands read very differently, **[click]** so we always compare a station with its own brand.
**[click]** Happy to explain in the Q&A.

**16 · Why** — *cold and dry air traps the smoke.*
This chart shows how each kind of weather goes with pollution. **[click]** Temperature has the strongest link, minus
0.73: the colder the day, the dirtier the air — see the cloud of points on the right. **[click]** Snow and rain clean
it, minus 0.45 in winter. **[click]** Wind, surprisingly, is almost zero. **[click]** **[click]** So guess three is only partly right. [Speaker 3] will show the forecast.

---

## Speaker 3 — the forecast, the verdict, the site

**17 · Set-up** — *tested honestly, on an unseen year.*
We trained on 2020 to 2023, **[click]** tuned on 2024, **[click]** and tested once on 2025 — a year the model never saw.
**[click]** It uses today's and last week's pollution plus the weather forecast. **[click]** The code makes sure
"yesterday" really means yesterday, so the model never peeks into the future.

**18 · Results** — *25 percent better.*
The grey bar is the simple rule "tomorrow is like today": it misses by 8.8 on average. **[click]** Our model: 6.5 —
25 percent better. **[click]** **[click]** It says
correctly whether tomorrow is unsafe on eight days out of ten. **[click]** **[click]** Guess four: confirmed.

**19 · Honest look** — *it underestimates the worst days.*
Orange is our forecast, white is reality. It follows the winters well, **[click]** but on the very worst days it
predicts too low — we say that openly.

**20 · What it relies on** — *smog is sticky.*
What does the model look at? **[click]** Mostly today's pollution — smog stays for days — **[click]** then temperature,
**[click]** then the changes in the weather.

**21 · A week ahead** — *useful for a week, anywhere in the city.*
It works not only for tomorrow but up to a week ahead, still better than the simple rules, **[click]** **[click]**
and it can give a value for any point of the city.

**22 · Limitations** — *we know where our results stop.*
**[click]** One station early on, **[click]** sensors that disagree, **[click]** links, not causes, **[click]** and a
model trained on past weather.

**23 · Verdict** — *three confirmed, one partly, plus a discovery.*
**[click]** Winter — confirmed. **[click]** Districts — confirmed, and the north is dirtier. **[click]** Weather — partly.
**[click]** Forecast — confirmed. We built a website so anyone can use this. Let us show it.

**24 · Video** *(plays by itself, 1:36 — stay silent)*

**25 · QR** — *try it yourself.*
Scan the code and pick tomorrow and your neighbourhood. *(Switch to the browser, show the forecast.)* The mountains are
there — now you know when you can see them. Thank you, we are happy to take your questions.
