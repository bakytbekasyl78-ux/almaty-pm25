"""Download modelled PM2.5 for Almaty (CAMS, via the free Open-Meteo air-quality API, no key) to data/raw/cams_pm25.csv.

Used only to check how well the CAMS estimate the website uses for "today's PM2.5" matches the
AirNow reference monitor. Network script, run once: python scripts/fetch_cams.py
"""
import sys
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from pm25.constants import LAT, LON  # noqa: E402

URL = "https://air-quality-api.open-meteo.com/v1/air-quality"


def main(start: str = "2022-08-01", end: str = "2025-11-30") -> None:
    r = requests.get(URL, params={"latitude": LAT, "longitude": LON, "hourly": "pm2_5",
                                  "start_date": start, "end_date": end, "timezone": "GMT"}, timeout=120)
    r.raise_for_status()
    h = r.json()["hourly"]
    df = pd.DataFrame({"ts_utc": pd.to_datetime(h["time"]), "cams_pm25": h["pm2_5"]}).dropna()
    out = ROOT / "data" / "raw" / "cams_pm25.csv"
    df.to_csv(out, index=False)
    print(f"{len(df)} hours, {df.ts_utc.min()} .. {df.ts_utc.max()} -> {out}")


if __name__ == "__main__":
    main()
