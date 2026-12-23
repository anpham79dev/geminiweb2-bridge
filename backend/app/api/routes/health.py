from fastapi import APIRouter

from ...config import find_blender

router = APIRouter(tags=["health"])


@router.get("/health")
def health():
    return {"blender": find_blender()}
