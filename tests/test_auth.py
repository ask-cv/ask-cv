import pytest
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

from app.auth import COOKIE, passwords, require_owner
from app.main import app

# Эти данные предназначены только для тестов. Собственный пароль сюда не вписывай.
LOGIN = {"username": "example-owner", "password": "test-only-passphrase"}


# Вычислять хеш дорого. scope="module" позволяет использовать один результат
# во всех тестах этого файла. Здесь достаточно return.
@pytest.fixture(scope="module")
def digest():
    return passwords.hash(LOGIN["password"])


# pytest ищет фикстуру по имени параметра client в функции теста.
# Для каждого теста создаётся новый клиент без cookie.
@pytest.fixture
def client(monkeypatch, tmp_path, digest):
    # tmp_path даёт отдельную папку. monkeypatch временно задаёт настройки
    # и восстановит их после теста. digest приходит из фикстуры выше.
    monkeypatch.setenv("ASKCV_DB_PATH", str(tmp_path / "test.sqlite3"))
    monkeypatch.setenv("ASKCV_OWNER_USERNAME", LOGIN["username"])
    monkeypatch.setenv("ASKCV_OWNER_PASSWORD_HASH", digest)
    # Вход в with запускает lifespan. Отключаем переходы, чтобы увидеть первый 303.
    with TestClient(app, follow_redirects=False) as browser:
        # browser — созданный выше объект TestClient. yield передаёт его pytest.
        # pytest подставляет этот объект в параметр client и запускает тест.
        # Всё это время блок with остаётся открытым. После теста pytest продолжит
        # выполнение здесь и выйдет из with, даже если assert завершился ошибкой.
        yield browser


# Начни с этого теста. Только что созданный клиент действует от лица гостя.
def test_public_and_private_pages(client):
    for path in ["/", "/profile", "/health", "/admin/login"]:
        assert client.get(path).status_code == 200
    # Проверяем по отдельности статус и адрес, куда сервер отправляет гостя.
    response = client.get("/admin")
    assert response.status_code == 303
    assert response.headers["location"] == "/admin/login"
    # Для выхода нужна действующая сессия. Зависимость вернёт гостю 401.
    assert client.post("/admin/logout").status_code == 401


# pytest дважды запускает одну функцию, меняя значение field.
@pytest.mark.parametrize("field", ["username", "password"])
def test_rejected_credentials(client, field):
    # Копируем поля LOGIN и заменяем только одно из них. Оригинал остаётся прежним.
    response = client.post("/admin/login", data={**LOGIN, field: "wrong"})
    assert response.status_code == 401
    assert "Invalid username or password" in response.text
    assert COOKIE not in client.cookies
    assert client.get("/admin").status_code == 303


# Прочитай этот тест как последовательность действий в одном браузере.
def test_sign_in_and_sign_out(client):
    # data=LOGIN имитирует отправку формы. Клиент запомнит cookie из ответа.
    response = client.post("/admin/login", data=LOGIN)
    assert response.status_code == 303
    assert response.headers["location"] == "/admin"
    assert "HttpOnly" in response.headers["set-cookie"]
    # Сохраняем строку отдельно, чтобы после выхода проверить отзыв токена.
    token = client.cookies[COOKIE]
    assert "Owner dashboard" in client.get("/admin").text
    assert client.post("/admin/logout").status_code == 303
    # Проверяем отсутствие конкретного ключа. Коллекция cookies продолжает существовать.
    assert COOKIE not in client.cookies
    assert client.get("/admin").status_code == 303
    # Возвращаем старое значение в тестовый клиент. Сервер уже отозвал его,
    # поэтому следующий GET должен снова перенаправить гостя на вход.
    client.cookies.set(COOKIE, token)
    assert client.get("/admin").status_code == 303


# Пример маршрута существует только в этом тесте. Два приложения используют
# один объект сессии, а у каждого клиента собственная коллекция cookie.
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


# После отказа из-за чужого Origin прежняя сессия должна остаться активной.
def test_foreign_origin_cannot_sign_out(client):
    client.post("/admin/login", data=LOGIN)
    response = client.post("/admin/logout", headers={"Origin": "https://other.test"})
    assert response.status_code == 403
    assert client.get("/admin").status_code == 200


# Повторный вход заменяет токен. Сравни ответ для старого и нового значений.
def test_session_replacement_and_expiry(client):
    client.post("/admin/login", data=LOGIN)
    old = client.cookies[COOKIE]
    client.post("/admin/login", data=LOGIN)
    assert (
        client.get("/admin", headers={"Cookie": f"{COOKIE}={old}"}).status_code == 303
    )
    assert client.get("/admin").status_code == 200
    # Имитируем окончание срока сессии, чтобы тест не ждал восемь часов.
    app.state.owner_session.expires = 0
    assert client.get("/admin").status_code == 303


# При пустом или неверном хеше вход закрыт, но публичная страница работает.
@pytest.mark.parametrize("value", ["", "$argon2id$invalid"])
def test_unconfigured_owner(client, monkeypatch, value):
    monkeypatch.setenv("ASKCV_OWNER_PASSWORD_HASH", value)
    assert client.post("/admin/login", data=LOGIN).status_code == 401
    assert client.get("/").status_code == 200
