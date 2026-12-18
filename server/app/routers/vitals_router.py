from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.authentication import require_role
from app.core.database import get_session
from app.enums.role import Role
from app.repositories.patient_repository import PatientRepository
from app.schemas.staff import StaffTokenDTO
from app.schemas.vitals import NewVitalsDTO, VitalsDTO
from app.services.vitals_service import VitalsService

router = APIRouter(prefix="/api/patients/{patient_id}/vitals", tags=["vitals"])


def get_vitals_service(session: Session = Depends(get_session)) -> VitalsService:
    return VitalsService(PatientRepository(session))


@router.post("", response_model=VitalsDTO, status_code=status.HTTP_201_CREATED)
def add_vitals(
    patient_id: int,
    data: NewVitalsDTO,
    staff: StaffTokenDTO = Depends(require_role(Role.DOCTOR, Role.NURSE)),
    service: VitalsService = Depends(get_vitals_service),
) -> VitalsDTO:
    vitals = service.add_vitals(patient_id, data, staff)
    if vitals is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Patient not found")
    return vitals
