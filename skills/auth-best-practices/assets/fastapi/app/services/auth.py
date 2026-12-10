import uuid
from collections.abc import Sequence
from datetime import timedelta

from sqlalchemy import delete, update
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session, col, func, select

from app import audit
from app.config import settings
from app.errors import (
    ConflictError,
    ForbiddenError,
    InvalidError,
    NotFoundError,
    UnauthorizedError,
)
from app.models.base import utc_now
from app.models.page import PageParams
from app.models.user import (
    PasswordReset,
    ResetToken,
    Role,
    User,
    UserSession,
    UserUpdate,
)
from app.security import (
    DUMMY_HASH,
    hash_password,
    new_token,
    password_problem,
    token_digest,
    unusable_hash,
    verify_password,
)

# One message for unknown user, wrong password, locked and disabled.
LOGIN_FAILED = "Wrong username or password, or too many attempts. Try again later."
MAX_FAILURES = 5
MAX_LOCK_MINUTES = 15
RESET_HOURS = 1


def create_user(
    session: Session,
    username: str,
    password: str | None = None,
    role: Role = "member",
    actor_id: uuid.UUID | None = None,
) -> User:
    """Without a password the account cannot sign in until a reset code is used."""
    username = username.strip().lower()
    if password is None:
        hashed = unusable_hash()
    else:
        _require_good_password(password, username, "password")
        hashed = hash_password(password)
    user = User(username=username, password_hash=hashed, role=role)
    session.add(user)
    audit.record(
        session,
        "user.create",
        actor_id=actor_id,
        target_type="user",
        target_id=user.id,
        changes={"role": role},
    )
    try:
        session.commit()
    except IntegrityError as exc:
        session.rollback()
        raise ConflictError("That username is taken.") from exc
    session.refresh(user)
    return user


def get_user_by_username(session: Session, username: str) -> User | None:
    statement = select(User).where(User.username == username.strip().lower())
    return session.exec(statement).first()


def log_in(session: Session, username: str, password: str) -> tuple[User, str]:
    user = get_user_by_username(session, username)
    if user is None:
        verify_password(password, DUMMY_HASH)
        audit.record(session, "auth.login", outcome="failure")
        session.commit()
        raise UnauthorizedError(LOGIN_FAILED)
    valid, upgraded = verify_password(password, user.password_hash)
    if not valid or _is_locked(user) or not user.is_active:
        if not valid:
            _count_failure(session, user)
        audit.record(
            session,
            "auth.login",
            outcome="failure",
            target_type="user",
            target_id=user.id,
        )
        session.commit()
        raise UnauthorizedError(LOGIN_FAILED)
    user.failed_logins = 0
    user.locked_until = None
    if upgraded is not None:
        user.password_hash = upgraded
    session.add(user)
    token = _start_session(session, user.id)
    audit.record(session, "auth.login", actor_id=user.id)
    session.commit()
    session.refresh(user)
    return user, token


def resolve_session(session: Session, token: str) -> User:
    statement = (
        select(UserSession, User)
        .join(User, col(User.id) == col(UserSession.user_id))
        .where(UserSession.token_hash == token_digest(token))
    )
    row = session.exec(statement).first()
    if row is None:
        raise UnauthorizedError("Sign in again.")
    current, user = row
    now = utc_now()
    idle = timedelta(minutes=settings.session_idle_minutes)
    if (
        now >= current.expires_at
        or now - current.last_seen_at > idle
        or not user.is_active
    ):
        session.delete(current)
        session.commit()
        raise UnauthorizedError("Sign in again.")
    if now - current.last_seen_at > timedelta(minutes=1):  # fewer writes
        current.last_seen_at = now
        session.add(current)
        session.commit()
        session.refresh(user)
    return user


def log_out(session: Session, token: str) -> None:
    statement = select(UserSession).where(UserSession.token_hash == token_digest(token))
    current = session.exec(statement).first()
    if current is not None:
        audit.record(session, "auth.logout", actor_id=current.user_id)
        session.delete(current)
        session.commit()


def change_password(
    session: Session, user_id: uuid.UUID, current: str, new: str
) -> str:
    """Return a new session token; every older session ends."""
    user = _get_user(session, user_id)
    if _is_locked(user) or not verify_password(current, user.password_hash)[0]:
        _count_failure(session, user)
        audit.record(
            session, "auth.password_change", outcome="failure", actor_id=user.id
        )
        session.commit()
        raise ForbiddenError("The current password is wrong.")
    _require_good_password(new, user.username, "new_password")
    _set_password(session, user, new)
    token = _start_session(session, user.id)
    audit.record(session, "auth.password_change", actor_id=user.id)
    session.commit()
    return token


def create_reset(
    session: Session, actor_id: uuid.UUID | None, user_id: uuid.UUID
) -> ResetToken:
    """The caller delivers the token: by email, or by hand on an offline site."""
    user = _get_user(session, user_id)
    session.exec(delete(PasswordReset).where(col(PasswordReset.user_id) == user.id))
    token = new_token()
    expires_at = utc_now() + timedelta(hours=RESET_HOURS)
    session.add(
        PasswordReset(
            user_id=user.id, token_hash=token_digest(token), expires_at=expires_at
        )
    )
    audit.record(
        session,
        "auth.reset_issued",
        actor_id=actor_id,
        target_type="user",
        target_id=user.id,
    )
    session.commit()
    return ResetToken(token=token, expires_at=expires_at)


def reset_password(session: Session, token: str, new: str) -> None:
    refused = UnauthorizedError("This reset code is not valid any more.")
    statement = select(PasswordReset).where(
        PasswordReset.token_hash == token_digest(token)
    )
    reset = session.exec(statement).first()
    if reset is None or reset.used_at is not None or utc_now() >= reset.expires_at:
        raise refused
    user = _get_user(session, reset.user_id)
    # Check before using the code, so a weak choice does not burn it.
    _require_good_password(new, user.username, "new_password")
    claimed = session.exec(
        update(PasswordReset)
        .where(col(PasswordReset.id) == reset.id)
        .where(col(PasswordReset.used_at).is_(None))
        .values(used_at=utc_now())
    )
    if claimed.rowcount != 1:  # used by a request running at the same time
        session.rollback()
        raise refused
    _set_password(session, user, new)
    audit.record(session, "auth.password_reset", actor_id=user.id)
    session.commit()


def update_user(
    session: Session, actor_id: uuid.UUID, user_id: uuid.UUID, payload: UserUpdate
) -> User:
    user = _get_user(session, user_id)
    if user.id == actor_id:
        raise ConflictError("Ask another administrator to change your account.")
    sent = payload.model_dump(exclude_unset=True, exclude_none=True)
    before = user.model_dump(include=set(sent))
    changes: dict[str, object] = {
        field: [before[field], value]
        for field, value in sent.items()
        if before[field] != value
    }
    if not changes:
        return user
    user.sqlmodel_update(sent)
    session.add(user)
    _end_sessions(session, user.id)
    audit.record(
        session,
        "user.update",
        actor_id=actor_id,
        target_type="user",
        target_id=user.id,
        changes=changes,
    )
    session.commit()
    session.refresh(user)
    return user


def list_users(session: Session, page: PageParams) -> tuple[Sequence[User], int]:
    statement = (
        select(User).order_by(col(User.username)).offset(page.offset).limit(page.limit)
    )
    total = session.exec(select(func.count()).select_from(User)).one()
    return session.exec(statement).all(), total


def _get_user(session: Session, user_id: uuid.UUID) -> User:
    user = session.get(User, user_id)
    if user is None:
        raise NotFoundError("User not found.")
    return user


def _require_good_password(password: str, username: str, field: str) -> None:
    problem = password_problem(
        password, username, settings.app_name, settings.password_min_length
    )
    if problem is not None:
        raise InvalidError(field, problem)


def _is_locked(user: User) -> bool:
    return user.locked_until is not None and utc_now() < user.locked_until


def _count_failure(session: Session, user: User) -> None:
    if _is_locked(user):
        return
    # Add in the database, so parallel guesses cannot overwrite each other.
    session.exec(
        update(User)
        .where(col(User.id) == user.id)
        .values(failed_logins=col(User.failed_logins) + 1)
    )
    session.refresh(user)
    if user.failed_logins >= MAX_FAILURES:
        minutes = min(2 ** (user.failed_logins - MAX_FAILURES), MAX_LOCK_MINUTES)
        user.locked_until = utc_now() + timedelta(minutes=minutes)
        session.add(user)


def _start_session(session: Session, user_id: uuid.UUID) -> str:
    now = utc_now()
    session.exec(
        delete(UserSession)
        .where(col(UserSession.user_id) == user_id)
        .where(col(UserSession.expires_at) < now)
    )
    token = new_token()
    session.add(
        UserSession(
            user_id=user_id,
            token_hash=token_digest(token),
            expires_at=now + timedelta(hours=settings.session_absolute_hours),
            last_seen_at=now,
        )
    )
    return token


def _end_sessions(session: Session, user_id: uuid.UUID) -> None:
    session.exec(delete(UserSession).where(col(UserSession.user_id) == user_id))


def _set_password(session: Session, user: User, new: str) -> None:
    user.password_hash = hash_password(new)
    user.failed_logins = 0
    user.locked_until = None
    session.add(user)
    _end_sessions(session, user.id)
