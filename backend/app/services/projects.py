"""Create projects, change status and approve versions."""

from sqlalchemy.orm import Session

from ..database import Approval, Project, now
from .errors import Conflict
from .queries import CLOSED_STATUSES, get_open_project, get_project, get_project_version

CONCEPT_STATUSES = ("draft", "waiting_concept_approval")
# (asset kind, approved or not) -> next status
NEXT_STATUS = {
    ("concept", True): "waiting_manual_input",
    ("concept", False): "draft",
    ("model", True): "completed",
    ("model", False): "waiting_manual_input",
}


def create_project(s: Session, name: str, prompt: str, kind: str) -> Project:
    project = Project(name=name, prompt=prompt, kind=kind)
    s.add(project)
    s.flush()
    return project


def update_project(s: Session, project_id: int, stage: str | None, locked_parts: list[str] | None) -> None:
    project = get_open_project(s, project_id)
    if stage is not None:
        project.stage = stage
    if locked_parts is not None:
        project.locked_parts = sorted(set(locked_parts))


def skip_concept(s: Session, project_id: int) -> None:
    project = get_open_project(s, project_id)
    if project.status not in CONCEPT_STATUSES:
        raise Conflict("The project is already past the concept step")
    project.status = "waiting_manual_input"


def decide(s: Session, project_id: int, version_id: int, approved: bool, note: str) -> None:
    project = get_open_project(s, project_id)
    version = get_project_version(s, project_id, version_id)
    if version.status != "ready":
        raise Conflict("This version is not ready for approval")
    if version.kind == "concept" and project.status not in CONCEPT_STATUSES:
        raise Conflict("The project is already past the concept step")
    s.add(Approval(version_id=version.id, decision="approved" if approved else "revision_requested", note=note))
    if approved:
        version.approved_at = now()
    project.status = NEXT_STATUS[version.kind, approved]


def cancel(s: Session, project_id: int) -> None:
    get_open_project(s, project_id).status = "cancelled"


def reopen(s: Session, project_id: int) -> None:
    project = get_project(s, project_id, lock=True)
    if project.status not in CLOSED_STATUSES:
        raise Conflict("The project is already open")
    project.status = "waiting_manual_input"
