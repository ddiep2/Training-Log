"""Parse the Garmin Connect "Export CSV" from the Activities page.

Pure functions only: text in, list of dicts out. No database code here.
"""

import csv
import io
from datetime import datetime

RUN_TYPES = {"Running", "Treadmill Running"}
METERS_PER_MILE = 1609.344
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"
REQUIRED_COLUMNS = ["Activity Type", "Date", "Title", "Distance", "Time", "Avg HR", "Max HR"]


class CSVFormatError(ValueError):
    """The file can't be read as a Garmin export. The message is shown to the person uploading."""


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
    """Return one dict per running activity in the CSV. Other activity types are skipped.

    Raises CSVFormatError if the file is missing Garmin columns or a run has no distance or time.
    """
    reader = csv.DictReader(io.StringIO(csv_text))

    # fieldnames is the header row. It's None for an empty file.
    columns = reader.fieldnames or []
    missing = [column for column in REQUIRED_COLUMNS if column not in columns]
    if missing:
        raise CSVFormatError(
            "This doesn't look like a Garmin Connect activities export. "
            f"Missing columns: {', '.join(missing)}."
        )

    runs = []
    for row in reader:
        if row["Activity Type"] not in RUN_TYPES:
            continue

        distance_mi = _to_float(row["Distance"])
        duration_s = _to_seconds(row["Time"])
        if distance_mi is None or duration_s is None:
            raise CSVFormatError(
                f"The run on {row['Date']} (line {reader.line_num}) has no distance or time."
            )

        runs.append(
            {
                "start_time": datetime.strptime(row["Date"], DATE_FORMAT),
                "activity_type": row["Activity Type"],
                "title": row["Title"],
                "distance_m": distance_mi * METERS_PER_MILE,
                "duration_s": duration_s,
                "avg_hr": _to_int(row["Avg HR"]),
                "max_hr": _to_int(row["Max HR"]),
            }
        )
    return runs
