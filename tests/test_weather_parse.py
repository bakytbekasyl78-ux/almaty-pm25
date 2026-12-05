import pandas as pd

from pm25.weather import parse_open_meteo

PAYLOAD = {
    "hourly": {
        "time": ["2024-01-01T00:00", "2024-01-01T01:00", "2024-01-01T02:00"],
        "temperature_2m": [-5.0, -5.5, -6.0],
        "relative_humidity_2m": [80, 82, 85],
        "wind_speed_10m": [1.0, 2.0, 0.5],
        "wind_direction_10m": [90, 180, 270],
        "precipitation": [0.0, 0.1, 0.0],
        "surface_pressure": [920.0, 920.5, 921.0],
    }
}


def test_parse_open_meteo_columns_and_tz():
    df = parse_open_meteo(PAYLOAD)
    assert list(df.columns) == [
        "ts", "w_temp_c", "w_rh", "w_wind_ms", "w_wind_dir", "w_precip_mm", "w_pressure_hpa",
    ]
    assert len(df) == 3
    assert str(df["ts"].dt.tz) == "Asia/Almaty"
    assert df["w_temp_c"].iloc[0] == -5.0
    # 00:00 UTC is 06:00 in Almaty before the 2024-03-01 switch to UTC+5
    assert df["ts"].iloc[0] == pd.Timestamp("2024-01-01 06:00", tz="Asia/Almaty")
