from collections.abc import Iterator

import pytest
from testcontainers.community.postgres import PostgresContainer

# Same pinned image as compose.yaml.
PGVECTOR_IMAGE = (
    "pgvector/pgvector:pg16"
    "@sha256:e6d8e5e37ceb25639628e11ca011b90ff6f2b7beb9c2698b2575f3b0038a4c30"
)


@pytest.fixture(scope="session")
def database_url() -> Iterator[str]:
    """Throwaway real Postgres (with pgvector available) for the test session."""
    with PostgresContainer(PGVECTOR_IMAGE, driver="asyncpg") as pg:
        yield pg.get_connection_url()
