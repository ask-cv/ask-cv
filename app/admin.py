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

router = APIRouter(prefix="/admin")
templates = Jinja2Templates(directory=Path(__file__).parent / "templates")


def page(request: Request, *, signed_in: bool = False, error: bool = False) -> Response:
    return templates.TemplateResponse(
        request=request,
        name="admin.html",
        context={"signed_in": signed_in, "error": error},
        status_code=401 if error else 200,
        headers={"Cache-Control": "no-store"},
    )


@router.get("/login")
async def login_form(request: Request) -> Response:
    return page(request)


@router.post("/login", dependencies=[Depends(check_origin)])
async def login(
    request: Request, username: Annotated[str, Form()], password: Annotated[str, Form()]
) -> Response:
    # Password hashing is expensive. Keep the event loop available for other requests.
    if not await run_in_threadpool(verify_credentials, username, password):
        return page(request, error=True)

    response = RedirectResponse("/admin", status_code=303)
    response.set_cookie(
        COOKIE,
        request.app.state.owner_session.start(),
        max_age=SESSION_SECONDS,
        httponly=True,
        samesite="strict",
        secure=request.url.scheme == "https",
    )
    return response


@router.get("")
async def dashboard(request: Request) -> Response:
    if not request.app.state.owner_session.valid(request):
        return RedirectResponse("/admin/login", status_code=303)
    return page(request, signed_in=True)


@router.post("/logout")
async def logout(session: Annotated[OwnerSession, Depends(require_owner)]) -> Response:
    session.token = None
    response = RedirectResponse("/admin/login", status_code=303)
    response.delete_cookie(COOKIE)
    return response
