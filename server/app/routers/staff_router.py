import logging

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.database import get_session
from app.repositories.staff_repository import StaffRepository
from app.schemas.staff import StaffTokenDTO
from app.services.staff_service import StaffService

logger = logging.getLogger("staff")
router = APIRouter(prefix="/api/staff", tags=["staff"])


def get_staff_service(session: Session = Depends(get_session)) -> StaffService:
    return StaffService(StaffRepository(session))


@router.get("", response_model=list[StaffTokenDTO])
def list_staff(service: StaffService = Depends(get_staff_service)) -> list[StaffTokenDTO]:
    try:
        return service.list_staff()
    except SQLAlchemyError:
        logger.exception(
            "Database error", extra={"context": {"event": "database_error", "action": "list_staff"}}
        )
        raise HTTPException(status.HTTP_500_INTERNAL_SERVER_ERROR, "Database error, please try again")
