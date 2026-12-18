from datetime import datetime

from pydantic import Field

from app.schemas.base import CamelModel


class NewVitalsDTO(CamelModel):
    heart_rate: int = Field(ge=20, le=250)
    bp_systolic: int = Field(ge=50, le=250)
    bp_diastolic: int = Field(ge=30, le=150)
    temperature: float = Field(ge=30, le=45)


class VitalsDTO(NewVitalsDTO):
    recorded_at: datetime
