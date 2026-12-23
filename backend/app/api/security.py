"""Block unknown websites from calling the app running on localhost."""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from starlette.middleware.trustedhost import TrustedHostMiddleware

CLIENT_HEADER = "x-studio-client"
SAFE_METHODS = ("GET", "HEAD")


def register_security(app: FastAPI) -> None:
    app.middleware("http")(_require_client_header)
    # Block DNS rebinding: accept only local Host values
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost"])


async def _require_client_header(request: Request, call_next):
    """Other origins cannot send this header without CORS, and the app does not enable CORS."""
    if request.method not in SAFE_METHODS and request.headers.get(CLIENT_HEADER) != "1":
        return JSONResponse({"detail": "Missing X-Studio-Client header"}, status_code=403)
    return await call_next(request)
