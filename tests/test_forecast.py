import pandas as pd
import pytest
import requests

from app_lib import forecast
from pm25.model import WEATHER_COLS, fit_gbm, make_features

KEY = "secret-key-123"


class FakeResp:
    def __init__(self, payload, status=200):
        self.payload, self.status_code = payload, status

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.HTTPError(f"{self.status_code} error")

    def json(self):
        return self.payload


def hours_payload(n_days=3, start="2026-01-01T00:00:00Z"):
    ts = pd.date_range(start, periods=24 * n_days, freq="h", tz="UTC")
    return {"results": [{"value": 20.0 + i % 5, "period": {"datetimeFrom": {"utc": t.isoformat()}}}
                        for i, t in enumerate(ts)]}


def fake_fetcher(sensors_ok=True, hours=None, status=200):
    def get(url, **kwargs):
        if status >= 400:
            return FakeResp({}, status)
        if url.endswith("/sensors"):
            return FakeResp({"results": [{"id": 77, "name": "pm25 µg/m³"}] if sensors_ok else []})
        return FakeResp(hours if hours is not None else hours_payload())
    return get


def test_fetch_returns_none_without_key():
    df, msg = forecast.fetch_reference_daily(None, fetcher=fake_fetcher())
    assert df is None and "key" in msg.lower()


def test_fetch_returns_none_on_http_error():
    df, msg = forecast.fetch_reference_daily(KEY, fetcher=fake_fetcher(status=500))
    assert df is None


def test_fetch_returns_none_on_empty_results():
    df, _ = forecast.fetch_reference_daily(KEY, fetcher=fake_fetcher(hours={"results": []}))
    assert df is None


def test_fetch_returns_none_when_no_pm25_sensor():
    df, _ = forecast.fetch_reference_daily(KEY, fetcher=fake_fetcher(sensors_ok=False))
    assert df is None


def test_api_key_never_in_message():
    for f in [fake_fetcher(status=500), fake_fetcher(hours={"results": []}), fake_fetcher()]:
        _, msg = forecast.fetch_reference_daily(KEY, fetcher=f)
        assert KEY not in msg


def test_fetch_builds_local_daily_means():
    df, _ = forecast.fetch_reference_daily(KEY, fetcher=fake_fetcher())
    assert list(df.columns) == ["date", "pm25"]
    assert (df["pm25"] > 0).all() and len(df) >= 2


def test_predict_next_returns_target_date_and_float():
    dates = pd.date_range("2025-01-01", periods=60, freq="D")
    hist = pd.DataFrame({"date": dates.date, "pm25": range(10, 70)})
    for i, c in enumerate(WEATHER_COLS):
        hist[c] = float(i)
    X, y = make_features(hist, next_day_weather=True)
    model = fit_gbm(X, y, n_estimators=10)
    pm = hist[["date", "pm25"]].tail(8)
    weather = hist[["date"] + WEATHER_COLS].tail(9).copy()
    weather.loc[len(weather)] = [pd.Timestamp("2025-03-02").date()] + [1.0] * len(WEATHER_COLS)
    target, value = forecast.predict_next(pm, weather, model, list(X.columns))
    assert target == pd.Timestamp("2025-03-02").date()
    assert isinstance(value, float)


def test_predict_next_none_without_tomorrow_weather():
    dates = pd.date_range("2025-01-01", periods=10, freq="D")
    pm = pd.DataFrame({"date": dates.date, "pm25": 20.0})
    weather = pd.DataFrame({"date": dates.date, **{c: 1.0 for c in WEATHER_COLS}})
    assert forecast.predict_next(pm, weather, None, []) is None
