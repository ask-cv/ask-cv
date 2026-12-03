from fastapi import FastAPI

from app.models import Profile
from app.sample_profile import SAMPLE_PROFILE

app = FastAPI(title="AskCV")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/profile")
def get_profile() -> Profile:
    return SAMPLE_PROFILE
