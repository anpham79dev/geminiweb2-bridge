from typing import Annotated

from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from ...database import SessionLocal
from ...services import uploads
from ...worker import worker
from ..responses import project_detail

MB = 1024 * 1024
MAX_IMAGE = 20 * MB
MAX_GLB = 200 * MB

router = APIRouter(prefix="/projects/{project_id}", tags=["uploads"])


@router.post("/concepts")
def upload_concept(project_id: int, file: Annotated[UploadFile, File()]):
    content = _read_limited(file, MAX_IMAGE)
    with SessionLocal.begin() as s:
        uploads.add_concept(s, project_id, content)
        return project_detail(s, project_id)


@router.post("/glb")
def upload_glb(
    project_id: int,
    file: Annotated[UploadFile, File()],
    target_height: Annotated[float, Form(gt=0, le=1000)] = 1.0,
    max_triangles: Annotated[int, Form(ge=100, le=2_000_000)] = 100_000,
):
    content = _read_limited(file, MAX_GLB)
    with SessionLocal.begin() as s:
        uploads.add_glb(s, project_id, content, target_height, max_triangles)
        result = project_detail(s, project_id)
    worker.notify()
    return result


def _read_limited(file: UploadFile, limit: int) -> bytes:
    content = file.file.read(limit + 1)
    if len(content) > limit:
        raise HTTPException(413, f"File exceeds {limit // MB} MB")
    return content
