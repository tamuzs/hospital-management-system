from datetime import datetime

from pydantic import Field

from app.schemas.base import CamelModel


class NewMedicationDTO(CamelModel):
    name: str = Field(min_length=1, max_length=100)


class MedicationDTO(NewMedicationDTO):
    id: int
    last_given_at: datetime | None
