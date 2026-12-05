# ---
# jupyter:
#   jupytext:
#     text_representation:
#       extension: .py
#       format_name: percent
#   kernelspec:
#     display_name: Python 3
#     language: python
#     name: python3
# ---

# %% [markdown]
# # Air pollution (PM2.5) in Almaty: when, where and why is the air bad?
#
# **SDS 311 Final Project** · Group: **{GROUP}** · Members: *(add names)*
#
# This notebook runs from top to bottom (Restart & Run All). It reads only files from the
# `data/` folder (no internet access is needed) and writes the key numbers to `results.json`.

# %% [markdown]
# ## 1. Research questions
#
# * **Q1.** When is PM2.5 above the WHO guideline: by season, hour of the day and day of the week?
# * **Q2.** Where in the city is the air worse (stations)?
# * **Q3.** Which weather factors are related to the PM2.5 level?
# * **Q4.** Can we predict tomorrow's PM2.5 better than the naive rule "tomorrow = today"?
#
# **Reference values.** WHO 2021 air quality guideline for PM2.5: 5 µg/m³ (annual mean) and
# 15 µg/m³ (24-hour mean).

# %% [markdown]
# ## 2. Data description
#
# * **Air quality:** Kaggle dataset `fichka/almaty-air-quality-history` (licence MIT), which collects
#   OpenAQ measurements. File `air_quality_data.csv`, one row per station and hour, time in UTC.
# * **Stations:** 146 stations of three providers: *AirNow* (1 reference monitor, the US consulate),
#   *Clarity* (38 sensors) and *AirGradient* (107 low-cost sensors). Station tables are
#   `locations_air_gradient.csv` and `locations_else.csv`.
# * **Weather:** Open-Meteo Historical Weather API (hourly temperature, humidity, wind, precipitation,
#   pressure for the centre of Almaty), downloaded once by `scripts/fetch_weather.py` into
#   `data/raw/weather_almaty.csv`.
# * **Main columns:** `pm25` (µg/m³), `pm10`, `lat`, `lon`, `provider_name`. Many other columns
#   (pm1, temperature, humidity) are more than 90% empty, so we do not use them.
#
# **Important limitation, discovered while exploring:** before April 2024 the data contain only
# **one** station (AirNow). The many-station network exists only from 2024, and 105 of the 107 AirGradient
# sensors report for only about two weeks (December 2025 - January 2026). Therefore long-term questions
# use the AirNow reference station and the spatial question (Q2) compares stations inside fixed time windows.

# %% [markdown]
# ## 3. Setup

# %%
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

# The notebook can sit in the project root or in notebooks/: find the data folder either way.
ROOT = Path.cwd() if (Path.cwd() / "data").exists() else Path.cwd().parent
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
PROCESSED.mkdir(parents=True, exist_ok=True)
RESULTS_PATH = ROOT / "results.json"

REF_STATION = "8876"  # AirNow reference monitor: the only station with data since 2020

pd.set_option("display.width", 160)
pd.set_option("display.max_columns", 20)
plt.rcParams.update({"figure.dpi": 110, "axes.grid": True, "grid.alpha": 0.3})

# %% [markdown]
# ### Project constants
# All thresholds live in one place so that every choice can be explained.

# %%
# INLINE: constants

# %% [markdown]
# ### Helper for key numbers
# `update_results` merges numbers into `results.json`, the single source of truth for the website, slides and video.

# %%
# INLINE: results

# %% [markdown]
# ## 4. Loading the raw data
# `load_raw` renames columns to simple names and converts the UTC time to Almaty local time.
# (Almaty was UTC+6 until 1 March 2024 and UTC+5 afterwards; the time zone database handles this.)

# %%
# INLINE: cleaning

# %%
raw = load_raw(RAW / "air_quality_data.csv")
print("rows:", len(raw), "| stations:", raw["station_id"].nunique())
print("period (local time):", raw["ts"].min(), "->", raw["ts"].max())
raw.head()

# %% [markdown]
# ### First look: who measures, and since when?

# %%
overview = raw.groupby("provider").agg(
    stations=("station_id", "nunique"),
    rows=("pm25", "size"),
    pm25_median=("pm25", "median"),
    first=("ts", "min"),
    last=("ts", "max"),
).round({"pm25_median": 1})
overview

# %%
stations_per_year = raw.groupby(raw["ts"].dt.year)["station_id"].nunique().rename("stations with data")
print(stations_per_year.to_string())

# %% [markdown]
# **Reading:** until 2023 there is a single station; 40 stations appear in 2024 and 142 in 2025.
# The three providers also report very different levels (median PM2.5 for low-cost AirGradient
# sensors is several times higher than for the AirNow reference monitor), so station comparisons
# must be read with care.

# %% [markdown]
# ## 5. Cleaning
#
# Steps, in this order (each one is logged in the *cleaning log* below):
#
# 1. **Missing PM2.5** (2.6% of rows) cannot be used.
# 2. **Duplicates** of the same station and hour.
# 3. **Stuck sensors:** the same value repeated for 12 or more hours in a row. In the raw file there are
#    values with six decimals repeated for hundreds of hours (e.g. 3,479 hours in a row at the AirNow
#    monitor), which are filled gaps rather than measurements.
# 4. **Zero or negative values:** impossible or "no signal" for hourly urban PM2.5.
# 5. **Too high values:** above 500 µg/m³, the top of the US AQI scale. Almost all such values come
#    from 8 Clarity sensors in summer and autumn 2025 (sensor saturation, not smog).
#
# We tested a sixth rule "PM2.5 must not exceed PM10" and decided **not** to use it: it would remove
# about a third of the rows that have PM10, because AirGradient reports PM10 on a different calibration.

# %%
clean, cleaning_log = clean_hourly(raw)
cleaning_log

# %% [markdown]
# ### Before and after

# %%
fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))

bins = np.arange(0, 1050, 25)
axes[0].hist(raw["pm25"].dropna(), bins=bins, alpha=0.55, color="tab:red", label="raw")
axes[0].hist(clean["pm25"], bins=bins, alpha=0.65, color="tab:blue", label="cleaned")
axes[0].set_yscale("log")
axes[0].set_xlabel("Hourly PM2.5 (µg/m³)")
axes[0].set_ylabel("Number of hourly readings (log scale)")
axes[0].set_title("Distribution of PM2.5: the 500-1000 spike is removed")
axes[0].legend()

by_provider = pd.DataFrame(
    {"raw": raw.groupby("provider").size(), "cleaned": clean.groupby("provider").size()}
)
by_provider.plot.bar(ax=axes[1], color=["tab:red", "tab:blue"], alpha=0.8, rot=0)
axes[1].set_xlabel("Provider")
axes[1].set_ylabel("Number of hourly readings")
axes[1].set_title("Rows kept by provider")
plt.tight_layout()
plt.show()

# %% [markdown]
# **Reading:** the cleaning removes the saturated values near 1000 µg/m³ and the stuck sensors;
# the main body of the distribution (up to ~300 µg/m³) is unchanged. Most rows are removed from the
# Clarity sensors, which have the long stuck periods.

# %% [markdown]
# ## 6. From hourly to daily values
#
# * A **station-day** is kept only if it has at least 18 hourly readings (`MIN_HOURS_PER_DAY`).
#   The date is the local Almaty date.
# * A **city-day** is the mean of the station daily means and needs at least 3 stations.
#   Because of the data history, the city series exists only from April 2024.
# * The **reference series** is the daily mean of the single AirNow monitor (available since 2020).

# %%
# INLINE: aggregate

# %%
station_daily = hourly_to_station_daily(clean)
city_daily = station_daily_to_city_daily(station_daily)
ref_daily = station_daily[station_daily["station_id"] == REF_STATION].rename(columns={"pm25_mean": "pm25"})
# one row per station (name, coordinates, provider), used for the map and the website
stations = clean.drop_duplicates("station_id")[["station_id", "name", "lat", "lon", "provider", "source"]]

print("station-days:", len(station_daily), "| city-days:", len(city_daily), "| reference days:", len(ref_daily))
ref_days_per_year = ref_daily.groupby(pd.to_datetime(ref_daily["date"]).dt.year).size().rename("reference days")
print(ref_days_per_year.to_string())

# %% [markdown]
# **Reading:** the reference series has only about 140 usable days in 2021 and 2022, because most
# hours of those years were filled-in constants and were removed. 2023-2025 are much better covered.
# We keep the gaps as gaps (no interpolation) so that we never invent data.

# %% [markdown]
# ## 7. Weather
# The hourly weather is saved in `data/raw/weather_almaty.csv`. Temperature, humidity, wind speed and pressure are
# averaged per day, precipitation is summed, and wind direction (an angle) is averaged as a vector
# through its sine and cosine (350° and 10° are both "north").

# %%
# INLINE: weather

# %%
weather_hourly = pd.read_csv(RAW / "weather_almaty.csv", parse_dates=["ts"])
weather_hourly["ts"] = pd.to_datetime(weather_hourly["ts"], utc=True).dt.tz_convert(TZ)
weather_daily = weather_hourly_to_daily(weather_hourly)

ref_daily = attach_weather(ref_daily, weather_daily)
city_daily = attach_weather(city_daily, weather_daily)
print("weather days:", len(weather_daily), "| reference days with weather:", ref_daily["w_temp_c"].notna().sum(), "of", len(ref_daily))

# %% [markdown]
# ## 8. Q1: When is PM2.5 above the norm?
#
# We use the **AirNow reference station**, the only one with data since 2020. The heating season is defined
# as October-March (months in `HEATING_MONTHS`). Helper functions:

# %%
# INLINE: analysis

# %%
ref_daily["date"] = pd.to_datetime(ref_daily["date"])
ref_daily["month"] = ref_daily["date"].dt.month
ref_daily["season"] = ref_daily["month"].map(season_of)
ref_hourly = clean[clean["station_id"] == REF_STATION]

share_above = exceedance_share(ref_daily["pm25"], WHO_DAILY)
share_by_season = ref_daily.groupby("season")["pm25"].apply(lambda s: exceedance_share(s, WHO_DAILY))
mean_by_season = ref_daily.groupby("season")["pm25"].mean()
print(f"Days above the WHO daily guideline ({WHO_DAILY:g} µg/m³): {share_above:.0%} of {len(ref_daily)} days")
print(share_by_season.map("{:.0%}".format).to_string())
print(mean_by_season.round(1).to_string())

# %% [markdown]
# ### Seasonality: month by month

# %%
monthly = ref_daily.groupby("month")["pm25"].agg(mean="mean", n="size")
monthly["share_above"] = ref_daily.groupby("month")["pm25"].apply(lambda s: exceedance_share(s, WHO_DAILY))

fig, axes = plt.subplots(1, 2, figsize=(12, 4.2))
colors = ["tab:red" if season_of(m) == "heating" else "tab:blue" for m in monthly.index]
axes[0].bar(monthly.index, monthly["mean"], color=colors)
axes[0].axhline(WHO_DAILY, color="black", ls="--", lw=1, label=f"WHO 24-h guideline ({WHO_DAILY:g})")
axes[0].set_xticks(range(1, 13))
axes[0].set_xlabel("Month (red = heating season Oct-Mar)")
axes[0].set_ylabel("Mean daily PM2.5 (µg/m³)")
axes[0].set_title("Average PM2.5 by month, AirNow station")
axes[0].legend()
axes[1].bar(monthly.index, monthly["share_above"] * 100, color=colors)
axes[1].set_xticks(range(1, 13))
axes[1].set_xlabel("Month")
axes[1].set_ylabel("Days above 15 µg/m³ (%)")
axes[1].set_ylim(0, 100)
axes[1].set_title("Share of days above the WHO daily guideline")
plt.tight_layout()
plt.show()

# %% [markdown]
# ### Hour of the day and day of the week

# %%
hour_all = profile(ref_hourly, "ts", "pm25", "hour")
hour_season = (
    ref_hourly.assign(season=ref_hourly["ts"].dt.month.map(season_of))
    .groupby(["season", ref_hourly["ts"].dt.hour.rename("hour")])["pm25"].mean().unstack(0)
)
dow = profile(ref_hourly, "ts", "pm25", "dow")

fig, axes = plt.subplots(1, 2, figsize=(12, 4.2))
hour_season["heating"].plot(ax=axes[0], color="tab:red", marker="o", ms=3, label="heating season")
hour_season["non-heating"].plot(ax=axes[0], color="tab:blue", marker="o", ms=3, label="non-heating season")
axes[0].set_xticks(range(0, 24, 3))
axes[0].set_xlabel("Hour of the day (Almaty local time)")
axes[0].set_ylabel("Mean hourly PM2.5 (µg/m³)")
axes[0].set_title("Daily rhythm at the reference station")
axes[0].legend()
axes[1].bar(dow["dow"], dow["mean"], color="tab:gray")
axes[1].set_xticks(range(7))
axes[1].set_xticklabels(["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"])
axes[1].set_xlabel("Day of the week")
axes[1].set_ylabel("Mean hourly PM2.5 (µg/m³)")
axes[1].set_ylim(0, dow["mean"].max() * 1.25)
axes[1].set_title("Day of the week (axis starts at zero)")
plt.tight_layout()
plt.show()

worst = hour_all.loc[hour_all["mean"].idxmax()]
best = hour_all.loc[hour_all["mean"].idxmin()]
print(f"Worst hour: {int(worst['hour']):02d}:00 ({worst['mean']:.1f} µg/m³); best hour: {int(best['hour']):02d}:00 ({best['mean']:.1f} µg/m³)")
print(f"Weekday means range from {dow['mean'].min():.1f} to {dow['mean'].max():.1f} µg/m³")
heat_peak = int(hour_season["heating"].idxmax())
heat_low = int(hour_season["heating"].idxmin())
print(f"Heating season: highest at {heat_peak:02d}:00 ({hour_season['heating'].max():.1f}), lowest at {heat_low:02d}:00 ({hour_season['heating'].min():.1f})")

# Do the other networks show the same daily rhythm? (heating season, each network's own stations)
heating_hourly = clean[clean["ts"].dt.month.isin(HEATING_MONTHS)]
peak_by_provider = heating_hourly.groupby(["provider", heating_hourly["ts"].dt.hour])["pm25"].mean().groupby(level=0).agg(
    peak_hour=lambda s: s.idxmax()[1], lowest_hour=lambda s: s.idxmin()[1])
peak_by_provider

# %% [markdown]
# **Reading.** Pollution is a *winter* problem: it follows the heating season. Over the whole year the worst hour at the
# reference monitor is in the evening; in the heating season it stays high from about midday into the evening and is
# lowest in the early morning (around 06:00) everywhere. The networks disagree on the exact peak hour (Clarity peaks
# later, around 21:00). Possible reasons are different locations and different conventions for labelling an hour
# (start or end of the hour, a 1-2 hour shift); so we trust the *shape* (morning low, afternoon-evening high) more than
# the exact hour. The day of the week hardly matters, which points to heating rather than weekday traffic or industry.

# %% [markdown]
# ### Calendar of smog (day x year)

# %%
cal = ref_daily.assign(year=ref_daily["date"].dt.year, doy=ref_daily["date"].dt.day_of_year)
grid = cal.pivot_table(index="year", columns="doy", values="pm25")
grid = grid.reindex(columns=range(1, 367))

fig, ax = plt.subplots(figsize=(12, 3.2))
cmap = plt.get_cmap("YlOrRd").copy()
cmap.set_bad("lightgray")  # days without data are grey, never zero
im = ax.imshow(np.ma.masked_invalid(grid.values), aspect="auto", cmap=cmap, vmin=0, vmax=150, interpolation="nearest")
ax.set_yticks(range(len(grid.index)))
ax.set_yticklabels(grid.index)
month_starts = pd.to_datetime("2025-01-01") + pd.to_timedelta(
    [pd.Timestamp(2025, m, 1).day_of_year - 1 for m in range(1, 13)], unit="D")
ax.set_xticks([d.day_of_year - 1 for d in month_starts])
ax.set_xticklabels(["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"])
ax.set_title("Daily mean PM2.5, AirNow station (grey = no data)")
ax.grid(False)
fig.colorbar(im, ax=ax, label="PM2.5 (µg/m³)", pad=0.01)
plt.tight_layout()
plt.show()

# %% [markdown]
# ### Years compared with the WHO annual guideline (5 µg/m³)

# %%
yearly = ref_daily.groupby(ref_daily["date"].dt.year)["pm25"].agg(mean="mean", days="size")
fig, ax = plt.subplots(figsize=(7, 4))
ax.bar(yearly.index.astype(str), yearly["mean"], color="tab:gray")
for x, (m, d) in enumerate(zip(yearly["mean"], yearly["days"])):
    ax.text(x, m + 0.8, f"{m:.0f}\n({d} days)", ha="center", fontsize=8)
ax.axhline(WHO_ANNUAL, color="black", ls="--", lw=1, label=f"WHO annual guideline ({WHO_ANNUAL:g})")
ax.set_xlabel("Year (2020 starts in April; 2021-2022 have many gaps)")
ax.set_ylabel("Mean of daily PM2.5 (µg/m³)")
ax.set_title("Annual average vs WHO guideline")
ax.set_ylim(0, yearly["mean"].max() * 1.25)
ax.legend()
plt.tight_layout()
plt.show()

# %% [markdown]
# **Caution:** years with many missing days (2021, 2022) are not comparable with the well covered 2023-2025,
# because the gaps are not spread evenly across the seasons. Even the best year is several times above 5 µg/m³.

# %%
update_results(RESULTS_PATH, "exceedance", {
    "who_daily": WHO_DAILY,
    "who_annual": WHO_ANNUAL,
    "share_days_above_who_daily": round(share_above, 4),
    "share_days_above_who_daily_heating": round(float(share_by_season["heating"]), 4),
    "share_days_above_who_daily_nonheating": round(float(share_by_season["non-heating"]), 4),
    "heating_mean": round(float(mean_by_season["heating"]), 1),
    "nonheating_mean": round(float(mean_by_season["non-heating"]), 1),
    "annual_mean_by_year": {str(y): round(float(m), 1) for y, m in yearly["mean"].items()},
    "days_by_year": {str(y): int(d) for y, d in yearly["days"].items()},
})
update_results(RESULTS_PATH, "hours", {
    "worst_hour": int(worst["hour"]), "worst_hour_mean": round(float(worst["mean"]), 1),
    "best_hour": int(best["hour"]), "best_hour_mean": round(float(best["mean"]), 1),
    "weekday_min_mean": round(float(dow["mean"].min()), 1), "weekday_max_mean": round(float(dow["mean"].max()), 1),
    "heating_peak_hour": heat_peak, "heating_lowest_hour": heat_low,
    "peak_hour_by_provider_heating": {p: int(v) for p, v in peak_by_provider["peak_hour"].items()},
})

# %% [markdown]
# ## 9. Q2: Where is the air worse?
#
# Stations can only be compared **over the same period**, because they were active at different times
# (and PM2.5 is much higher in winter). We therefore compare station averages inside two fixed windows:
#
# * **Winter 2025 (1 Jan - 28 Feb):** the peak of the heating season; AirNow and Clarity stations. Minimum 40 days.
# * **Dec 2025 - Jan 2026 (1 Dec - 7 Jan):** the AirGradient network, which has about 100 stations but only for these
#   few weeks. Minimum 12 days.
#
# The three providers use different sensors, so comparisons are most reliable *within* a provider.

# %%
sd_dates = station_daily.assign(date=pd.to_datetime(station_daily["date"]))


def station_means(start: str, end: str, min_days: int) -> pd.DataFrame:
    """Mean of daily means per station inside [start, end]; stations with too few days are dropped."""
    w = sd_dates[(sd_dates["date"] >= start) & (sd_dates["date"] <= end)]
    g = w.groupby("station_id").agg(days=("pm25_mean", "size"), pm25=("pm25_mean", "mean")).reset_index()
    return g[g["days"] >= min_days].merge(stations, on="station_id")


winter = station_means("2025-01-01", "2025-02-28", 40)
dec_jan = station_means("2025-12-01", "2026-01-07", 12)
print("winter window:", winter["provider"].value_counts().to_dict())
print("Dec-Jan window:", dec_jan["provider"].value_counts().to_dict())

# %%
markers = {"AirNow": "*", "Clarity": "o", "AirGradient": "^"}
vmax = 150
fig, axes = plt.subplots(1, 2, figsize=(13, 5.2))
for ax, data, title in [(axes[0], winter, "Winter 2025 (Jan-Feb)"), (axes[1], dec_jan, "Dec 2025 - Jan 2026")]:
    for prov, g in data.groupby("provider"):
        sc = ax.scatter(g["lon"], g["lat"], c=g["pm25"], cmap="YlOrRd", vmin=0, vmax=vmax,
                        marker=markers[prov], s=140 if prov == "AirNow" else 60,
                        edgecolor="black", linewidth=0.5, label=prov)
    ax.set_aspect(1 / np.cos(np.deg2rad(43.25)))
    ax.set_xlabel("Longitude (°E)")
    ax.set_ylabel("Latitude (°N)")
    ax.set_title(f"Mean PM2.5 per station: {title}")
    ax.legend(loc="lower right", fontsize=8)
fig.colorbar(sc, ax=axes, label="Mean daily PM2.5 (µg/m³)", shrink=0.8)
plt.show()

# %% [markdown]
# ### Best and worst stations in the winter window

# %%
ranked = winter.sort_values("pm25")
show = pd.concat([ranked.head(8), ranked.tail(8)])
prov_color = {"AirNow": "tab:green", "Clarity": "tab:orange", "AirGradient": "tab:purple"}
fig, ax = plt.subplots(figsize=(8, 5.5))
ax.barh([n[:30] for n in show["name"]], show["pm25"], color=[prov_color[p] for p in show["provider"]])
ax.axvline(WHO_DAILY, color="black", ls="--", lw=1)
ax.set_xlabel("Mean daily PM2.5, 1 Jan - 28 Feb 2025 (µg/m³)")
ax.set_title("8 cleanest and 8 most polluted stations, Jan-Feb 2025")
from matplotlib.patches import Patch
ax.legend(handles=[Patch(color=c, label=p) for p, c in prov_color.items() if p in set(show["provider"])]
          + [plt.Line2D([], [], color="black", ls="--", label=f"WHO 24-h guideline ({WHO_DAILY:g})")])
plt.tight_layout()
plt.show()
print(f"Cleanest: {ranked.iloc[0]['name']} ({ranked.iloc[0]['pm25']:.1f}); most polluted: {ranked.iloc[-1]['name']} ({ranked.iloc[-1]['pm25']:.1f})")
print(f"Spread between stations: {ranked['pm25'].max() / ranked['pm25'].min():.1f}x")
ag = dec_jan.sort_values("pm25")
print(f"AirGradient network, Dec-Jan: {len(ag)} stations, mean {ag['pm25'].min():.0f} to {ag['pm25'].max():.0f} µg/m³ (median {ag['pm25'].median():.0f})")

# %% [markdown]
# **Reading.** Inside the same winter weeks, station averages differ by a large factor, so *where you are in the
# city matters*. We do not name districts, because the data have no district field: we only have coordinates.
# Limitations: low-cost sensors are not calibrated against each other, the two windows contain different
# sensor networks and different weather, so absolute values must not be compared between the two maps.

# %% [markdown]
# ### North vs south
# On both maps the southern stations, nearer the mountain foothills, look cleaner. We test it inside a single network
# per window (Clarity in winter 2025, AirGradient in December 2025), so sensor calibration cannot cause it: Spearman
# correlation of station mean with latitude, and the median of the southern vs the northern half of the stations.

# %%
north_south = {}
for label, frame in [("winter_2025", winter), ("dec_jan_2026", dec_jan)]:
    main_provider = frame["provider"].value_counts().idxmax()
    f = frame[frame["provider"] == main_provider]
    rho, p_value = spearmanr(f["lat"], f["pm25"])
    south = f[f["lat"] < f["lat"].median()]["pm25"].median()
    north = f[f["lat"] >= f["lat"].median()]["pm25"].median()
    north_south[label] = {"provider": main_provider, "stations": int(len(f)), "spearman_lat": round(float(rho), 2),
                          "p_value": float(f"{p_value:.2g}"), "south_median": round(float(south), 1), "north_median": round(float(north), 1)}
pd.DataFrame(north_south).T

# %% [markdown]
# **Reading.** Within each network, the further north a station is, the dirtier its air (ρ ≈ 0.65-0.70): the southern
# half of the stations has a clearly lower median than the northern half. A likely reason is that the south lies higher,
# on the foothills, while the north is lower and closer to more heating and traffic; our data show the pattern, not
# its cause.

# %%
update_results(RESULTS_PATH, "stations", {
    "north_south": north_south,
    "n_stations_winter_window": int(len(winter)),
    "winter_window": "2025-01-01 to 2025-02-28",
    "worst_station_name": str(ranked.iloc[-1]["name"]), "worst_station_mean": round(float(ranked.iloc[-1]["pm25"]), 1),
    "best_station_name": str(ranked.iloc[0]["name"]), "best_station_mean": round(float(ranked.iloc[0]["pm25"]), 1),
    "spread_ratio": round(float(ranked["pm25"].max() / ranked["pm25"].min()), 1),
    "n_stations_dec_jan_window": int(len(dec_jan)),
    "dec_jan_median": round(float(dec_jan["pm25"].median()), 1),
    "provider_median_hourly": {p: round(float(v), 1) for p, v in clean.groupby("provider")["pm25"].median().items()},
})

# %% [markdown]
# ## 10. Q3: Which weather factors go with PM2.5?
#
# We use **Spearman rank correlation** on daily values at the reference station. It measures whether two variables
# rise and fall together, without assuming a straight line, and is robust to extreme days.
# **Correlation is not causation:** cold weather also means more heating, so temperature is partly a stand-in for
# emissions.

# %%
weather_labels = {
    "w_temp_c": "Temperature (°C)",
    "w_rh": "Relative humidity (%)",
    "w_wind_ms": "Wind speed (m/s)",
    "w_precip_mm": "Precipitation (mm/day)",
    "w_pressure_hpa": "Surface pressure (hPa)",
    "w_wind_cos": "Wind from north (+) / south (-)",
    "w_wind_sin": "Wind from east (+) / west (-)",
}
cols = list(weather_labels)
corr = {
    "all days": spearman_table(ref_daily, "pm25", cols).set_index("feature")["rho"],
    "heating": spearman_table(ref_daily[ref_daily["season"] == "heating"], "pm25", cols).set_index("feature")["rho"],
    "non-heating": spearman_table(ref_daily[ref_daily["season"] == "non-heating"], "pm25", cols).set_index("feature")["rho"],
}
corr = pd.DataFrame(corr).rename(index=weather_labels)
corr.round(2)

# %%
fig, axes = plt.subplots(1, 2, figsize=(13, 4.6), gridspec_kw={"width_ratios": [1.1, 1]})
corr.plot.barh(ax=axes[0], color=["tab:gray", "tab:red", "tab:blue"], width=0.8)
axes[0].axvline(0, color="black", lw=0.8)
axes[0].set_xlabel("Spearman correlation with daily PM2.5")
axes[0].set_title("Weather vs PM2.5 (reference station)")
axes[0].invert_yaxis()
for season, color in [("heating", "tab:red"), ("non-heating", "tab:blue")]:
    g = ref_daily[ref_daily["season"] == season]
    axes[1].scatter(g["w_temp_c"], g["pm25"], s=8, alpha=0.5, color=color, label=season)
axes[1].set_yscale("log")
axes[1].set_xlabel("Daily mean temperature (°C)")
axes[1].set_ylabel("Daily PM2.5 (µg/m³, log scale)")
axes[1].set_title("Colder days are more polluted")
axes[1].legend()
plt.tight_layout()
plt.show()
print(corr["all days"].round(2).to_string())

# %% [markdown]
# **Reading.** Across the whole year all the relations look strong: temperature is the strongest (negative), followed by
# pressure, wind direction and humidity (positive). But most of this is the *season*: winter is cold, dry, high-pressure
# and has heating. Inside the heating season only **temperature** (still clearly negative) and **precipitation**
# (negative: snow and rain wash particles out of the air) remain important, while pressure, humidity and wind speed
# drop to about zero. In the warm season everything is weak. This is an association, not proof of cause.

# %%
update_results(RESULTS_PATH, "weather", {
    "spearman_all_days": {k: round(float(v), 2) for k, v in corr["all days"].items()},
    "spearman_heating": {k: round(float(v), 2) for k, v in corr["heating"].items()},
    "spearman_nonheating": {k: round(float(v), 2) for k, v in corr["non-heating"].items()},
})

# %% [markdown]
# ## 11. Q4: Can we predict tomorrow's PM2.5?
#
# **Task.** On day *t* predict the daily mean PM2.5 of day *t+1* at the reference station.
#
# **Features** (all known on day *t*): PM2.5 today, yesterday, two days ago, the 7-day average, today's weather,
# time of year and a heating-season flag. Lags are computed on a full calendar, so "yesterday" is really yesterday.
# We build two variants:
#
# * **Model A** uses only information up to today.
# * **Model B** also uses *tomorrow's weather*. On the website this comes from a weather forecast; in training it is
#   the archived weather of that day (reanalysis), so B is slightly optimistic compared with real use.
#
# **Model:** gradient boosting (many small decision trees, each correcting the errors of the previous ones), trained
# only on our data with scikit-learn: free and without any outside service.
#
# **Honest evaluation.** The split is by time, never shuffled: train 2020-2023, validation 2024 (used only to choose
# parameters), test 2025 (looked at once). The final model is re-fitted on train+validation. Baselines: **persistence**
# ("tomorrow = today") and the **7-day average**. Metrics: MAE and RMSE in µg/m³ (lower is better) and R².

# %%
# INLINE: model

# %%
model_input = ref_daily[["date", "pm25"] + WEATHER_COLS]
fitted, predictions, metrics, splits = {}, {}, {}, {}
for name, use_next in [("A", False), ("B", True)]:
    X, y = make_features(model_input, next_day_weather=use_next)
    parts = temporal_split(X, y)
    X_tr, y_tr = parts["train"]
    X_va, y_va = parts["val"]
    X_te, y_te = parts["test"]
    best = tune_gbm(X_tr, y_tr, X_va, y_va)
    model = fit_gbm(pd.concat([X_tr, X_va]), pd.concat([y_tr, y_va]), **best)
    fitted[name] = (model, list(X.columns), best)
    predictions[name] = pd.Series(model.predict(X_te), index=X_te.index)
    metrics[name] = evaluate(y_te, predictions[name])
    splits[name] = (X_te, y_te, len(X_tr) + len(X_va))
    print(f"Model {name}: {len(X_tr)} train, {len(X_va)} validation, {len(X_te)} test days; best parameters {best}")

X_te, y_te, n_fit_days = splits["B"]
metrics["persistence"] = evaluate(y_te, persistence_forecast(X_te))
metrics["7-day mean"] = evaluate(y_te, X_te["pm25_roll7"])
table = pd.DataFrame(metrics).T.loc[["persistence", "7-day mean", "A", "B"]].round(2)
table.index = ["Persistence (tomorrow = today)", "7-day average", "Model A (no weather for tomorrow)", "Model B (with tomorrow's weather)"]
table.columns = ["MAE (µg/m³)", "RMSE (µg/m³)", "R²"]
table

# %%
skill_a = skill_vs_baseline(metrics["A"]["mae"], metrics["persistence"]["mae"])
skill_b = skill_vs_baseline(metrics["B"]["mae"], metrics["persistence"]["mae"])
print(f"Test period: {X_te.index.min().date()} -> {X_te.index.max().date()} ({len(X_te)} days)")
print(f"MAE reduction versus persistence: model A {skill_a:.1%}, model B {skill_b:.1%}")

# By season: where does the model help?
bad = {"season": X_te.index.month.map(season_of)}
by_season = pd.DataFrame({
    "persistence MAE": (y_te - persistence_forecast(X_te)).abs().groupby(bad["season"]).mean(),
    "model B MAE": (y_te - predictions["B"]).abs().groupby(bad["season"]).mean(),
    "days": y_te.groupby(bad["season"]).size(),
}).round(1)
by_season

# %%
fig, axes = plt.subplots(1, 2, figsize=(13, 4.5), gridspec_kw={"width_ratios": [2, 1]})
target_dates = y_te.index + pd.Timedelta(days=1)
axes[0].plot(target_dates, y_te.values, color="black", lw=1.2, label="actual")
axes[0].plot(target_dates, persistence_forecast(X_te).values, color="tab:gray", lw=0.9, alpha=0.8, label="persistence")
axes[0].plot(target_dates, predictions["B"].values, color="tab:red", lw=1.1, label="model B")
axes[0].set_xlabel("Date (2025 test period)")
axes[0].set_ylabel("Daily mean PM2.5 (µg/m³)")
axes[0].set_title("Forecast for the next day vs actual")
axes[0].legend()
axes[1].scatter(y_te, predictions["B"], s=10, alpha=0.5, color="tab:red")
lim = max(y_te.max(), predictions["B"].max()) * 1.05
axes[1].plot([0, lim], [0, lim], color="black", lw=0.8, ls="--")
axes[1].set_xlim(0, lim)
axes[1].set_ylim(0, lim)
axes[1].set_xlabel("Actual PM2.5 (µg/m³)")
axes[1].set_ylabel("Predicted PM2.5 (µg/m³)")
axes[1].set_title("Model B: predicted vs actual")
plt.tight_layout()
plt.show()

# %% [markdown]
# **Reading.** The model follows the big winter episodes, but, like any forecast of smog, it underestimates the sharpest
# peaks. It beats "tomorrow = today" and the 7-day average on the test year; tomorrow's weather adds a further gain.
# The gain is real but **moderate**: persistence is already a strong baseline because smog lasts for days.

# %% [markdown]
# ### Can it warn about a bad day?
# We ask a simpler question: will tomorrow be **above the WHO 24-hour guideline (15 µg/m³)**?

# %%
exceed = {
    "persistence": exceedance_scores(y_te, persistence_forecast(X_te), WHO_DAILY),
    "model B": exceedance_scores(y_te, predictions["B"], WHO_DAILY),
}
pd.DataFrame(exceed).T.round(3).rename(columns={"accuracy": "accuracy (all days)", "recall": "recall (bad days found)"})

# %% [markdown]
# ### Why? Feature importance with SHAP
# SHAP values show how much each feature pushed an individual prediction up or down; averaged over the test days
# they give a fair ranking of what the model relies on.

# %%
import shap

model_b, feature_names_b, best_b = fitted["B"]
shap_values = shap.TreeExplainer(model_b).shap_values(X_te)
shap_summary = pd.DataFrame({"feature": feature_names_b, "mean_abs_shap": np.abs(shap_values).mean(axis=0)})
shap_summary = shap_summary.sort_values("mean_abs_shap", ascending=False).reset_index(drop=True)
shap_summary["label"] = shap_summary["feature"].map(FEATURE_LABELS)

top = shap_summary.head(10).iloc[::-1]
fig, ax = plt.subplots(figsize=(7.5, 4.5))
ax.barh(top["label"], top["mean_abs_shap"], color="tab:red")
ax.set_xlabel("Mean |SHAP value| (µg/m³ effect on the forecast)")
ax.set_title("What drives tomorrow's forecast? (model B, test days)")
plt.tight_layout()
plt.show()
shap_summary.head(8)

# %% [markdown]
# **Reading.** Today's pollution level dominates, which is why persistence is hard to beat; the weather features
# (temperature, tomorrow's wind and precipitation) explain the *changes* between today and tomorrow.

# %%
update_results(RESULTS_PATH, "model", {
    "test_start": str(X_te.index.min().date()), "test_end": str(X_te.index.max().date()),
    "n_test_days": int(len(X_te)), "n_fit_days": int(n_fit_days),
    "baseline_mae": round(metrics["persistence"]["mae"], 2), "baseline_rmse": round(metrics["persistence"]["rmse"], 2),
    "baseline_r2": round(metrics["persistence"]["r2"], 2),
    "mean7_mae": round(metrics["7-day mean"]["mae"], 2),
    "model_mae": round(metrics["B"]["mae"], 2), "model_rmse": round(metrics["B"]["rmse"], 2),
    "model_r2": round(metrics["B"]["r2"], 2), "skill": round(skill_b, 3),
    "variant_no_future_weather": {
        "mae": round(metrics["A"]["mae"], 2), "rmse": round(metrics["A"]["rmse"], 2),
        "r2": round(metrics["A"]["r2"], 2), "skill": round(skill_a, 3),
    },
    "exceedance_accuracy_model": round(exceed["model B"]["accuracy"], 3),
    "exceedance_accuracy_baseline": round(exceed["persistence"]["accuracy"], 3),
    "exceedance_recall_model": round(exceed["model B"]["recall"], 3),
    "exceedance_recall_baseline": round(exceed["persistence"]["recall"], 3),
    "top_feature": str(shap_summary.loc[0, "label"]),
    "best_params": {k: (v if isinstance(v, str) else int(v)) for k, v in best_b.items()},
})
save_model(fitted["A"][0], fitted["A"][1], PROCESSED / "model_A.joblib")
save_model(model_b, feature_names_b, PROCESSED / "model_B.joblib")
shap_summary.to_csv(PROCESSED / "shap_summary.csv", index=False)
pd.DataFrame({
    "date": target_dates, "actual": y_te.values, "persistence": persistence_forecast(X_te).values,
    "model_a": predictions["A"].values, "model_b": predictions["B"].values,
}).to_parquet(PROCESSED / "test_predictions.parquet")

# %% [markdown]
# ### Further ahead: 1 to 7 days
# For the website a user picks a **date** (up to a week ahead) instead of "tomorrow". We train one **direct** model
# per horizon *h* = 1..7: features of day *t* (as above) plus the weather of the target day *t+h* (from a weather
# forecast on the website), target = PM2.5 of day *t+h*. Same split, same tuning on 2024, test once on 2025.
# Baselines: persistence ("the day in *h* days = today") and the **normal level** for that day of the year
# (average of 2020-2024 within ±7 days). Beyond 7 days the website shows only the normal level, not a forecast.

# %%
# INLINE: local

# %%
fit_days = ref_daily[pd.to_datetime(ref_daily["date"]) <= pd.Timestamp(VAL_END)]
normal = day_of_year_normal(fit_days)          # fitted on 2020-2024 only, so 2025 stays unseen
horizon_rows = []
for h in range(1, 8):
    X, y = make_features(model_input, next_day_weather=True, horizon=h)
    parts = temporal_split(X, y)
    (X_tr, y_tr), (X_va, y_va), (X_te_h, y_te_h) = parts["train"], parts["val"], parts["test"]
    best_h = tune_gbm(X_tr, y_tr, X_va, y_va)
    model_h = fit_gbm(pd.concat([X_tr, X_va]), pd.concat([y_tr, y_va]), **best_h)
    save_model(model_h, list(X.columns), PROCESSED / f"model_h{h}.joblib")
    clim = normal.loc[(X_te_h.index + pd.Timedelta(days=h)).dayofyear].to_numpy()
    horizon_rows.append({
        "horizon (days)": h, "test days": len(X_te_h),
        "model MAE": evaluate(y_te_h, model_h.predict(X_te_h))["mae"],
        "persistence MAE": evaluate(y_te_h, X_te_h["pm25_lag0"])["mae"],
        "normal-level MAE": evaluate(y_te_h, clim)["mae"],
    })
horizons = pd.DataFrame(horizon_rows).set_index("horizon (days)").round(2)
horizons

# %%
fig, ax = plt.subplots(figsize=(7.5, 4))
for col, color in [("model MAE", "tab:red"), ("persistence MAE", "tab:gray"), ("normal-level MAE", "tab:blue")]:
    ax.plot(horizons.index, horizons[col], marker="o", color=color, label=col.replace(" MAE", ""))
ax.set_xlabel("Days ahead")
ax.set_ylabel("MAE on 2025 (µg/m³)")
ax.set_title("Forecast error grows with the horizon")
ax.legend()
plt.tight_layout()
plt.show()

# %% [markdown]
# **Reading.** The error grows with the horizon, as it should: smog persists for a few days, so the first days
# profit from today's level, while a week ahead the model is close to the normal level for the season. The model stays
# better than both baselines at every horizon, which is why the website offers a forecast up to 7 days and only the
# normal level after that.

# %% [markdown]
# ### From the reference monitor to "my place"
# The forecast is for the reference monitor. To give a value for any point of the city we compute a **local factor**
# for every station and season: on each day, the station divided by the median of *its own network* that day (this
# removes the offset between uncalibrated networks), then the median over days. The website interpolates these factors
# between stations (inverse-distance weighting, as on the smog map) and multiplies the forecast by the factor.
# Assumption: the reference monitor represents a typical place (Clarity sensors read on average about the same as it
# in the heating season).

# %%
factors = local_factors(station_daily, stations)
factors = factors.merge(stations[["station_id", "name", "lat", "lon", "provider"]], on="station_id")
fig, axes = plt.subplots(1, 2, figsize=(12, 4.8), sharex=True, sharey=True)
for ax, season in zip(axes, ["heating", "non-heating"]):
    f = factors[factors["season"] == season]
    sc = ax.scatter(f["lon"], f["lat"], c=f["factor"], cmap="RdYlGn_r", vmin=0.5, vmax=1.5, s=28, edgecolor="k", lw=0.3)
    ax.set_title(f"Local factor, {season} season ({len(f)} stations)")
    ax.set_xlabel("Longitude")
axes[0].set_ylabel("Latitude")
fig.colorbar(sc, ax=axes, label="x typical place")
plt.show()
factors.groupby("season")["factor"].describe().round(2)

# %%
factors.to_parquet(PROCESSED / "local_factors.parquet")
normal.to_frame().to_parquet(PROCESSED / "doy_normal.parquet")
f_heat = factors[factors["season"] == "heating"]["factor"]
update_results(RESULTS_PATH, "horizons", {
    "mae_model": [round(v, 2) for v in horizons["model MAE"]],
    "mae_persistence": [round(v, 2) for v in horizons["persistence MAE"]],
    "mae_normal": [round(v, 2) for v in horizons["normal-level MAE"]],
    "test_days": [int(v) for v in horizons["test days"]],
    "local_factor_stations_heating": int(len(f_heat)),
    "local_factor_heating_p10_p90": [round(float(f_heat.quantile(0.1)), 2), round(float(f_heat.quantile(0.9)), 2)],
})

# %% [markdown]
# ## 12. Saving processed data and key numbers
# Processed tables go to `data/processed/`. Key numbers go to `results.json`; later the website,
# slides and video read their numbers only from this file.

# %%
clean.to_parquet(PROCESSED / "clean_hourly.parquet")
station_daily.to_parquet(PROCESSED / "station_daily.parquet")
city_daily.to_parquet(PROCESSED / "city_daily.parquet")
ref_daily.to_parquet(PROCESSED / "ref_daily.parquet")
weather_daily.to_parquet(PROCESSED / "weather_daily.parquet")
stations.to_parquet(PROCESSED / "stations.parquet")

update_results(RESULTS_PATH, "data", {
    "n_stations_raw": int(raw["station_id"].nunique()),
    "n_stations_used": int(clean["station_id"].nunique()),
    "n_rows_raw": int(len(raw)),
    "n_rows_clean": int(len(clean)),
    "period_start": str(clean["ts"].min().date()),
    "period_end": str(clean["ts"].max().date()),
    "n_city_days": int(len(city_daily)),
    "n_reference_days": int(len(ref_daily)),
    "reference_station": REF_STATION,
})
update_results(RESULTS_PATH, "cleaning", {
    row["step"]: int(row["rows_removed"]) for _, row in cleaning_log.iloc[1:].iterrows()
})
load_results(RESULTS_PATH)["data"]

# %% [markdown]
# ## 13. Conclusions and limitations
# (The numbers below are read from `results.json`, so they always match the analysis above.)

# %%
from IPython.display import Markdown, display

R = load_results(RESULTS_PATH)
E, H, S, W, M = R["exceedance"], R["hours"], R["stations"], R["weather"], R["model"]
display(Markdown(f"""
**Q1 - When?** PM2.5 is a *winter* problem. At the reference station the heating-season average is
**{E['heating_mean']} µg/m³** against **{E['nonheating_mean']} µg/m³** in the warm months, and
**{E['share_days_above_who_daily_heating']:.0%}** of heating-season days exceed the WHO 24-hour guideline
({E['who_daily']:g} µg/m³) versus {E['share_days_above_who_daily_nonheating']:.0%} of warm-season days. Over the year the worst
hour is **{H['worst_hour']:02d}:00** ({H['worst_hour_mean']} µg/m³) and the cleanest **{H['best_hour']:02d}:00** ({H['best_hour_mean']} µg/m³);
in the heating season the reference monitor peaks at {H['heating_peak_hour']:02d}:00. Early morning is the cleanest time in every
network, while the exact peak hour differs between networks.
The day of the week barely matters ({H['weekday_min_mean']}-{H['weekday_max_mean']} µg/m³). Even the best-covered years
(2023-2025) average {E['annual_mean_by_year']['2023']}-{E['annual_mean_by_year']['2025']} µg/m³, about five times the WHO annual
guideline of {E['who_annual']:g} µg/m³.

**Q2 - Where?** In the winter 2025 window station averages range from **{S['best_station_mean']}** ({S['best_station_name']}) to
**{S['worst_station_mean']}** µg/m³ ({S['worst_station_name']}), a factor of {S['spread_ratio']}. Location matters, but different
sensor providers are not calibrated against each other.

**Q3 - Why?** Temperature has the strongest negative relation with PM2.5 (Spearman rho =
{W['spearman_all_days']['Temperature (°C)']} over all days, {W['spearman_heating']['Temperature (°C)']} inside the heating season);
precipitation also goes with cleaner air in winter. This is association, not causation: cold weather also means more heating.

**Q4 - Forecast.** On the 2025 test days ({M['n_test_days']} days) the model's mean absolute error is
**{M['model_mae']} µg/m³** against {M['baseline_mae']} for "tomorrow = today", an improvement of **{M['skill']:.0%}**
(**{M['variant_no_future_weather']['skill']:.0%}** without tomorrow's weather). The gain is real but moderate.

**Limitations.**
* Before April 2024 only one station exists, so long-term results rest on a single monitor, and 2021-2022 have many gaps
  (stuck values were removed, nothing was interpolated).
* The three sensor networks differ in calibration; the many-station maps cover short windows.
* The forecast is evaluated on one test year; model B uses archived weather for tomorrow, so real-life accuracy with a weather
  forecast will be a little lower. The test set ends in November 2025, before the December smog.
* Heating-season months (October-March) are our simplification of the real heating period.
* The sensor networks disagree on the exact hour of the daily peak (possibly different hour-labelling conventions).
"""))

# %% [markdown]
# ## 14. Sources and AI disclosure
#
# **Data**
# * Air quality: Kaggle dataset *Historical Air Quality Measurements: Almaty, KZ* (`fichka/almaty-air-quality-history`,
#   licence MIT), compiled from the OpenAQ platform (openaq.org).
# * Weather: Open-Meteo Historical Weather API (open-meteo.com); *weather data by Open-Meteo.com*.
# * Guideline values: World Health Organization, *WHO global air quality guidelines* (2021): PM2.5 annual mean 5 µg/m³,
#   24-hour mean 15 µg/m³.
#
# **Software:** Python, pandas, NumPy, SciPy, scikit-learn, SHAP, matplotlib, jupytext, nbconvert.
#
# **AI tools:** the code, tests and text of this notebook were developed with the help of **Claude (Anthropic, via Claude
# Code)** as a coding assistant, under the direction of the group. *(Team: confirm or edit this statement before submission.)*
