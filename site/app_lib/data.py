"""Data access for the site. Everything is read from small files in site/data/ and results.json."""
import json
from pathlib import Path

import pandas as pd
import streamlit as st

SITE = Path(__file__).resolve().parent.parent
ROOT = SITE.parent
DATA = SITE / "data"

PROVIDER_NOTE = (
    "Three sensor networks are mixed here (AirNow reference monitor, Clarity, AirGradient low-cost sensors). "
    "They are not calibrated against each other: AirGradient readings are typically several times higher."
)


@st.cache_data
def load(name: str) -> pd.DataFrame:
    path = DATA / name
    return pd.read_csv(path) if path.suffix == ".csv" else pd.read_parquet(path)


@st.cache_data
def results() -> dict:
    return json.loads((ROOT / "results.json").read_text())


def station_label(stations: pd.DataFrame) -> dict:
    """station_id -> 'Name (Provider)' for select boxes."""
    return {r.station_id: f"{r.name} ({r.provider})" for r in stations.itertuples()}
REPO_URL = "https://github.com/bakytbekasyl78-ux/almaty-pm25"  # set when the repository is created
