from sqlalchemy import Enum, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.base import Base
from app.enums.role import Role


class Staff(Base):
    __tablename__ = "staff"

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String, unique=True)
    role: Mapped[Role] = mapped_column(Enum(Role))
