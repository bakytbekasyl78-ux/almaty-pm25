"""Entry point of the website:  streamlit run site/streamlit_app.py"""
import sys
from pathlib import Path

_SITE = Path(__file__).resolve().parent
for _p in (_SITE, _SITE.parent / "src"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import streamlit as st  # noqa: E402

st.set_page_config(page_title="Almaty Air · PM2.5", page_icon=":material/airwave:", layout="centered")

from app_lib import ui  # noqa: E402

ui.inject_css()
ui.apply_plotly_theme()

pages = [
    st.Page("app_pages/home.py", title="Overview", icon=":material/home:", default=True),
    st.Page("app_pages/map.py", title="Map over time", icon=":material/map:"),
    st.Page("app_pages/calendar.py", title="Smog calendar", icon=":material/calendar_month:"),
    st.Page("app_pages/best_hours.py", title="Best hours outside", icon=":material/schedule:"),
    st.Page("app_pages/why.py", title="Why? (model explained)", icon=":material/psychology:"),
    st.Page("app_pages/cigarettes.py", title="Cigarette equivalent", icon=":material/smoking_rooms:"),
    st.Page("app_pages/forecast.py", title="Tomorrow's forecast", icon=":material/online_prediction:"),
    st.Page("app_pages/methodology.py", title="Methodology", icon=":material/menu_book:"),
]
st.navigation(pages).run()
ui.footer()
