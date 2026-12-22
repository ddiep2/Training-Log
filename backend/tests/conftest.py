import os
import tempfile

# pytest loads conftest.py before any test file, so this runs before app.db is imported.
# Point the app at a throwaway SQLite file. Tests never need Docker, and they can never
# touch a real database even if DATABASE_URL is set in your shell.
_test_dir = tempfile.mkdtemp()
os.environ["DATABASE_URL"] = f"sqlite:///{_test_dir}/test.db"
# Same idea for CORS: tests always see the default, whatever is set in your shell.
os.environ["ALLOWED_ORIGINS"] = "http://localhost:5173"
# Uploads are open by default in tests. Tests that need a key set it with monkeypatch.
os.environ.pop("UPLOAD_TOKEN", None)

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.db import Base, engine  # noqa: E402
from app.main import app  # noqa: E402


@pytest.fixture
def client():
    """A test client with empty tables, so every test starts from a clean database."""
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    with TestClient(app) as test_client:
        yield test_client
