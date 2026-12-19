from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from os import environ
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

# Здесь router получает местное имя admin_router. Сами маршруты описаны в admin.py.
from app.admin import router as admin_router
from app.auth import OwnerSession
from app.db import migrate
from app.models import Profile
from app.sample_profile import SAMPLE_PROFILE


# FastAPI входит в этот блок один раз при запуске приложения.
# Код до yield готовит базу и объект сессии к первому запросу.
@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    database_path = Path(environ.get("ASKCV_DB_PATH", "local-data/askcv.sqlite3"))
    migrate(database_path)
    # Все запросы одного процесса видят этот объект через request.app.state.
    # После перезапуска создаётся новый объект без активного токена.
    app.state.owner_session = OwnerSession()
    # В этой точке приложение готово принимать запросы. При остановке FastAPI
    # возобновит выполнение и выйдет из блока lifespan.
    yield


app = FastAPI(title="AskCV", lifespan=lifespan)
# Здесь FastAPI узнаёт о путях /admin, /admin/login и /admin/logout.
app.include_router(admin_router)
templates = Jinja2Templates(directory=Path(__file__).parent / "templates")


@app.get("/", response_class=HTMLResponse)
def profile_page(request: Request) -> HTMLResponse:
    template = "profile.html"
    # HTMX просит обновить только часть страницы. В таком случае вернём фрагмент HTML.
    if request.headers.get("HX-Request") == "true":
        template = "_profile.html"

    return templates.TemplateResponse(
        request=request,
        name=template,
        context={"profile": get_profile()},
        headers={"Vary": "HX-Request"},
    )


# Docker периодически запрашивает этот адрес, чтобы проверить работу сервиса.
@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


# Публичный пример. Эту функцию также вызывает profile_page для HTML-страницы.
@app.get("/profile")
def get_profile() -> Profile:

    return SAMPLE_PROFILE
