import logging
from datetime import UTC, datetime

from app.core.errors import MedicationNotFoundError, PatientNotFoundError
from app.enums.timeline_event_type import TimelineEventType
from app.models import Medication, TimelineEvent
from app.repositories.patient_repository import PatientRepository
from app.schemas.medication import MedicationDTO, NewMedicationDTO
from app.schemas.patient_action_result import PatientActionResultDTO
from app.schemas.staff import StaffTokenDTO
from app.schemas.timeline_event import TimelineEventDTO

logger = logging.getLogger("medications")


class MedicationService:
    def __init__(self, repository: PatientRepository):
        self.repository = repository

    def prescribe_medication(
        self, patient_id: int, data: NewMedicationDTO, staff: StaffTokenDTO
    ) -> PatientActionResultDTO[MedicationDTO]:
        patient = self.repository.get_by_id(patient_id)
        if patient is None:
            # Service: business rule, no HTTP.
            raise PatientNotFoundError(patient_id)

        # One transaction: save() writes both rows together, so both are saved or neither is.
        medication = Medication(patient_id=patient_id, name=data.name)
        timeline_event = TimelineEvent(
            patient_id=patient_id,
            type=TimelineEventType.MED_PRESCRIBED,
            description=f"Prescribed {data.name}",
            staff_id=staff.id,
        )
        self.repository.save(medication, timeline_event)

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
        return PatientActionResultDTO(
            item=MedicationDTO.model_validate(medication),
            timeline_event=TimelineEventDTO.parse_to_dto(timeline_event, staff.username),
        )

    def mark_medication_given(
        self, patient_id: int, medication_id: int, staff: StaffTokenDTO
    ) -> PatientActionResultDTO[MedicationDTO]:
        patient = self.repository.get_by_id(patient_id)
        if patient is None:
            raise PatientNotFoundError(patient_id)

        # Check if this patient has this medication before marking
        medication = self.repository.get_patient_medication(patient_id, medication_id)
        if medication is None:
            raise MedicationNotFoundError(medication_id)

        medication.last_given_at = datetime.now(UTC)
        timeline_event = TimelineEvent(
            patient_id=patient_id,
            type=TimelineEventType.MED_GIVEN,
            description=f"Gave {medication.name}",
            staff_id=staff.id,
        )
        self.repository.save(medication, timeline_event)

        logger.info(
            "Medication given",
            extra={
                "context": {
                    "event": "med_given",
                    "patient_id": patient_id,
                    "medication_id": medication_id,
                    "medication": medication.name,
                    "staff_id": staff.id,
                    "username": staff.username,
                    "role": staff.role,
                }
            },
        )
        return PatientActionResultDTO(
            item=MedicationDTO.model_validate(medication),
            timeline_event=TimelineEventDTO.parse_to_dto(timeline_event, staff.username),
        )
