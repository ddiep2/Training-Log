from pathlib import Path

FIXTURE = Path(__file__).parent / "fixtures" / "sample_activities.csv"


def upload_text(client, csv_text):
    return client.post(
        "/runs/upload",
        files={"file": ("upload.csv", csv_text.encode("utf-8"), "text/csv")},
    )


def test_csv_missing_garmin_columns_returns_400(client):
    response = upload_text(client, "Activity Type,Date\nRunning,2026-12-13 07:15:13\n")

    assert response.status_code == 400
    detail = response.json()["detail"]
    assert "Garmin Connect activities export" in detail
    assert "Distance" in detail and "Time" in detail


def test_empty_file_returns_400(client):
    response = upload_text(client, "")

    assert response.status_code == 400


def test_run_without_distance_returns_400_and_saves_nothing(client):
    # The 2026-12-05 easy run is the only row with distance "2.05". Blank it out.
    csv_text = FIXTURE.read_text(encoding="utf-8").replace('"2.05"', '"--"')

    response = upload_text(client, csv_text)

    assert response.status_code == 400
    assert "2026-12-05 10:29:06" in response.json()["detail"]
    # The good rows in the same file must not be saved either.
    assert client.get("/runs").json() == []
