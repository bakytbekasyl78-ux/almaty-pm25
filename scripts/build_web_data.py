"""Export everything the static website needs into web/data/*.json (no network, deterministic).

Run after the notebook:  python scripts/build_web_data.py
"""
import json
import shutil
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from pm25.analysis import exceedance_share, season_of  # noqa: E402
from pm25.constants import FEATURE_LABELS, WHO_DAILY  # noqa: E402
from pm25.model import WEATHER_COLS, load_model, make_features, temporal_split  # noqa: E402

P = ROOT / "data" / "processed"
OUT = ROOT / "web" / "data"


def r1(x):
    return None if x is None or (isinstance(x, float) and np.isnan(x)) else round(float(x), 1)


def dump(name, obj):
    (OUT / name).write_text(json.dumps(obj, ensure_ascii=False, separators=(",", ":")))


def export_model():
    """Gradient boosting = init + learning_rate * sum(tree outputs). Trees go out as flat arrays."""
    model, features = load_model(P / "model_B.joblib")
    trees = []
    for est in model.estimators_[:, 0]:
        t = est.tree_
        trees.append({
            "left": t.children_left.tolist(), "right": t.children_right.tolist(),
            "feature": t.feature.tolist(), "threshold": [round(float(v), 8) for v in t.threshold],
            "value": [float(v) for v in t.value[:, 0, 0]],
        })
    ref = pd.read_parquet(P / "ref_daily.parquet")
    X, _ = make_features(ref[["date", "pm25"] + WEATHER_COLS], next_day_weather=True)
    X_te = temporal_split(X, X["pm25_lag0"])["test"][0][features]
    init = float(model.init_.predict(X_te.iloc[:1])[0]) if hasattr(model.init_, "predict") else 0.0
    dump("model.json", {"features": features, "init": init, "learning_rate": float(model.learning_rate), "trees": trees})
    sample = X_te.iloc[::15]
    dump("model_check.json", {"rows": sample.to_dict("records"), "expected": model.predict(sample).tolist()})
    # typical weather per season for the offline scenario forecast
    w = pd.read_parquet(P / "weather_daily.parquet")
    w["season"] = pd.to_datetime(w["date"]).dt.month.map(season_of)
    dump("weather_typical.json", {s: {c: round(float(g[c].median()), 3) for c in WEATHER_COLS} for s, g in w.groupby("season")})


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    shutil.copy(ROOT / "results.json", OUT / "results.json")
    clean = pd.read_parquet(P / "clean_hourly.parquet")
    st = pd.read_parquet(P / "stations.parquet")
    dump("stations.json", [{"id": r.station_id, "name": r.name, "lat": round(r.lat, 5), "lon": round(r.lon, 5),
                            "provider": r.provider} for r in st.itertuples()])

    c = clean[["station_id", "ts", "pm25"]].copy()
    c["month"] = c["ts"].dt.strftime("%Y-%m")
    c["hour"] = c["ts"].dt.hour
    c["season"] = c["ts"].dt.month.map(season_of)
    # map: per station and month, [all-day mean, hour 0..23 means]; all-day needs 72+ readings, an hour 5+
    allday = c.groupby(["station_id", "month"]).pm25.agg(["mean", "size"])
    hourly = c.groupby(["station_id", "month", "hour"]).pm25.agg(["mean", "size"])
    monthly = {}
    for (sid, month), row in allday.iterrows():
        if row["size"] < 72:
            continue
        hrs = hourly.loc[(sid, month)] if (sid, month) in hourly.index.droplevel(2) else None
        vals = [r1(row["mean"])] + [
            r1(hrs.loc[h, "mean"]) if hrs is not None and h in hrs.index and hrs.loc[h, "size"] >= 5 else None
            for h in range(24)]
        monthly.setdefault(sid, {})[month] = vals
    months = sorted({m for v in monthly.values() for m in v})
    dump("monthly.json", {"months": months, "values": monthly})

    prof = c.groupby(["station_id", "season", "hour"]).pm25.agg(["mean", "size"])
    profiles = {}
    for (sid, season, hour), row in prof.iterrows():
        if row["size"] >= 20:
            profiles.setdefault(sid, {}).setdefault(season, [None] * 24)[hour] = r1(row["mean"])
    dump("profiles.json", profiles)

    ref = pd.read_parquet(P / "ref_daily.parquet")
    city = pd.read_parquet(P / "city_daily.parquet")
    dump("calendar.json", {
        "Reference station (AirNow), 2020-2025": [[str(d), r1(v)] for d, v in zip(ref["date"], ref["pm25"])],
        "City average, all stations (2024-2026)": [[str(d), r1(v)] for d, v in zip(city["date"], city["pm25_city"])],
    })
    ref["month"] = pd.to_datetime(ref["date"]).dt.month
    dump("months_ref.json", [{"month": int(m), "mean": r1(g["pm25"].mean()),
                              "share_above": round(exceedance_share(g["pm25"], WHO_DAILY), 3), "days": int(len(g))}
                             for m, g in ref.groupby("month")])

    shap = pd.read_csv(P / "shap_summary.csv")
    dump("shap.json", [{"feature": f, "label": FEATURE_LABELS.get(f, f), "value": round(float(v), 3)}
                       for f, v in zip(shap["feature"], shap["mean_abs_shap"])])
    pred = pd.read_parquet(P / "test_predictions.parquet")
    dump("predictions.json", [{"date": str(d.date()), "actual": r1(a), "persistence": r1(p), "model": r1(m)}
                              for d, a, p, m in zip(pred["date"], pred["actual"], pred["persistence"], pred["model_b"])])
    export_model()
    total = sum(f.stat().st_size for f in OUT.iterdir()) / 1024
    print(f"web data written to {OUT} ({total:.0f} KB)")


if __name__ == "__main__":
    main()
