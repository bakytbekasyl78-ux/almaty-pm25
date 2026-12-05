"""How good is the CAMS PM2.5 estimate (Open-Meteo air-quality API) as a stand-in for the AirNow reading?

The website has no live sensor data (an OpenAQ key cannot be hidden in a static page), so it fills
"today", "yesterday", ... with the free CAMS model estimate. This script
  1. compares daily CAMS with the AirNow reference monitor (2022-09 .. 2025-11),
  2. fits a seasonal scale factor on days up to 2024 (mean AirNow / mean CAMS, per season),
  3. measures on the 2025 test days how much the forecast loses when its PM2.5 inputs come from
     scaled CAMS instead of the real readings,
and writes the numbers to results.json (section "cams"); the website reads the factors from there.

Needs data/raw/cams_pm25.csv (python scripts/fetch_cams.py) and the processed data and model.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from pm25.constants import TZ, TRAIN_END, VAL_END  # noqa: E402
from pm25.model import evaluate, load_model, make_features  # noqa: E402
from pm25.results import update_results  # noqa: E402


def cams_daily(path: Path) -> pd.DataFrame:
    c = pd.read_csv(path, parse_dates=["ts_utc"])
    c["date"] = pd.to_datetime(c.ts_utc.dt.tz_localize("UTC").dt.tz_convert(TZ).dt.date)
    d = c.groupby("date").agg(cams=("cams_pm25", "mean"), n=("cams_pm25", "size"))
    return d[d.n >= 20].drop(columns="n").reset_index()


def main() -> None:
    ref = pd.read_parquet(ROOT / "data" / "processed" / "ref_daily.parquet")
    ref["date"] = pd.to_datetime(ref["date"])
    m = ref.merge(cams_daily(ROOT / "data" / "raw" / "cams_pm25.csv"), on="date")

    fit = m[m.date <= VAL_END]
    ratio = {s: float(g.pm25.mean() / g.cams.mean()) for s, g in fit.groupby("season")}
    m["cams_scaled"] = [ratio[s] * v for s, v in zip(m.season, m.cams)]

    by_season = {}
    for s, g in m.groupby("season"):
        by_season[s] = {"days": int(len(g)), "airnow_mean": round(float(g.pm25.mean()), 1),
                        "cams_mean": round(float(g.cams.mean()), 1),
                        "spearman": round(float(spearmanr(g.pm25, g.cams)[0]), 2)}

    # forecast on 2025 with real vs CAMS-based PM2.5 inputs (same model, same weather)
    model, feats = load_model(ROOT / "data" / "processed" / "model_B.joblib")
    X, y = make_features(ref, True)
    d2 = ref.merge(m[["date", "cams_scaled"]], on="date", how="left")
    Xc, _ = make_features(d2.assign(pm25=d2.cams_scaled), True)
    idx = X.index.intersection(Xc.index)
    idx = idx[idx > pd.Timestamp(VAL_END)]
    real = evaluate(y.loc[idx], model.predict(X.loc[idx, feats]))
    cams = evaluate(y.loc[idx], model.predict(Xc.loc[idx, feats]))
    persist = evaluate(y.loc[idx], X.loc[idx, "pm25_lag0"])

    # the same check for the 1..7-day models used by the "your day, your place" forecast on the website
    by_h = []
    for h in range(1, 8):
        mh, fh = load_model(ROOT / "data" / "processed" / f"model_h{h}.joblib")
        Xh, yh = make_features(ref, True, horizon=h)
        Xch, _ = make_features(d2.assign(pm25=d2.cams_scaled), True, horizon=h)
        ih = Xh.index.intersection(Xch.index)
        ih = ih[ih > pd.Timestamp(VAL_END)]
        by_h.append(round(evaluate(yh.loc[ih], mh.predict(Xch.loc[ih, fh]))["mae"], 2))

    out = {
        "forecast_mae_cams_inputs_by_horizon": by_h,
        "period": f"{m.date.min():%Y-%m-%d} .. {m.date.max():%Y-%m-%d}",
        "days": int(len(m)),
        "spearman_all": round(float(spearmanr(m.pm25, m.cams)[0]), 2),
        "by_season": by_season,
        "scale": {s: round(v, 3) for s, v in ratio.items()},
        "scale_fit_period": f"{fit.date.min():%Y-%m-%d} .. {VAL_END}",
        "test_days": int(len(idx)),
        "forecast_mae_real_inputs": round(real["mae"], 2),
        "forecast_mae_cams_inputs": round(cams["mae"], 2),
        "persistence_mae_real_inputs": round(persist["mae"], 2),
    }
    update_results(ROOT / "results.json", "cams", out)
    print(out)


if __name__ == "__main__":
    assert TRAIN_END < VAL_END
    main()
