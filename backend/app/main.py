"""Create the application. Run: python -m app.main"""

from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from .agent.review import fail_interrupted
from .api import router
from .api.errors import register_error_handlers
from .api.security import register_security
from .auto.runner import runner
from .auto.runs import pause_interrupted
from .config import APP_HOST, APP_PORT, FRONTEND_DIST
from .database import engine, init_db
from .worker import worker


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    pause_interrupted()
    fail_interrupted()
    worker.start()
    runner.start()
    yield
    runner.stop()
    worker.stop()
    engine.dispose()


def create_app() -> FastAPI:
    app = FastAPI(title="Gemini Bridge", lifespan=lifespan)
    register_security(app)
    register_error_handlers(app)
    app.include_router(router)
    if FRONTEND_DIST.is_dir():
        app.mount("/", StaticFiles(directory=FRONTEND_DIST, html=True), name="frontend")
    return app


app = create_app()

if __name__ == "__main__":
    uvicorn.run(app, host=APP_HOST, port=APP_PORT)
