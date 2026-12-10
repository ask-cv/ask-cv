from uuid import UUID

from pydantic import BaseModel


class Profile(BaseModel):
    name: str
    summary: str
    skills: list[str]
    projects: list[str]


class DraftEntry(BaseModel):
    id: UUID
    text: str


class ProfileDraft(BaseModel):
    name: str
    summary: str
    skills: list[str]
    projects: list[DraftEntry]
    experience: list[DraftEntry]
    education: list[str]


class StoredProfile(BaseModel):
    id: UUID
    slug: str
    draft: ProfileDraft
