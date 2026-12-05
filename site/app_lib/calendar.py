import numpy as np
import pandas as pd


def to_grid(daily: pd.DataFrame, year: int) -> pd.DataFrame:
    """12 x 31 grid (month x day of month) of daily PM2.5; days without data (or impossible dates) are NaN."""
    grid = pd.DataFrame(np.nan, index=range(1, 13), columns=range(1, 32))
    d = daily[pd.to_datetime(daily["date"]).dt.year == year]
    dates = pd.to_datetime(d["date"])
    for dt, v in zip(dates, d["pm25"]):
        grid.loc[dt.month, dt.day] = v
    return grid
