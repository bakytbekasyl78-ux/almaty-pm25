# Likely questions and short answers (all numbers from results.json)

1. **Why only one station before 2024 — is your "when" analysis reliable?**
   The long series is the AirNow reference monitor (the best-calibrated sensor). It covers 2020-2025 with 1,468 valid
   days; we report the 2021-2022 gaps and do not read a trend from them.

2. **Why remove "stuck" sensors? Could the value really stay the same?**
   A real PM2.5 sensor reading the exact same value for 12+ hours is a failure, not clean air. 78,843 such readings
   were removed (flatline rule, found with groupby + shift + cumsum + transform).

3. **Why the threshold of 500 µg/m³?**
   The raw data had an artificial spike of values between 500 and 1000 that does not follow the distribution; the
   worst real day in the clean data is 229 (daily mean). 2,119 readings were above 500.

4. **Why daily means and the "18 hours" rule?**
   The WHO guideline is defined for 24-hour means; a day with fewer than 18 hours would be biased toward the hours
   that happen to be measured.

5. **Can you compare AirGradient with Clarity directly?**
   No: they are not calibrated against each other (hourly medians 54.8 vs 14.1). That is why every place comparison is
   done inside one network, and why we use the local factor relative to the network's daily median.

6. **Is the north-south difference real or just a network effect?**
   It holds inside one network in each window: Clarity, 29 stations, ρ = 0.70 (winter 2025); AirGradient, 101
   stations, ρ = 0.65 (Dec 2025). Southern half median 42.5 vs northern 76.3 µg/m³ (winter 2025). It is a pattern;
   we do not claim the cause (likely altitude and the density of heating and traffic).

7. **Correlation is not causation — what do you actually claim about weather?**
   Only associations: colder days go with more PM2.5 (Spearman −0.73 overall, −0.57 within winter), snow and rain
   with less in winter (−0.45). The within-season numbers remove the simple "winter vs summer" effect.

8. **Why Spearman and not Pearson?**
   PM2.5 is strongly skewed with extreme winter days; Spearman uses ranks, so a few extreme days cannot dominate.

9. **How did you avoid data leakage in the forecast?**
   The split is chronological (train 2020-2023, validate 2024, test 2025, looked at once); features use only day t
   and earlier (plus tomorrow's weather), and lags are computed on a full calendar with reindex so "yesterday" is
   really yesterday.

10. **Isn't using tomorrow's weather cheating?**
    In practice it comes from a weather forecast. We trained with archived weather, so real use is slightly worse —
    stated as a limitation. Without tomorrow's weather the error is 7.23 (vs 6.53 with it, 8.76 for persistence).

11. **Why gradient boosting and not a neural network?**
    About 1,000 training days: gradient boosting handles small tabular data well, is fast and explainable with SHAP.
    Parameters were chosen on 2024 only (100 trees, depth 4, absolute-error loss).

12. **Is 25.5% a big improvement?**
    Persistence is a strong rival because smog lasts for days. The model cuts the average error from 8.76 to 6.53
    and calls 82.6% of days correctly above/below the WHO limit (79.1% for persistence); R² 0.79 vs 0.59.

13. **What about the sharpest peaks?**
    The model underestimates them, like most smog forecasts; we show it on slide 19 and list it as a limitation.

14. **How does the forecast work a week ahead and for any place?**
    One model per horizon (1-7 days): error grows from 6.5 to about 8 µg/m³, always below persistence and the normal
    level. Beyond 7 days only the normal level for the date. A local factor per station (interpolated between
    stations) moves the monitor's forecast to any point.

15. **Can someone reproduce your results?**
    Yes: one notebook (`SDS311_Project_GroupName.ipynb`) runs top to bottom in about 30 s from the raw data, every
    number is written to results.json, and 67 automated tests check the pipeline, the model export and the deck.
    We used Claude (Anthropic) as a coding assistant; the analysis decisions and interpretation are ours.

16. **You said the sensors disagree on the peak hour — what exactly?**
    In the heating season the reference monitor (AirNow) peaks around 15:00, AirGradient around 20:00 and Clarity around
    21:00 (about a 2-hour shift between networks in cross-correlation). It could be different time stamping or placement,
    so we only claim the rhythm: cleanest around 06:00, worse from the afternoon into the evening.
