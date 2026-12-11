import pytest
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

from app.auth import COOKIE, passwords, require_owner
from app.main import app

LOGIN = {"username": "example-owner", "password": "test-only-passphrase"}


@pytest.fixture(scope="module")
def digest():
    return passwords.hash(LOGIN["password"])


@pytest.fixture
def client(monkeypatch, tmp_path, digest):
    monkeypatch.setenv("ASKCV_DB_PATH", str(tmp_path / "test.sqlite3"))
    monkeypatch.setenv("ASKCV_OWNER_USERNAME", LOGIN["username"])
    monkeypatch.setenv("ASKCV_OWNER_PASSWORD_HASH", digest)
    with TestClient(app, follow_redirects=False) as browser:
        yield browser


def test_public_and_private_pages(client):
    for path in ["/", "/profile", "/health", "/admin/login"]:
        assert client.get(path).status_code == 200
    response = client.get("/admin")
    assert response.status_code == 303
    assert response.headers["location"] == "/admin/login"
    assert client.post("/admin/logout").status_code == 401


@pytest.mark.parametrize("field", ["username", "password"])
def test_rejected_credentials(client, field):
    response = client.post("/admin/login", data={**LOGIN, field: "wrong"})
    assert response.status_code == 401
    assert "Invalid username or password" in response.text
    assert COOKIE not in client.cookies
    assert client.get("/admin").status_code == 303


def test_sign_in_and_sign_out(client):
    response = client.post("/admin/login", data=LOGIN)
    assert response.status_code == 303
    assert response.headers["location"] == "/admin"
    assert "HttpOnly" in response.headers["set-cookie"]
    token = client.cookies[COOKIE]
    assert "Owner dashboard" in client.get("/admin").text
    assert client.post("/admin/logout").status_code == 303
    assert COOKIE not in client.cookies
    assert client.get("/admin").status_code == 303
    client.cookies.set(COOKIE, token)
    assert client.get("/admin").status_code == 303


def test_api_write_uses_same_session(client):
    # Exercise the dependency without adding a fake endpoint to the real app.
    api = FastAPI()
    api.state.owner_session = app.state.owner_session

    @api.post("/api/admin/example", dependencies=[Depends(require_owner)])
    async def save():
        return {"saved": True}

    with TestClient(api) as caller:
        path = "/api/admin/example"
        assert caller.post(path).status_code == 401
        client.post("/admin/login", data=LOGIN)
        caller.cookies.set(COOKIE, client.cookies[COOKIE])
        assert caller.post(path).json() == {"saved": True}
        client.post("/admin/logout")
        assert caller.post(path).status_code == 401


def test_foreign_origin_cannot_sign_out(client):
    client.post("/admin/login", data=LOGIN)
    response = client.post("/admin/logout", headers={"Origin": "https://other.test"})
    assert response.status_code == 403
    assert client.get("/admin").status_code == 200


def test_session_replacement_and_expiry(client):
    client.post("/admin/login", data=LOGIN)
    old = client.cookies[COOKIE]
    client.post("/admin/login", data=LOGIN)
    assert (
        client.get("/admin", headers={"Cookie": f"{COOKIE}={old}"}).status_code == 303
    )
    assert client.get("/admin").status_code == 200
    app.state.owner_session.expires = 0
    assert client.get("/admin").status_code == 303


@pytest.mark.parametrize("value", ["", "$argon2id$invalid"])
def test_unconfigured_owner(client, monkeypatch, value):
    monkeypatch.setenv("ASKCV_OWNER_PASSWORD_HASH", value)
    assert client.post("/admin/login", data=LOGIN).status_code == 401
    assert client.get("/").status_code == 200
