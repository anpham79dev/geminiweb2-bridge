"""Read data and check preconditions before an operation."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import AssetVersion, LoopStep, Project
from .errors import Conflict, NotFound

CLOSED_STATUSES = ("completed", "cancelled")


def list_projects(s: Session) -> list[Project]:
    return list(s.scalars(select(Project).order_by(Project.updated_at.desc())))


def get_project(s: Session, project_id: int, lock: bool = False) -> Project:
    project = s.get(Project, project_id, with_for_update=lock)
    if project is None:
        raise NotFound("Project not found")
    return project


def get_open_project(s: Session, project_id: int) -> Project:
    """Lock the project row so two simultaneous operations do not clobber each other."""
    project = get_project(s, project_id, lock=True)
    if project.status in CLOSED_STATUSES:
        raise Conflict("The project is closed, reopen it first")
    if project.status == "model_processing":
        raise Conflict("Blender is building, wait for it to finish")
    return project


def get_version(s: Session, version_id: int) -> AssetVersion:
    version = s.get(AssetVersion, version_id)
    if version is None:
        raise NotFound("Version not found")
    return version


def get_project_version(s: Session, project_id: int, version_id: int) -> AssetVersion:
    version = get_version(s, version_id)
    if version.project_id != project_id:
        raise NotFound("Version not found")
    return version


def get_ready_model(s: Session, project_id: int, version_id: int | None) -> AssetVersion:
    if version_id is None:
        raise Conflict("No model version selected")
    version = get_project_version(s, project_id, version_id)
    if version.kind != "model" or version.status != "ready":
        raise Conflict("This version has not finished building or is not a model")
    return version


def get_editable_model(s: Session, project_id: int, version_id: int | None) -> AssetVersion:
    version = get_ready_model(s, project_id, version_id)
    if version.scene is None:
        raise Conflict("Models imported from GLB have no scene JSON, so Gemini cannot revise them")
    return version


def list_versions(s: Session, project_id: int) -> list[AssetVersion]:
    return list(s.scalars(select(AssetVersion).where(AssetVersion.project_id == project_id).order_by(AssetVersion.id)))


def list_steps(s: Session, project_id: int) -> list[LoopStep]:
    return list(s.scalars(select(LoopStep).where(LoopStep.project_id == project_id).order_by(LoopStep.id)))


def find_approved_concept(s: Session, project_id: int) -> AssetVersion | None:
    query = (
        select(AssetVersion)
        .where(AssetVersion.project_id == project_id, AssetVersion.kind == "concept", AssetVersion.approved_at.is_not(None))
        .order_by(AssetVersion.approved_at.desc())
        .limit(1)
    )
    return s.scalar(query)


def find_critic_issues(s: Session, version_id: int) -> list[dict]:
    query = (
        select(LoopStep)
        .where(LoopStep.base_version_id == version_id, LoopStep.kind == "critic", LoopStep.error.is_(None))
        .order_by(LoopStep.id.desc())
        .limit(1)
    )
    step = s.scalar(query)
    return step.parsed["issues"] if step else []
