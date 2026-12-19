import logging

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.database import get_session
from app.repositories.staff_repository import StaffRepository
from app.schemas.auth import LoginRequestDTO, LoginResponseDTO
from app.services.auth_service import AuthService

logger = logging.getLogger("auth")
router = APIRouter(prefix="/api/auth", tags=["auth"])


def get_auth_service(session: Session = Depends(get_session)) -> AuthService:
    return AuthService(StaffRepository(session))


@router.post("/login", response_model=LoginResponseDTO)
def login(request: LoginRequestDTO, service: AuthService = Depends(get_auth_service)) -> LoginResponseDTO:
    try:
        response = service.login(request.username)
    except SQLAlchemyError:
        logger.exception(
            "Database error",
            extra={"context": {"event": "database_error", "action": "login", "username": request.username}},
        )
        raise HTTPException(status.HTTP_500_INTERNAL_SERVER_ERROR, "Database error, please try again")
    if response is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Unknown username")
    return response
