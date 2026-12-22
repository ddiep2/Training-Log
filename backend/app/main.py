import os
import secrets
from contextlib import asynccontextmanager
from datetime import date, datetime

from fastapi import Depends, FastAPI, Header, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import Base, engine, get_db
from app.models import Run
from app.parser import CSVFormatError, parse_activities
from app.stats import weekly_stats


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Runs once when the server starts: create any tables that don't exist yet.
    Base.metadata.create_all(engine)
    yield


app = FastAPI(title="Training Log", lifespan=lifespan)

# Browsers block a web page from calling an API on a different address unless the API
# says that page is allowed. ALLOWED_ORIGINS lists the allowed page addresses, comma separated.
allowed_origins = [
    origin.strip()
    for origin in os.getenv("ALLOWED_ORIGINS", "http://localhost:5173").split(",")
    if origin.strip()
]
# allow_headers: the upload key is sent in a custom header. Browsers ask permission for custom
# headers first (a "preflight" request), and the upload is blocked unless the header is listed.
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_methods=["GET", "POST"],
    allow_headers=["X-Upload-Token"],
)


def require_upload_token(x_upload_token: str | None = Header(default=None)):
    """FastAPI dependency: reject the request unless it carries the right upload key.

    FastAPI fills x_upload_token from the X-Upload-Token header (underscores become dashes).
    If UPLOAD_TOKEN isn't set (local development and tests), every upload is allowed.
    """
    expected = os.getenv("UPLOAD_TOKEN")
    if not expected:
        return
    # compare_digest takes the same time whether the first or the last character is wrong,
    # so nobody can guess the key one character at a time by timing the responses.
    if x_upload_token is None or not secrets.compare_digest(
        x_upload_token.encode(), expected.encode()
    ):
        raise HTTPException(status_code=401, detail="Missing or wrong upload key.")


class RunOut(BaseModel):
    """The shape of one run in API responses."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    start_time: datetime
    activity_type: str
    title: str
    distance_m: float
    duration_s: int
    avg_hr: int | None
    max_hr: int | None


class WeekOut(BaseModel):
    """The shape of one week in the weekly stats response."""

    week_start: date
    runs: int
    miles: float
    avg_pace_s_per_mile: int | None


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/runs/upload", dependencies=[Depends(require_upload_token)])
def upload_runs(file: UploadFile, db: Session = Depends(get_db)):
    # "utf-8-sig" also removes the invisible byte-order mark some exports start with.
    text = file.file.read().decode("utf-8-sig")
    try:
        parsed = parse_activities(text)
    except CSVFormatError as error:
        # Parsing happens before anything is saved, so a bad file adds nothing.
        raise HTTPException(status_code=400, detail=str(error))

    existing = set(db.scalars(select(Run.start_time)))
    added = 0
    skipped = 0
    for run in parsed:
        if run["start_time"] in existing:
            skipped += 1
            continue
        db.add(Run(**run))
        existing.add(run["start_time"])  # also catches a run repeated within the same file
        added += 1

    db.commit()
    return {"added": added, "skipped": skipped}


@app.get("/runs", response_model=list[RunOut])
def list_runs(db: Session = Depends(get_db)):
    return db.scalars(select(Run).order_by(Run.start_time.desc())).all()


@app.get("/stats/weekly", response_model=list[WeekOut])
def get_weekly_stats(db: Session = Depends(get_db)):
    rows = db.execute(select(Run.start_time, Run.distance_m, Run.duration_s)).mappings()
    return weekly_stats([dict(row) for row in rows])
