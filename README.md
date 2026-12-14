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

Requires [uv](https://docs.astral.sh/uv/) and Docker.

```bash
make install   # dependencies + pre-commit hooks
make check     # lint, type-check, tests
make up        # local Postgres (pgvector)
make run       # API on http://localhost:8000
```

## License

MIT
