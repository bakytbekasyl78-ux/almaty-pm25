import numpy as np
import pandas as pd

from app_lib import advice, calendar, cigarette, maps, who


def test_cigarette_22_is_one():
    assert cigarette.equivalent(22.0) == 1.0


def test_cigarette_zero_is_zero():
    assert cigarette.equivalent(0.0) == 0.0


def test_who_band_at_threshold():
    assert who.band(15.0)[0] == "Within WHO 24-h guideline"
    assert who.band(15.1)[0] != "Within WHO 24-h guideline"
    assert who.band(200)[0] == "Extreme"


def test_who_color_is_same_for_same_band():
    assert who.color(40) == who.color(50)


def monthly():
    return pd.DataFrame({
        "station_id": ["a", "a", "a", "b"],
        "month": ["2025-01", "2025-01", "2025-01", "2025-02"],
        "hour": [-1, 8, 19, 8],
        "pm25_mean": [50.0, 30.0, 80.0, 20.0],
        "n": [500, 20, 20, 20],
    })


def test_filter_map_by_month_and_hour():
    out = maps.filter_map(monthly(), "2025-01", 19)
    assert list(out["pm25_mean"]) == [80.0]


def test_filter_map_hour_none_uses_all_day_rows():
    out = maps.filter_map(monthly(), "2025-01", None)
    assert list(out["pm25_mean"]) == [50.0]


def test_filter_map_unknown_month_returns_empty():
    assert maps.filter_map(monthly(), "1999-01", None).empty


def test_missing_day_is_nan_not_zero():
    daily = pd.DataFrame({"date": pd.to_datetime(["2025-01-01", "2025-01-03"]), "pm25": [10.0, 30.0]})
    g = calendar.to_grid(daily, 2025)
    assert g.loc[1, 1] == 10.0 and np.isnan(g.loc[1, 2]) and g.loc[1, 3] == 30.0


def test_grid_shape_12_by_31():
    daily = pd.DataFrame({"date": pd.to_datetime(["2025-06-15"]), "pm25": [5.0]})
    assert calendar.to_grid(daily, 2025).shape == (12, 31)


def test_invalid_calendar_days_are_nan():
    daily = pd.DataFrame({"date": pd.date_range("2025-01-01", "2025-12-31"), "pm25": 10.0})
    g = calendar.to_grid(daily, 2025)
    assert np.isnan(g.loc[2, 30]) and np.isnan(g.loc[4, 31]) and g.loc[3, 31] == 10.0


def profiles():
    hours = list(range(24))
    return pd.DataFrame({
        "station_id": "a", "season": "heating", "hour": hours,
        "pm25_mean": [50 + h for h in hours], "n": 100,
    })


def test_best_hours_are_lowest_means():
    assert advice.best_worst_hours(profiles(), "a", "heating")["best"] == [0, 1, 2]


def test_worst_hours_are_highest_means():
    assert advice.best_worst_hours(profiles(), "a", "heating")["worst"] == [23, 22, 21]


def test_returns_none_when_no_data_for_season():
    assert advice.best_worst_hours(profiles(), "a", "non-heating") is None


def test_k_larger_than_available_hours():
    p = profiles().head(2)
    out = advice.best_worst_hours(p, "a", "heating", k=5)
    assert out["best"] == [0, 1] and out["worst"] == [1, 0]
