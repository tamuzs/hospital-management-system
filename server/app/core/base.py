from sqlalchemy.orm import DeclarativeBase


# Parent of every model; collects all tables into Base.metadata (used by Alembic).
class Base(DeclarativeBase):
    pass
