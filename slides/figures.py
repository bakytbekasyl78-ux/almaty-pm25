"""The notebook's key charts, re-drawn from data/processed in the deck's dark colours (PNG, transparent background).

Same data and the same computations as notebooks/SDS311_Project_GroupName.ipynb; only the styling differs.
Run: .venv/bin/python slides/figures.py   -> slides/build/fig_*.png
"""
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from pm25.analysis import season_of  # noqa: E402
from pm25.cleaning import clean_hourly, load_raw  # noqa: E402
from pm25.constants import WHO_ANNUAL, WHO_DAILY  # noqa: E402

P = ROOT / "data" / "processed"
OUT = ROOT / "slides" / "build"
R = json.loads((ROOT / "results.json").read_text())

INK, MUTED, GRID = "#E9EEF6", "#9AA7BD", "#26324A"
AMBER, RED, GREEN, YELLOW, ORANGE, PURPLE, BLUE = "#F5A524", "#EF4444", "#34D399", "#FACC15", "#FB923C", "#C084FC", "#60A5FA"
BANDS = [(15, GREEN), (35, YELLOW), (55, ORANGE), (150, RED), (1e9, PURPLE)]


def aqi(v):
    return next(c for b, c in BANDS if v <= b)


plt.rcParams.update({
    "font.family": "Arial", "font.size": 13, "text.color": INK, "axes.labelcolor": MUTED, "xtick.color": MUTED,
    "ytick.color": MUTED, "axes.edgecolor": GRID, "axes.facecolor": "none", "figure.facecolor": "none",
    "savefig.facecolor": "none", "axes.grid": True, "grid.color": GRID, "grid.linewidth": .8, "axes.spines.top": False,
    "axes.spines.right": False, "axes.titlesize": 15, "axes.titleweight": "bold", "axes.titlecolor": INK,
    "axes.titlelocation": "left", "axes.titlepad": 12, "legend.frameon": False, "legend.labelcolor": INK,
})


def save(fig, name, keep_titles=False):
    """The slide's headline carries the message, so single-panel charts lose their title; panel titles stay."""
    if not keep_titles:
        for ax in fig.axes:
            ax.set_title("")
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"fig_{name}.png", dpi=220, bbox_inches="tight", transparent=True)
    plt.close(fig)


def ref():
    d = pd.read_parquet(P / "ref_daily.parquet")
    d["date"] = pd.to_datetime(d["date"])
    return d


def cleaning():
    raw = load_raw(ROOT / "data" / "raw" / "air_quality_data.csv")
    clean, _ = clean_hourly(raw)
    fig, ax = plt.subplots(figsize=(7.2, 4.0))
    bins = np.linspace(0, 1000, 101)
    ax.hist(raw["pm25"].dropna().clip(0, 1000), bins=bins, color=MUTED, alpha=.55, label="raw")
    ax.hist(clean["pm25"], bins=bins, color=AMBER, alpha=.9, label="cleaned")
    ax.set_yscale("log")
    ax.set_xlabel("hourly PM2.5 (µg/m³)")
    ax.set_ylabel("readings (log scale)")
    ax.set_title("Distribution of PM2.5: the 500-1000 spike is removed")
    ax.legend()
    save(fig, "cleaning")


def stations_timeline():
    sd = pd.read_parquet(P / "station_daily.parquet")
    sd["month"] = pd.to_datetime(sd["date"]).dt.to_period("M").dt.to_timestamp()
    n = sd.groupby("month")["station_id"].nunique()
    full = n.reindex(pd.date_range(n.index.min(), n.index.max(), freq="MS"), fill_value=0)
    fig, ax = plt.subplots(figsize=(10, 2.9))
    ax.bar(full.index, full.values, width=25, color=[AMBER if v > 1 else BLUE for v in full.values])
    ax.set_ylabel("stations")
    ax.set_title("Stations with data, per month")
    ax.annotate("one station\n(AirNow)", xy=(pd.Timestamp("2022-06-01"), 1), xytext=(pd.Timestamp("2021-06-01"), 40),
                color=INK, fontsize=12, arrowprops=dict(arrowstyle="-", color=MUTED))
    save(fig, "stations_timeline")


def monthly():
    d = ref()
    m = d.groupby(d["date"].dt.month)["pm25"].mean()
    share = d.assign(above=d["pm25"] > WHO_DAILY).groupby(d["date"].dt.month)["above"].mean() * 100
    names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.1))
    axes[0].bar(names, m.values, color=[aqi(v) for v in m.values])
    axes[0].axhline(WHO_DAILY, color=INK, ls="--", lw=1.2, label="WHO 24-hour guideline: 15")
    axes[0].legend(loc="upper center", fontsize=11)
    axes[0].set_title("Average PM2.5 by month, AirNow station")
    axes[0].set_ylabel("µg/m³")
    axes[1].bar(names, share.values, color=[RED if v > 50 else MUTED for v in share.values])
    axes[1].set_ylim(0, 100)
    axes[1].set_title("Share of days above the WHO daily guideline")
    axes[1].set_ylabel("% of days")
    for ax in axes:
        ax.grid(axis="x", visible=False)
        ax.tick_params(axis="x", labelsize=11)
    save(fig, "monthly", keep_titles=True)


def annual():
    a = R["exceedance"]["annual_mean_by_year"]
    years, vals = list(a.keys()), list(a.values())
    fig, ax = plt.subplots(figsize=(7.2, 4.1))
    ax.bar(years, vals, color=[aqi(v) for v in vals], width=.62)
    ax.axhline(WHO_ANNUAL, color=INK, ls="--", lw=1.4, label="WHO annual guideline: 5")
    ax.legend(loc="upper right", fontsize=11)
    ax.set_ylim(0, 52)
    for x, v in zip(years, vals):
        ax.text(x, v + 1, f"{v:.0f}", ha="center", color=INK, fontsize=12, fontweight="bold")
    ax.set_title("Annual average vs WHO guideline")
    ax.set_ylabel("µg/m³")
    ax.grid(axis="x", visible=False)
    save(fig, "annual")


def calendar():
    d = ref()
    cal = d.assign(year=d["date"].dt.year, doy=d["date"].dt.day_of_year)
    grid = cal.pivot_table(index="year", columns="doy", values="pm25")
    grid = grid.reindex(columns=range(1, 367))
    from matplotlib.colors import BoundaryNorm, ListedColormap
    cmap = ListedColormap([GREEN, YELLOW, ORANGE, RED, PURPLE])
    cmap.set_bad("#1A2336")
    norm = BoundaryNorm([0, 15, 35, 55, 150, 1000], cmap.N)
    fig, ax = plt.subplots(figsize=(12, 3.4))
    ax.imshow(np.ma.masked_invalid(grid.values), aspect="auto", cmap=cmap, norm=norm, interpolation="nearest")
    ax.set_yticks(range(len(grid.index)), grid.index)
    starts = [1, 32, 60, 91, 121, 152, 182, 213, 244, 274, 305, 335]
    ax.set_xticks([s - 1 for s in starts], ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"])
    ax.grid(False)
    ax.set_title("Daily mean PM2.5, AirNow station (dark = no data)")
    save(fig, "calendar")


def hours():
    c = pd.read_parquet(P / "clean_hourly.parquet", columns=["station_id", "ts", "pm25"])
    h = c[c["station_id"] == R["data"]["reference_station"]]
    prof = h.assign(season=h["ts"].dt.month.map(season_of)).groupby(["season", h["ts"].dt.hour.rename("hour")])["pm25"].mean().unstack(0)
    fig, ax = plt.subplots(figsize=(7.2, 4.1))
    ax.plot(prof.index, prof["heating"], color=RED, lw=3, label="heating season (Oct-Mar)")
    ax.plot(prof.index, prof["non-heating"], color=GREEN, lw=3, label="warm season (Apr-Sep)")
    ax.axhline(WHO_DAILY, color=INK, ls="--", lw=1)
    ax.set_xticks(range(0, 24, 3), [f"{x:02d}:00" for x in range(0, 24, 3)])
    ax.set_ylabel("µg/m³")
    ax.set_title("Daily rhythm at the reference station")
    ax.legend(loc="upper left")
    save(fig, "hours")


def stations():
    sd = pd.read_parquet(P / "station_daily.parquet")
    st = pd.read_parquet(P / "stations.parquet")
    sd["date"] = pd.to_datetime(sd["date"])
    w = sd[(sd["date"] >= "2025-01-01") & (sd["date"] <= "2025-02-28")]
    s = w.groupby("station_id")["pm25_mean"].agg(["mean", "size"]).query("size >= 40").join(st.set_index("station_id")["name"])
    s = s.sort_values("mean")
    pick = pd.concat([s.head(8), s.tail(8)])
    fig, ax = plt.subplots(figsize=(7.4, 5.2))
    ax.barh(pick["name"].str.slice(0, 28), pick["mean"], color=[aqi(v) for v in pick["mean"]])
    ax.axvline(WHO_DAILY, color=INK, ls="--", lw=1)
    ax.set_xlabel("mean PM2.5, Jan-Feb 2025 (µg/m³)")
    ax.set_title("8 cleanest and 8 most polluted stations")
    ax.grid(axis="y", visible=False)
    ax.tick_params(axis="y", labelsize=10.5)
    save(fig, "stations")


def local_factors():
    f = pd.read_parquet(P / "local_factors.parquet")
    f = f[f["season"] == "heating"]
    fig, ax = plt.subplots(figsize=(6.2, 5.0))
    sc = ax.scatter(f["lon"], f["lat"], c=f["factor"], cmap="RdYlGn_r", vmin=.5, vmax=1.5, s=46, edgecolor="#0B1322", lw=.6)
    cb = fig.colorbar(sc, ax=ax, fraction=.046, pad=.03)
    cb.set_label("× typical place", color=MUTED)
    cb.ax.tick_params(colors=MUTED)
    cb.outline.set_edgecolor(GRID)
    ax.set_xlabel("longitude")
    ax.set_ylabel("latitude")
    ax.set_title(f"Local factor, heating season ({len(f)} stations)")
    save(fig, "local_factors")


def weather():
    sp_all, sp_heat = R["weather"]["spearman_all_days"], R["weather"]["spearman_heating"]
    order = ["Temperature (°C)", "Precipitation (mm/day)", "Surface pressure (hPa)", "Relative humidity (%)", "Wind speed (m/s)"]
    labels = ["Temperature", "Precipitation", "Pressure", "Humidity", "Wind speed"]
    y = np.arange(len(order))
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.2), gridspec_kw={"width_ratios": [1.1, 1]})
    ba = axes[0].barh(y + .19, [sp_all[k] for k in order], height=.36, color=MUTED, label="all days")
    bh = axes[0].barh(y - .19, [sp_heat[k] for k in order], height=.36, color=AMBER, label="heating season")
    for bars, vals in [(ba, [sp_all[k] for k in order]), (bh, [sp_heat[k] for k in order])]:   # value at the end of each bar
        for bar, v in zip(bars, vals):
            x = bar.get_width()
            axes[0].text(x + (0.02 if x >= 0 else -0.02), bar.get_y() + bar.get_height() / 2, f"{v:+.2f}".replace("-", "−"),
                         va="center", ha="left" if x >= 0 else "right", fontsize=10.5, color=INK)
    axes[0].set_yticks(y, labels)
    axes[0].invert_yaxis()
    axes[0].axvline(0, color=INK, lw=1)
    axes[0].set_xlim(-1.0, 1.0)
    axes[0].set_xlabel("Spearman correlation with daily PM2.5")
    axes[0].set_title("Weather vs PM2.5 (reference station)")
    axes[0].legend(loc="upper right", frameon=True, facecolor="#0B1020", edgecolor=GRID, framealpha=1)
    axes[0].grid(axis="y", visible=False)
    d = ref().dropna(subset=["w_temp_c"])
    axes[1].scatter(d["w_temp_c"], d["pm25"], s=9, alpha=.45, c=[aqi(v) for v in d["pm25"]], lw=0)
    axes[1].set_xlabel("daily temperature (°C)")
    axes[1].set_ylabel("PM2.5 (µg/m³)")
    axes[1].set_title("Colder days are more polluted")
    save(fig, "weather", keep_titles=True)


def forecast():
    p = pd.read_parquet(P / "test_predictions.parquet")
    p["date"] = pd.to_datetime(p["date"])
    fig, axes = plt.subplots(1, 2, figsize=(12.4, 4.2), gridspec_kw={"width_ratios": [2.1, 1]})
    axes[0].plot(p["date"], p["actual"], color=INK, lw=1.4, label="actual")
    axes[0].plot(p["date"], p["persistence"], color=MUTED, lw=1, ls="--", alpha=.8, label="tomorrow = today")
    axes[0].plot(p["date"], p["model_b"], color=AMBER, lw=2, label="model")
    axes[0].set_ylabel("µg/m³")
    axes[0].set_title("Forecast for the next day vs actual (2025, never seen in training)")
    axes[0].legend(loc="upper right")
    import matplotlib.dates as mdates
    axes[0].xaxis.set_major_locator(mdates.MonthLocator(bymonth=[1, 3, 5, 7, 9, 11]))
    axes[0].xaxis.set_major_formatter(mdates.DateFormatter("%b"))
    axes[1].scatter(p["actual"], p["model_b"], s=12, alpha=.6, color=AMBER, lw=0)
    lim = max(p["actual"].max(), p["model_b"].max()) * 1.05
    axes[1].plot([0, lim], [0, lim], color=INK, lw=1, ls="--")
    axes[1].set_xlim(0, lim)
    axes[1].set_ylim(0, lim)
    axes[1].set_xlabel("actual")
    axes[1].set_ylabel("predicted")
    axes[1].set_title("Predicted vs actual")
    save(fig, "forecast", keep_titles=True)


def shap():
    s = pd.read_csv(P / "shap_summary.csv").head(8).iloc[::-1]
    fig, ax = plt.subplots(figsize=(7.2, 4.4))
    colors = [AMBER if i >= len(s) - 3 else MUTED for i in range(len(s))]
    ax.barh(s["label"], s["mean_abs_shap"], color=colors)
    ax.set_xlabel("mean |SHAP| (µg/m³ effect on the forecast)")
    ax.set_title("What drives tomorrow's forecast?")
    ax.grid(axis="y", visible=False)
    save(fig, "shap")


def horizons():
    h = R["horizons"]
    x = np.arange(1, 8)
    fig, ax = plt.subplots(figsize=(7.2, 4.1))
    ax.plot(x, h["mae_persistence"], marker="o", color=MUTED, lw=2.4, label="same as today")
    ax.plot(x, h["mae_normal"], marker="o", color=BLUE, lw=2.4, label="normal level for the date")
    ax.plot(x, h["mae_model"], marker="o", color=AMBER, lw=3, label="our model")
    ax.set_xticks(x)
    ax.set_xlabel("days ahead")
    ax.set_ylabel("MAE on 2025 (µg/m³)")
    ax.set_ylim(0, 13)
    ax.set_title("Forecast error grows with the horizon")
    ax.legend(loc="lower right")
    save(fig, "horizons")


def stripes():
    """One vertical stripe per day, coloured by the daily mean at the reference monitor (dark = no data)."""
    d = ref().set_index("date")["pm25"]
    full = d.reindex(pd.date_range("2020-04-01", "2025-12-31", freq="D"))
    from matplotlib.colors import BoundaryNorm, ListedColormap
    cmap = ListedColormap([GREEN, YELLOW, ORANGE, RED, PURPLE])
    cmap.set_bad("#111827")
    norm = BoundaryNorm([0, 15, 35, 55, 150, 1000], cmap.N)
    fig = plt.figure(figsize=(16, 2.2))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.imshow(np.ma.masked_invalid(full.values)[None, :], aspect="auto", cmap=cmap, norm=norm, interpolation="nearest")
    ax.set_axis_off()
    fig.savefig(OUT / "fig_stripes.png", dpi=200, transparent=True)
    plt.close(fig)


def daily_series():
    d = ref().set_index("date")["pm25"]
    full = d.reindex(pd.date_range(d.index.min(), d.index.max(), freq="D"))
    fig, ax = plt.subplots(figsize=(12, 3.9))
    ax.fill_between(full.index, full.values, color=AMBER, alpha=.25, lw=0)
    ax.plot(full.index, full.values, color=AMBER, lw=.9)
    ax.axhline(WHO_DAILY, color=INK, ls="--", lw=1, label="WHO 24-hour guideline: 15")
    top = d.idxmax()
    ax.scatter([top], [d.max()], s=70, color=RED, zorder=5)
    ax.annotate(f"{d.max():.0f} µg/m³ · {top:%d %b %Y}", xy=(top, d.max()), xytext=(25, -8), textcoords="offset points", color=INK, fontsize=13, fontweight="bold")
    ax.set_ylabel("daily mean PM2.5 (µg/m³)")
    ax.legend(loc="upper right")
    save(fig, "daily_series")


def providers():
    raw = load_raw(ROOT / "data" / "raw" / "air_quality_data.csv")
    clean, _ = clean_hourly(raw)
    a, b = raw["provider"].value_counts(), clean["provider"].value_counts()
    order = a.index.tolist()
    y = np.arange(len(order))
    fig, ax = plt.subplots(figsize=(6.4, 3.2))
    ax.barh(y + .2, [a[k] for k in order], height=.38, color=MUTED, label="raw")
    ax.barh(y - .2, [b.get(k, 0) for k in order], height=.38, color=AMBER, label="after cleaning")
    ax.set_yticks(y, order)
    ax.invert_yaxis()
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v / 1000:.0f}k"))
    ax.set_xlabel("hourly readings")
    ax.legend(loc="lower right")
    ax.grid(axis="y", visible=False)
    save(fig, "providers")


def station_maps():
    sd = pd.read_parquet(P / "station_daily.parquet")
    st = pd.read_parquet(P / "stations.parquet").set_index("station_id")
    sd["date"] = pd.to_datetime(sd["date"])
    fig, axes = plt.subplots(1, 2, figsize=(12, 5.0), sharex=True, sharey=True)
    for ax, (a, b, mind, title) in zip(axes, [("2025-01-01", "2025-02-28", 40, "Jan-Feb 2025"), ("2025-12-01", "2026-01-07", 12, "Dec 2025 - early Jan 2026")]):
        w = sd[(sd["date"] >= a) & (sd["date"] <= b)]
        m = w.groupby("station_id")["pm25_mean"].agg(["mean", "size"]).query("size >= @mind").join(st[["lat", "lon"]])
        ax.scatter(m["lon"], m["lat"], c=[aqi(v) for v in m["mean"]], s=60, edgecolor="#0B1322", lw=.6)
        ax.set_title(f"{title} · {len(m)} stations")
        ax.set_xlabel("longitude")
    axes[0].set_ylabel("latitude")
    save(fig, "station_maps", keep_titles=True)


if __name__ == "__main__":
    for f in [stripes, daily_series, providers, station_maps, cleaning, stations_timeline, monthly, annual, calendar, hours, stations, local_factors, weather, forecast, shap, horizons]:
        f()
        print("ok", f.__name__)
