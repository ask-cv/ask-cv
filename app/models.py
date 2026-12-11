from uuid import UUID

from pydantic import BaseModel, ConfigDict, field_validator


class Profile(BaseModel):
    name: str
    summary: str
    skills: list[str]
    projects: list[str]


class DraftEntry(BaseModel):
    id: UUID
    text: str


class ProfileDraft(BaseModel):
    model_config = ConfigDict(revalidate_instances="always")

    name: str
    summary: str
    skills: list[str]
    projects: list[DraftEntry]
    experience: list[DraftEntry]
    education: list[str]

    @field_validator("projects", "experience")
    @classmethod
    def validate_entry_ids(cls, entries: list[DraftEntry]) -> list[DraftEntry]:
        seen: set[UUID] = set()

        for entry in entries:
            if entry.id in seen:
                raise ValueError(f"Duplicate entry ID: {entry.id}")
            seen.add(entry.id)

        return entries


class StoredProfile(BaseModel):
    id: UUID
    slug: str
    draft: ProfileDraft
