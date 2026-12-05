import sys
from pathlib import Path

# make site/ (app_lib) and src/ (pm25) importable, also when this page is run on its own
_SITE = Path(__file__).resolve().parents[1]
for _p in (_SITE, _SITE.parent / "src"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import streamlit as st  # noqa: E402

from app_lib.data import results  # noqa: E402

R = results()
E, H, M, D = R["exceedance"], R["hours"], R["model"], R["data"]

st.title("Almaty Air: what 6 years of PM2.5 data say")
st.markdown(
    "Fine particles (**PM2.5**) are the most harmful common air pollutant. We cleaned "
    f"**{D['n_rows_clean']:,}** hourly measurements from **{D['n_stations_used']}** stations "
    f"({D['period_start'][:4]}-{D['period_end'][:4]}) and asked when, where and why Almaty's air is bad."
)

c1, c2 = st.columns(2)
c1.metric("Heating-season days above WHO guideline", f"{E['share_days_above_who_daily_heating']:.0%}",
          help=f"Daily mean above {E['who_daily']:g} µg/m³, reference station, Oct-Mar")
c2.metric("Average PM2.5: winter vs summer", f"{E['heating_mean']:g} vs {E['nonheating_mean']:g}",
          help="µg/m³, heating season (Oct-Mar) vs the rest of the year")
c3, c4 = st.columns(2)
c3.metric("Worst hour (all-year average)", f"{H["worst_hour"]:02d}:00", help=f"{H["worst_hour_mean"]} µg/m³ on average at the reference station; in winter it stays high from midday to evening")
c4.metric("Forecast better than 'tomorrow = today'", f"{M['skill']:.0%}",
          help=f"Mean absolute error {M['model_mae']} vs {M['baseline_mae']} µg/m³ on {M['n_test_days']} test days in 2025")

st.subheader("Explore")
st.page_link("app_pages/map.py", label="Map over time: how pollution moves across the city", icon=":material/map:")
st.page_link("app_pages/calendar.py", label="Smog calendar: every day since 2020", icon=":material/calendar_month:")
st.page_link("app_pages/best_hours.py", label="Best hours to be outside", icon=":material/schedule:")
st.page_link("app_pages/why.py", label="Why? What drives smog, in plain words", icon=":material/psychology:")
st.page_link("app_pages/cigarettes.py", label="How many cigarettes is a day of this air?", icon=":material/smoking_rooms:")
st.page_link("app_pages/forecast.py", label="Tomorrow's forecast", icon=":material/online_prediction:")

st.caption("SDS 311 Final Project. Data: OpenAQ via Kaggle (MIT licence) and Open-Meteo. Not medical advice.")
