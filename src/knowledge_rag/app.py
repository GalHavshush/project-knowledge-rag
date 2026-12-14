from fastapi import FastAPI

app = FastAPI(title="knowledge-rag")


@app.get("/healthz")
def healthz() -> dict[str, str]:
    return {"status": "ok"}
