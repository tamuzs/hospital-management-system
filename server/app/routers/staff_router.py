from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_session
from app.repositories.staff_repository import StaffRepository
from app.schemas.staff import StaffTokenDTO
from app.services.staff_service import StaffService

router = APIRouter(prefix="/api/staff", tags=["staff"])


def get_staff_service(session: Session = Depends(get_session)) -> StaffService:
    return StaffService(StaffRepository(session))


@router.get("", response_model=list[StaffTokenDTO])
def list_staff(service: StaffService = Depends(get_staff_service)) -> list[StaffTokenDTO]:
    return service.list_staff()
