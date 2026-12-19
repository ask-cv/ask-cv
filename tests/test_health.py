from fastapi.testclient import TestClient

from app.main import app


# Проверяем ответ сервиса на запрос, который использует Docker.
def test_health_returns_ok() -> None:
    with TestClient(app) as client:
        response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
