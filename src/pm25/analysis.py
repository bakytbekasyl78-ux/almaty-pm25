"""Small analysis helpers used by the notebook and the site."""
import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from pm25.constants import HEATING_MONTHS


def exceedance_share(values: pd.Series, threshold: float) -> float:
    """Share of observations strictly above `threshold` (NaN ignored; NaN if nothing is left)."""
    v = values.dropna()
    if v.empty:
        return float("nan")
    return float((v > threshold).mean())


def season_of(month: int) -> str:
    """'heating' for months in HEATING_MONTHS, otherwise 'non-heating'."""
    return "heating" if month in HEATING_MONTHS else "non-heating"


def profile(df: pd.DataFrame, ts_col: str, value_col: str, by: str) -> pd.DataFrame:
    """Mean/median/count of `value_col` grouped by hour, day of week (0=Mon), month or season."""
    ts = df[ts_col]
    if by == "hour":
        key = ts.dt.hour
    elif by == "dow":
        key = ts.dt.day_of_week
    elif by == "month":
        key = ts.dt.month
    elif by == "season":
        key = ts.dt.month.map(season_of)
    else:
        raise ValueError(f"by must be one of hour/dow/month/season, got {by!r}")
    g = df.groupby(key.rename(by))[value_col]
    return g.agg(mean="mean", median="median", n="count").reset_index()


def spearman_table(df: pd.DataFrame, target: str, cols: list[str]) -> pd.DataFrame:
    """Spearman rank correlation of `target` with each column (NaN pairs dropped pairwise)."""
    rows = []
    for c in cols:
        pair = df[[target, c]].dropna()
        rho, p = spearmanr(pair[target], pair[c]) if len(pair) > 2 else (np.nan, np.nan)
        rows.append({"feature": c, "rho": rho, "p": p, "n": len(pair)})
    return pd.DataFrame(rows)
