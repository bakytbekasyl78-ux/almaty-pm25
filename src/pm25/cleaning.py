"""Loading and cleaning of the raw hourly PM2.5 table.

Pipeline: load_raw() -> clean_hourly().  clean_hourly returns the cleaned table AND a
"cleaning log" with one row per step (how many rows/stations were removed and why).
"""
from pathlib import Path

import pandas as pd

from pm25.constants import FLATLINE_HOURS, PM25_MAX, TZ


def load_raw(measurements: Path) -> pd.DataFrame:
    """Read air_quality_data.csv and return it with canonical column names and local time."""
    raw = pd.read_csv(measurements, parse_dates=["datetime"])
    df = pd.DataFrame(
        {
            "station_id": raw["location_id"].astype(str),
            # raw timestamps are UTC; convert to Almaty local time (UTC+6, then UTC+5 from 2024-03-01)
            "ts": raw["datetime"].dt.tz_convert(TZ),
            "pm25": raw["pm25"],
            "pm10": raw["pm10"],
            "provider": raw["provider_name"],
            "name": raw["name"],
            "lat": raw["lat"],
            "lon": raw["lon"],
        }
    )
    # AirGradient (own low-cost sensors, community network) vs everything else (AirNow, Clarity)
    df["source"] = df["provider"].map(lambda p: "airgradient" if p == "AirGradient" else "other")
    return df


def _flatline_mask(df: pd.DataFrame, min_run: int) -> pd.Series:
    """True for rows that belong to a run of >= min_run identical consecutive values of one station."""
    df = df.sort_values(["station_id", "ts"])
    new_run = (df["pm25"] != df.groupby("station_id")["pm25"].shift()) | (
        df["station_id"] != df["station_id"].shift()
    )
    run_id = new_run.cumsum()
    run_len = df.groupby(run_id)["pm25"].transform("size")
    return (run_len >= min_run).reindex(df.index)


def clean_hourly(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Apply the cleaning steps in order and return (clean_table, cleaning_log)."""
    df = df.sort_values(["station_id", "ts"]).reset_index(drop=True)
    log = [
        {
            "step": "0. start",
            "reason": "raw table loaded",
            "rows_removed": 0,
            "stations_removed": 0,
            "rows_after": len(df),
            "stations_after": df["station_id"].nunique(),
        }
    ]

    def record(step: str, reason: str, before: pd.DataFrame, after: pd.DataFrame) -> None:
        log.append(
            {
                "step": step,
                "reason": reason,
                "rows_removed": len(before) - len(after),
                "stations_removed": before["station_id"].nunique() - after["station_id"].nunique(),
                "rows_after": len(after),
                "stations_after": after["station_id"].nunique(),
            }
        )

    # 1. rows without a PM2.5 value carry no information
    after = df[df["pm25"].notna()]
    record("1. missing", "PM2.5 value is empty", df, after)
    df = after

    # 2. exact duplicates of (station, time)
    after = df.drop_duplicates(["station_id", "ts"])
    record("2. duplicates", "same station and hour appears twice", df, after)
    df = after

    # 3. stuck sensor: same value repeated for FLATLINE_HOURS or more consecutive readings.
    #    Must come before the zero/max rules so a stuck run is detected as one run.
    flat = _flatline_mask(df, FLATLINE_HOURS).reindex(df.index).fillna(False)
    after = df[~flat.astype(bool)]
    record("3. flatline", f"identical value repeated >= {FLATLINE_HOURS} h (stuck sensor / filled gap)", df, after)
    df = after

    # 4. negative values are impossible; exact zeros mean "no signal" for hourly urban PM2.5
    after = df[df["pm25"] > 0]
    record("4. zero/negative", "PM2.5 <= 0 (impossible or no signal)", df, after)
    df = after

    # 5. values above the physical/sensor limit
    after = df[df["pm25"] <= PM25_MAX]
    record("5. too high", f"PM2.5 > {PM25_MAX:g} ug/m3 (sensor saturation)", df, after)
    df = after

    return df.reset_index(drop=True), pd.DataFrame(log)
