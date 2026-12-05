import numpy as np
import pandas as pd

from pm25.analysis import exceedance_share, profile, season_of, spearman_table


def test_exceedance_share_known_values():
    assert np.isclose(exceedance_share(pd.Series([10, 20, 30]), 15), 2 / 3)


def test_exceedance_is_strictly_above_threshold():
    assert exceedance_share(pd.Series([15.0, 15.0]), 15.0) == 0.0


def test_exceedance_ignores_nan():
    assert exceedance_share(pd.Series([10, 20, np.nan]), 15) == 0.5


def test_exceedance_empty_is_nan():
    assert np.isnan(exceedance_share(pd.Series([], dtype=float), 15))


def test_season_of_boundaries():
    assert season_of(10) == "heating" and season_of(3) == "heating"
    assert season_of(4) == "non-heating" and season_of(9) == "non-heating"


def hourly_frame():
    ts = pd.date_range("2025-01-01", periods=24 * 14, freq="h", tz="Asia/Almaty")
    return pd.DataFrame({"ts": ts, "pm25": np.arange(len(ts), dtype=float)})


def test_profile_by_hour_has_24_rows():
    out = profile(hourly_frame(), "ts", "pm25", "hour")
    assert list(out.columns) == ["hour", "mean", "median", "n"]
    assert len(out) == 24 and (out["n"] == 14).all()


def test_profile_by_dow_has_7_rows_and_season_has_heating_only_in_january():
    df = hourly_frame()
    assert len(profile(df, "ts", "pm25", "dow")) == 7
    assert list(profile(df, "ts", "pm25", "season")["season"]) == ["heating"]


def test_spearman_perfect_monotone_gives_one():
    x = np.arange(20, dtype=float)
    df = pd.DataFrame({"pm25": x ** 3, "temp": x})  # monotone but not linear
    out = spearman_table(df, "pm25", ["temp"])
    assert np.isclose(out["rho"].iloc[0], 1.0) and out["n"].iloc[0] == 20


def test_spearman_nan_pairs_dropped():
    df = pd.DataFrame({"pm25": [1.0, 2, 3, 4, 5, 6], "temp": [1.0, 2, np.nan, 4, 5, 6]})
    out = spearman_table(df, "pm25", ["temp"])
    assert out["n"].iloc[0] == 5
