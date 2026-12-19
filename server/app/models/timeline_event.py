from datetime import datetime

from sqlalchemy import DateTime, Enum, ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.base import Base
from app.enums.timeline_event_type import TimelineEventType
from app.models.staff import Staff


class TimelineEvent(Base):
    __tablename__ = "timeline_events"

    # eager_defaults: values the DB fills in (id, created_at) come back with the INSERT (RETURNING),
    # so no extra SELECT is needed to read them.
    __mapper_args__ = {"eager_defaults": True}

    id: Mapped[int] = mapped_column(primary_key=True)
    patient_id: Mapped[int] = mapped_column(ForeignKey("patients.id", ondelete="CASCADE"), index=True)
    type: Mapped[TimelineEventType] = mapped_column(Enum(TimelineEventType))
    description: Mapped[str] = mapped_column(String)
    staff_id: Mapped[int] = mapped_column(ForeignKey("staff.id"))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    staff: Mapped[Staff] = relationship()
