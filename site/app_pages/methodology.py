import sys
from pathlib import Path

# make site/ (app_lib) and src/ (pm25) importable, also when this page is run on its own
_SITE = Path(__file__).resolve().parents[1]
for _p in (_SITE, _SITE.parent / "src"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import streamlit as st  # noqa: E402

from app_lib import ui  # noqa: E402
from app_lib.data import REPO_URL, results  # noqa: E402

R = results()
D, C = R["data"], R["cleaning"]
ui.page_header("How", "Methodology", "Sources, cleaning, models and limitations: everything behind the numbers.")
st.markdown(f"""
**Data.** {D['n_rows_raw']:,} hourly PM2.5 readings from {D['n_stations_raw']} stations (OpenAQ, via the Kaggle dataset
*fichka/almaty-air-quality-history*, MIT licence), {D['period_start']} to {D['period_end']}. Weather: Open-Meteo.

**Cleaning.** Removed: empty values ({C['1. missing']:,}), stuck sensors repeating one value for 12+ hours
({C['3. flatline']:,}), zero readings ({C['4. zero/negative']:,}) and values above 500 µg/m³ ({C['5. too high']:,}).
{D['n_rows_clean']:,} readings remain. Times are converted from UTC to Almaty time.

**Daily values.** A station-day needs 18+ hourly readings; the city average needs 3+ stations.

**Forecast model.** Gradient boosting (scikit-learn) on the AirNow reference station, trained on 2020-2024 and
tested on 2025. Inputs: recent PM2.5, today's and tomorrow's weather, season.

**Limitations.**
* Before April 2024 there is only one station; 2021-2022 have large gaps.
* The three sensor networks are not calibrated against each other.
* The forecast uses archived weather in training and a weather forecast live, so live accuracy is a bit lower.
* Everything here is based on historical data and is not medical advice.

**Guidelines.** WHO global air quality guidelines (2021): PM2.5 24-hour mean 15 µg/m³, annual mean 5 µg/m³.

**Code and notebook:** [{REPO_URL}]({REPO_URL})

**Team:** SDS 311 group (names to be added). Built with the help of Claude (Anthropic) as a coding assistant.
""")
