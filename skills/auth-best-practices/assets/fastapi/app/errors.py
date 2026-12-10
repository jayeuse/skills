import logging
from collections.abc import Mapping
from http import HTTPStatus

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException

logger = logging.getLogger(__name__)


class AppError(Exception):
    status_code = 500
    error_type = "internal_error"
    errors: list[dict[str, object]] | None = None

    def __init__(self, detail: str) -> None:
        super().__init__(detail)
        self.detail = detail


class UnauthorizedError(AppError):
    status_code = 401
    error_type = "unauthorized"


class ForbiddenError(AppError):
    status_code = 403
    error_type = "forbidden"


class NotFoundError(AppError):
    status_code = 404
    error_type = "not_found"


class ConflictError(AppError):
    status_code = 409
    error_type = "conflict"


class InvalidError(AppError):
    """A rule the request schema cannot express. Names the field, like a 422."""

    status_code = 422
    error_type = "validation_error"

    def __init__(self, field: str, message: str) -> None:
        super().__init__(message)
        self.errors = [{"loc": ["body", field], "msg": message, "type": "value_error"}]


def problem(
    request: Request,
    status: int,
    error_type: str,
    detail: str,
    headers: Mapping[str, str] | None = None,
    errors: list[dict[str, object]] | None = None,
) -> JSONResponse:
    request_id: str = request.state.request_id
    body: dict[str, object] = {
        "type": f"/errors/{error_type}",
        "title": HTTPStatus(status).phrase,
        "status": status,
        "detail": detail,
        "instance": request.url.path,
        "request_id": request_id,
    }
    if errors is not None:
        body["errors"] = errors
    # Set the header here too: the 500 handler runs outside user middleware.
    return JSONResponse(
        body,
        status_code=status,
        headers={**(headers or {}), "X-Request-ID": request_id},
        media_type="application/problem+json",
    )


def register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppError)
    async def app_error(request: Request, exc: AppError) -> JSONResponse:
        logger.warning("%s: %s", exc.error_type, exc.detail)
        return problem(
            request, exc.status_code, exc.error_type, exc.detail, errors=exc.errors
        )

    @app.exception_handler(RequestValidationError)
    async def validation_error(
        request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        # Drop "input" and "ctx": they can echo secrets.
        errors: list[dict[str, object]] = [
            {k: e[k] for k in ("loc", "msg", "type")} for e in exc.errors()
        ]
        return problem(
            request, 422, "validation_error", "Invalid request.", errors=errors
        )

    @app.exception_handler(HTTPException)
    async def http_error(request: Request, exc: HTTPException) -> JSONResponse:
        return problem(
            request, exc.status_code, "http_error", str(exc.detail), exc.headers
        )

    @app.exception_handler(Exception)
    async def unhandled_error(request: Request, exc: Exception) -> JSONResponse:
        logger.error(
            "Unhandled error",
            exc_info=exc,
            extra={"request_id": request.state.request_id},
        )
        return problem(request, 500, "internal_error", "Internal server error.")
