"""Parse the Garmin Connect "Export CSV" from the Activities page.

Pure functions only: text in, list of dicts out. No database code here.
"""

import csv
import io
from datetime import datetime

RUN_TYPES = {"Running", "Treadmill Running"}
METERS_PER_MILE = 1609.344
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"


def _clean_number(value: str) -> str | None:
    """Strip spaces and thousands separators. Garmin writes "--" for missing values."""
    value = value.strip().replace(",", "")
    if value in ("", "--"):
        return None
    return value


def _to_float(value: str) -> float | None:
    cleaned = _clean_number(value)
    return None if cleaned is None else float(cleaned)


def _to_int(value: str) -> int | None:
    cleaned = _clean_number(value)
    return None if cleaned is None else int(cleaned)


def _to_seconds(value: str) -> int | None:
    """Convert "HH:MM:SS" to whole seconds. Seconds may have a decimal, e.g. "05.6"."""
    cleaned = _clean_number(value)
    if cleaned is None:
        return None
    hours, minutes, seconds = cleaned.split(":")
    return int(hours) * 3600 + int(minutes) * 60 + round(float(seconds))


def parse_activities(csv_text: str) -> list[dict]:
    """Return one dict per running activity in the CSV. Other activity types are skipped."""
    runs = []
    for row in csv.DictReader(io.StringIO(csv_text)):
        if row["Activity Type"] not in RUN_TYPES:
            continue

        distance_mi = _to_float(row["Distance"])
        runs.append(
            {
                "start_time": datetime.strptime(row["Date"], DATE_FORMAT),
                "activity_type": row["Activity Type"],
                "title": row["Title"],
                "distance_m": None if distance_mi is None else distance_mi * METERS_PER_MILE,
                "duration_s": _to_seconds(row["Time"]),
                "avg_hr": _to_int(row["Avg HR"]),
                "max_hr": _to_int(row["Max HR"]),
            }
        )
    return runs
