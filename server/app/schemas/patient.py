from datetime import datetime

from app.enums.ward import Ward
from app.schemas.base import CamelModel


class PatientListItem(CamelModel):
    id: int
    first_name: str
    last_name: str
    ward: Ward
    diagnosis: str
    last_vitals_at: datetime | None


class WardGroup(CamelModel):
    ward: Ward
    patients: list[PatientListItem]
