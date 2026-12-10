from fastapi import APIRouter
from sqlalchemy import literal
from sqlmodel import select

from app.database import SessionDep

router = APIRouter(tags=["health"])


@router.get("/health")
def health(session: SessionDep) -> dict[str, str]:
    """Public. Fails when the database cannot be reached."""
    session.exec(select(literal(1))).one()
    return {"status": "ok"}
