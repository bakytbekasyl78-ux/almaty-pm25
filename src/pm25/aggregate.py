"""Hourly -> daily aggregation (per station, then for the whole city)."""
import pandas as pd

from pm25.constants import MIN_HOURS_PER_DAY, MIN_STATIONS_PER_DAY


def hourly_to_station_daily(df: pd.DataFrame, min_hours: int = MIN_HOURS_PER_DAY) -> pd.DataFrame:
    """Daily mean per station. A day needs at least `min_hours` hourly readings.

    The date is the LOCAL (Asia/Almaty) calendar date, because `ts` is already in local time.
    Columns: station_id, date, pm25_mean, n_hours.
    """
    d = df[["station_id", "ts", "pm25"]].copy()
    d["date"] = d["ts"].dt.date  # local calendar date
    out = (
        d.groupby(["station_id", "date"], as_index=False)
        .agg(pm25_mean=("pm25", "mean"), n_hours=("pm25", "size"))
    )
    return out[out["n_hours"] >= min_hours].reset_index(drop=True)


def station_daily_to_city_daily(sd: pd.DataFrame, min_stations: int = MIN_STATIONS_PER_DAY) -> pd.DataFrame:
    """City-wide daily value = plain mean of the station daily means (each station counts once).

    A city day needs at least `min_stations` stations. Columns: date, pm25_city, n_stations.
    """
    out = sd.groupby("date", as_index=False).agg(
        pm25_city=("pm25_mean", "mean"), n_stations=("station_id", "nunique")
    )
    return out[out["n_stations"] >= min_stations].reset_index(drop=True)
