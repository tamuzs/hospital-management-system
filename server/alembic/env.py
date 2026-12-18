import app.models  # noqa: F401  (registers every table on Base.metadata so Alembic sees them)
from alembic import context
from app.core.base import Base
from app.core.database import engine

with engine.connect() as connection:
    context.configure(connection=connection, target_metadata=Base.metadata)
    with context.begin_transaction():
        context.run_migrations()
