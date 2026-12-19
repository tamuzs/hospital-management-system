import logging

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.authentication import require_role
from app.core.database import get_session
from app.core.errors import PatientNotFoundError
from app.enums.role import Role
from app.repositories.patient_repository import PatientRepository
from app.schemas.patient_action_result import PatientActionResultDTO
from app.schemas.staff import StaffTokenDTO
from app.schemas.vitals import NewVitalsDTO, VitalsDTO
from app.services.vitals_service import VitalsService

logger = logging.getLogger("vitals")
router = APIRouter(prefix="/api/patients/{patient_id}/vitals", tags=["vitals"])


def get_vitals_service(session: Session = Depends(get_session)) -> VitalsService:
    return VitalsService(PatientRepository(session))


@router.post("", response_model=PatientActionResultDTO[VitalsDTO], status_code=status.HTTP_201_CREATED)
def add_vitals(
    patient_id: int,
    data: NewVitalsDTO,
    staff: StaffTokenDTO = Depends(require_role(Role.DOCTOR, Role.NURSE)),
    service: VitalsService = Depends(get_vitals_service),
) -> PatientActionResultDTO[VitalsDTO]:
    try:
        return service.add_vitals(patient_id, data, staff)
    # Router: translates business errors into HTTP.
    except PatientNotFoundError:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Patient not found")
    except SQLAlchemyError:
        logger.exception(
            "Database error",
            extra={
                "context": {
                    "event": "database_error",
                    "action": "add_vitals",
                    "patient_id": patient_id,
                    "staff_id": staff.id,
                }
            },
        )
        raise HTTPException(status.HTTP_500_INTERNAL_SERVER_ERROR, "Database error, please try again")
