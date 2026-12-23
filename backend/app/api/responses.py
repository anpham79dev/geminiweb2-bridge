"""API response data."""

from datetime import datetime

from sqlalchemy.orm import Session

from ..database import AssetVersion, LoopStep, Project
from ..services.progress import loop_progress
from ..services.queries import get_project, list_steps, list_versions


def project_detail(s: Session, project_id: int) -> dict:
    s.flush()
    versions = list_versions(s, project_id)
    return {
        **project_summary(get_project(s, project_id)),
        **loop_progress(versions),
        "versions": [_version(v) for v in versions],
        "steps": [_step(step) for step in list_steps(s, project_id)],
    }


def project_summary(project: Project) -> dict:
    fields = ("id", "name", "prompt", "kind", "status", "stage", "locked_parts")
    return {**pick(project, fields), "updated_at": utc(project.updated_at)}


def _version(version: AssetVersion) -> dict:
    fields = ("id", "parent_id", "kind", "number", "stage", "status", "scene", "report", "score", "critic_score", "error")
    return {
        **pick(version, fields),
        "approved": version.approved_at is not None,
        "created_at": utc(version.created_at),
    }


def _step(step: LoopStep) -> dict:
    return {
        **pick(step, ("id", "kind", "base_version_id", "result_version_id", "error")),
        "issues": (step.parsed or {}).get("issues", []),
        "created_at": utc(step.created_at),
    }


def pick(row, fields: tuple[str, ...]) -> dict:
    return {name: getattr(row, name) for name in fields}


def utc(value: datetime) -> str:
    return value.isoformat() + "Z"
