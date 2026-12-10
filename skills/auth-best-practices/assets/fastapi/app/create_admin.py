"""Run on the server.

uv run python -m app.create_admin          create the first administrator
uv run python -m app.create_admin --reset  one-time code for a forgotten password
"""

import sys
from getpass import getpass

from sqlmodel import Session

from app.database import engine
from app.errors import AppError
from app.services import auth as auth_service


def main() -> None:
    username = input("Administrator username: ")
    with Session(engine) as session:
        try:
            if "--reset" in sys.argv:
                user = auth_service.get_user_by_username(session, username)
                if user is None or user.role != "admin":
                    sys.exit("No administrator has that name.")
                code = auth_service.create_reset(session, None, user.id).token
                sys.stdout.write(f"One-time code, valid for 1 hour: {code}\n")
            else:
                password = getpass("Password: ")
                auth_service.create_user(session, username, password, "admin")
                sys.stdout.write("Administrator created.\n")
        except AppError as exc:
            sys.exit(exc.detail)


if __name__ == "__main__":
    main()
