"""Weather helpers: parse the Open-Meteo response and build daily weather features."""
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
