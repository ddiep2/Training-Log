from datetime import date, datetime

import pytest

from app.stats import weekly_stats

METERS_PER_MILE = 1609.344


def make_run(start_time, miles, seconds):
    return {
        "start_time": start_time,
        "distance_m": miles * METERS_PER_MILE,
        "duration_s": seconds,
    }


def test_two_runs_same_week_are_combined():
    runs = [
        make_run(datetime(2026, 12, 14, 7, 0), 3, 1800),
        make_run(datetime(2026, 12, 16, 7, 0), 3, 2000),
    ]
    result = weekly_stats(runs)
    assert len(result) == 1
    assert result[0]["runs"] == 2
    assert result[0]["miles"] == pytest.approx(6)


def test_sunday_run_belongs_to_previous_monday():
    result = weekly_stats([make_run(datetime(2026, 12, 20, 7, 0), 3, 1800)])
    assert result[0]["week_start"] == date(2026, 12, 14)


def test_average_pace_per_mile():
    runs = [
        make_run(datetime(2026, 12, 14, 7, 0), 2, 1200),
        make_run(datetime(2026, 12, 16, 7, 0), 4, 2400),
    ]
    result = weekly_stats(runs)
    assert result[0]["avg_pace_s_per_mile"] == 600


def test_empty_week_is_filled_in():
    runs = [
        make_run(datetime(2026, 12, 8, 7, 0), 3, 1800),
        make_run(datetime(2026, 12, 22, 7, 0), 3, 1800),
    ]
    result = weekly_stats(runs)
    assert len(result) == 3
    assert result[1]["runs"] == 0
    assert result[1]["miles"] == 0
    assert result[1]["avg_pace_s_per_mile"] is None


def test_no_runs_returns_empty_list():
    assert weekly_stats([]) == []