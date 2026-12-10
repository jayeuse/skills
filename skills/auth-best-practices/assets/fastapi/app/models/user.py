import uuid
from datetime import datetime
from typing import Literal

from sqlmodel import Field, SQLModel
from sqlmodel.sql.sqltypes import AutoString

from app.models.base import TableBase

Role = Literal["admin", "member"]
# Long enough for passphrases, short enough that hashing cannot be abused.
MAX_PASSWORD = 128


class User(TableBase, table=True):
    __tablename__ = "app_user"  # "user" is reserved in Postgres

    username: str = Field(unique=True, max_length=64)
    password_hash: str
    role: Role = Field(default="member", sa_type=AutoString)
    is_active: bool = True
    failed_logins: int = 0
    locked_until: datetime | None = None


class UserSession(TableBase, table=True):
    user_id: uuid.UUID = Field(
        foreign_key="app_user.id", ondelete="CASCADE", index=True
    )
    token_hash: str = Field(unique=True, max_length=64)
    expires_at: datetime
    last_seen_at: datetime


class PasswordReset(TableBase, table=True):
    user_id: uuid.UUID = Field(
        foreign_key="app_user.id", ondelete="CASCADE", index=True
    )
    token_hash: str = Field(unique=True, max_length=64)
    expires_at: datetime
    used_at: datetime | None = None


class LoginIn(SQLModel):
    username: str = Field(max_length=64)
    password: str = Field(max_length=MAX_PASSWORD)


class PasswordChange(SQLModel):
    current_password: str = Field(max_length=MAX_PASSWORD)
    new_password: str = Field(max_length=MAX_PASSWORD)


class PasswordResetIn(SQLModel):
    token: str = Field(max_length=128)
    new_password: str = Field(max_length=MAX_PASSWORD)


class UserCreate(SQLModel):
    # No password: the user sets their own with a one-time code.
    username: str = Field(min_length=3, max_length=64)
    role: Role = "member"


class UserUpdate(SQLModel):
    role: Role | None = None
    is_active: bool | None = None


class UserPublic(SQLModel):
    id: uuid.UUID
    username: str
    role: Role
    is_active: bool
    created_at: datetime


class ResetToken(SQLModel):
    token: str
    expires_at: datetime
