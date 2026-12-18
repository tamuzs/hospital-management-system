from collections.abc import Iterator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import settings

# engine = connection to the DB from DATABASE_URL; SessionLocal creates sessions on that engine.
engine = create_engine(settings.database_url)
SessionLocal = sessionmaker(engine)


# FastAPI dependency: one session per request, closed automatically after the response.
def get_session() -> Iterator[Session]:
    with SessionLocal() as session:
        yield session
