from pathlib import Path

FIXTURE = Path(__file__).parent / "fixtures" / "sample_activities.csv"


def test_upload_adds_running_activities(client):
    with FIXTURE.open("rb") as f:
        response = client.post("/runs/upload", files={"file": ("sample_activities.csv", f, "text/csv")})

    assert response.status_code == 200
    # 5 activities in the fixture, 4 are runs (the Cycling row is ignored), none already stored.
    assert response.json() == {"added": 4, "skipped": 0}
