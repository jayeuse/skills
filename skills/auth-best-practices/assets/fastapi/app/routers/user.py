import uuid

from fastapi import APIRouter, Depends, status

from app.auth import AdminDep, no_store
from app.database import SessionDep
from app.models.page import Page, PageQuery
from app.models.user import ResetToken, User, UserCreate, UserPublic, UserUpdate
from app.services import auth as auth_service

router = APIRouter(prefix="/users", tags=["users"], dependencies=[Depends(no_store)])


@router.post("", response_model=UserPublic, status_code=status.HTTP_201_CREATED)
def create_user(payload: UserCreate, session: SessionDep, admin: AdminDep) -> User:
    return auth_service.create_user(
        session, payload.username, role=payload.role, actor_id=admin.id
    )


@router.get("", response_model=Page[UserPublic])
def list_users(
    page: PageQuery, session: SessionDep, admin: AdminDep
) -> Page[UserPublic]:
    users, total = auth_service.list_users(session, page)
    items = [UserPublic.model_validate(user) for user in users]
    return Page(total=total, items=items)


@router.patch("/{user_id}", response_model=UserPublic)
def update_user(
    user_id: uuid.UUID, payload: UserUpdate, session: SessionDep, admin: AdminDep
) -> User:
    return auth_service.update_user(session, admin.id, user_id, payload)


@router.post("/{user_id}/password-reset", response_model=ResetToken)
def create_reset(
    user_id: uuid.UUID, session: SessionDep, admin: AdminDep
) -> ResetToken:
    return auth_service.create_reset(session, admin.id, user_id)
