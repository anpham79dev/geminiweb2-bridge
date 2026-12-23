"""Map domain errors to HTTP status codes."""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from ..services.errors import Conflict, InvalidReply, NotFound


def register_error_handlers(app: FastAPI) -> None:
    app.add_exception_handler(NotFound, _not_found)
    app.add_exception_handler(Conflict, _conflict)
    app.add_exception_handler(InvalidReply, _invalid_reply)


async def _not_found(_: Request, exc: NotFound) -> JSONResponse:
    return JSONResponse({"detail": str(exc)}, status_code=404)


async def _conflict(_: Request, exc: Conflict) -> JSONResponse:
    return JSONResponse({"detail": str(exc)}, status_code=409)


async def _invalid_reply(_: Request, exc: InvalidReply) -> JSONResponse:
    return JSONResponse({"detail": str(exc), "repair_prompt": exc.repair_prompt}, status_code=422)
