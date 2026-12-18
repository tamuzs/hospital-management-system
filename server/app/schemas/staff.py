from app.enums.role import Role
from app.schemas.base import CamelModel


class StaffTokenDTO(CamelModel):
    id: int
    username: str
    role: Role

