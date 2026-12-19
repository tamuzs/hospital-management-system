import logging

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.authentication import require_role
from app.core.database import get_session
from app.core.errors import MedicationNotFoundError, PatientNotFoundError
from app.enums.role import Role
from app.repositories.patient_repository import PatientRepository
from app.schemas.medication import MedicationDTO, NewMedicationDTO
from app.schemas.patient_action_result import PatientActionResultDTO
from app.schemas.staff import StaffTokenDTO
from app.services.medication_service import MedicationService

logger = logging.getLogger("medications")
router = APIRouter(prefix="/api/patients/{patient_id}/medications", tags=["medications"])


def get_medication_service(session: Session = Depends(get_session)) -> MedicationService:
    return MedicationService(PatientRepository(session))


@router.post("", response_model=PatientActionResultDTO[MedicationDTO], status_code=status.HTTP_201_CREATED)
def prescribe_medication(
    patient_id: int,
    data: NewMedicationDTO,
    staff: StaffTokenDTO = Depends(require_role(Role.DOCTOR)),
    service: MedicationService = Depends(get_medication_service),
) -> PatientActionResultDTO[MedicationDTO]:
    try:
        return service.prescribe_medication(patient_id, data, staff)
    # Router: translates business errors into HTTP.
    except PatientNotFoundError:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Patient not found")
    except SQLAlchemyError:
        logger.exception(
            "Database error",
            extra={
                "context": {
                    "event": "database_error",
                    "action": "prescribe_medication",
                    "patient_id": patient_id,
                    "staff_id": staff.id,
                }
            },
        )
        raise HTTPException(status.HTTP_500_INTERNAL_SERVER_ERROR, "Database error, please try again")


@router.post("/{medication_id}/given", response_model=PatientActionResultDTO[MedicationDTO])
def mark_medication_given(
    patient_id: int,
    medication_id: int,
    staff: StaffTokenDTO = Depends(require_role(Role.DOCTOR, Role.NURSE)),
    service: MedicationService = Depends(get_medication_service),
) -> PatientActionResultDTO[MedicationDTO]:
    try:
        return service.mark_medication_given(patient_id, medication_id, staff)
    except PatientNotFoundError:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Patient not found")
    except MedicationNotFoundError:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Medication not found")
    except SQLAlchemyError:
        logger.exception(
            "Database error",
            extra={
                "context": {
                    "event": "database_error",
                    "action": "mark_medication_given",
                    "patient_id": patient_id,
                    "medication_id": medication_id,
                    "staff_id": staff.id,
                }
            },
        )
        raise HTTPException(status.HTTP_500_INTERNAL_SERVER_ERROR, "Database error, please try again")
