import logging
import time

from app.core.errors import (
    DuplicateNationalIdError,
    NothingToUpdateError,
    PatientNotFoundError,
)
from app.enums.timeline_event_type import TimelineEventType
from app.enums.ward import WARD_LABELS, Ward
from app.models import Patient, TimelineEvent
from app.repositories.patient_repository import PatientRepository
from app.schemas.patient import (
    NewPatientWithDiagnosisDTO,
    PatientDetailDTO,
    PatientListItemDTO,
    ReturnedPatientInfoDTO,
    UpdateDiagnosisDTO,
    UpdatePatientDTO,
)
from app.schemas.patient_action_result import PatientActionResultDTO
from app.schemas.staff import StaffTokenDTO
from app.schemas.timeline_event import TimelineEventDTO
from app.schemas.ward_group import WardGroupDTO

PATIENT_LIST_DELAY_SECONDS = 3

logger = logging.getLogger("patients")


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
                national_id=patient.national_id,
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

    def create_patient(self, data: NewPatientWithDiagnosisDTO, staff: StaffTokenDTO) -> PatientListItemDTO:
        if self.repository.get_by_national_id(data.national_id) is not None:
            raise DuplicateNationalIdError(data.national_id)

        # Take DTO data and parse to sqlAlchemy to put in DB
        patient = Patient(**data.model_dump())
        description = f"Admitted to {WARD_LABELS[data.ward]}"
        # adds what diagnosis the patient was admitted with
        if data.diagnosis:
            description += f": {data.diagnosis}"
        patient.timeline_events.append(
            TimelineEvent(
                type=TimelineEventType.ADMITTED,
                description=description,
                staff_id=staff.id,
            )
        )
        self.repository.save(patient)

        logger.info(
            "Patient created",
            extra={
                "context": {
                    "event": "patient_created",
                    "patient_id": patient.id,
                    "staff_id": staff.id,
                    "username": staff.username,
                    "role": staff.role,
                }
            },
        )
        return PatientListItemDTO(
            id=patient.id,
            national_id=patient.national_id,
            first_name=patient.first_name,
            last_name=patient.last_name,
            ward=patient.ward,
            diagnosis=patient.diagnosis,
            last_vitals_at=None,
        )

    def update_patient(
        self, patient_id: int, data: UpdatePatientDTO, staff: StaffTokenDTO
    ) -> PatientActionResultDTO[ReturnedPatientInfoDTO]:
        patient = self.repository.get_by_id(patient_id)
        if patient is None:
            raise PatientNotFoundError(patient_id)
        if (
            data.national_id
            and data.national_id != patient.national_id
            and self.repository.get_by_national_id(data.national_id)
        ):
            raise DuplicateNationalIdError(data.national_id)

        # Only fields whose value changed are added (they become UPDATEs).
        changed_fields = []
        # exclude_none: only the fields that were sent; the rest of the patient stays as it is in the DB.
        for field, value in data.model_dump(exclude_none=True).items():
            # Checks the current values vs new, if diffrent changes in dict, and later saves patient with the new value
            if getattr(patient, field) != value:
                setattr(patient, field, value)
                changed_fields.append(field)
        if not changed_fields:
            raise NothingToUpdateError(patient_id)

        fields_changed = [
            f"ward → {WARD_LABELS[patient.ward]}" if field == "ward" else field.replace("_", " ")
            for field in changed_fields
        ]
        timeline_event = TimelineEvent(
            patient_id=patient_id,
            type=TimelineEventType.INFO_UPDATED,
            description=f"Info updated: {', '.join(fields_changed)}",
            staff_id=staff.id,
        )
        self.repository.save(patient, timeline_event)

        logger.info(
            "Patient updated",
            extra={
                "context": {
                    "event": "patient_updated",
                    "patient_id": patient_id,
                    "fields": changed_fields,
                    "staff_id": staff.id,
                    "username": staff.username,
                    "role": staff.role,
                }
            },
        )
        return PatientActionResultDTO(
            # Returns the full patient as it is now in the DB, with our changes
            item=ReturnedPatientInfoDTO.model_validate(patient),
            timeline_event=TimelineEventDTO.parse_to_dto(timeline_event, staff.username),
        )

    def delete_patient(self, patient_id: int, staff: StaffTokenDTO) -> None:
        patient = self.repository.get_by_id(patient_id)
        if patient is None:
            raise PatientNotFoundError(patient_id)

        self.repository.delete(patient)
        logger.info(
            "Patient deleted",
            extra={
                "context": {
                    "event": "patient_deleted",
                    "patient_id": patient_id,
                    "staff_id": staff.id,
                    "username": staff.username,
                    "role": staff.role,
                }
            },
        )
