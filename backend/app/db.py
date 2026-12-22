import os

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

# Docker Compose sets DATABASE_URL to the Postgres container.
# Without it (running locally or in tests) we fall back to a SQLite file,
# so importing this module never crashes.
def normalize_database_url(url: str) -> str:
    """Some hosts hand out "postgres://..." URLs, but SQLAlchemy only accepts "postgresql://"."""
    if url.startswith("postgres://"):
        return "postgresql://" + url.removeprefix("postgres://")
    return url


# Query options such as Neon's "?sslmode=require" stay in the URL and are passed
# through to the psycopg driver unchanged.
DATABASE_URL = normalize_database_url(os.getenv("DATABASE_URL", "sqlite:///./traininglog.db"))

if DATABASE_URL.startswith("sqlite"):
    # SQLite by default only lets the thread that opened a connection use it.
    # FastAPI runs requests on several threads, so we turn that check off.
    engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
else:
    # pool_pre_ping checks a saved connection still works before using it. Neon's free tier
    # suspends the database when idle, which closes saved connections behind our back.
    engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine)


class Base(DeclarativeBase):
    pass


def get_db():
    """FastAPI dependency: one database session per request, always closed afterwards."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
