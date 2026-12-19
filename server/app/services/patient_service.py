import logging
import time
from datetime import date

from app.core.errors import PatientNotFoundError
from app.enums.timeline_event_type import TimelineEventType
from app.enums.ward import Ward
from app.models.timeline_event import TimelineEvent
from app.repositories.patient_repository import PatientRepository
from app.schemas.patient import PatientDetailDTO, PatientListItemDTO, UpdateDiagnosisDTO
from app.schemas.patient_action_result import PatientActionResultDTO
from app.schemas.staff import StaffTokenDTO
from app.schemas.timeline_event import TimelineEventDTO
from app.schemas.ward_group import WardGroupDTO

PATIENT_LIST_DELAY_SECONDS = 3

logger = logging.getLogger("patients")


def calculate_age(birth_date: date, today: date) -> int:
    had_birthday_this_year = (today.month, today.day) >= (birth_date.month, birth_date.day)
    return today.year - birth_date.year - (0 if had_birthday_this_year else 1)


class PatientService:
    def __init__(self, repository: PatientRepository):
        self.repository = repository

    def list_by_ward(self) -> list[WardGroupDTO]:
        # Deliberate delay required by the assignment (simulates a slow overview query).
        time.sleep(PATIENT_LIST_DELAY_SECONDS)

        groups: dict[Ward, list[PatientListItemDTO]] = {}
        for patient, last_vitals_at in self.repository.list_with_last_vitals():
            item = PatientListItemDTO(
                id=patient.id,
                first_name=patient.first_name,
                last_name=patient.last_name,
                ward=patient.ward,
                diagnosis=patient.diagnosis,
                last_vitals_at=last_vitals_at,
            )
            groups.setdefault(patient.ward, []).append(item)

        return [WardGroupDTO(ward=ward, patients=groups.get(ward, [])) for ward in Ward]

    def get_detail(self, patient_id: int) -> PatientDetailDTO:
        patient = self.repository.get_by_id(patient_id)
        if patient is None:
            # Service: business rule, no HTTP.
            raise PatientNotFoundError(patient_id)

        latest_vitals = max(patient.vitals, key=lambda vitals: vitals.recorded_at, default=None)
        timeline = sorted(patient.timeline_events, key=lambda event: event.created_at, reverse=True)

        return PatientDetailDTO(
            id=patient.id,
            national_id=patient.national_id,
            first_name=patient.first_name,
            last_name=patient.last_name,
            sex=patient.sex,
            birth_date=patient.birth_date,
            age=calculate_age(patient.birth_date, date.today()),
            health_plan=patient.health_plan,
            ward=patient.ward,
            diagnosis=patient.diagnosis,
            medications=patient.medications,
            latest_vitals=latest_vitals,
            timeline=[TimelineEventDTO.parse_to_dto(event, event.staff.username) for event in timeline],
        )

    def change_diagnosis(
        self, patient_id: int, data: UpdateDiagnosisDTO, staff: StaffTokenDTO
    ) -> PatientActionResultDTO[UpdateDiagnosisDTO]:
        patient = self.repository.get_by_id(patient_id)
        if patient is None:
            raise PatientNotFoundError(patient_id)

        patient.diagnosis = data.diagnosis
        timeline_event = TimelineEvent(
            patient_id=patient_id,
            type=TimelineEventType.DIAGNOSIS_CHANGED,
            description=f"Diagnosis changed to {data.diagnosis}",
            staff_id=staff.id,
        )
        self.repository.save(patient, timeline_event)

        logger.info(
            "Diagnosis changed",
            extra={
                "context": {
                    "event": "diagnosis_changed",
                    "patient_id": patient_id,
                    "staff_id": staff.id,
                    "username": staff.username,
                    "role": staff.role,
                }
            },
        )
        return PatientActionResultDTO(
            item=UpdateDiagnosisDTO(diagnosis=patient.diagnosis),
            timeline_event=TimelineEventDTO.parse_to_dto(timeline_event, staff.username),
        )
