from collections.abc import Iterator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import settings

# engine = connection to the DB from DATABASE_URL; SessionLocal creates sessions on that engine.
engine = create_engine(settings.database_url)
# expire_on_commit=False: makes objects keep their values after commit, so building the response
# doesn't read the rows we just saved back from the DB.
SessionLocal = sessionmaker(engine, expire_on_commit=False)


# FastAPI dependency: one session per request, closed automatically after the response.
def get_session() -> Iterator[Session]:
    with SessionLocal() as session:
        yield session
