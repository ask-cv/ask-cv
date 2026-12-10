from pathlib import Path
from uuid import uuid4

from app.db import create_profile, get_profile, migrate, save_draft
from app.models import DraftEntry, ProfileDraft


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
