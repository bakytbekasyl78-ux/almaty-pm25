"""Live next-day forecast: latest PM2.5 from OpenAQ (needs a free API key) + Open-Meteo weather forecast.

Every network call is wrapped so that a failure returns None and a short message; the page then
shows a banner and the latest data from our dataset. The API key is never put into messages.
"""
import pandas as pd
import requests

from pm25.constants import TZ
from pm25.model import WEATHER_COLS, latest_feature_row
from pm25.weather import HOURLY_VARS, parse_open_meteo, weather_hourly_to_daily

OPENAQ = "https://api.openaq.org/v3"
REFERENCE_LOCATION = 8876  # AirNow monitor used to train the model
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"


def fetch_reference_daily(api_key: str | None, fetcher=requests.get, days: int = 10):
    """Daily mean PM2.5 (local dates, >= 18 hourly values) of the reference monitor. Returns (df | None, message)."""
    if not api_key:
        return None, "No OpenAQ API key configured."
    headers = {"X-API-Key": api_key}
    try:
        r = fetcher(f"{OPENAQ}/locations/{REFERENCE_LOCATION}/sensors", headers=headers, timeout=15)
        r.raise_for_status()
        sensors = [s for s in r.json().get("results", []) if "pm25" in s.get("name", "").lower()]
        if not sensors:
            return None, "The reference station has no PM2.5 sensor in OpenAQ."
        now = pd.Timestamp.now(tz="UTC").floor("h")
        params = {
            "datetime_from": (now - pd.Timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "datetime_to": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "limit": 1000,
        }
        r = fetcher(f"{OPENAQ}/sensors/{sensors[0]['id']}/hours", headers=headers, params=params, timeout=15)
        r.raise_for_status()
        rows = r.json().get("results", [])
    except Exception as err:  # network errors, HTTP errors, bad JSON
        return None, f"OpenAQ request failed ({type(err).__name__})."
    if not rows:
        return None, "OpenAQ returned no recent measurements for the reference station."
    h = pd.DataFrame({
        "ts": pd.to_datetime([x["period"]["datetimeFrom"]["utc"] for x in rows], utc=True).tz_convert(TZ),
        "pm25": [x.get("value") for x in rows],
    })
    h = h[(h["pm25"] > 0) & (h["pm25"] <= 500)]  # same rules as the notebook's cleaning
    h["date"] = h["ts"].dt.date
    daily = h.groupby("date")["pm25"].agg(["mean", "size"])
    daily = daily[daily["size"] >= 18]["mean"].rename("pm25").reset_index()
    if daily.empty:
        return None, "Not enough recent hourly data for a full day."
    return daily, f"Live data: {len(daily)} recent days from OpenAQ."


def fetch_weather_forecast(fetcher=requests.get, past_days: int = 10):
    """Daily weather for the last days and the next two (Open-Meteo, no key needed). Returns (df | None, message)."""
    params = {
        "latitude": 43.238, "longitude": 76.945, "hourly": ",".join(HOURLY_VARS),
        "timezone": "GMT", "wind_speed_unit": "ms", "past_days": past_days, "forecast_days": 2,
    }
    try:
        r = fetcher(FORECAST_URL, params=params, timeout=15)
        r.raise_for_status()
        return weather_hourly_to_daily(parse_open_meteo(r.json())), "Weather forecast: Open-Meteo."
    except Exception as err:
        return None, f"Weather forecast request failed ({type(err).__name__})."


def predict_next(pm_daily: pd.DataFrame, weather_daily: pd.DataFrame, model, feature_names: list):
    """Forecast for the day after the last day with PM2.5. Returns (target_date, value) or None."""
    d = weather_daily.merge(pm_daily, on="date", how="left")
    d = d[["date", "pm25"] + WEATHER_COLS]
    row = latest_feature_row(d, next_day_weather=True)
    if row.empty or model is None:
        return None
    target = (row.index[0] + pd.Timedelta(days=1)).date()
    return target, float(model.predict(row[feature_names])[0])
