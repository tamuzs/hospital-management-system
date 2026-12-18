from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Patient, Vitals


class PatientRepository:
    def __init__(self, session: Session):
        self.session = session

    def list_with_last_vitals(self) -> list[tuple[Patient, datetime | None]]:
        last_vitals = (
            select(Vitals.patient_id, func.max(Vitals.recorded_at).label("last_vitals_at"))
            .group_by(Vitals.patient_id)
            .subquery()
        )
        query = (
            select(Patient, last_vitals.c.last_vitals_at)
            .outerjoin(last_vitals, last_vitals.c.patient_id == Patient.id)
            .order_by(Patient.last_name, Patient.first_name)
        )
        return [(patient, last_vitals_at) for patient, last_vitals_at in self.session.execute(query)]
