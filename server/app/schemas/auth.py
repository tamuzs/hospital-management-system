from app.schemas.base import CamelModel
from app.schemas.staff import StaffTokenDTO


class LoginRequestDTO(CamelModel):
    username: str


class LoginResponseDTO(CamelModel):
    token: str
    staff: StaffTokenDTO
