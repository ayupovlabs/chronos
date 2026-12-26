from sqlalchemy import MetaData

from chronos.storage.base import Base


def test_base_has_metadata() -> None:
    assert isinstance(Base.metadata, MetaData)
    assert len(Base.metadata.tables) == 0
