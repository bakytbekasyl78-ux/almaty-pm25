import sys
from pathlib import Path

# make site/ (app_lib) and src/ (pm25) importable, also when this page is run on its own
_SITE = Path(__file__).resolve().parents[1]
for _p in (_SITE, _SITE.parent / "src"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import streamlit as st  # noqa: E402

from app_lib import ui, who  # noqa: E402
from app_lib.data import results  # noqa: E402

R = results()
E, H, M, D = R["exceedance"], R["hours"], R["model"], R["data"]

ui.hero(
    "SDS 311 · Almaty air quality",
    "The mountains are there. Can you see them?",
    f"We cleaned <b>{D['n_rows_clean']:,}</b> hourly PM2.5 readings from <b>{D['n_stations_used']}</b> stations "
    f"({D['period_start'][:4]}-{D['period_end'][:4]}) to find out when, where and why Almaty's air turns grey.",
    pm25=E["heating_mean"],
)
ui.kpi_cards([
    (f"{E['share_days_above_who_daily_heating']:.0%}", "of heating-season days above the WHO 24-h guideline", who.color(60)),
    (f"{E['heating_mean']:g}", f"µg/m³ winter average, vs {E['nonheating_mean']:g} in summer", who.color(E["heating_mean"])),
    (f"{H['worst_hour']:02d}:00", "worst hour on average over the year (reference station)", who.color(36)),
    (f"{M['skill']:.0%}", f"smaller forecast error than 'tomorrow = today' ({M['model_mae']} vs {M['baseline_mae']} µg/m³)", "#4f7fb0"),
])
st.subheader("Two skies, one city")
st.markdown("The same view drawn with the average PM2.5 of a summer day and of a winter day at the reference station. "
            "The haze density follows the data.")
ui.two_skies(E["nonheating_mean"], E["heating_mean"])

st.subheader("Explore")
st.page_link("app_pages/map.py", label="Map over time: how pollution moves across the city", icon=":material/map:")
st.page_link("app_pages/calendar.py", label="Smog calendar: every day since 2020", icon=":material/calendar_month:")
st.page_link("app_pages/best_hours.py", label="Best hours to be outside", icon=":material/schedule:")
st.page_link("app_pages/why.py", label="Why? What drives smog, in plain words", icon=":material/psychology:")
st.page_link("app_pages/cigarettes.py", label="How many cigarettes is a day of this air?", icon=":material/smoking_rooms:")
st.page_link("app_pages/forecast.py", label="Tomorrow's forecast", icon=":material/online_prediction:")

