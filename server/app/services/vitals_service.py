import logging

from app.core.errors import PatientNotFoundError
from app.enums.timeline_event_type import TimelineEventType
from app.models import TimelineEvent, Vitals
from app.repositories.patient_repository import PatientRepository
from app.schemas.patient_action_result import PatientActionResultDTO
from app.schemas.staff import StaffTokenDTO
from app.schemas.timeline_event import TimelineEventDTO
from app.schemas.vitals import NewVitalsDTO, VitalsDTO

logger = logging.getLogger("vitals")


class VitalsService:
    def __init__(self, repository: PatientRepository):
        self.repository = repository

    def add_vitals(
        self, patient_id: int, data: NewVitalsDTO, staff: StaffTokenDTO
    ) -> PatientActionResultDTO[VitalsDTO]:
        patient = self.repository.get_by_id(patient_id)
        if patient is None:
            # Service: business rule, no HTTP.
            raise PatientNotFoundError(patient_id)

        # One transaction: append() only adds to the session (nothing written yet),
        # save() commits everything together, so both rows are saved or neither is.
        vitals = Vitals(**data.model_dump())
        patient.vitals.append(vitals)
        timeline_event = TimelineEvent(
            type=TimelineEventType.VITALS,
            description=f"Vitals: HR {data.heart_rate}, BP {data.bp_systolic}/{data.bp_diastolic}, Temp {data.temperature}",
            staff_id=staff.id,
        )
        patient.timeline_events.append(timeline_event)
        self.repository.save(patient)

        logger.info(
            "Vitals inserted",
            extra={
                "context": {
                    "event": "vitals_inserted",
                    "patient_id": patient_id,
                    "staff_id": staff.id,
                    "username": staff.username,
                    "role": staff.role,
                    **data.model_dump(),
                }
            },
        )
        return PatientActionResultDTO(
            item=VitalsDTO.model_validate(vitals),
            timeline_event=TimelineEventDTO.parse_to_dto(timeline_event),
        )
