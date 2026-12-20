"""Weekly running totals. Pure functions: no database code here."""

from datetime import date, timedelta

METERS_PER_MILE = 1609.344


def monday_of(day: date) -> date:
    """Return the Monday of the week that contains `day`."""
    # weekday() is 0 for Monday, 1 for Tuesday ... 6 for Sunday,
    # which is exactly how many days we need to step back.
    return day - timedelta(days=day.weekday())


def weekly_stats(runs: list[dict]) -> list[dict]:
    """Group runs into Monday-to-Sunday weeks, oldest first, including empty weeks."""
    if not runs:
        return []

    # Add up each week's totals, keyed by that week's Monday.
    totals: dict[date, dict] = {}
    for run in runs:
        week_start = monday_of(run["start_time"].date())
        week = totals.setdefault(week_start, {"runs": 0, "meters": 0.0, "seconds": 0})
        week["runs"] += 1
        week["meters"] += run["distance_m"]
        week["seconds"] += run["duration_s"]

    # Walk one week at a time from the first Monday to the last, filling gaps with empty weeks.
    weeks = []
    week_start = min(totals)
    last_week_start = max(totals)
    while week_start <= last_week_start:
        week = totals.get(week_start)
        if week is None:
            weeks.append({"week_start": week_start, "runs": 0, "miles": 0.0, "avg_pace_s_per_mile": None})
        else:
            miles = week["meters"] / METERS_PER_MILE
            pace = round(week["seconds"] / miles) if miles > 0 else None
            weeks.append(
                {
                    "week_start": week_start,
                    "runs": week["runs"],
                    "miles": round(miles, 2),
                    "avg_pace_s_per_mile": pace,
                }
            )
        week_start += timedelta(weeks=1)

    return weeks
