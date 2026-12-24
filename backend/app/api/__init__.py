from fastapi import APIRouter

from .routes import agent, auto, bridge, health, loop, projects, uploads, versions

router = APIRouter(prefix="/api")
for module in (health, agent, auto, bridge, projects, uploads, loop, versions):
    router.include_router(module.router)
