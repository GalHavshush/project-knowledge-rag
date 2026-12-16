# project-knowledge-rag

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

## License

MIT
