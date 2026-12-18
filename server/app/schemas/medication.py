from datetime import datetime

from app.schemas.base import CamelModel


class MedicationDTO(CamelModel):
    id: int
    name: str
    last_given_at: datetime | None
