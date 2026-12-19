from datetime import date

from sqlalchemy import Enum, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.base import Base
from app.enums.health_plan import HealthPlan
from app.enums.sex import Sex
from app.enums.ward import Ward
from app.models.medication import Medication
from app.models.timeline_event import TimelineEvent
from app.models.vitals import Vitals


class Patient(Base):
    __tablename__ = "patients"

    id: Mapped[int] = mapped_column(primary_key=True)
    national_id: Mapped[str] = mapped_column(String(9), unique=True)
    first_name: Mapped[str] = mapped_column(String)
    last_name: Mapped[str] = mapped_column(String)
    sex: Mapped[Sex] = mapped_column(Enum(Sex))
    birth_date: Mapped[date]
    health_plan: Mapped[HealthPlan] = mapped_column(Enum(HealthPlan))
    ward: Mapped[Ward] = mapped_column(Enum(Ward))
    diagnosis: Mapped[str | None] = mapped_column(String)

    # order_by: newest prescription first (ids only grow, so a higher id = added later);
    # without it the DB returns rows in no fixed order.
    medications: Mapped[list[Medication]] = relationship(
        cascade="all, delete-orphan", passive_deletes=True, order_by="Medication.id.desc()"
    )
    vitals: Mapped[list[Vitals]] = relationship(cascade="all, delete-orphan", passive_deletes=True)
    timeline_events: Mapped[list[TimelineEvent]] = relationship(
        cascade="all, delete-orphan", passive_deletes=True
    )
