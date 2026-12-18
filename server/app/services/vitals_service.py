import logging

from app.enums.timeline_event_type import TimelineEventType
from app.models import TimelineEvent, Vitals
from app.repositories.patient_repository import PatientRepository
from app.schemas.staff import StaffTokenDTO
from app.schemas.vitals import NewVitalsDTO, VitalsDTO

logger = logging.getLogger("vitals")


class VitalsService:
    def __init__(self, repository: PatientRepository):
        self.repository = repository

    def add_vitals(self, patient_id: int, data: NewVitalsDTO, staff: StaffTokenDTO) -> VitalsDTO | None:
        patient = self.repository.get_by_id(patient_id)
        if patient is None:
            return None

        vitals = Vitals(**data.model_dump())
        patient.vitals.append(vitals)
        patient.timeline_events.append(
            TimelineEvent(
                type=TimelineEventType.VITALS,
                description=f"Vitals: HR {data.heart_rate}, BP {data.bp_systolic}/{data.bp_diastolic}, Temp {data.temperature}",
                staff_id=staff.id,
            )
        )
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
        return VitalsDTO.model_validate(vitals)
