from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Patient, Vitals


# Database access for a patient and everything that belongs to them (vitals, medications, timeline events).
# Those only exist as part of a patient, and each action changes the patient's data and adds to their timeline,
# so services add them through the patient (patient.vitals.append(...)) and save() commits it all in one transaction.
# That's why VitalsService, MedicationService etc. all use this repository instead of one repository per table.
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

    def save(self, patient: Patient) -> None:
        self.session.add(patient)
        self.session.commit()
