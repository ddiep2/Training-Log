from sqlalchemy import create_engine

from app.db import normalize_database_url

NEON_URL = (
    "postgresql://user:secret@ep-example-123.us-east-2.aws.neon.tech/neondb"
    "?sslmode=require&channel_binding=require"
)


def test_neon_url_passes_ssl_settings_to_psycopg():
    # create_engine doesn't connect, so no database is needed for this test.
    engine = create_engine(normalize_database_url(NEON_URL))
    _, connect_kwargs = engine.dialect.create_connect_args(engine.url)

    assert engine.dialect.driver == "psycopg"
    assert connect_kwargs["sslmode"] == "require"
    assert connect_kwargs["channel_binding"] == "require"
    assert connect_kwargs["host"] == "ep-example-123.us-east-2.aws.neon.tech"


def test_postgres_scheme_is_renamed():
    assert normalize_database_url("postgres://u:p@host/db") == "postgresql://u:p@host/db"


def test_other_urls_are_unchanged():
    assert normalize_database_url(NEON_URL) == NEON_URL
    assert normalize_database_url("sqlite:///./x.db") == "sqlite:///./x.db"
