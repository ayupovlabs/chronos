import asyncio
from logging.config import fileConfig

from alembic import context
from sqlalchemy.engine import Connection
from sqlalchemy.pool import NullPool

from chronos.storage.base import Base
from chronos.storage.config import Settings
from chronos.storage.database import build_async_engine, build_database_url

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Подключим metadata позже, когда создадим SQLAlchemy Base.
target_metadata = Base.metadata


def run_migrations_offline() -> None:
    settings = Settings()
    database_url = build_database_url(settings)

    context.configure(
        url=database_url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection: Connection) -> None:
    context.configure(
        connection=connection,
        target_metadata=target_metadata,
    )

    with context.begin_transaction():
        context.run_migrations()


async def run_async_migrations() -> None:
    settings = Settings()
    engine = build_async_engine(settings)

    try:
        async with engine.connect() as connection:
            await connection.run_sync(do_run_migrations)
    finally:
        await engine.dispose()


def run_migrations_online() -> None:
    asyncio.run(run_async_migrations())


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
