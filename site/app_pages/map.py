import sys
from pathlib import Path

# make site/ (app_lib) and src/ (pm25) importable, also when this page is run on its own
_SITE = Path(__file__).resolve().parents[1]
for _p in (_SITE, _SITE.parent / "src"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import plotly.express as px  # noqa: E402
import streamlit as st  # noqa: E402

from app_lib import ui, who  # noqa: E402
from app_lib.data import PROVIDER_NOTE, load  # noqa: E402
from app_lib.maps import filter_map  # noqa: E402

ui.page_header("Where", "Map over time", "Average PM2.5 per station for the chosen month. Move the slider and watch the heating season roll over the city.")
ui.aqi_legend()

monthly = load("monthly_station.parquet")
stations = load("stations.parquet")
months = sorted(monthly.loc[monthly["hour"] == -1, "month"].unique())
default = "2025-01" if "2025-01" in months else months[-1]
month = st.select_slider("Month", options=months, value=default)
mode = st.radio("Time of day", ["All day", "One hour"], horizontal=True)
hour = st.slider("Hour (Almaty time)", 0, 23, 19) if mode == "One hour" else None
providers = st.multiselect("Networks", sorted(stations["provider"].unique()), default=sorted(stations["provider"].unique()))

data = filter_map(monthly, month, hour).merge(stations, on="station_id")
data = data[data["provider"].isin(providers)]
if data.empty:
    st.info("No station has enough data for this month, hour and network selection. Try another month.")
else:
    data = data.assign(level=data["pm25_mean"].map(lambda v: who.band(v)[0]))
    fig = px.scatter_map(
        data, lat="lat", lon="lon", color="pm25_mean", range_color=(0, who.SCALE_MAX),
        color_continuous_scale=who.COLORSCALE, hover_name="name",
        hover_data={"provider": True, "pm25_mean": ":.1f", "level": True, "lat": False, "lon": False},
        zoom=10, center={"lat": 43.25, "lon": 76.92}, height=520, map_style="carto-positron",
        labels={"pm25_mean": "PM2.5 µg/m³"},
    )
    fig.update_traces(marker={"size": 13})
    fig.update_layout(margin={"l": 0, "r": 0, "t": 0, "b": 0})
    st.plotly_chart(fig, config={"scrollZoom": False})  # page scrolling must not zoom the map
    label = "all day" if hour is None else f"{hour:02d}:00"
    st.caption(f"{len(data)} stations, {month}, {label}. Green = within the WHO 24-hour guideline (15 µg/m³); "
               "the colour scale is the same on every page.")
st.caption(PROVIDER_NOTE)
