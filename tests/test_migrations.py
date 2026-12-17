import asyncio
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import text

from knowledge_rag.db import make_engine

ROOT = Path(__file__).resolve().parent.parent
TABLES = {"repositories", "documents", "chunks", "embedding_cache"}


def _query(url: str, sql: str) -> list[tuple[object, ...]]:
    async def run() -> list[tuple[object, ...]]:
        engine = make_engine(url)
        try:
            async with engine.connect() as conn:
                return [tuple(r) for r in (await conn.execute(text(sql))).all()]
        finally:
            await engine.dispose()

    return asyncio.run(run())


def _tables(url: str) -> set[str]:
    rows = _query(
        url, "SELECT tablename FROM pg_tables WHERE tablename <> 'alembic_version'"
    )
    return {str(r[0]) for r in rows} & TABLES


def test_upgrade_then_downgrade(
    database_url: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("DATABASE_URL", database_url)
    cfg = Config(str(ROOT / "alembic.ini"))

    command.upgrade(cfg, "head")
    assert _tables(database_url) == TABLES
    command.check(cfg)  # models.py and the migration describe the same schema
    assert _query(database_url, "SELECT 1 FROM pg_extension WHERE extname='vector'")

    # tsv is generated from embed_text with the 'simple' text search config.
    # The connection never commits, so this insert is rolled back.
    vec = "[" + ",".join(["0"] * 1024) + "]"
    rows = _query(
        database_url,
        "WITH r AS (INSERT INTO repositories(owner, name) VALUES ('o', 'n')"
        " RETURNING id),"
        " d AS (INSERT INTO documents(repo_id, path, content_hash, index_version,"
        " commit_sha) SELECT id, 'a.py', 'h', 'v', 's' FROM r RETURNING id)"
        " INSERT INTO chunks(document_id, start_line, end_line, text, embed_text,"
        " embedding, embedding_key)"
        f" SELECT id, 1, 2, 't', 'def get_user_by_id()', '{vec}', 'k' FROM d"
        " RETURNING tsv::text",
    )
    # No stemming or stop-word removal ('by' kept); Postgres splits snake_case parts.
    assert rows == [("'by':4 'def':1 'get':2 'id':5 'user':3",)]

    command.downgrade(cfg, "base")
    assert _tables(database_url) == set()
