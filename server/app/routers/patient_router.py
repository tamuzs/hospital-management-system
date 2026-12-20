import logging

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.authentication import get_current_staff, require_role
from app.core.database import get_session
from app.core.errors import (
    DuplicateNationalIdError,
    NothingToUpdateError,
    PatientNotFoundError,
)
from app.enums.role import Role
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
from app.schemas.ward_group import WardGroupDTO
from app.services.patient_service import PatientService

logger = logging.getLogger("patients")

# dependencies=[...] on the router: every patient route requires a logged-in staff member.
router = APIRouter(prefix="/api/patients", tags=["patients"], dependencies=[Depends(get_current_staff)])


# Builds the service for each request: session -> repository -> service (dependency injection).
def get_patient_service(session: Session = Depends(get_session)) -> PatientService:
    return PatientService(PatientRepository(session))


@router.get("", response_model=list[WardGroupDTO])
def list_patients(service: PatientService = Depends(get_patient_service)) -> list[WardGroupDTO]:
    try:
        return service.list_by_ward()
    except SQLAlchemyError:
        logger.exception(
            "Database error", extra={"context": {"event": "database_error", "action": "list_patients"}}
        )
        raise HTTPException(status.HTTP_500_INTERNAL_SERVER_ERROR, "Database error, please try again")


@router.get("/{patient_id}", response_model=PatientDetailDTO)
def get_patient(patient_id: int, service: PatientService = Depends(get_patient_service)) -> PatientDetailDTO:
    try:
        return service.get_detail(patient_id)
    # Router: translates business errors into HTTP.
    except PatientNotFoundError:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Patient not found")
    except SQLAlchemyError:
        logger.exception(
            "Database error",
            extra={"context": {"event": "database_error", "action": "get_patient", "patient_id": patient_id}},
        )
        raise HTTPException(status.HTTP_500_INTERNAL_SERVER_ERROR, "Database error, please try again")


@router.patch("/{patient_id}/diagnosis", response_model=PatientActionResultDTO[UpdateDiagnosisDTO])
def change_diagnosis(
    patient_id: int,
    data: UpdateDiagnosisDTO,
    staff: StaffTokenDTO = Depends(require_role(Role.DOCTOR)),
    service: PatientService = Depends(get_patient_service),
) -> PatientActionResultDTO[UpdateDiagnosisDTO]:
    try:
        return service.change_diagnosis(patient_id, data, staff)
    except PatientNotFoundError:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Patient not found")
    except SQLAlchemyError:
        logger.exception(
            "Database error",
            extra={
                "context": {"event": "database_error", "action": "change_diagnosis", "patient_id": patient_id}
            },
        )
        raise HTTPException(status.HTTP_500_INTERNAL_SERVER_ERROR, "Database error, please try again")


@router.post("", response_model=PatientListItemDTO, status_code=status.HTTP_201_CREATED)
def create_patient(
    data: NewPatientWithDiagnosisDTO,
    staff: StaffTokenDTO = Depends(require_role(Role.SECRETARY)),
    service: PatientService = Depends(get_patient_service),
) -> PatientListItemDTO:
    try:
        return service.create_patient(data, staff)
    except DuplicateNationalIdError:
        raise HTTPException(status.HTTP_409_CONFLICT, "A patient with this national ID already exists")
    except SQLAlchemyError:
        logger.exception(
            "Database error", extra={"context": {"event": "database_error", "action": "create_patient"}}
        )
        raise HTTPException(status.HTTP_500_INTERNAL_SERVER_ERROR, "Database error, please try again")


# Only the changed fields are sent, so two people editing different fields at once
# don't overwrite each other's changes (the same field at once: the last save wins).
@router.patch("/{patient_id}", response_model=PatientActionResultDTO[ReturnedPatientInfoDTO])
def update_patient(
    patient_id: int,
    data: UpdatePatientDTO,
    staff: StaffTokenDTO = Depends(require_role(Role.SECRETARY)),
    service: PatientService = Depends(get_patient_service),
) -> PatientActionResultDTO[ReturnedPatientInfoDTO]:
    try:
        return service.update_patient(patient_id, data, staff)
    except PatientNotFoundError:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Patient not found")
    except NothingToUpdateError:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Nothing to update")
    except DuplicateNationalIdError:
        raise HTTPException(status.HTTP_409_CONFLICT, "A patient with this national ID already exists")
    except SQLAlchemyError:
        logger.exception(
            "Database error",
            extra={
                "context": {"event": "database_error", "action": "update_patient", "patient_id": patient_id}
            },
        )
        raise HTTPException(status.HTTP_500_INTERNAL_SERVER_ERROR, "Database error, please try again")


@router.delete("/{patient_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_patient(
    patient_id: int,
    staff: StaffTokenDTO = Depends(require_role(Role.SECRETARY)),
    service: PatientService = Depends(get_patient_service),
) -> None:
    try:
        service.delete_patient(patient_id, staff)
    except PatientNotFoundError:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Patient not found")
    except SQLAlchemyError:
        logger.exception(
            "Database error",
            extra={
                "context": {"event": "database_error", "action": "delete_patient", "patient_id": patient_id}
            },
        )
        raise HTTPException(status.HTTP_500_INTERNAL_SERVER_ERROR, "Database error, please try again")
