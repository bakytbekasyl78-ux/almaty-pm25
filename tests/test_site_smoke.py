"""Every page must run without an exception (AppTest runs Streamlit scripts without a browser)."""
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

SITE = Path(__file__).resolve().parent.parent / "site"
# home uses st.page_link, which only works inside the navigation: it is covered by test_entry_point_runs
PAGES = sorted(p for p in (SITE / "app_pages").glob("*.py") if p.stem != "home")


def test_entry_point_runs():
    at = AppTest.from_file(str(SITE / "streamlit_app.py"), default_timeout=60).run()
    assert not at.exception


@pytest.mark.parametrize("page", PAGES, ids=lambda p: p.stem)
def test_page_runs_without_exception(page):
    at = AppTest.from_file(str(page), default_timeout=60).run()
    assert not at.exception, at.exception


def test_forecast_without_key_shows_banner_not_crash():
    at = AppTest.from_file(str(SITE / "app_pages" / "forecast.py"), default_timeout=60).run()
    assert not at.exception
    assert any("not available" in w.value for w in at.warning)


def test_best_hours_other_season_and_station():
    at = AppTest.from_file(str(SITE / "app_pages" / "best_hours.py"), default_timeout=60).run()
    at.radio[0].set_value("non-heating").run()
    assert not at.exception
    # every station must give either a result or a friendly message
    import pandas as pd
    ids = pd.read_parquet(SITE / "data" / "advice_profiles.parquet")["station_id"].unique()
    for sid in list(ids[:10]) + list(ids[-5:]):
        at.selectbox[0].set_value(sid).run()
        assert not at.exception
        assert at.success or at.info


def test_map_one_hour_mode():
    at = AppTest.from_file(str(SITE / "app_pages" / "map.py"), default_timeout=60).run()
    at.radio[0].set_value("One hour").run()
    assert not at.exception
