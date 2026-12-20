from datetime import datetime

from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base


class Run(Base):
    __tablename__ = "runs"

    id: Mapped[int] = mapped_column(primary_key=True)
    start_time: Mapped[datetime] = mapped_column(unique=True)
    activity_type: Mapped[str]
    title: Mapped[str]
    distance_m: Mapped[float]
    duration_s: Mapped[int]
    avg_hr: Mapped[int | None]
    max_hr: Mapped[int | None]
