import pandas as pd
import pytest

from pm25.cleaning import clean_hourly, load_raw
from pm25.constants import FLATLINE_HOURS, PM25_MAX

COLS = "datetime,location_id,pm25,pm1,pm10,relativehumidity,temperature,um003,name,lat,lon,provider_name"


def make_clean_input(rows):
    """rows: list of (station_id, hour_index, pm25). Returns a canonical-format frame."""
    base = pd.Timestamp("2025-01-10 00:00", tz="Asia/Almaty")
    return pd.DataFrame(
        {
            "station_id": [str(r[0]) for r in rows],
            "ts": [base + pd.Timedelta(hours=r[1]) for r in rows],
            "pm25": [r[2] for r in rows],
            "pm10": float("nan"),
            "provider": "Clarity",
            "source": "other",
            "name": "x",
            "lat": 43.2,
            "lon": 76.9,
        }
    )


def varied(n, start=10.0):
    """n different values so they are not flagged as a flatline."""
    return [start + 0.37 * i for i in range(n)]


def test_load_converts_utc_to_almaty(tmp_path):
    csv = tmp_path / "m.csv"
    csv.write_text(
        COLS + "\n"
        "2024-02-01 00:00:00+00:00,1,10.0,,,,,,A,43.2,76.9,AirNow\n"
        "2024-04-01 00:00:00+00:00,1,11.0,,,,,,A,43.2,76.9,AirGradient\n"
    )
    df = load_raw(csv)
    assert str(df["ts"].dt.tz) == "Asia/Almaty"
    # UTC+6 before 2024-03-01, UTC+5 after
    assert df["ts"].iloc[0].hour == 6
    assert df["ts"].iloc[1].hour == 5
    assert list(df["source"]) == ["other", "airgradient"]
    assert df["station_id"].iloc[0] == "1"


def test_negative_pm25_removed():
    vals = varied(20)
    vals[3] = -2.0
    out, log = clean_hourly(make_clean_input([(1, i, v) for i, v in enumerate(vals)]))
    assert (out["pm25"] >= 0).all() and len(out) == 19


def test_above_pm25_max_removed():
    vals = varied(20)
    vals[5] = PM25_MAX + 1
    out, _ = clean_hourly(make_clean_input([(1, i, v) for i, v in enumerate(vals)]))
    assert out["pm25"].max() <= PM25_MAX and len(out) == 19


def test_zero_reading_removed():
    vals = varied(20)
    vals[7] = 0.0
    out, _ = clean_hourly(make_clean_input([(1, i, v) for i, v in enumerate(vals)]))
    assert (out["pm25"] > 0).all() and len(out) == 19


def test_flatline_removed_but_short_repeat_kept():
    vals = varied(30)
    for i in range(5, 5 + FLATLINE_HOURS):  # a long constant run
        vals[i] = 33.3
    vals[25] = vals[26] = 44.4  # a harmless 2-hour repeat
    out, _ = clean_hourly(make_clean_input([(1, i, v) for i, v in enumerate(vals)]))
    assert len(out) == 30 - FLATLINE_HOURS
    assert 33.3 not in set(out["pm25"])
    assert (out["pm25"] == 44.4).sum() == 2


def test_duplicates_removed():
    rows = [(1, i, v) for i, v in enumerate(varied(10))]
    out, _ = clean_hourly(make_clean_input(rows + [rows[0]]))
    assert len(out) == 10


def test_missing_pm25_removed():
    vals = varied(10)
    vals[2] = float("nan")
    out, _ = clean_hourly(make_clean_input([(1, i, v) for i, v in enumerate(vals)]))
    assert out["pm25"].notna().all() and len(out) == 9


def test_log_rows_add_up_and_tracks_stations():
    rows = [(1, i, v) for i, v in enumerate(varied(20))]
    rows += [(2, i, 0.0) for i in range(5)]  # station 2 is all zero readings
    out, log = clean_hourly(make_clean_input(rows))
    assert list(log.columns) == ["step", "reason", "rows_removed", "stations_removed", "rows_after", "stations_after"]
    prev_after = log["rows_after"].iloc[0]
    for _, r in log.iloc[1:].iterrows():
        assert prev_after - r["rows_removed"] == r["rows_after"]
        prev_after = r["rows_after"]
    assert log["rows_after"].iloc[-1] == len(out)
    assert log["stations_after"].iloc[-1] == 1  # station 2 vanished
    assert log["stations_removed"].sum() == 1


@pytest.mark.parametrize("n", [0])
def test_empty_after_cleaning_does_not_crash(n):
    out, log = clean_hourly(make_clean_input([(1, 0, 0.0)]))
    assert len(out) == 0 and log["rows_after"].iloc[-1] == 0
