import logging

from app.core.authentication import create_token
from app.repositories.staff_repository import StaffRepository
from app.schemas.auth import LoginResponseDTO
from app.schemas.staff import StaffTokenDTO

logger = logging.getLogger("auth")


class AuthService:
    def __init__(self, repository: StaffRepository):
        self.repository = repository

    def login(self, username: str) -> LoginResponseDTO | None:
        staff = self.repository.get_by_username(username)
        if staff is None:
            logger.warning(
                "Login failed",
                extra={"context": {"event": "login", "status": "failed", "username": username}},
            )
            return None

        logger.info(
            "Login succeeded",
            extra={
                "context": {
                    "event": "login",
                    "status": "success",
                    "username": staff.username,
                    "staff_id": staff.id,
                    "role": staff.role,
                }
            },
        )
        return LoginResponseDTO(token=create_token(staff), staff=StaffTokenDTO.model_validate(staff))
