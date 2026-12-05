# Defence script — three speakers, timed for 10 minutes (English)

**Idea:** 20% of the words carry 80% of the story. Each slide has **one message** (in bold below) — say it plainly,
point at the one thing on the chart that proves it, and move on. Finer details (exact thresholds, model settings,
statistics) are offered for the Q&A; the answers are in `QA.md` and `SCRIPT_FULL.md`.
**[click]** = press the clicker once (matches the animations). ~7 minutes of talk + the 1:36 video.

**The thread of the talk:** *the mountains disappear every winter → we find when, where and why → we learn to forecast
it → we built a site so anyone can check their own day.*

| Speaker | Slides | Part | Talk |
|---|---|---|---|
| **Speaker 1** | 1-8 | The problem, the questions, the data | ~2:15 |
| **Speaker 2** | 9-16 | What we found: when, where, why | ~2:30 |
| **Speaker 3** | 17-25 | The forecast, the verdict, the site | ~2:15 + video |

---

## Speaker 1 — the problem and the data

**1 · Title** — *message: this is a real, visible problem.*
Good morning, we are [group name]. If you live in Almaty, you know the winter days when the mountains simply disappear.
Behind us is every day of the last six years — one stripe per day. Red is polluted air. See how every winter turns red?
That is what our project is about.

**2 · Six winters** — *message: it happens every year, and it gets extreme.*
This line is the daily air pollution. Every winter it explodes. On the worst day, 24 December 2020, the air was
**[click]** fifteen times above what the World Health Organization considers safe.

**3 · PM2.5** — *message: these particles are tiny and harmful, and there is a clear safe limit.*
We measure PM2.5 — particles so small **[click]** that this dot is one next to a human hair. They go straight into the
lungs. The WHO says a day should stay under **[click]** 15, a year under **[click]** 5. Keep the number 15 in mind.

**4 · Questions** — *message: four simple questions, four testable guesses.*
We asked four questions, and for each we made a guess before looking at the answer:
**[click]** When is it worst? We guessed winter.
**[click]** Where? We guessed some districts are always worse.
**[click]** Why? We guessed cold and calm weather.
**[click]** And can we predict tomorrow better than just saying "same as today"?

**5 · Data** — *message: a big, real dataset.*
We worked with over half a million hourly measurements **[click]** from 146 stations over six years, **[click]** plus the
weather for every day. **[click]** Most readings come from cheap sensors; one station is a professional reference monitor.

**6 · A catch** — *message: we adapted to what the data allows.*
One surprise: for the first four years there is only **one** station. **[click]** So for "when" we used that long
history, **[click]** and for "where" we used the last two years, when the city has dozens of sensors.

**7 · Cleaning** — *message: we didn't trust raw data — 1 in 5 readings was broken.*
Before any analysis we cleaned the data. **[click]** Some readings were empty. **[click]** The biggest problem: sensors
that got stuck, repeating the same number for twelve hours or more. Our three lines of pandas find these frozen sensors
automatically. **[click]** **[click]** We also removed impossible values — on the right you can see a fake spike
disappear. About 100,000 readings went out; 441,697 stayed. The exact rules are in our backup if you want them.

**8 · Pipeline** — *message: one clear, reproducible pipeline.*
Here is our whole analysis in seven pandas steps. **[click]** Load and convert to Almaty time, **[click]** clean,
**[click]** turn hours into daily averages per station and for the city, **[click]** add the weather and prepare the
model. Everything runs from one notebook in about thirty seconds. Now [Speaker 2] will show what the data told us.

---

## Speaker 2 — what we found

**9 · When** — *message: winter is four times worse than summer.*
Look at the bars: November to February tower over the safe line. In the heating season the average is **[click]**
46.5 — almost four times the summer's 12. **[click]** Nine out of ten winter days are above the safe limit.
**[click]** It takes just two lines of pandas: group the days by month and average. **[click]** Our first guess is
confirmed.

**10 · Every year** — *message: there is no "clean year".*
And it is not one bad year. **[click]** Every single year is five to nine times above the WHO annual limit.
**[click]**

**11 · Every day** — *message: more than half of all days are unsafe.*
Here every day is one square, one row per year. **[click]** Over six years, **more than half of all days** were above the
safe limit. **[click]** One pandas pivot turns the list of days into this picture.

**12 · Hours** — *message: mornings are the best time to be outside.*
Within a day, the air is cleanest **[click]** early in the morning and worst in the afternoon and evening. **[click]**
**[click]** And interestingly — weekends are no better than weekdays. The sensors don't fully agree on the exact peak hour;
we can go into that in the Q&A. **[click]**

**13 · Where** — *message: your district matters — up to four times.*
Now where. These are the cleanest and the dirtiest stations. **[click]** The dirtiest averaged 94.6, the cleanest
24.5 — almost **four times** more pollution in the same city, the same winter. **[click]** **[click]** Our second guess
is confirmed.

**14 · North and south** — *message: our own discovery — the north is dirtier.*
And here is something we discovered ourselves. On the maps, the south — near the mountains — is green, the north is red.
**[click]** **[click]** The pattern is strong in both winters, **[click]** with the north almost twice as polluted.
We compared sensors of the same type, so it is not a measurement trick. Why it happens is a question for further study.
**[click]**

**15 · Like with like** — *message: we compared fairly.*
**[click]** Different sensor brands read very differently — one shows four times more than another. **[click]** So we
always compare a station with sensors of its own brand on the same day. **[click]** The details are happy material for
the Q&A.

**16 · Why** — *message: cold and dry air traps the smoke; wind barely matters.*
Why does it happen? The strongest link is temperature: **[click]** the colder the day, the dirtier the air — you can see
it in the scatter on the right. **[click]** Snow and rain clean the air. **[click]** But wind, surprisingly, barely
matters. **[click]** **[click]** So our third guess is only partly right. Now [Speaker 3] will show whether we can
predict it.

---

## Speaker 3 — the forecast, the verdict, the site

**17 · Set-up** — *message: we tested the model honestly, on a year it had never seen.*
To forecast tomorrow, we trained on 2020 to 2023, **[click]** tuned on 2024, **[click]** and tested **once** on 2025 —
a year the model had never seen. **[click]** It uses today's pollution and the weather forecast. **[click]** The code
makes sure "yesterday" really means yesterday — no peeking into the future.

**18 · Results** — *message: 25% better than the simple rule.*
The simple rule "tomorrow is like today" is off by 8.8 on average. **[click]** Our model: 6.5 — **25 percent better**.
**[click]** **[click]** It correctly tells you if tomorrow will be unsafe on more than eight days out of ten. **[click]**
And the weather forecast really helps. **[click]** Our fourth guess is confirmed.

**19 · Honest look** — *message: good overall, but it underestimates the worst days.*
Orange is our forecast, white is reality. It follows the winters well, **[click]** but on the very worst days it
predicts too low. We say that openly.

**20 · What it relies on** — *message: smog is sticky.*
What does the model look at? **[click]** Mostly today's pollution — smog stays for days. **[click]** Then temperature,
**[click]** then the weather changes.

**21 · A week ahead** — *message: useful up to a week, anywhere in the city.*
It works not only for tomorrow but up to a week ahead, still better than the simple rules. **[click]** **[click]** And
it can give a value for any point of the city.

**22 · Limitations** — *message: we know where our results stop.*
Four honest limits: **[click]** one station in the early years, **[click]** sensors that disagree, **[click]** links,
not proven causes, **[click]** and a model trained on past weather.

**23 · Verdict** — *message: three guesses confirmed, one partly — plus a discovery.*
So: **[click]** winter — confirmed. **[click]** Districts differ — confirmed, and the north is dirtier. **[click]** Weather —
partly. **[click]** Forecasting — confirmed. We wanted anyone to be able to use this, so we built a website. Let us show it.

**24 · Video** *(plays by itself, 1:36 — stay silent)*

**25 · QR** — *message: try it yourself, right now.*
Scan the code — pick tomorrow and your own neighbourhood. *(Switch to the browser and show the forecast.)*
The mountains are there — now you know when you can see them. Thank you, we are happy to take your questions.
