# Build stage: resolve dependencies from the lockfile into a virtualenv.
FROM python:3.13-slim AS build
COPY --from=ghcr.io/astral-sh/uv:0.12 /uv /bin/uv
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=0
WORKDIR /app
# Dependencies first so this layer is cached until the lockfile changes.
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev --no-install-project
COPY src ./src
RUN uv sync --locked --no-dev --no-editable

# Runtime stage: only the virtualenv, run as a non-root user.
FROM python:3.13-slim
RUN useradd --create-home --uid 10001 app
COPY --from=build --chown=app /app/.venv /app/.venv
ENV PATH="/app/.venv/bin:$PATH" PYTHONUNBUFFERED=1
USER app
EXPOSE 8080
# Cloud Run sets PORT; default to 8080 elsewhere.
CMD ["sh", "-c", "exec uvicorn knowledge_rag.app:app --host 0.0.0.0 --port ${PORT:-8080}"]
