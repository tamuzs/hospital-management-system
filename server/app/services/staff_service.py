from app.repositories.staff_repository import StaffRepository
from app.schemas.staff import StaffTokenDTO


class StaffService:
    def __init__(self, repository: StaffRepository):
        self.repository = repository

    def list_staff(self) -> list[StaffTokenDTO]:
        # model_validate converts a SQLAlchemy object into a Pydantic DTO (reads its attributes).
        return [StaffTokenDTO.model_validate(staff) for staff in self.repository.list_all_staff()]
