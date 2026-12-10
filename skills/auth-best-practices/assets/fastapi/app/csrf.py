from urllib.parse import urlsplit

from fastapi import Request
from starlette.datastructures import Headers
from starlette.types import ASGIApp, Receive, Scope, Send

from app.errors import problem

SAFE_METHODS = frozenset({"GET", "HEAD", "OPTIONS"})


class SameOriginMiddleware:
    """CSRF defence: refuse changes that a browser sends from another site.

    Uses the headers browsers set and pages cannot forge. A request with neither
    header does not come from a browser, so no cookie was attached by one.
    """

    def __init__(self, app: ASGIApp, public_origin: str | None = None) -> None:
        self.app = app
        self.public_origin = public_origin

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if (
            scope["type"] == "http"
            and scope["method"] not in SAFE_METHODS
            and not self._allowed(Headers(scope=scope))
        ):
            response = problem(
                Request(scope), 403, "forbidden", "Cross-site request refused."
            )
            await response(scope, receive, send)
            return
        await self.app(scope, receive, send)

    def _allowed(self, headers: Headers) -> bool:
        site = headers.get("sec-fetch-site")
        if site is not None:
            return site in ("same-origin", "none")
        origin = headers.get("origin")
        if origin is None:
            return True
        if self.public_origin is not None:
            return origin == self.public_origin
        return urlsplit(origin).netloc == headers.get("host")
