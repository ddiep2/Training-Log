from pathlib import Path

FIXTURE = Path(__file__).parent / "fixtures" / "sample_activities.csv"


def test_upload_adds_running_activities(client):
    with FIXTURE.open("rb") as f:
        response = client.post("/runs/upload", files={"file": ("sample_activities.csv", f, "text/csv")})

    assert response.status_code == 200
    # 5 activities in the fixture, 4 are runs (the Cycling row is ignored), none already stored.
    assert response.json() == {"added": 4, "skipped": 0}

def upload_fixture(client):
    with FIXTURE.open("rb") as f:
        return client.post("/runs/upload", files={"file": ("sample_activities.csv", f, "text/csv")})


def test_second_upload_skips_duplicates(client):
    first = upload_fixture(client)
    second = upload_fixture(client)

    assert first.json() == {"added": 4, "skipped": 0}
    assert second.json() == {"added": 0, "skipped": 4}
    assert len(client.get("/runs").json()) == 4