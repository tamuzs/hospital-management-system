# Importing all models registers their tables on Base.metadata (Alembic needs every table).
from app.models.medication import Medication
from app.models.patient import Patient
from app.models.staff import Staff
from app.models.timeline_event import TimelineEvent
from app.models.vitals import Vitals

__all__ = ["Medication", "Patient", "Staff", "TimelineEvent", "Vitals"]
