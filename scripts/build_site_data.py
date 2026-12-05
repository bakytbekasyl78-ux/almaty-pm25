"""Aggregate data/processed/ (written by the notebook) into small files in site/data/ for a fast website.

Run from the project root after the notebook:  python scripts/build_site_data.py
No network access. Deterministic.
"""
import shutil
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from pm25.analysis import season_of  # noqa: E402

P = ROOT / "data" / "processed"
OUT = ROOT / "site" / "data"
MIN_HOURS_MONTH_ALLDAY = 72   # station-month needs >= 3 days of hourly data for the all-day mean
MIN_HOURS_MONTH_HOUR = 5      # station-month-hour cell needs >= 5 readings
MIN_HOURS_PROFILE = 20        # station-season-hour profile needs >= 20 readings


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    clean = pd.read_parquet(P / "clean_hourly.parquet")
    stations = pd.read_parquet(P / "stations.parquet")
    stations[["station_id", "name", "lat", "lon", "provider"]].to_parquet(OUT / "stations.parquet")

    # Map: monthly means per station, all day (hour = -1) and per hour of day
    c = clean[["station_id", "ts", "pm25"]].copy()
    c["month"] = c["ts"].dt.strftime("%Y-%m")
    c["hour"] = c["ts"].dt.hour
    allday = c.groupby(["station_id", "month"]).pm25.agg(pm25_mean="mean", n="size").reset_index()
    allday = allday[allday["n"] >= MIN_HOURS_MONTH_ALLDAY].assign(hour=-1)
    hourly = c.groupby(["station_id", "month", "hour"]).pm25.agg(pm25_mean="mean", n="size").reset_index()
    hourly = hourly[hourly["n"] >= MIN_HOURS_MONTH_HOUR]
    monthly = pd.concat([allday, hourly], ignore_index=True)[["station_id", "month", "hour", "pm25_mean", "n"]]
    monthly["pm25_mean"] = monthly["pm25_mean"].round(1)
    monthly.to_parquet(OUT / "monthly_station.parquet")

    # Calendar: reference station and city average
    ref = pd.read_parquet(P / "ref_daily.parquet")
    city = pd.read_parquet(P / "city_daily.parquet")
    cal = pd.concat([
        pd.DataFrame({"series": "Reference station (AirNow)", "date": pd.to_datetime(ref["date"]),
                      "pm25": ref["pm25"], "n_stations": 1}),
        pd.DataFrame({"series": "City average (all stations, 2024+)", "date": pd.to_datetime(city["date"]),
                      "pm25": city["pm25_city"], "n_stations": city["n_stations"]}),
    ], ignore_index=True)
    cal["pm25"] = cal["pm25"].round(1)
    cal.to_parquet(OUT / "calendar_daily.parquet")

    # Best hours: hourly profile per station and season
    c["season"] = c["ts"].dt.month.map(season_of)
    prof = c.groupby(["station_id", "season", "hour"]).pm25.agg(pm25_mean="mean", n="size").reset_index()
    prof = prof[prof["n"] >= MIN_HOURS_PROFILE]
    prof["pm25_mean"] = prof["pm25_mean"].round(1)
    prof.to_parquet(OUT / "advice_profiles.parquet")

    # Forecast page: latest reference data (fallback) and model artefacts
    ref_last = ref.assign(date=pd.to_datetime(ref["date"])).sort_values("date").tail(30)[["date", "pm25"]]
    ref_last.to_parquet(OUT / "latest_reference.parquet")
    for name in ["model_B.joblib", "shap_summary.csv", "test_predictions.parquet"]:
        shutil.copy(P / name, OUT / name)

    total = sum(f.stat().st_size for f in OUT.iterdir()) / 1024
    print(f"site data written to {OUT} ({total:.0f} KB)")


if __name__ == "__main__":
    main()
