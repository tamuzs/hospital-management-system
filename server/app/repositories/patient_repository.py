from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Patient, Vitals


class PatientRepository:
    def __init__(self, session: Session):
        self.session = session

    def list_with_last_vitals(self) -> list[tuple[Patient, datetime | None]]:
        # Correlated subquery: for each patient row, the newest recorded_at of that patient's vitals.
        last_vitals_at = (
            select(func.max(Vitals.recorded_at))
            .where(Vitals.patient_id == Patient.id)
            .scalar_subquery()
        )
        query = select(Patient, last_vitals_at).order_by(Patient.last_name, Patient.first_name)
        return [(patient, last_vitals_at) for patient, last_vitals_at in self.session.execute(query)]

    def get_by_id(self, patient_id: int) -> Patient | None:
        return self.session.get(Patient, patient_id)
