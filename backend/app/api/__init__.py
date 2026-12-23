from fastapi import APIRouter

from .routes import agent, health, loop, projects, uploads, versions

router = APIRouter(prefix="/api")
for module in (health, agent, projects, uploads, loop, versions):
    router.include_router(module.router)
