import sys
from pathlib import Path

# make site/ (app_lib) and src/ (pm25) importable, also when this page is run on its own
_SITE = Path(__file__).resolve().parents[1]
for _p in (_SITE, _SITE.parent / "src"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import joblib  # noqa: E402
import plotly.graph_objects as go  # noqa: E402
import streamlit as st  # noqa: E402

from app_lib import forecast, ui, who  # noqa: E402
from app_lib.data import DATA, load, results  # noqa: E402

ui.page_header("Next", "Tomorrow's forecast", "Our model, trained on 2020-2024, predicts the next day's average PM2.5 at the reference station.")
M = results()["model"]


def get_key():
    try:
        return st.secrets.get("OPENAQ_API_KEY")
    except Exception:  # no secrets file at all
        return None


@st.cache_data(ttl=3600, show_spinner="Fetching live data...")
def live_forecast(key):
    pm, msg = forecast.fetch_reference_daily(key)
    if pm is None:
        return None, msg
    weather, wmsg = forecast.fetch_weather_forecast()
    if weather is None:
        return None, wmsg
    obj = joblib.load(DATA / "model_B.joblib")
    res = forecast.predict_next(pm, weather, obj["model"], obj["feature_names"])
    if res is None:
        return None, "Not enough recent days to build the forecast."
    return (res, pm), msg


out, message = live_forecast(get_key())
if out is not None:
    (target, value), pm = out
    label, colour = who.band(value)
    st.metric(f"Forecast daily PM2.5 for {target:%A, %d %B %Y}", f"{value:.0f} µg/m³", help="Reference station (AirNow)")
    st.markdown(f"Level: <span style='color:{colour};font-weight:600'>{label}</span>", unsafe_allow_html=True)
    st.caption(message)
else:
    st.warning(f"Live forecast is not available right now: {message} Showing the latest data from our dataset instead.")
    last = load("latest_reference.parquet")
    st.markdown(f"Last day in our dataset: **{last['date'].max():%d %B %Y}** ({last['pm25'].iloc[-1]:.0f} µg/m³).")
    st.subheader("Replay: how the model did on a 2025 test day")
    pred = load("test_predictions.parquet")
    day = st.select_slider("Day", options=list(pred["date"].dt.date), value=pred["date"].dt.date.iloc[30])
    row = pred[pred["date"].dt.date == day].iloc[0]
    c1, c2, c3 = st.columns(3)
    c1.metric("Actual", f"{row['actual']:.0f}")
    c2.metric("Model", f"{row['model_b']:.0f}", f"{row['model_b'] - row['actual']:+.0f}", delta_color="off")
    c3.metric("Tomorrow = today", f"{row['persistence']:.0f}", f"{row['persistence'] - row['actual']:+.0f}", delta_color="off")
    fig = go.Figure()
    fig.add_scatter(x=pred["date"], y=pred["actual"], name="actual", line={"color": "black", "width": 1.5})
    fig.add_scatter(x=pred["date"], y=pred["model_b"], name="model", line={"color": "#d7301f", "width": 1.2})
    fig.add_vline(x=str(day), line_dash="dot")
    fig.update_layout(height=320, margin={"l": 0, "r": 0, "t": 10, "b": 0}, legend={"orientation": "h"},
                      yaxis={"title": "PM2.5 (µg/m³)", "rangemode": "tozero"})
    st.plotly_chart(fig)

st.subheader("How accurate is it?")
st.markdown(
    f"On **{M['n_test_days']}** days of 2025 that the model never saw, its average error was **{M['model_mae']} µg/m³**, "
    f"against **{M['baseline_mae']} µg/m³** for the naive rule \"tomorrow = today\" "
    f"(**{M['skill']:.0%}** smaller). It predicts bad days (above 15 µg/m³) correctly "
    f"**{M['exceedance_accuracy_model']:.0%}** of the time, but it underestimates the sharpest smog peaks."
)
st.caption("Forecast for the AirNow reference station. Live inputs: OpenAQ (latest PM2.5) and Open-Meteo (weather forecast).")
