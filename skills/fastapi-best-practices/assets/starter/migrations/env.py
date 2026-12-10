from alembic import context
from sqlmodel import SQLModel

import app.models  # noqa: F401  (registers table models)
from app.database import engine


def run_migrations() -> None:
    with engine.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=SQLModel.metadata,
            render_as_batch=True,  # SQLite cannot alter constraints in place
        )
        with context.begin_transaction():
            context.run_migrations()


run_migrations()
