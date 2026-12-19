"""One owner and one active session per server process."""

from os import environ
from secrets import compare_digest, token_urlsafe
from time import monotonic

from fastapi import HTTPException, Request
from pwdlib import PasswordHash
from pwdlib.exceptions import HashVerificationError, UnknownHashError

# Имя cookie одинаково во всех запросах. Её значение меняется при каждом входе.
COOKIE = "askcv_owner"
# Восемь часов в секундах. Этот срок используют и сервер, и браузер.
SESSION_SECONDS = 8 * 60 * 60
passwords = PasswordHash.recommended()


# Функция получает данные формы. Правильное имя и хеш берём из окружения.
# Для локального запуска через Docker их передаёт compose.yaml.
def verify_credentials(username: str, password: str) -> bool:
    owner = environ.get("ASKCV_OWNER_USERNAME")
    digest = environ.get("ASKCV_OWNER_PASSWORD_HASH", "")
    # Пустые настройки и пример из .env.example оставляют вход закрытым.
    if not owner or not digest.startswith("$argon2id$"):
        return False
    try:
        # Библиотека сверяет пароль с хешем. Оба условия должны выполниться.
        return passwords.verify(password, digest) and username == owner
    # Повреждённый хеш тоже приводит к отказу во входе.
    except HashVerificationError, UnknownHashError:
        return False


# У каждого экземпляра свои token и expires. В main.py создаётся один экземпляр.
class OwnerSession:
    def __init__(self) -> None:
        # self указывает на текущий объект. До первого входа токена нет.
        self.token: str | None = None
        self.expires = 0.0

    def start(self) -> str:
        # Генерируем случайную строку из 32 байтов. Новое значение заменяет старое,
        # поэтому второй успешный вход завершает предыдущую сессию.
        self.token = token_urlsafe(32)
        # monotonic() измеряет время в секундах. Сравнивать его с датой нельзя.
        self.expires = monotonic() + SESSION_SECONDS
        return self.token

    def valid(self, request: Request) -> bool:
        # Если браузер не прислал cookie, get вернёт пустую строку.
        supplied = request.cookies.get(COOKIE, "")
        # Python проверяет условия сверху вниз до первого False. Нужны действующий
        # токен, оставшееся время и точное совпадение. isascii проверяет, можно ли
        # безопасно передать строку в compare_digest.
        return (
            self.token is not None
            and monotonic() < self.expires
            and supplied.isascii()
            and compare_digest(supplied, self.token)
        )


# Если клиент указал Origin, сверяем схему, имя хоста и порт с адресом запроса.
# Без заголовка Origin эта дополнительная проверка пропускается.
def check_origin(request: Request) -> None:
    # Browsers send Origin on form POSTs. Reject submissions from other sites.
    origin = request.headers.get("origin")
    if origin and origin != f"{request.url.scheme}://{request.url.netloc}":
        raise HTTPException(403, "Unexpected origin")


# FastAPI вызывает эту функцию через Depends перед защищённой операцией.
async def require_owner(request: Request) -> OwnerSession:
    session: OwnerSession = request.app.state.owner_session
    if not session.valid(request):
        # Исключение останавливает обработку. Обычный return False сам по себе
        # не запретил бы FastAPI перейти к обработчику.
        raise HTTPException(401, "Sign in required")
    if request.method not in {"GET", "HEAD", "OPTIONS"}:
        check_origin(request)
    # В admin.py обработчик logout получает этот же объект в параметре session.
    return session
