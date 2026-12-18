from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Staff


class StaffRepository:
    def __init__(self, session: Session):
        self.session = session

    def list_all_staff(self) -> list[Staff]:
        return list(self.session.scalars(select(Staff).order_by(Staff.username)))

    def get_by_username(self, username: str) -> Staff | None:
        return self.session.scalar(select(Staff).where(Staff.username == username))
