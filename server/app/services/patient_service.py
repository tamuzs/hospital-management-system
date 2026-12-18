import time

from app.enums.ward import Ward
from app.repositories.patient_repository import PatientRepository
from app.schemas.patient import PatientListItem, WardGroup

PATIENT_LIST_DELAY_SECONDS = 3


class PatientService:
    def __init__(self, repository: PatientRepository):
        self.repository = repository

    def list_by_ward(self) -> list[WardGroup]:
        # Deliberate delay required by the assignment (simulates a slow overview query).
        time.sleep(PATIENT_LIST_DELAY_SECONDS)

        groups: dict[Ward, list[PatientListItem]] = {}
        for patient, last_vitals_at in self.repository.list_with_last_vitals():
            item = PatientListItem(
                id=patient.id,
                first_name=patient.first_name,
                last_name=patient.last_name,
                ward=patient.ward,
                diagnosis=patient.diagnosis,
                last_vitals_at=last_vitals_at,
            )
            groups.setdefault(patient.ward, []).append(item)

        return [WardGroup(ward=ward, patients=groups[ward]) for ward in Ward if ward in groups]
