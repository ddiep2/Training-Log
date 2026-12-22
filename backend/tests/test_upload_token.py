from pathlib import Path

import pytest

FIXTURE = Path(__file__).parent / "fixtures" / "sample_activities.csv"
TOKEN = "correct-horse-battery-staple"


def upload_fixture(client, headers=None):
    with FIXTURE.open("rb") as f:
        return client.post(
            "/runs/upload",
            files={"file": ("sample_activities.csv", f, "text/csv")},
            headers=headers,
        )


@pytest.fixture
def token_required(monkeypatch):
    """Turn on upload protection for one test. monkeypatch undoes it afterwards."""
    monkeypatch.setenv("UPLOAD_TOKEN", TOKEN)


def test_upload_without_token_is_rejected(client, token_required):
    response = upload_fixture(client)

    assert response.status_code == 401
    assert response.json() == {"detail": "Missing or wrong upload key."}


def test_upload_with_wrong_token_is_rejected(client, token_required):
    response = upload_fixture(client, headers={"X-Upload-Token": "wrong-key"})

    assert response.status_code == 401
    # Nothing may be saved when the key is wrong.
    assert client.get("/runs").json() == []


def test_upload_with_right_token_succeeds(client, token_required):
    response = upload_fixture(client, headers={"X-Upload-Token": TOKEN})

    assert response.status_code == 200
    assert response.json() == {"added": 4, "skipped": 0}


def test_upload_works_without_token_when_none_is_configured(client):
    # UPLOAD_TOKEN is unset here, like in local development.
    response = upload_fixture(client)

    assert response.status_code == 200


def test_browser_preflight_allows_the_upload_key_header(client):
    # Before sending a custom header to another origin, the browser asks with an OPTIONS request.
    response = client.options(
        "/runs/upload",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "x-upload-token",
        },
    )

    assert response.status_code == 200
    assert "x-upload-token" in response.headers["access-control-allow-headers"].lower()
