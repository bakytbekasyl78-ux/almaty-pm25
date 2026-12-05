"""Download hourly historical weather for Almaty from Open-Meteo and save it to data/raw/.

This is the ONLY script that touches the network. The notebook reads the saved CSV.
Run from the project root:  python scripts/fetch_weather.py
"""
import sys
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from pm25.constants import LAT, LON  # noqa: E402
from pm25.weather import HOURLY_VARS, parse_open_meteo  # noqa: E402

URL = "https://archive-api.open-meteo.com/v1/archive"
START, END = "2020-04-01", "2026-01-10"  # a little wider than the air-quality period
OUT = ROOT / "data" / "raw" / "weather_almaty.csv"


def fetch_year(start: str, end: str) -> pd.DataFrame:
    params = {
        "latitude": LAT,
        "longitude": LON,
        "start_date": start,
        "end_date": end,
        "hourly": ",".join(HOURLY_VARS),
        "timezone": "GMT",  # UTC; converted to Asia/Almaty in parse_open_meteo
        "wind_speed_unit": "ms",
    }
    resp = requests.get(URL, params=params, timeout=60)
    resp.raise_for_status()
    return parse_open_meteo(resp.json())


def main() -> None:
    chunks = []
    for year in range(2020, 2027):
        start = max(f"{year}-01-01", START)
        end = min(f"{year}-12-31", END)
        print("fetching", start, end)
        chunks.append(fetch_year(start, end))
    df = pd.concat(chunks, ignore_index=True)
    df = df.dropna(subset=["ts"]).drop_duplicates("ts").sort_values("ts")
    df.to_csv(OUT, index=False)
    print("saved", OUT, df.shape, df["ts"].min(), df["ts"].max())


if __name__ == "__main__":
    main()
