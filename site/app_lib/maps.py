import pandas as pd


def filter_map(df: pd.DataFrame, month: str, hour: int | None) -> pd.DataFrame:
    """Rows of monthly_station for one month; hour=None means the all-day average (stored as hour -1)."""
    h = -1 if hour is None else hour
    return df[(df["month"] == month) & (df["hour"] == h)]
