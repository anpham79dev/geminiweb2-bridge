from fastapi import APIRouter

from ...services import projects, queries
from ..deps import Db
from ..requests import DecisionIn, ProjectIn, ProjectPatch
from ..responses import project_detail, project_summary

router = APIRouter(prefix="/projects", tags=["projects"])


@router.get("")
def list_projects(s: Db):
    return [project_summary(p) for p in queries.list_projects(s)]


@router.post("", status_code=201)
def create_project(body: ProjectIn, s: Db):
    return project_summary(projects.create_project(s, body.name, body.prompt, body.kind))


@router.get("/{project_id}")
def read_project(project_id: int, s: Db):
    return project_detail(s, project_id)


@router.patch("/{project_id}")
def update_project(project_id: int, body: ProjectPatch, s: Db):
    projects.update_project(s, project_id, body.stage, body.locked_parts)
    return project_detail(s, project_id)


@router.post("/{project_id}/skip-concept")
def skip_concept(project_id: int, s: Db):
    projects.skip_concept(s, project_id)
    return project_detail(s, project_id)


@router.post("/{project_id}/cancel")
def cancel(project_id: int, s: Db):
    projects.cancel(s, project_id)
    return project_detail(s, project_id)


@router.post("/{project_id}/reopen")
def reopen(project_id: int, s: Db):
    projects.reopen(s, project_id)
    return project_detail(s, project_id)


@router.post("/{project_id}/versions/{version_id}/decision")
def decide(project_id: int, version_id: int, body: DecisionIn, s: Db):
    projects.decide(s, project_id, version_id, body.approved, body.note)
    return project_detail(s, project_id)
