"""Accept concept images and GLB files uploaded by the user."""

import io

from PIL import Image, UnidentifiedImageError
from sqlalchemy.orm import Session

from ..storage import CONCEPT_FILE, SOURCE_FILE, create_version_dir, file_hash
from .errors import Conflict
from .queries import get_open_project
from .versions import create_version, queue_build

IMAGE_FORMATS = ("PNG", "JPEG", "WEBP")
MAX_IMAGE_SIDE = 2048
GLB_MAGIC = b"glTF"


def add_concept(s: Session, project_id: int, content: bytes) -> None:
    project = get_open_project(s, project_id)
    image = _decode_image(content)
    version = create_version(s, project, "concept", status="ready")
    path = create_version_dir(version) / CONCEPT_FILE
    image.save(path)
    version.sha256 = file_hash(path)
    project.status = "waiting_concept_approval"


def add_glb(s: Session, project_id: int, content: bytes, target_height: float, max_triangles: int) -> None:
    project = get_open_project(s, project_id)
    if not content.startswith(GLB_MAGIC):
        raise Conflict("The file is not a valid GLB")
    version = create_version(s, project, "model", stage=project.stage)
    source = create_version_dir(version) / SOURCE_FILE
    source.write_bytes(content)
    payload = {"kind": "glb", "source": str(source), "target_height": target_height, "max_triangles": max_triangles}
    queue_build(s, project, version, payload)


def _decode_image(content: bytes) -> Image.Image:
    """Decode and re-save as PNG; the original file is not kept."""
    try:
        image = Image.open(io.BytesIO(content), formats=IMAGE_FORMATS).convert("RGB")
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError):
        raise Conflict("The file is not a valid PNG, JPEG or WebP image") from None
    image.thumbnail((MAX_IMAGE_SIDE, MAX_IMAGE_SIDE))
    return image
