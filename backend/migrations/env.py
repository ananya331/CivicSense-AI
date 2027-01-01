from alembic import context

from backend.database import configured_engine
from backend.models import Base

engine = configured_engine()
with engine.connect() as connection:
    context.configure(connection=connection, target_metadata=Base.metadata)
    with context.begin_transaction():
        context.run_migrations()
engine.dispose()
