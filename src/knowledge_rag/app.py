from fastapi import FastAPI

app = FastAPI(title="knowledge-rag")


@app.get("/healthz")
def healthz() -> dict[str, str]:
    """Liveness: the process is up. Readiness (DB reachable) comes with the database."""
    return {"status": "ok"}
