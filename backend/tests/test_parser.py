from pathlib import Path

import pytest

from app.parser import parse_activities

FIXTURE = Path(__file__).parent / "fixtures" / "sample_activities.csv"


def load_runs():
    return parse_activities(FIXTURE.read_text(encoding="utf-8"))


def find_run(runs, date):
    for run in runs:
        if str(run["start_time"]).startswith(date):
            return run
    return None


def test_skips_non_running_activities():
    runs = load_runs()
    assert len(runs) == 4
    assert all(run["activity_type"] != "Cycling" for run in runs)


def test_half_marathon_distance_and_time():
    run = find_run(load_runs(), "2026-12-13")
    assert run["distance_m"] == pytest.approx(13.11 * 1609.344)
    assert run["duration_s"] == 6746
    assert run["avg_hr"] == 165


def test_treadmill_run_is_kept():
    run = find_run(load_runs(), "2026-06-23")
    assert run is not None
    assert run["activity_type"] == "Treadmill Running"


def test_missing_heart_rate_becomes_none():
    run = find_run(load_runs(), "2026-11-15")
    assert run["avg_hr"] is None
    assert run["max_hr"] == 150