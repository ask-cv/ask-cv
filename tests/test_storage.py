from pathlib import Path
from uuid import uuid4

import pytest
from pydantic import ValidationError

from app.db import create_profile, get_profile, migrate, save_draft
from app.models import DraftEntry, ProfileDraft


# Временная база позволяет проверить независимость двух профилей.
def test_store_and_edit_two_profiles(tmp_path: Path) -> None:
    database_path = tmp_path / "askcv.sqlite3"
    migrate(database_path)

    first_draft = ProfileDraft(
        name="Alesia Example",
        summary="Junior Python developer.",
        skills=["Python", "Git"],
        projects=[DraftEntry(id=uuid4(), text="Built a CV page.")],
        experience=[DraftEntry(id=uuid4(), text="Wrote API tests.")],
        education=["Python course"],
    )
    second_draft = ProfileDraft(
        name="Sam Example",
        summary="Web developer.",
        skills=["HTML", "CSS"],
        projects=[DraftEntry(id=uuid4(), text="Built a portfolio.")],
        experience=[DraftEntry(id=uuid4(), text="Maintained a website.")],
        education=["Web development course"],
    )

    first = create_profile(database_path, "alesia-check", first_draft)
    second = create_profile(database_path, "sam-check", second_draft)
    assert first.id != second.id

    migrate(database_path)
    assert get_profile(database_path, "alesia-check") == first
    assert get_profile(database_path, "sam-check") == second

    original_project = first_draft.projects[0]
    edited_project = original_project.model_copy(
        update={"text": "Built and tested a CV page."}
    )
    edited_draft = first_draft.model_copy(update={"projects": [edited_project]})
    save_draft(database_path, first.id, edited_draft)

    loaded = get_profile(database_path, "alesia-check")
    assert loaded == first.model_copy(update={"draft": edited_draft})
    assert get_profile(database_path, "sam-check") == second


# Один и тот же сценарий проверяет проекты и опыт работы.
@pytest.mark.parametrize("field_name", ["projects", "experience"])
def test_reject_duplicate_entry_ids(tmp_path: Path, field_name: str) -> None:
    database_path = tmp_path / "askcv.sqlite3"
    migrate(database_path)

    entry = DraftEntry(id=uuid4(), text="Original entry.")
    draft = ProfileDraft(
        name="Alesia Example",
        summary="Junior Python developer.",
        skills=["Python"],
        projects=[entry] if field_name == "projects" else [],
        experience=[entry] if field_name == "experience" else [],
        education=[],
    )
    original = create_profile(database_path, "alesia-check", draft)

    duplicate = DraftEntry(id=entry.id, text="Different entry with the same ID.")
    duplicate_entries = [entry, duplicate]

    # Здесь ожидаем ошибку валидации. Если её не будет, pytest отметит тест как упавший.
    with pytest.raises(ValidationError, match="Duplicate entry ID"):
        ProfileDraft.model_validate(
            {**draft.model_dump(), field_name: duplicate_entries}
        )

    invalid_draft = draft.model_copy(update={field_name: duplicate_entries})

    with pytest.raises(ValidationError, match="Duplicate entry ID"):
        create_profile(database_path, "duplicate-check", invalid_draft)

    assert get_profile(database_path, "duplicate-check") is None

    with pytest.raises(ValidationError, match="Duplicate entry ID"):
        save_draft(database_path, original.id, invalid_draft)

    assert get_profile(database_path, "alesia-check") == original
