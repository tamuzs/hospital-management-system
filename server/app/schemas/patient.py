from datetime import date, datetime

from app.enums.health_plan import HealthPlan
from app.enums.sex import Sex
from app.enums.ward import Ward
from app.schemas.base import CamelModel
from app.schemas.medication import MedicationDTO
from app.schemas.timeline_event import TimelineEventDTO
from app.schemas.vitals import VitalsDTO


class PatientListItemDTO(CamelModel):
    id: int
    first_name: str
    last_name: str
    ward: Ward
    diagnosis: str
    last_vitals_at: datetime | None



class PatientDetailDTO(CamelModel):
    id: int
    national_id: str
    first_name: str
    last_name: str
    sex: Sex
    birth_date: date
    age: int
    health_plan: HealthPlan
    ward: Ward
    diagnosis: str
    medications: list[MedicationDTO]
    latest_vitals: VitalsDTO | None
    timeline: list[TimelineEventDTO]
