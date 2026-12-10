from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.config import settings
from app.csrf import SameOriginMiddleware
from app.database import engine
from app.errors import register_error_handlers
from app.log import configure_logging
from app.middleware import RequestIDMiddleware
from app.routers import auth, health, note, user


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    yield
    engine.dispose()


def create_app() -> FastAPI:
    configure_logging()
    app = FastAPI(title=settings.app_name, lifespan=lifespan)
    app.add_middleware(SameOriginMiddleware, public_origin=settings.public_origin)
    app.add_middleware(RequestIDMiddleware)  # added last, so it runs first
    register_error_handlers(app)
    app.include_router(health.router)
    app.include_router(auth.router, prefix="/api/v1")
    app.include_router(user.router, prefix="/api/v1")
    app.include_router(note.router, prefix="/api/v1")
    return app


app = create_app()
