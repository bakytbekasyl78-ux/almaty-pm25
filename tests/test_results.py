import json

from pm25.results import load_results, update_results


def test_update_results_creates_file(tmp_path):
    p = tmp_path / "results.json"
    update_results(p, "data", {"n_stations": 145})
    assert json.loads(p.read_text()) == {"data": {"n_stations": 145}}


def test_update_results_merges_sections(tmp_path):
    p = tmp_path / "results.json"
    update_results(p, "data", {"a": 1})
    update_results(p, "model", {"mae": 5.0})
    update_results(p, "data", {"b": 2})  # same section: keys are merged, other sections untouched
    assert load_results(p) == {"data": {"a": 1, "b": 2}, "model": {"mae": 5.0}}


def test_load_results_missing_file_is_empty(tmp_path):
    assert load_results(tmp_path / "nope.json") == {}
