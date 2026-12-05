import numpy as np
import pandas as pd

from pm25.weather import attach_weather, weather_hourly_to_daily


def day_of_weather(date="2025-01-10", **overrides):
    ts = pd.date_range(pd.Timestamp(date, tz="Asia/Almaty"), periods=24, freq="h")
    w = pd.DataFrame(
        {
            "ts": ts,
            "w_temp_c": -5.0,
            "w_rh": 70.0,
            "w_wind_ms": 2.0,
            "w_wind_dir": 0.0,
            "w_precip_mm": 0.1,
            "w_pressure_hpa": 920.0,
        }
    )
    for k, v in overrides.items():
        w[k] = v
    return w


def test_wind_dir_becomes_sin_cos():
    north = weather_hourly_to_daily(day_of_weather(w_wind_dir=0.0))
    south = weather_hourly_to_daily(day_of_weather(w_wind_dir=180.0))
    assert np.isclose(north["w_wind_cos"].iloc[0], 1.0) and np.isclose(south["w_wind_cos"].iloc[0], -1.0)
    assert np.isclose(north["w_wind_sin"].iloc[0], 0.0, atol=1e-9)


def test_wind_dir_is_vector_average_not_angle_average():
    # 350 and 10 degrees are both nearly north; a plain average (180) would point south
    w = day_of_weather()
    w["w_wind_dir"] = [350.0, 10.0] * 12
    out = weather_hourly_to_daily(w)
    assert out["w_wind_cos"].iloc[0] > 0.9


def test_precip_is_summed_not_averaged():
    out = weather_hourly_to_daily(day_of_weather(w_precip_mm=0.5))
    assert np.isclose(out["w_precip_mm"].iloc[0], 12.0)


def test_daily_has_one_row_per_local_date():
    w = pd.concat([day_of_weather("2025-01-10"), day_of_weather("2025-01-11")], ignore_index=True)
    out = weather_hourly_to_daily(w)
    assert list(out["date"]) == [pd.Timestamp("2025-01-10").date(), pd.Timestamp("2025-01-11").date()]


def test_join_keeps_row_count_and_exposes_missing_weather():
    city = pd.DataFrame(
        {
            "date": [pd.Timestamp("2025-01-10").date(), pd.Timestamp("2025-01-12").date()],
            "pm25_city": [20.0, 30.0],
        }
    )
    wd = weather_hourly_to_daily(day_of_weather("2025-01-10"))
    out = attach_weather(city, wd)
    assert len(out) == len(city)
    assert out["w_temp_c"].notna().tolist() == [True, False]  # 2025-01-12 has no weather: NaN, not dropped
