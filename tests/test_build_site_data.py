import subprocess
import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "site" / "data"


@pytest.fixture(scope="module", autouse=True)
def built():
    proc = subprocess.run([sys.executable, str(ROOT / "scripts" / "build_site_data.py")], cwd=ROOT,
                          capture_output=True, text=True)
    assert proc.returncode == 0, proc.stderr[-2000:]


def test_site_data_total_size_under_limit():
    assert sum(f.stat().st_size for f in DATA.iterdir()) < 15 * 1024 ** 2


def test_expected_files_and_columns_exist():
    expected = {
        "stations.parquet": ["station_id", "name", "lat", "lon", "provider"],
        "monthly_station.parquet": ["station_id", "month", "hour", "pm25_mean", "n"],
        "calendar_daily.parquet": ["series", "date", "pm25", "n_stations"],
        "advice_profiles.parquet": ["station_id", "season", "hour", "pm25_mean", "n"],
        "latest_reference.parquet": ["date", "pm25"],
        "test_predictions.parquet": ["date", "actual", "persistence", "model_b"],
    }
    for name, cols in expected.items():
        df = pd.read_parquet(DATA / name)
        assert set(cols) <= set(df.columns), name
        assert len(df) > 0, name
    shap = pd.read_csv(DATA / "shap_summary.csv")
    assert {"feature", "mean_abs_shap"} <= set(shap.columns)
    assert (DATA / "model_B.joblib").exists()


def test_no_nan_in_station_coordinates():
    st = pd.read_parquet(DATA / "stations.parquet")
    assert st[["lat", "lon"]].notna().all().all()


def test_all_day_rows_use_hour_minus_one():
    m = pd.read_parquet(DATA / "monthly_station.parquet")
    assert set(m["hour"]) <= set(range(-1, 24)) and (m["hour"] == -1).any()
