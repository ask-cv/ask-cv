import sqlite3
from contextlib import closing
from pathlib import Path
from uuid import UUID, uuid4

from app.models import ProfileDraft, StoredProfile


# При старте приложения создаём структуру базы SQLite, если её ещё нет.
def migrate(database_path: Path) -> None:
    database_path.parent.mkdir(parents=True, exist_ok=True)

    # Контекст connection управляет транзакцией, а closing закрывает соединение.
    with closing(sqlite3.connect(database_path)) as connection, connection:
        connection.execute("BEGIN IMMEDIATE")
        version = connection.execute("PRAGMA user_version").fetchone()[0]

        if version == 1:
            return

        if version != 0:
            raise RuntimeError(f"Unsupported database schema version: {version}")

        connection.execute(
            """
            CREATE TABLE profiles (
                id TEXT PRIMARY KEY NOT NULL,
                slug TEXT NOT NULL UNIQUE,
                draft_json TEXT NOT NULL
            )
            """
        )
        connection.execute("PRAGMA user_version = 1")


class DuplicateSlugError(ValueError):
    """Raised when a profile already uses the requested slug."""


# Создаём профиль с уникальным адресом. Ошибку дубликата можно обработать отдельно.
def create_profile(
    database_path: Path, slug: str, draft: ProfileDraft
) -> StoredProfile:
    draft = ProfileDraft.model_validate(draft)
    profile = StoredProfile(id=uuid4(), slug=slug, draft=draft)

    try:
        with closing(sqlite3.connect(database_path)) as connection, connection:
            connection.execute(
                "INSERT INTO profiles (id, slug, draft_json) VALUES (?, ?, ?)",
                (str(profile.id), profile.slug, profile.draft.model_dump_json()),
            )
    except sqlite3.IntegrityError as error:
        if error.sqlite_errorcode == sqlite3.SQLITE_CONSTRAINT_UNIQUE:
            raise DuplicateSlugError(f"Profile slug already exists: {slug}") from error
        raise

    return profile


# Поиск по адресу может ничего не найти. Тогда результатом будет None.
def get_profile(database_path: Path, slug: str) -> StoredProfile | None:
    with closing(sqlite3.connect(database_path)) as connection:
        row = connection.execute(
            "SELECT id, slug, draft_json FROM profiles WHERE slug = ?",
            (slug,),
        ).fetchone()

    if row is None:
        return None

    profile_id, saved_slug, draft_json = row
    return StoredProfile(
        id=UUID(profile_id),
        slug=saved_slug,
        draft=ProfileDraft.model_validate_json(draft_json),
    )


class ProfileNotFoundError(LookupError):
    """Raised when no profile has the requested ID."""


# Записываем черновик конкретного профиля по его идентификатору.
def save_draft(database_path: Path, profile_id: UUID, draft: ProfileDraft) -> None:
    draft = ProfileDraft.model_validate(draft)
    with closing(sqlite3.connect(database_path)) as connection, connection:
        result = connection.execute(
            "UPDATE profiles SET draft_json = ? WHERE id = ?",
            (draft.model_dump_json(), str(profile_id)),
        )

        if result.rowcount == 0:
            raise ProfileNotFoundError(f"Profile ID not found: {profile_id}")
