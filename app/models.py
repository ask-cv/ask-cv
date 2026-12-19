from uuid import UUID

from pydantic import BaseModel, ConfigDict, field_validator


# Pydantic проверяет поля по подсказкам типов. Так выглядит публичный пример.
class Profile(BaseModel):
    name: str
    summary: str
    skills: list[str]
    projects: list[str]


# У каждой записи есть постоянный идентификатор, даже если текст изменится.
class DraftEntry(BaseModel):
    id: UUID
    text: str


# Черновик содержит отдельные записи для проектов и опыта работы.
class ProfileDraft(BaseModel):
    model_config = ConfigDict(revalidate_instances="always")

    name: str
    summary: str
    skills: list[str]
    projects: list[DraftEntry]
    experience: list[DraftEntry]
    education: list[str]

    # Проверяем каждый список отдельно. В seen запоминаем уже встреченные ID.
    @field_validator("projects", "experience")
    @classmethod
    def validate_entry_ids(cls, entries: list[DraftEntry]) -> list[DraftEntry]:
        seen: set[UUID] = set()

        for entry in entries:
            if entry.id in seen:
                raise ValueError(f"Duplicate entry ID: {entry.id}")
            seen.add(entry.id)

        return entries


# slug — короткая часть адреса профиля. id используется внутри приложения.
class StoredProfile(BaseModel):
    id: UUID
    slug: str
    draft: ProfileDraft
