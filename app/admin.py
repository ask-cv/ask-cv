from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, Depends, Form, Request, Response
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from starlette.concurrency import run_in_threadpool

from app.auth import (
    COOKIE,
    SESSION_SECONDS,
    OwnerSession,
    check_origin,
    require_owner,
    verify_credentials,
)

# К каждому пути ниже добавится /admin. Форма входа доступна гостям.
router = APIRouter(prefix="/admin")
templates = Jinja2Templates(directory=Path(__file__).parent / "templates")


# Звёздочка требует передавать signed_in и error по имени.
# Jinja2 использует эти значения для выбора содержимого admin.html.
def page(request: Request, *, signed_in: bool = False, error: bool = False) -> Response:
    return templates.TemplateResponse(
        request=request,
        name="admin.html",
        context={"signed_in": signed_in, "error": error},
        # Ошибка входа возвращает статус 401 вместе с HTML формы.
        status_code=401 if error else 200,
        headers={"Cache-Control": "no-store"},
    )


# GET показывает форму. Имя и пароль на этом этапе ещё не отправлены.
@router.get("/login")
async def login_form(request: Request) -> Response:
    return page(request)


# При нажатии Sign in браузер отправляет POST. Сначала FastAPI проверит Origin.
@router.post("/login", dependencies=[Depends(check_origin)])
async def login(
    # Имена параметров совпадают с name полей в HTML. Form читает тело запроса.
    request: Request,
    username: Annotated[str, Form()],
    password: Annotated[str, Form()],
) -> Response:
    # Password hashing is expensive. Keep the event loop available for other requests.
    # Передаём функцию и два аргумента в рабочий поток. await ждёт результат.
    # При ошибке return завершит обработку до создания сессии.
    if not await run_in_threadpool(verify_credentials, username, password):
        return page(request, error=True)

    # Собираем ответ. Браузер получит его после return и сделает GET /admin.
    response = RedirectResponse("/admin", status_code=303)
    response.set_cookie(
        COOKIE,
        # start() записывает токен на сервере и возвращает его для заголовка Set-Cookie.
        request.app.state.owner_session.start(),
        max_age=SESSION_SECONDS,
        # HttpOnly запрещает доступ к cookie через document.cookie. Strict ограничивает
        # отправку между сайтами. При HTTPS включается флаг Secure.
        httponly=True,
        samesite="strict",
        secure=request.url.scheme == "https",
    )
    return response


# Пустой путь вместе с префиксом даёт /admin. Гость получит 303 на форму.
@router.get("")
async def dashboard(request: Request) -> Response:
    if not request.app.state.owner_session.valid(request):
        return RedirectResponse("/admin/login", status_code=303)
    return page(request, signed_in=True)


# До вызова logout зависимость проверит вход. Гость получит 401.
@router.post("/logout")
async def logout(session: Annotated[OwnerSession, Depends(require_owner)]) -> Response:
    # Сервер отзывает токен. Даже сохранённая копия cookie потеряет силу.
    session.token = None
    response = RedirectResponse("/admin/login", status_code=303)
    # Клиенту также нужно удалить свою копию. Это отдельное действие.
    response.delete_cookie(COOKIE)
    return response
