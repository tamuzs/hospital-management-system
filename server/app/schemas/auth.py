from app.schemas.base import CamelModel
from app.schemas.staff import StaffTokenDTO


class LoginRequest(CamelModel):
    username: str


class LoginResponse(CamelModel):
    token: str
    staff: StaffTokenDTO
