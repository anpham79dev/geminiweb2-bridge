from fastapi import APIRouter
from fastapi.responses import FileResponse

from ...services.errors import NotFound
from ...services.queries import get_version
from ...storage import CONCEPT_FILE, MODEL_FILE, version_dir
from ..deps import Db

# Only these files can be downloaded through the API
MEDIA_TYPES = {
    CONCEPT_FILE: "image/png",
    "sheet_material.png": "image/png",
    "sheet_ids.png": "image/png",
    "closeups.png": "image/png",
    MODEL_FILE: "model/gltf-binary",
}

router = APIRouter(prefix="/versions", tags=["versions"])


@router.get("/{version_id}/files/{name}")
def read_file(version_id: int, name: str, s: Db):
    path = version_dir(get_version(s, version_id)) / name if name in MEDIA_TYPES else None
    if path is None or not path.is_file():
        raise NotFound("File not found")
    return FileResponse(path, media_type=MEDIA_TYPES[name])
