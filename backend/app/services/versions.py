"""Create new versions and queue builds. Old versions are never overwritten."""

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..database import AssetVersion, Job, Project


def create_version(s: Session, project: Project, kind: str, **fields) -> AssetVersion:
    query = select(func.max(AssetVersion.number)).where(
        AssetVersion.project_id == project.id, AssetVersion.kind == kind
    )
    version = AssetVersion(project_id=project.id, kind=kind, number=(s.scalar(query) or 0) + 1, **fields)
    s.add(version)
    s.flush()
    return version


def queue_build(s: Session, project: Project, version: AssetVersion, payload: dict) -> None:
    s.add(Job(version_id=version.id, payload=payload))
    project.status = "model_processing"
