from pathlib import Path

FIXTURE = Path(__file__).parent / "fixtures" / "sample_activities.csv"


def test_weekly_stats_covers_every_week_from_first_to_last_run(client):
    with FIXTURE.open("rb") as f:
        client.post("/runs/upload", files={"file": ("sample_activities.csv", f, "text/csv")})

    response = client.get("/stats/weekly")

    assert response.status_code == 200
    # The oldest fixture run (Tue 2026-06-23) is in the week of Mon 2026-06-22.
    # The newest (Sun 2026-12-13) is in the week of Mon 2026-12-07.
    # That's 24 weeks apart, so 25 weeks counting both ends, empty weeks included.
    assert len(response.json()) == 25
