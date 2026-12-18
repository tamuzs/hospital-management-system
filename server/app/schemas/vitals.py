from datetime import datetime

from app.schemas.base import CamelModel


class VitalsDTO(CamelModel):
    heart_rate: int
    bp_systolic: int
    bp_diastolic: int
    temperature: float
    recorded_at: datetime
