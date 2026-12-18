
# the bridge between Alembic (the library that creates the migration),
# database (connects to Postgres and runs the migration there)
# and models (gives Alembic the description of how the tables should look)
import os

from alembic import context
from sqlalchemy import create_engine

import app.models  # noqa: F401
from app.core.base import Base

engine = create_engine(os.environ["DATABASE_URL"])

with engine.connect() as connection:
    context.configure(connection=connection, target_metadata=Base.metadata)
    with context.begin_transaction():
        context.run_migrations()
