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

        # One transaction: append() only adds to the session (nothing written yet),
        # save() commits everything together, so both rows are saved or neither is.
        medication = Medication(name=data.name)
        patient.medications.append(medication)
        timeline_event = TimelineEvent(
            type=TimelineEventType.MED_PRESCRIBED,
            description=f"Prescribed {data.name}",
            staff_id=staff.id,
        )
        patient.timeline_events.append(timeline_event)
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
        return PatientActionResultDTO(
            item=MedicationDTO.model_validate(medication),
            timeline_event=TimelineEventDTO.parse_to_dto(timeline_event),
        )

    def mark_medication_given(
        self, patient_id: int, medication_id: int, staff: StaffTokenDTO
    ) -> PatientActionResultDTO[MedicationDTO]:
        patient = self.repository.get_by_id(patient_id)
        if patient is None:
            raise PatientNotFoundError(patient_id)
        # Searched only among this patient's medications, so a medication of another patient
        # can't be marked through this patient's URL (it gives "Medication not found").
        medication = None
        for patient_medication in patient.medications:
            if patient_medication.id == medication_id:
                medication = patient_medication
        if medication is None:
            raise MedicationNotFoundError(medication_id)

        medication.last_given_at = datetime.now(UTC)
        timeline_event = TimelineEvent(
            type=TimelineEventType.MED_GIVEN,
            description=f"Gave {medication.name}",
            staff_id=staff.id,
        )
        patient.timeline_events.append(timeline_event)
        self.repository.save(patient)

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
            timeline_event=TimelineEventDTO.parse_to_dto(timeline_event),
        )
