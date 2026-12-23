"""One turn of the loop: receive the reply, check it, then queue the build."""

from sqlalchemy.orm import Session

from ..database import AssetVersion, LoopStep, Project
from ..domain.replies import CriticReply, InitialReply, RevisionReply
from ..domain.revision import apply_revision
from ..domain.scene import Scene
from .errors import Conflict, InvalidReply
from .projects import CONCEPT_STATUSES
from .queries import get_editable_model, get_open_project, get_ready_model
from .reply_json import describe_error
from .reply_parser import parse_reply
from .versions import create_version, queue_build


def submit_reply(s: Session, project_id: int, kind: str, version_id: int | None, text: str) -> InvalidReply | None:
    """Return the error instead of raising, so a bad paste is still committed to history."""
    project = get_open_project(s, project_id)
    base = _find_base(s, project, kind, version_id)
    step = LoopStep(project_id=project.id, kind=kind, raw_reply=text, base_version_id=base.id if base else None)
    s.add(step)
    try:
        reply = parse_reply(kind, text)
        scene = _next_scene(project, base, reply)
    except ValueError as exc:  # includes pydantic's ValidationError
        step.error = describe_error(exc)
        return InvalidReply(step.error)
    step.parsed = reply.model_dump(mode="json")
    if scene is None:
        base.critic_score = reply.score
    else:
        step.result_version_id = _queue_scene(s, project, base, scene, reply).id
    return None


def _find_base(s: Session, project: Project, kind: str, version_id: int | None) -> AssetVersion | None:
    if kind == "critic":
        return get_ready_model(s, project.id, version_id)
    if kind == "revision":
        return get_editable_model(s, project.id, version_id)
    if project.status in CONCEPT_STATUSES:
        raise Conflict("Approve or skip the concept first")
    return None


def _next_scene(
    project: Project, base: AssetVersion | None, reply: InitialReply | RevisionReply | CriticReply
) -> Scene | None:
    """The next scene to build. A critic turn does not create a new scene."""
    if isinstance(reply, InitialReply):
        return reply.scene
    if isinstance(reply, RevisionReply):
        return apply_revision(Scene.model_validate(base.scene), reply, set(project.locked_parts))
    return None


def _queue_scene(
    s: Session, project: Project, base: AssetVersion | None, scene: Scene, reply: InitialReply | RevisionReply
) -> AssetVersion:
    data = scene.model_dump(mode="json")
    views = [v.model_dump() for v in reply.view_requests] if isinstance(reply, RevisionReply) else []
    version = create_version(
        s, project, "model", stage=project.stage, scene=data, parent_id=base.id if base else None
    )
    queue_build(s, project, version, {"kind": "scene", "scene": data, "view_requests": views})
    return version
