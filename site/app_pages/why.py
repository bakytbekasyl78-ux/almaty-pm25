import sys
from pathlib import Path

# make site/ (app_lib) and src/ (pm25) importable, also when this page is run on its own
_SITE = Path(__file__).resolve().parents[1]
for _p in (_SITE, _SITE.parent / "src"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import plotly.graph_objects as go  # noqa: E402
import streamlit as st  # noqa: E402

from app_lib import ui  # noqa: E402
from app_lib.data import load, results  # noqa: E402
from pm25.constants import FEATURE_LABELS  # noqa: E402

ui.page_header("Why", "What drives tomorrow's smog", "What the forecasting model relies on, measured with SHAP and explained in plain words.")
st.markdown(
    "Our forecasting model learned from 2020-2024 data. **SHAP values** measure how much each piece of "
    "information moved the model's forecast, on average, on the 2025 test days. Longer bar = more influence."
)
shap = load("shap_summary.csv").head(10).iloc[::-1]
shap["label"] = shap["feature"].map(FEATURE_LABELS).fillna(shap["feature"])
fig = go.Figure(go.Bar(x=shap["mean_abs_shap"], y=shap["label"], orientation="h", marker_color="#d7301f",
                       hovertemplate="%{y}: %{x:.2f} µg/m³<extra></extra>"))
fig.update_layout(height=420, margin={"l": 0, "r": 0, "t": 10, "b": 0},
                  xaxis={"title": "Average effect on the forecast (µg/m³)"})
st.plotly_chart(fig)

W = results()["weather"]
st.subheader("In plain words")
st.markdown(
    f"* **Smog is sticky.** Today's level and the last week's average matter most: a smoggy day is usually followed by another.\n"
    f"* **Cold means smog.** Colder days are dirtier (correlation {W['spearman_all_days']['Temperature (°C)']} over the year): "
    "more heating, and cold air near the ground traps the smoke.\n"
    f"* **Snow and rain clean the air** in winter (correlation {W['spearman_heating']['Precipitation (mm/day)']} in the heating season).\n"
    "* Correlation is not causation: weather and heating change together, so we cannot separate them perfectly."
)
