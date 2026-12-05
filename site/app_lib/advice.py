import pandas as pd


def best_worst_hours(profiles: pd.DataFrame, station_id: str, season: str, k: int = 3) -> dict | None:
    """Cleanest and dirtiest hours of the day from historical hourly averages; None if there is no data."""
    p = profiles[(profiles["station_id"] == station_id) & (profiles["season"] == season)]
    if p.empty:
        return None
    p = p.sort_values("pm25_mean")
    return {
        "best": [int(h) for h in p["hour"].head(k)],
        "worst": [int(h) for h in p["hour"].iloc[::-1].head(k)],
        "mean_by_hour": p.sort_values("hour")[["hour", "pm25_mean"]].reset_index(drop=True),
    }
