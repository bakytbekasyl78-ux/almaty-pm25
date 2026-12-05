"""From the reference forecast to "my place": local factors per station, and the normal level for a day of the year.

Local factor. The sensor networks are not calibrated against each other (AirGradient reads higher), so a station is
compared with the *typical sensor of its own network on the same day*: relative = station / network median that day.
The factor of a station in a season is the median of these daily ratios. 1.0 means "like a typical place in the city";
1.3 means "usually 30% dirtier". Comparing within a network removes the network offset. We then assume that the
reference monitor stands for a typical place (Clarity sensors, on the days they overlap with it, have a median ratio of
about 1.0 in the heating season), so: forecast for a place = reference forecast x local factor.
"""
import numpy as np
import pandas as pd

from pm25.analysis import season_of


def local_factors(station_daily: pd.DataFrame, stations: pd.DataFrame, min_network: int = 5,
                  min_days: int = 14) -> pd.DataFrame:
    """Columns: station_id, season, factor, n_days. Only days with >= min_network stations of the same network
    count, and a station-season needs >= min_days such days."""
    d = station_daily.merge(stations[["station_id", "provider"]], on="station_id")
    d["date"] = pd.to_datetime(d["date"])
    grp = d.groupby(["provider", "date"])["pm25_mean"]
    d["net_median"] = grp.transform("median")
    d["net_n"] = grp.transform("size")
    d = d[(d["net_n"] >= min_network) & (d["net_median"] > 0)].copy()
    d["rel"] = d["pm25_mean"] / d["net_median"]
    d["season"] = d["date"].dt.month.map(season_of)
    out = d.groupby(["station_id", "season"])["rel"].agg(factor="median", n_days="size").reset_index()
    return out[out["n_days"] >= min_days].reset_index(drop=True)


def day_of_year_normal(daily: pd.DataFrame, value_col: str = "pm25", window: int = 7) -> pd.Series:
    """Normal level for each day of the year 1..366: mean over all years of the days within +-window days
    (circular, so late December and early January share information). Index 1..366."""
    d = daily[["date", value_col]].dropna().copy()
    doy = pd.to_datetime(d["date"]).dt.dayofyear.to_numpy()
    v = d[value_col].to_numpy()
    out = {}
    for k in range(1, 367):
        dist = np.minimum(np.abs(doy - k), 366 - np.abs(doy - k))
        sel = v[dist <= window]
        out[k] = float(sel.mean()) if len(sel) else np.nan
    return pd.Series(out, name="normal")
