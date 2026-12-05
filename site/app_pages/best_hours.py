import sys
from pathlib import Path

# make site/ (app_lib) and src/ (pm25) importable, also when this page is run on its own
_SITE = Path(__file__).resolve().parents[1]
for _p in (_SITE, _SITE.parent / "src"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import plotly.graph_objects as go  # noqa: E402
import streamlit as st  # noqa: E402

from app_lib import ui, who  # noqa: E402
from app_lib.advice import best_worst_hours  # noqa: E402
from app_lib.data import load, station_label  # noqa: E402

ui.page_header("Practical", "Best hours to be outside", "Pick a station and a season. We look at the <b>historical</b> average for each hour of the day.")

prof = load("advice_profiles.parquet")
stations = load("stations.parquet")
stations = stations[stations["station_id"].isin(prof["station_id"])]
labels = station_label(stations)
ids = sorted(labels, key=lambda s: (s != "8876", labels[s]))  # reference station first
station = st.selectbox("Station", ids, format_func=labels.get)
season = st.radio("Season", ["heating", "non-heating"], horizontal=True,
                  format_func=lambda s: "Heating season (Oct-Mar)" if s == "heating" else "Warm season (Apr-Sep)")

res = best_worst_hours(prof, station, season)
if res is None:
    st.info("This station has no data for the chosen season. Try the other season or another station.")
else:
    fmt = ", ".join
    st.success(f"Cleanest hours: **{fmt(f'{h:02d}:00' for h in res['best'])}**")
    st.error(f"Most polluted hours: **{fmt(f'{h:02d}:00' for h in res['worst'])}**")
    m = res["mean_by_hour"]
    fig = go.Figure(go.Bar(x=m["hour"], y=m["pm25_mean"], marker_color=[who.color(v) for v in m["pm25_mean"]],
                           hovertemplate="%{x}:00 - %{y:.1f} µg/m³<extra></extra>"))
    fig.update_layout(height=340, margin={"l": 0, "r": 0, "t": 10, "b": 0},
                      xaxis={"title": "Hour of the day (Almaty time)", "dtick": 3},
                      yaxis={"title": "Average PM2.5 (µg/m³)", "rangemode": "tozero"})
    st.plotly_chart(fig)
st.caption("Based on historical data, not a live reading and not medical advice.")
