"""Next-day PM2.5 forecast: features, chronological split, baseline, gradient boosting, metrics."""
from itertools import product
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, r2_score

from pm25.constants import HEATING_MONTHS, SEED, TRAIN_END, VAL_END

# daily weather columns produced by weather_hourly_to_daily
WEATHER_COLS = [
    "w_temp_c", "w_rh", "w_wind_ms", "w_wind_sin", "w_wind_cos", "w_precip_mm", "w_pressure_hpa",
]


def make_features(daily: pd.DataFrame, next_day_weather: bool, value_col: str = "pm25", horizon: int = 1):
    """Build (X, y) for predicting the PM2.5 of day t+1 from information available on day t.

    `daily` has one row per date with `date`, `value_col` and the WEATHER_COLS. Lags are taken on a
    complete calendar (a missing day is NaN), so "lag 1" always means yesterday, never "the previous row".
    Rows with any missing feature or a missing target are dropped.

    next_day_weather=True adds the weather of day t+1 (columns `next_*`); on the website this comes
    from a weather forecast, in training it is the archived weather of that day.

    horizon=h predicts day t+h instead of t+1 (a separate "direct" model per horizon); the `next_*` weather is
    then the weather of the target day t+h.
    """
    d = daily.copy()
    d["date"] = pd.to_datetime(d["date"])
    d = d.set_index("date").sort_index()
    full = d.reindex(pd.date_range(d.index.min(), d.index.max(), freq="D"))
    p = full[value_col]

    X = pd.DataFrame(index=full.index)
    X["pm25_lag0"] = p                                   # today
    X["pm25_lag1"] = p.shift(1)                          # yesterday
    X["pm25_lag2"] = p.shift(2)
    X["pm25_roll7"] = p.rolling(7, min_periods=3).mean()  # mean of the last 7 days (at least 3 present)
    for c in WEATHER_COLS:
        X[c] = full[c]                                   # today's weather
    X["month_sin"] = np.sin(2 * np.pi * full.index.month / 12)
    X["month_cos"] = np.cos(2 * np.pi * full.index.month / 12)
    X["is_heating"] = full.index.month.isin(HEATING_MONTHS).astype(float)
    if next_day_weather:
        for c in WEATHER_COLS:
            X["next_" + c] = full[c].shift(-horizon)     # weather of the target day

    y = p.shift(-horizon)                                # target: PM2.5 of day t+horizon
    keep = X.notna().all(axis=1) & y.notna()
    return X[keep], y[keep]


def latest_feature_row(daily: pd.DataFrame, next_day_weather: bool, value_col: str = "pm25") -> pd.DataFrame:
    """Features of the LAST day in `daily` (its target, tomorrow, is unknown): used for live forecasts.

    For next_day_weather=True, `daily` must contain one extra row for tomorrow with the weather
    forecast and an empty `value_col`.
    """
    d = daily.copy()
    d["date"] = pd.to_datetime(d["date"])
    last_day = d.loc[d[value_col].notna(), "date"].max()
    # a dummy target for the day after makes make_features keep the last day; it is never used
    d = d[d["date"] <= last_day + pd.Timedelta(days=1)].set_index("date")
    d.loc[last_day + pd.Timedelta(days=1), value_col] = 0.0
    X, _ = make_features(d.reset_index(), next_day_weather, value_col)
    return X.loc[[last_day]] if last_day in X.index else X.iloc[0:0]


def temporal_split(X, y, train_end: str = TRAIN_END, val_end: str = VAL_END) -> dict:
    """Chronological split: train <= train_end < val <= val_end < test. Never shuffled."""
    t_end, v_end = pd.Timestamp(train_end), pd.Timestamp(val_end)
    masks = {
        "train": X.index <= t_end,
        "val": (X.index > t_end) & (X.index <= v_end),
        "test": X.index > v_end,
    }
    return {k: (X[m], y[m]) for k, m in masks.items()}


def persistence_forecast(X: pd.DataFrame) -> pd.Series:
    """Naive baseline: tomorrow equals today."""
    return X["pm25_lag0"]


def fit_gbm(X, y, seed: int = SEED, **params) -> GradientBoostingRegressor:
    """Gradient boosting with sensible small-data defaults; `params` override them."""
    defaults = dict(n_estimators=200, learning_rate=0.05, max_depth=3, subsample=0.8, random_state=seed)
    defaults.update(params)
    return GradientBoostingRegressor(**defaults).fit(X, y)


def tune_gbm(X_train, y_train, X_val, y_val, seed: int = SEED) -> dict:
    """Small grid search; the best parameters are the ones with the lowest MAE on the validation set."""
    grid = product([2, 3, 4], [100, 300], ["squared_error", "absolute_error"])
    best, best_mae = None, np.inf
    for depth, n_est, loss in grid:
        params = dict(max_depth=depth, n_estimators=n_est, loss=loss)
        mae = mean_absolute_error(y_val, fit_gbm(X_train, y_train, seed, **params).predict(X_val))
        if mae < best_mae:
            best, best_mae = params, mae
    return best


def evaluate(y_true, y_pred) -> dict:
    """MAE and RMSE (in µg/m³) and R²."""
    err = np.asarray(y_true, dtype=float) - np.asarray(y_pred, dtype=float)
    return {
        "mae": float(np.mean(np.abs(err))),
        "rmse": float(np.sqrt(np.mean(err ** 2))),
        "r2": float(r2_score(y_true, y_pred)),
    }


def skill_vs_baseline(model_mae: float, baseline_mae: float) -> float:
    """Relative error reduction versus the baseline: 0 = same, 0.2 = 20% smaller MAE, <0 = worse."""
    return 1.0 - model_mae / baseline_mae


def exceedance_scores(y_true, y_pred, threshold: float) -> dict:
    """How well do we call 'tomorrow is above the threshold'? accuracy over all days, recall over bad days."""
    actual = np.asarray(y_true) > threshold
    predicted = np.asarray(y_pred) > threshold
    recall = float((predicted & actual).sum() / actual.sum()) if actual.any() else float("nan")
    return {"accuracy": float((actual == predicted).mean()), "recall": recall}


def save_model(model, feature_names: list, path: Path) -> None:
    joblib.dump({"model": model, "feature_names": list(feature_names)}, path)


def load_model(path: Path):
    """Returns (model, feature_names)."""
    obj = joblib.load(path)
    return obj["model"], obj["feature_names"]
