from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column

from app.core.base import Base


class Vitals(Base):
    __tablename__ = "vitals"

    # eager_defaults: values the DB fills in (id, recorded_at) come back with the INSERT (RETURNING),
    # so no extra SELECT is needed to read them.
    __mapper_args__ = {"eager_defaults": True}

    id: Mapped[int] = mapped_column(primary_key=True)
    patient_id: Mapped[int] = mapped_column(ForeignKey("patients.id", ondelete="CASCADE"))
    heart_rate: Mapped[int]
    bp_systolic: Mapped[int]
    bp_diastolic: Mapped[int]
    temperature: Mapped[float]
    recorded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
