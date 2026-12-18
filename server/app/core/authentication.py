import logging
from datetime import UTC, datetime, timedelta

import jwt
from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.core.config import settings
from app.enums.role import Role
from app.models import Staff
from app.schemas.staff import StaffTokenDTO

TOKEN_ALGORITHM = "HS256"
TOKEN_EXPIRE_HOURS = 8

logger = logging.getLogger("auth")
bearer_scheme = HTTPBearer(auto_error=False)


# Creates a JWT signed with AUTH_SECRET_KEY; changing its content breaks the signature.
def create_token(staff: Staff) -> str:
    payload = {
        "sub": str(staff.id),
        "username": staff.username,
        "role": staff.role.value,
        "exp": datetime.now(UTC) + timedelta(hours=TOKEN_EXPIRE_HOURS),
    }
    return jwt.encode(payload, settings.auth_secret_key, algorithm=TOKEN_ALGORITHM)


# Dependency: reads "Authorization: Bearer <token>", verifies it, returns who is logged in (401 if not).
def get_current_staff(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
) -> StaffTokenDTO:
    if credentials is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Not logged in")
    try:
        payload = jwt.decode(
            credentials.credentials, settings.auth_secret_key, algorithms=[TOKEN_ALGORITHM]
        )
    except jwt.InvalidTokenError:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid or expired token")
    return StaffTokenDTO(id=int(payload["sub"]), username=payload["username"], role=payload["role"])


# Factory: require_role(Role.DOCTOR) runs once and returns check_role, which FastAPI runs on every request.
# Wrong role -> 403 + "permission_denied" log.
def require_role(*allowed_roles: Role):
    def check_role(
        request: Request, staff: StaffTokenDTO = Depends(get_current_staff)
    ) -> StaffTokenDTO:
        if staff.role not in allowed_roles:
            logger.warning(
                "Permission denied",
                extra={
                    "context": {
                        "event": "permission_denied",
                        "staff_id": staff.id,
                        "username": staff.username,
                        "role": staff.role,
                        "method": request.method,
                        "path": request.url.path,
                    }
                },
            )
            raise HTTPException(status.HTTP_403_FORBIDDEN, "Your role is not allowed to do this")
        return staff

    return check_role
