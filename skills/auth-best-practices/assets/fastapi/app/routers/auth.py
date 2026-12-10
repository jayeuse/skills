from fastapi import APIRouter, Depends, Request, Response, status

from app.auth import CurrentUserDep, cookie_name, no_store
from app.config import settings
from app.database import SessionDep
from app.errors import UnauthorizedError
from app.models.user import (
    LoginIn,
    PasswordChange,
    PasswordResetIn,
    User,
    UserPublic,
)
from app.services import auth as auth_service

router = APIRouter(prefix="/auth", tags=["auth"], dependencies=[Depends(no_store)])


def _set_cookie(response: Response, token: str) -> None:
    response.set_cookie(
        cookie_name(),
        token,
        httponly=True,
        secure=settings.cookie_secure,
        samesite="lax",
        path="/",
    )


@router.post("/login", response_model=UserPublic)
def log_in(payload: LoginIn, session: SessionDep, response: Response) -> User:
    user, token = auth_service.log_in(session, payload.username, payload.password)
    _set_cookie(response, token)
    return user


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def log_out(request: Request, session: SessionDep, response: Response) -> None:
    token = request.cookies.get(cookie_name())
    if token is not None:
        auth_service.log_out(session, token)
    response.delete_cookie(
        cookie_name(), path="/", secure=settings.cookie_secure, httponly=True
    )


@router.get("/me", response_model=UserPublic)
def me(session: SessionDep, current: CurrentUserDep) -> User:
    user = session.get(User, current.id)
    if user is None:
        raise UnauthorizedError("Sign in again.")
    return user


@router.post("/password", status_code=status.HTTP_204_NO_CONTENT)
def change_password(
    payload: PasswordChange,
    session: SessionDep,
    current: CurrentUserDep,
    response: Response,
) -> None:
    token = auth_service.change_password(
        session, current.id, payload.current_password, payload.new_password
    )
    _set_cookie(response, token)


@router.post("/reset", status_code=status.HTTP_204_NO_CONTENT)
def reset_password(payload: PasswordResetIn, session: SessionDep) -> None:
    auth_service.reset_password(session, payload.token, payload.new_password)
