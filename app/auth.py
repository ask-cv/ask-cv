"""One owner and one active session per server process."""

from os import environ
from secrets import compare_digest, token_urlsafe
from time import monotonic

from fastapi import HTTPException, Request
from pwdlib import PasswordHash
from pwdlib.exceptions import HashVerificationError, UnknownHashError

COOKIE = "askcv_owner"
SESSION_SECONDS = 8 * 60 * 60
passwords = PasswordHash.recommended()


def verify_credentials(username: str, password: str) -> bool:
    owner = environ.get("ASKCV_OWNER_USERNAME")
    digest = environ.get("ASKCV_OWNER_PASSWORD_HASH", "")
    if not owner or not digest.startswith("$argon2id$"):
        return False
    try:
        return passwords.verify(password, digest) and username == owner
    except HashVerificationError, UnknownHashError:
        return False


class OwnerSession:
    def __init__(self) -> None:
        self.token: str | None = None
        self.expires = 0.0

    def start(self) -> str:
        self.token = token_urlsafe(32)
        self.expires = monotonic() + SESSION_SECONDS
        return self.token

    def valid(self, request: Request) -> bool:
        supplied = request.cookies.get(COOKIE, "")
        return (
            self.token is not None
            and monotonic() < self.expires
            and supplied.isascii()
            and compare_digest(supplied, self.token)
        )


def check_origin(request: Request) -> None:
    # Browsers send Origin on form POSTs. Reject submissions from other sites.
    origin = request.headers.get("origin")
    if origin and origin != f"{request.url.scheme}://{request.url.netloc}":
        raise HTTPException(403, "Unexpected origin")


async def require_owner(request: Request) -> OwnerSession:
    session: OwnerSession = request.app.state.owner_session
    if not session.valid(request):
        raise HTTPException(401, "Sign in required")
    if request.method not in {"GET", "HEAD", "OPTIONS"}:
        check_origin(request)
    return session
