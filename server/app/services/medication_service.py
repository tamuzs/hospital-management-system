import logging

from app.core.errors import PatientNotFoundError
from app.enums.timeline_event_type import TimelineEventType
from app.models import Medication, TimelineEvent
from app.repositories.patient_repository import PatientRepository
from app.schemas.medication import MedicationDTO, NewMedicationDTO
from app.schemas.staff import StaffTokenDTO

logger = logging.getLogger("medications")


class MedicationService:
    def __init__(self, repository: PatientRepository):
        self.repository = repository

    def prescribe_medication(
        self, patient_id: int, data: NewMedicationDTO, staff: StaffTokenDTO
    ) -> MedicationDTO:
        patient = self.repository.get_by_id(patient_id)
        if patient is None:
            # Service: business rule, no HTTP.
            raise PatientNotFoundError(patient_id)

        # One transaction: append() only adds to the session (nothing written yet),
        # save() commits everything together, so both rows are saved or neither is.
        medication = Medication(name=data.name)
        patient.medications.append(medication)
        patient.timeline_events.append(
            TimelineEvent(
                type=TimelineEventType.MED_PRESCRIBED,
                description=f"Prescribed {data.name}",
                staff_id=staff.id,
            )
        )
        self.repository.save(patient)

        logger.info(
            "Medication prescribed",
            extra={
                "context": {
                    "event": "med_prescribed",
                    "patient_id": patient_id,
                    "medication_id": medication.id,
                    "medication": data.name,
                    "staff_id": staff.id,
                    "username": staff.username,
                    "role": staff.role,
                }
            },
        )
        return MedicationDTO.model_validate(medication)
