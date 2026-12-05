import numpy as np
import pandas as pd

from pm25.local import day_of_year_normal, local_factors


def test_local_factor_is_relative_to_the_network_and_removes_its_offset():
    dates = pd.date_range("2025-01-01", periods=20, freq="D")
    rows, st = [], []
    # network X: 5 stations at 10, one station "dirty" at 20; network Y reads 3x higher everywhere
    for net, k in [("X", 1.0), ("Y", 3.0)]:
        for i in range(6):
            sid = f"{net}{i}"
            st.append({"station_id": sid, "provider": net})
            for d in dates:
                rows.append({"station_id": sid, "date": d, "pm25_mean": k * (20.0 if i == 0 else 10.0)})
    f = local_factors(pd.DataFrame(rows), pd.DataFrame(st)).set_index("station_id")["factor"]
    assert f["X0"] == 2.0 and f["Y0"] == 2.0           # same place effect, network offset gone
    assert f["X3"] == 1.0 and f["Y3"] == 1.0


def test_local_factor_needs_enough_days_and_network_size():
    dates = pd.date_range("2025-01-01", periods=10, freq="D")
    rows = [{"station_id": f"S{i}", "date": d, "pm25_mean": 10.0} for i in range(3) for d in dates]
    st = pd.DataFrame({"station_id": ["S0", "S1", "S2"], "provider": ["X"] * 3})
    assert local_factors(pd.DataFrame(rows), st).empty   # only 3 stations in the network


def test_day_of_year_normal_wraps_around_new_year():
    d = pd.DataFrame({"date": pd.to_datetime(["2024-12-30", "2025-01-02"]), "pm25": [40.0, 60.0]})
    n = day_of_year_normal(d, window=7)
    assert n[1] == 50.0 and n[365] == 50.0               # both days within 7 days of each other across the year end
    assert np.isnan(n[180])
