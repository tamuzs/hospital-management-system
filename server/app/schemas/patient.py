from datetime import date, datetime
from typing import Annotated

from pydantic import AfterValidator, Field, computed_field

from app.core.dates import calculate_age
from app.enums.health_plan import HealthPlan
from app.enums.sex import Sex
from app.enums.ward import Ward
from app.schemas.base import CamelModel
from app.schemas.medication import MedicationDTO
from app.schemas.timeline_event import TimelineEventDTO
from app.schemas.vitals import VitalsDTO


class PatientListItemDTO(CamelModel):
    id: int
    national_id: str
    first_name: str
    last_name: str
    ward: Ward
    diagnosis: str | None
    last_vitals_at: datetime | None


def birth_date_not_in_future(value: date) -> date:
    if value > date.today():
        raise ValueError("Birth date can't be in the future")
    return value


NationalId = Annotated[str, Field(pattern=r"^\d{9}$")]
Name = Annotated[str, Field(min_length=1, max_length=50)]
BirthDate = Annotated[date, AfterValidator(birth_date_not_in_future)]
Diagnosis = Annotated[str, Field(min_length=1, max_length=500)]


class NewPatientDTO(CamelModel):
    national_id: NationalId
    first_name: Name
    last_name: Name
    sex: Sex
    birth_date: BirthDate
    health_plan: HealthPlan
    ward: Ward


# Only on add; after that the diagnosis changes only through the doctor's endpoint.
class NewPatientWithDiagnosisDTO(NewPatientDTO):
    diagnosis: Diagnosis | None = None


# PATCH body: only the fields the user changed are sent; the others stay None and aren't touched.
class UpdatePatientDTO(CamelModel):
    national_id: NationalId | None = None
    first_name: Name | None = None
    last_name: Name | None = None
    sex: Sex | None = None
    birth_date: BirthDate | None = None
    health_plan: HealthPlan | None = None
    ward: Ward | None = None


# age isn't a DB column: @computed_field calculates it from birth_date whenever the DTO is built,
# so it can be read like a field (dto.age) and is included in the DTO response.
class ReturnedPatientInfoDTO(NewPatientDTO):
    @computed_field
    @property
    def age(self) -> int:
        return calculate_age(self.birth_date, date.today())


class PatientDetailDTO(ReturnedPatientInfoDTO):
    id: int
    diagnosis: str | None
    medications: list[MedicationDTO]
    latest_vitals: VitalsDTO | None
    timeline: list[TimelineEventDTO]


class UpdateDiagnosisDTO(CamelModel):
    diagnosis: Diagnosis
