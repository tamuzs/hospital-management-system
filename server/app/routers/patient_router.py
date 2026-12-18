from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_session
from app.core.authentication import get_current_staff
from app.repositories.patient_repository import PatientRepository
from app.schemas.patient import PatientDetailDTO
from app.schemas.ward_group import WardGroupDTO
from app.services.patient_service import PatientService

# dependencies=[...] on the router: every patient route requires a logged-in staff member.
router = APIRouter(
    prefix="/api/patients", tags=["patients"], dependencies=[Depends(get_current_staff)]
)


# Builds the service for each request: session -> repository -> service (dependency injection).
def get_patient_service(session: Session = Depends(get_session)) -> PatientService:
    return PatientService(PatientRepository(session))


@router.get("", response_model=list[WardGroupDTO])
def list_patients(service: PatientService = Depends(get_patient_service)) -> list[WardGroupDTO]:
    return service.list_by_ward()


@router.get("/{patient_id}", response_model=PatientDetailDTO)
def get_patient(patient_id: int, service: PatientService = Depends(get_patient_service)) -> PatientDetailDTO:
    patient = service.get_detail(patient_id)
    if patient is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Patient not found")
    return patient
