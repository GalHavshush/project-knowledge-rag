import pytest
from sqlalchemy import text

from knowledge_rag.db import make_engine, make_session_factory
from knowledge_rag.settings import Settings


async def test_connects_and_runs_query(database_url: str) -> None:
    engine = make_engine(database_url)
    try:
        async with make_session_factory(engine)() as session:
            assert (await session.execute(text("SELECT 1"))).scalar_one() == 1
            version = (await session.execute(text("SHOW server_version"))).scalar_one()
            assert version.startswith("16")
    finally:
        await engine.dispose()


def test_settings_reads_database_url(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DATABASE_URL", "postgresql+asyncpg://u:p@h/d")
    assert Settings().database_url == "postgresql+asyncpg://u:p@h/d"  # type: ignore[call-arg]
