import numpy as np
import pandas as pd
import pytest

from pm25.model import (
    WEATHER_COLS, evaluate, exceedance_scores, fit_gbm, make_features,
    persistence_forecast, skill_vs_baseline, temporal_split,
)


def daily_frame(n=60, start="2025-01-01", skip=()):
    dates = pd.date_range(start, periods=n, freq="D")
    df = pd.DataFrame({"date": dates.date, "pm25": np.arange(n, dtype=float) + 10})
    for i, c in enumerate(WEATHER_COLS):
        df[c] = np.sin(np.arange(n) / (3 + i))
    return df.drop(index=list(skip)).reset_index(drop=True)


def test_target_is_next_day():
    X, y = make_features(daily_frame(), next_day_weather=False)
    t = pd.Timestamp("2025-01-20")
    assert y.loc[t] == 10 + 20  # pm25 of 2025-01-21 (index 20)
    assert X.loc[t, "pm25_lag0"] == 10 + 19


def test_features_do_not_use_future_target():
    df = daily_frame()
    X1, _ = make_features(df, next_day_weather=True)
    df2 = df.copy()
    df2.loc[df2.index >= 25, "pm25"] = 9999.0  # change everything from day 25 on
    X2, _ = make_features(df2, next_day_weather=True)
    t = pd.Timestamp("2025-01-22")  # row t may see pm25 up to day t only (target is t+1)
    pd.testing.assert_series_equal(X1.loc[t], X2.loc[t])


def test_lag_uses_calendar_days_not_rows():
    df = daily_frame(skip=[10])  # the day 2025-01-11 has no measurement
    X, _ = make_features(df, next_day_weather=False)
    assert pd.Timestamp("2025-01-11") not in X.index  # no value that day
    assert pd.Timestamp("2025-01-12") not in X.index  # lag1 would be the missing day
    assert pd.Timestamp("2025-01-13") not in X.index  # lag2 would be the missing day
    t = pd.Timestamp("2025-01-14")
    assert X.loc[t, "pm25_lag1"] == 10 + 12  # pm25 of 2025-01-13 (index 12), not of the previous ROW


def test_next_weather_columns_only_when_requested():
    A, _ = make_features(daily_frame(), next_day_weather=False)
    B, _ = make_features(daily_frame(), next_day_weather=True)
    assert not any(c.startswith("next_") for c in A.columns)
    assert {"next_" + c for c in WEATHER_COLS} <= set(B.columns)
    assert B.notna().all().all()


def test_split_is_chronological_and_disjoint():
    X, y = make_features(daily_frame(n=400, start="2023-06-01"), next_day_weather=False)
    parts = temporal_split(X, y, train_end="2023-12-31", val_end="2024-06-30")
    assert parts["train"][0].index.max() < parts["val"][0].index.min()
    assert parts["val"][0].index.max() < parts["test"][0].index.min()
    assert sum(len(p[0]) for p in parts.values()) == len(X)
    for Xp, yp in parts.values():
        assert len(Xp) == len(yp) and (Xp.index == yp.index).all()


def test_persistence_equals_lag0():
    X, _ = make_features(daily_frame(), next_day_weather=False)
    assert (persistence_forecast(X) == X["pm25_lag0"]).all()


def test_skill_vs_baseline():
    assert skill_vs_baseline(5.0, 5.0) == 0.0
    assert skill_vs_baseline(4.0, 5.0) == pytest.approx(0.2)
    assert skill_vs_baseline(6.0, 5.0) < 0


def test_evaluate_known_values():
    m = evaluate(pd.Series([1.0, 2.0, 3.0]), pd.Series([1.0, 2.0, 4.0]))
    assert m["mae"] == pytest.approx(1 / 3)
    assert m["rmse"] == pytest.approx(np.sqrt(1 / 3))
    assert m["r2"] == pytest.approx(1 - 1 / 2)


def test_exceedance_scores():
    s = exceedance_scores(pd.Series([10.0, 20.0, 30.0, 5.0]), pd.Series([12.0, 10.0, 40.0, 4.0]), threshold=15.0)
    assert s["accuracy"] == pytest.approx(0.75)
    assert s["recall"] == pytest.approx(0.5)  # of the 2 truly bad days, 1 was predicted bad


def test_fit_gbm_is_deterministic_with_seed():
    X, y = make_features(daily_frame(n=120), next_day_weather=True)
    p1 = fit_gbm(X, y).predict(X)
    p2 = fit_gbm(X, y).predict(X)
    assert np.array_equal(p1, p2)


def test_latest_feature_row_has_no_target_requirement():
    from pm25.model import latest_feature_row
    df = daily_frame(n=20)
    row = latest_feature_row(df, next_day_weather=False)
    assert row.index[0] == pd.Timestamp("2025-01-20")  # the last day, although its target is unknown
    assert row["pm25_lag0"].iloc[0] == 10 + 19


def test_horizon_target_and_weather_are_h_days_ahead():
    df = daily_frame()
    X, y = make_features(df, next_day_weather=True, horizon=3)
    t = pd.Timestamp("2025-01-20")                       # index 19
    assert y.loc[t] == 10 + 22                           # pm25 of 2025-01-23 (index 22)
    assert X.loc[t, "pm25_lag0"] == 10 + 19
    assert X.loc[t, "next_w_temp_c"] == pytest.approx(df.loc[22, "w_temp_c"])  # weather of the target day


def test_horizon_one_is_the_default():
    df = daily_frame()
    X1, y1 = make_features(df, next_day_weather=True)
    X2, y2 = make_features(df, next_day_weather=True, horizon=1)
    pd.testing.assert_frame_equal(X1, X2)
    pd.testing.assert_series_equal(y1, y2)
