# AskCV • вход владельца

Это учебная копия коммита `c610414` по [задаче №17](https://github.com/ask-cv/ask-cv/issues/17).
Распакуй архив. В VS Code выбери «Файл → Открыть папку» и открой папку, где лежит этот файл.
Через Ctrl+P можно найти файл по имени, а через Ctrl+F — нужную функцию.

## Первый опыт с yield

Открой [тесты входа](tests/test_auth.py). Найди `def client(` и `def test_sign_in_and_sign_out(client)`.
У слова client две роли. Сначала это имя фикстуры, затем параметр теста.
pytest находит фикстуру по имени. Она создаёт TestClient и называет его browser.
В строке `yield browser` pytest получает сам объект и передаёт его тесту под именем client.
Оба имени обозначают один клиент. Поэтому его cookie сохраняется от входа до выхода.

Чтобы увидеть паузу, временно добавь три строки в учебной копии.

1. Перед `yield browser` вставь `print("1. Клиент открыт")` с тем же отступом.
2. Сразу после yield с тем же отступом вставь `print("3. Тест завершён")`.
3. В начале тела test_sign_in_and_sign_out вставь `print("2. Выполняется тест")` с отступом в четыре пробела.

Открой терминал VS Code в папке проекта. Для запуска нужен uv, инструкция по установке есть в [руководстве для Windows](docs/windows-setup.md).

```powershell
uv python install
uv sync --locked
uv run --locked python -m pytest -s -q tests/test_auth.py::test_sign_in_and_sign_out
```

Флаг -s позволяет увидеть print. Ожидай порядок 1, 2, 3. После третьего сообщения Python выйдет из with и закроет клиент.
Если заменить yield на return внутри with, выход из with произойдёт ещё до начала теста. После опыта убери три print.

## Проследи путь запроса

| Открой | Что найти |
|---|---|
| [app/main.py](app/main.py) | lifespan создаёт OwnerSession. include_router подключает адреса админки. |
| [app/templates/admin.html](app/templates/admin.html) | В форме входа найди action и имена полей. |
| [app/admin.py](app/admin.py) | Сравни login_form и login. Одинаковый путь обрабатывается разными функциями для GET и POST. |
| [app/auth.py](app/auth.py) | Проследи verify_credentials → start → valid. Что останется в памяти после logout? |
| [tests/test_auth.py](tests/test_auth.py) | В test_sign_in_and_sign_out найди две проверки после выхода. Одна проверяет браузер, другая проверяет сервер. |

## Проверка проекта

```powershell
uv run --locked python -m pytest -q
```

Тесты сами задают временные настройки. Для ручного входа следуй разделу Configure owner sign-in locally в [README](README.md).
Значения из .env.example служат образцом. Создай свой .env отдельно. Команда генерации хеша в README скрывает ввод пароля.
Если make отсутствует, при запущенном Docker Desktop выполни `docker compose up --build --detach --wait`.
Открой http://127.0.0.1:8000/admin. Введи выбранное имя и исходный пароль. Выйди и снова открой /admin.
Для остановки выполни `docker compose down`.

Сервер держит одну сессию в памяти процесса до восьми часов. Перезапуск или новый вход прекратит предыдущую сессию.
