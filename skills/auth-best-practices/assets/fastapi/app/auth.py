import logging
import uuid
from dataclasses import dataclass
from typing import Annotated

from fastapi import Depends, Request, Response

from app.config import settings
from app.database import SessionDep
from app.errors import ForbiddenError, UnauthorizedError
from app.models.user import Role
from app.services import auth as auth_service

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class CurrentUser:
    id: uuid.UUID
    role: Role = "member"


def cookie_name() -> str:
    # "__Host-" makes the browser require Secure, Path=/ and no Domain.
    return "__Host-session" if settings.cookie_secure else "session"


def no_store(response: Response) -> None:
    """For responses that carry account data or codes."""
    response.headers["Cache-Control"] = "no-store"


def get_current_user(request: Request, session: SessionDep) -> CurrentUser:
    token = request.cookies.get(cookie_name())
    if token is None:
        raise UnauthorizedError("Sign in first.")
    user = auth_service.resolve_session(session, token)
    return CurrentUser(id=user.id, role=user.role)


CurrentUserDep = Annotated[CurrentUser, Depends(get_current_user)]


def require_admin(request: Request, user: CurrentUserDep) -> CurrentUser:
    if user.role != "admin":
        logger.warning("auth.refused user=%s path=%s", user.id, request.url.path)
        raise ForbiddenError("Only an administrator can do this.")
    return user


AdminDep = Annotated[CurrentUser, Depends(require_admin)]
