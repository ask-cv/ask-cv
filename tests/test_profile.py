from fastapi.testclient import TestClient

from app.main import app


# GET /profile возвращает JSON. Метод json() превращает его в данные Python.
def test_profile_returns_sample_profile() -> None:
    with TestClient(app) as client:
        response = client.get("/profile")

    assert response.status_code == 200
    assert response.json() == {
        "name": "Alesia Example",
        "summary": "Junior Python developer.",
        "skills": ["Python", "Git"],
        "projects": ["CV profile"],
    }
