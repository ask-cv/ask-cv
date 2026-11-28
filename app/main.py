from fastapi import FastAPI

app = FastAPI(title="AskCV")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
