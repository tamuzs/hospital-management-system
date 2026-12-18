from app.enums.ward import Ward
from app.schemas.base import CamelModel
from app.schemas.patient import PatientListItemDTO


class WardGroupDTO(CamelModel):
    ward: Ward
    patients: list[PatientListItemDTO]
