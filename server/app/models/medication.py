from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.base import Base


class Medication(Base):
    __tablename__ = "medications"

    id: Mapped[int] = mapped_column(primary_key=True)
    # Added index: without it, get medications of patient_id 4 reads every medication of every patient
    # with it, Postgres jumps to this patient_id medication rows
    patient_id: Mapped[int] = mapped_column(ForeignKey("patients.id", ondelete="CASCADE"), index=True)
    name: Mapped[str] = mapped_column(String)
    last_given_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
