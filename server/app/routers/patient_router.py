from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_session
from app.repositories.patient_repository import PatientRepository
from app.schemas.patient import WardGroup
from app.services.patient_service import PatientService

router = APIRouter(prefix="/api/patients", tags=["patients"])


def get_patient_service(session: Session = Depends(get_session)) -> PatientService:
    return PatientService(PatientRepository(session))


@router.get("", response_model=list[WardGroup])
def list_patients(service: PatientService = Depends(get_patient_service)) -> list[WardGroup]:
    return service.list_by_ward()
