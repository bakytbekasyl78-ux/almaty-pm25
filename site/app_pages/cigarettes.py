import sys
from pathlib import Path

# make site/ (app_lib) and src/ (pm25) importable, also when this page is run on its own
_SITE = Path(__file__).resolve().parents[1]
for _p in (_SITE, _SITE.parent / "src"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import streamlit as st  # noqa: E402

from app_lib import cigarette, ui, who  # noqa: E402
from app_lib.data import load, results  # noqa: E402

ui.page_header("Feel it", "Cigarette equivalent", "Turning micrograms into something everyone understands.")
st.markdown(
    "A rule of thumb from **Berkeley Earth**: breathing air with a daily average of **22 µg/m³** of PM2.5 "
    "harms health roughly as much as smoking **one cigarette a day**."
)
E = results()["exceedance"]
choice = st.radio("Air quality", ["Typical winter day", "Typical summer day", "My own value"], horizontal=True)
if choice == "Typical winter day":
    value = E["heating_mean"]
elif choice == "Typical summer day":
    value = E["nonheating_mean"]
else:
    value = st.slider("Daily mean PM2.5 (µg/m³)", 0, 300, 60)

cigs = cigarette.equivalent(value)
st.metric(f"{value:g} µg/m³ for a day ≈", f"{cigs:.1f} cigarettes")
st.markdown(f"Level: **{who.band(value)[0]}**. Over a heating season of 182 such days ≈ **{cigs * 182:.0f} cigarettes**.")
ui.cigarettes_row(cigs)
st.warning("Rough estimate for awareness only, not a medical assessment. Air pollution affects everyone, "
           "including children and the elderly, unlike smoking.")
st.caption(f"Source: [Berkeley Earth, Air Pollution and Cigarette Equivalence]({cigarette.SOURCE_URL}). "
           "Typical values: reference station averages from our analysis.")
