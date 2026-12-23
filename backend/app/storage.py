"""Location of each version's files on disk."""

import hashlib
from pathlib import Path

from .config import PROJECTS_DIR
from .database.models import AssetVersion

CONCEPT_FILE = "concept.png"
MODEL_FILE = "model.glb"
SOURCE_FILE = "source.glb"


def version_dir(version: AssetVersion) -> Path:
    return PROJECTS_DIR / str(version.project_id) / f"{version.kind}_v{version.number}"


def create_version_dir(version: AssetVersion) -> Path:
    folder = version_dir(version)
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def file_hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()
