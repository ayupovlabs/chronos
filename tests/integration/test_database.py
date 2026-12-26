import pytest
from sqlalchemy import text

from chronos.storage.config import Settings
from chronos.storage.database import build_async_engine


@pytest.mark.asyncio
async def test_database_connection() -> None:
    settings = Settings()
    engine = build_async_engine(settings)

    try:
        async with engine.connect() as connection:
            result = await connection.execute(text("SELECT 1"))
            value = result.scalar_one()

        assert value == 1
    finally:
        await engine.dispose()
