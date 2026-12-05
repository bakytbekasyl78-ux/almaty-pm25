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
from app_lib.calendar import to_grid  # noqa: E402
from app_lib.data import load  # noqa: E402
from pm25.analysis import exceedance_share  # noqa: E402
from pm25.constants import WHO_DAILY  # noqa: E402

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

ui.page_header("When", "Smog calendar", "Every day since 2020, one square per day. Winters glow red; summers stay green.")
ui.aqi_legend()
cal = load("calendar_daily.parquet")
series = st.radio("Series", sorted(cal["series"].unique(), reverse=True))
d = cal[cal["series"] == series]
years = sorted(d["date"].dt.year.unique())
year = st.select_slider("Year", options=years, value=years[-2] if len(years) > 1 else years[-1])
dy = d[d["date"].dt.year == year]

grid = to_grid(dy, year)
fig = go.Figure(go.Heatmap(
    z=grid.values, x=list(range(1, 32)), y=MONTHS, colorscale=who.COLORSCALE, zmin=0, zmax=who.SCALE_MAX,
    colorbar={"title": "µg/m³"}, hovertemplate="%{y} %{x}: %{z:.1f} µg/m³<extra></extra>", xgap=1, ygap=1,
))
fig.update_layout(height=430, margin={"l": 0, "r": 0, "t": 10, "b": 0}, plot_bgcolor="#e6e6e6",
                  yaxis={"autorange": "reversed"}, xaxis={"title": "Day of month", "dtick": 5})
st.plotly_chart(fig)

share = exceedance_share(dy["pm25"], WHO_DAILY)
st.markdown(f"**{year}:** {len(dy)} days with data; **{share:.0%}** of them above the WHO 24-hour guideline "
            f"({WHO_DAILY:g} µg/m³). Grey cells = no data (never treated as clean air).")
if series.startswith("Reference"):
    st.caption("Computed from one station: the AirNow reference monitor (the only station with data since 2020).")
else:
    st.caption(f"Mean of the station daily means; each day uses at least 3 stations "
               f"(median {int(dy['n_stations'].median()) if len(dy) else 0} stations per day in {year}).")
