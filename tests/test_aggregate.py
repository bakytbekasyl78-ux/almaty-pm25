import pandas as pd

from pm25.aggregate import hourly_to_station_daily, station_daily_to_city_daily


def hourly(station, start_local, n_hours, value=20.0):
    ts = pd.date_range(pd.Timestamp(start_local, tz="Asia/Almaty"), periods=n_hours, freq="h")
    return pd.DataFrame({"station_id": station, "ts": ts, "pm25": value})


def test_day_with_17_hours_dropped_18_kept():
    df = pd.concat([hourly("a", "2025-01-10 00:00", 17), hourly("b", "2025-01-10 00:00", 18)])
    sd = hourly_to_station_daily(df)
    assert list(sd["station_id"]) == ["b"]
    assert sd["n_hours"].iloc[0] == 18


def test_local_day_boundary_uses_almaty_time():
    # 24 hours starting at local midnight belong to ONE local date, even though they span two UTC dates
    sd = hourly_to_station_daily(hourly("a", "2025-01-10 00:00", 24))
    assert len(sd) == 1
    assert sd["date"].iloc[0] == pd.Timestamp("2025-01-10").date()
    assert sd["n_hours"].iloc[0] == 24


def test_day_across_utc5_shift_keeps_all_hours():
    # every real hour around the 2024-03-01 offset change must be counted exactly once
    utc = pd.date_range("2024-02-28 18:00", "2024-03-03 17:00", freq="h", tz="UTC")
    df = pd.DataFrame({"station_id": "a", "ts": utc.tz_convert("Asia/Almaty"), "pm25": 20.0})
    sd = hourly_to_station_daily(df)
    assert sd["n_hours"].sum() == len(df)
    assert sd["date"].is_unique
    assert sd["n_hours"].max() == 25  # the day with the repeated hour


def test_city_day_needs_three_stations():
    rows = []
    for st in ["a", "b", "c"]:
        rows.append({"station_id": st, "date": pd.Timestamp("2025-01-10").date(), "pm25_mean": 10.0, "n_hours": 24})
    for st in ["a", "b"]:
        rows.append({"station_id": st, "date": pd.Timestamp("2025-01-11").date(), "pm25_mean": 10.0, "n_hours": 24})
    city = station_daily_to_city_daily(pd.DataFrame(rows))
    assert list(city["date"]) == [pd.Timestamp("2025-01-10").date()]
    assert city["n_stations"].iloc[0] == 3


def test_city_mean_is_mean_of_station_means():
    d = pd.Timestamp("2025-01-10").date()
    sd = pd.DataFrame(
        {
            "station_id": ["a", "b", "c"],
            "date": [d, d, d],
            "pm25_mean": [10.0, 20.0, 60.0],
            "n_hours": [24, 18, 24],  # unequal hours must not change the weights
        }
    )
    city = station_daily_to_city_daily(sd)
    assert city["pm25_city"].iloc[0] == 30.0
