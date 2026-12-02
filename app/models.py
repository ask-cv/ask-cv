from pydantic import BaseModel


class Profile(BaseModel):
    name: str
    summary: str
    skills: list[str]
    projects: list[str]
