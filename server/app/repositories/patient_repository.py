from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.base import Base
from app.models import Medication, Patient, Vitals


# Database access for a patient and everything that belongs to them (vitals, medications, timeline events).
# Those only exist as part of a patient, and each action changes the patient's data and adds to their timeline,
# so services save the new rows together with save(...) in one transaction.
# That's why VitalsService, MedicationService etc. all use this repository instead of one repository per table.
class PatientRepository:
    def __init__(self, session: Session):
        self.session = session

    def list_with_last_vitals(self) -> list[tuple[Patient, datetime | None]]:
        # Correlated subquery: for each patient row, the newest recorded_at of that patient's vitals.
        last_vitals_at = (
            select(func.max(Vitals.recorded_at)).where(Vitals.patient_id == Patient.id).scalar_subquery()
        )
        # lower(): case-insensitive, otherwise every lowercase name would come after all capitalized ones.
        query = select(Patient, last_vitals_at).order_by(
            func.lower(Patient.last_name), func.lower(Patient.first_name)
        )
        return [(patient, last_vitals_at) for patient, last_vitals_at in self.session.execute(query)]

    # Loads only the patient's own columns. Relationships are lazy: the first access to e.g. patient.medications
    # runs another query that loads ALL of them, so actions use their own more efficient functions.
    def get_by_id(self, patient_id: int) -> Patient | None:
        return self.session.get(Patient, patient_id)

    def get_by_national_id(self, national_id: str) -> Patient | None:
        return self.session.scalar(select(Patient).where(Patient.national_id == national_id))

    def get_patient_medication(self, patient_id: int, medication_id: int) -> Medication | None:
        query = select(Medication).where(Medication.id == medication_id, Medication.patient_id == patient_id)
        return self.session.scalar(query)

    # Saves new or changed rows in one transaction: all of them are saved, or none.
    # add_all INSERTs new objects and UPDATEs existing objects with changed properties.
    # New rows are linked by patient_id (not patient.vitals.append), so the patient's
    # existing vitals/timeline aren't loaded just to add one row.
    def save(self, *rows: Base) -> None:
        self.session.add_all(rows)
        self.session.commit()

    # The DB deletes the patient's vitals, medications and timeline itself (ON DELETE CASCADE + passive_deletes),
    # so they aren't loaded first.
    def delete(self, patient: Patient) -> None:
        self.session.delete(patient)
        self.session.commit()
