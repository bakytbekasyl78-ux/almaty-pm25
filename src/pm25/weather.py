"""Weather helpers: parse the Open-Meteo response and build daily weather features."""
import numpy as np
import pandas as pd

from pm25.constants import TZ

# Open-Meteo variable name -> our column name
HOURLY_VARS = {
    "temperature_2m": "w_temp_c",
    "relative_humidity_2m": "w_rh",
    "wind_speed_10m": "w_wind_ms",
    "wind_direction_10m": "w_wind_dir",
    "precipitation": "w_precip_mm",
    "surface_pressure": "w_pressure_hpa",
}


def parse_open_meteo(payload: dict) -> pd.DataFrame:
    """Turn an Open-Meteo JSON response into an hourly table with local (Asia/Almaty) time."""
    hourly = payload["hourly"]
    df = pd.DataFrame({"ts": pd.to_datetime(hourly["time"])})
    # The API is asked for UTC (default). Converting UTC -> Asia/Almaty ourselves avoids the
    # ambiguous repeated hour that local wall-clock labels have when the UTC offset changes.
    df["ts"] = df["ts"].dt.tz_localize("UTC").dt.tz_convert(TZ)
    for api_name, our_name in HOURLY_VARS.items():
        df[our_name] = hourly[api_name]
    return df


def weather_hourly_to_daily(w: pd.DataFrame) -> pd.DataFrame:
    """Hourly weather -> one row per local date.

    Temperature, humidity, wind speed and pressure are averaged; precipitation is SUMMED;
    wind direction is an angle, so we average its sin and cos (a vector average) instead.
    """
    w = w.copy()
    w["date"] = w["ts"].dt.date
    rad = np.deg2rad(w["w_wind_dir"])
    w["w_wind_sin"] = np.sin(rad)
    w["w_wind_cos"] = np.cos(rad)
    return w.groupby("date", as_index=False).agg(
        w_temp_c=("w_temp_c", "mean"),
        w_rh=("w_rh", "mean"),
        w_wind_ms=("w_wind_ms", "mean"),
        w_wind_sin=("w_wind_sin", "mean"),
        w_wind_cos=("w_wind_cos", "mean"),
        w_precip_mm=("w_precip_mm", "sum"),
        w_pressure_hpa=("w_pressure_hpa", "mean"),
    )


def attach_weather(daily: pd.DataFrame, weather_daily: pd.DataFrame) -> pd.DataFrame:
    """Left-join daily weather onto a daily table by `date`. Never drops rows: missing weather is NaN."""
    return daily.merge(weather_daily, on="date", how="left", validate="many_to_one")
