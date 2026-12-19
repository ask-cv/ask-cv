import pytest
from fastapi.testclient import TestClient

from app import main
from app.models import Profile


# Полная страница, HTML-фрагмент и API должны показывать один профиль.
def test_page_and_htmx_fragment_use_the_same_profile_as_the_api(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    profile = Profile(
        name="Sample & Candidate",
        summary="An example profile.",
        skills=["Python", "Git"],
        projects=["<Example>"],
    )
    monkeypatch.setattr(main, "SAMPLE_PROFILE", profile)

    with TestClient(main.app) as client:
        page = client.get("/")
        fragment = client.get("/", headers={"HX-Request": "true"})
        api = client.get("/profile")

    assert api.json() == profile.model_dump()
    for response in (page, fragment):
        assert response.status_code == 200
        assert response.headers["content-type"].startswith("text/html")
        assert response.headers["vary"] == "HX-Request"
        assert "<h1>Sample &amp; Candidate</h1>" in response.text
        assert "<p>An example profile.</p>" in response.text
        assert "<li>Python</li>" in response.text
        assert "<li>Git</li>" in response.text
        assert "<li>&lt;Example&gt;</li>" in response.text

    assert "<!doctype html>" in page.text
    assert 'hx-target="#profile"' in page.text
    assert fragment.text.startswith('<article id="profile">')
    assert fragment.text.strip().endswith("</article>")
