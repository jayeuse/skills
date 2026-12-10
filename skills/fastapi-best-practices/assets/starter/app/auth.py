import uuid
from dataclasses import dataclass
from typing import Annotated

from fastapi import Depends

from app.errors import UnauthorizedError


@dataclass(frozen=True)
class CurrentUser:
    id: uuid.UUID


def get_current_user() -> CurrentUser:
    """Replace with the project's authentication. Denies every request until then."""
    raise UnauthorizedError("Authentication is not configured.")


CurrentUserDep = Annotated[CurrentUser, Depends(get_current_user)]
