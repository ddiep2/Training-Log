import os

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

# Docker Compose sets DATABASE_URL to the Postgres container.
# Without it (running locally or in tests) we fall back to a SQLite file,
# so importing this module never crashes.
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./traininglog.db")

# SQLite by default only lets the thread that opened a connection use it.
# FastAPI runs requests on several threads, so we turn that check off.
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(DATABASE_URL, connect_args=connect_args)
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
