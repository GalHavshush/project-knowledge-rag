# project-knowledge-rag

[![CI](https://github.com/GalHavshush/project-knowledge-rag/actions/workflows/ci.yml/badge.svg)](https://github.com/GalHavshush/project-knowledge-rag/actions/workflows/ci.yml)

Ask questions about a GitHub repository's code and docs. Get grounded answers with line-level citations, or an honest "I don't know".

Work in progress. Planned:

- Structure-aware ingestion of a pinned public Python repository (markdown by heading, Python by function/class)
- Hybrid retrieval (pgvector + Postgres full-text search), reciprocal rank fusion and reranking
- Answers with citations pinned to commit permalinks; uncited claims removed
- Evaluation harness with dev and held-out question sets; every retrieval change is measured
- Incremental, idempotent repository sync on a Postgres-backed job queue
- Deployed on Cloud Run + Neon Postgres via GitHub Actions

## Development

Requires [uv](https://docs.astral.sh/uv/).

```bash
uv run pytest                                   # run the tests
uv run ruff check .                             # lint (add --fix to auto-fix)
uv run ruff format .                            # format (add --check to only report)
uv run mypy                                     # type-check (strict)
uv run uvicorn knowledge_rag.app:app --reload   # API on http://localhost:8000
```

Enable the git hooks (Ruff + gitleaks secret scan) once per clone:

```bash
uv run pre-commit install
```

## Docker

```bash
docker build -t knowledge-rag .
docker run --rm -p 8080:8080 knowledge-rag   # http://localhost:8080/healthz
```

The image listens on `$PORT` (default 8080) and runs as a non-root user.

## Local database

Postgres 16 with [pgvector](https://github.com/pgvector/pgvector), via Docker Compose.

```bash
cp .env.example .env                 # once; placeholders only, .env is gitignored
docker compose up -d --wait db       # start (listens on 127.0.0.1:$POSTGRES_PORT, default 5432)
docker compose exec db psql -U postgres -d knowledge_rag   # open a SQL shell
docker compose down                  # stop; add -v to also wipe the data
```

Set `POSTGRES_PORT` in `.env` if 5432 is already used by a local Postgres.

Apply the schema with `uv run alembic upgrade head` (undo with `uv run alembic downgrade base`).

The app reads `DATABASE_URL` from the environment or `.env` (see `.env.example`). Tests start their own throwaway Postgres container via testcontainers, so Docker must be running for `uv run pytest`.

## License

MIT
