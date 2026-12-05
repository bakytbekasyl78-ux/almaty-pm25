"""The static website gets its data and model as JSON. The exported model must predict exactly like sklearn,
both in Python (reference evaluator) and in the browser code (web/assets/js/model.js, run with node)."""
import json
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
DATA = ROOT / "web" / "data"


@pytest.fixture(scope="module", autouse=True)
def exported():
    proc = subprocess.run([sys.executable, str(ROOT / "scripts" / "build_web_data.py")], cwd=ROOT,
                          capture_output=True, text=True)
    assert proc.returncode == 0, proc.stderr[-2000:]


def predict_exported(model_json: dict, row: dict) -> float:
    total = model_json["init"]
    for t in model_json["trees"]:
        node = 0
        while t["left"][node] != -1:
            f = model_json["features"][t["feature"][node]]
            node = t["left"][node] if row[f] <= t["threshold"][node] else t["right"][node]
        total += model_json["learning_rate"] * t["value"][node]
    return total


def test_exported_model_matches_sklearn():
    from pm25.model import load_model
    model, features = load_model(ROOT / "data" / "processed" / "model_B.joblib")
    m = json.loads((DATA / "model.json").read_text())
    sample = pd.DataFrame(json.loads((DATA / "model_check.json").read_text())["rows"])
    expected = model.predict(sample[features])
    got = np.array([predict_exported(m, r) for r in sample.to_dict("records")])
    assert np.allclose(got, expected, atol=1e-6)


@pytest.mark.skipif(shutil.which("node") is None, reason="node not installed")
def test_browser_model_matches_sklearn():
    proc = subprocess.run(["node", str(ROOT / "tests" / "js" / "check_model.mjs")], cwd=ROOT,
                          capture_output=True, text=True)
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert "OK" in proc.stdout


def test_web_data_files_and_size():
    for name in ["results.json", "stations.json", "monthly.json", "calendar.json", "profiles.json",
                 "shap.json", "predictions.json", "model.json", "months_ref.json"]:
        assert (DATA / name).exists(), name
    assert sum(f.stat().st_size for f in DATA.iterdir()) < 8 * 1024 ** 2


def test_calendar_has_no_fake_zeros():
    cal = json.loads((DATA / "calendar.json").read_text())
    for series in cal.values():
        assert all(v is None or v > 0 for _, v in series)


def test_cams_scaling_is_exported():
    """The site scales the CAMS estimate with factors from scripts/compare_cams.py."""
    cams = json.loads((DATA / "results.json").read_text())["cams"]
    assert cams["scale"]["heating"] > 1 > cams["scale"]["non-heating"] > 0   # CAMS too low in winter, too high in summer
    assert cams["forecast_mae_real_inputs"] < cams["forecast_mae_cams_inputs"]


@pytest.mark.skipif(shutil.which("node") is None, reason="node not installed")
def test_site_javascript_parses():
    """A syntax error in main.js blanks the whole page, so check every site script before deploying."""
    for js in (ROOT / "web" / "assets" / "js").glob("*.js"):
        proc = subprocess.run(["node", "--check", str(js)], capture_output=True, text=True)
        assert proc.returncode == 0, f"{js.name}: {proc.stderr[-500:]}"


def test_horizon_models_exported_for_1_to_7_days():
    models = json.loads((DATA / "models_h.json").read_text())
    checks = json.loads((DATA / "models_h_check.json").read_text())
    assert len(models) == 7
    for m, c in zip(models, checks):
        got = [predict_exported(m, r) for r in c["rows"]]
        assert np.allclose(got, c["expected"], atol=1e-6)


def test_local_factors_and_normal_exported():
    f = json.loads((DATA / "local_factors.json").read_text())
    assert {r["season"] for r in f} == {"heating", "non-heating"}
    assert all(0 < r["f"] < 5 for r in f)
    normal = json.loads((DATA / "doy_normal.json").read_text())
    assert len(normal) == 366 and all(v is not None and v > 0 for v in normal)
    assert normal[14] > normal[195]     # mid-January dirtier than mid-July
