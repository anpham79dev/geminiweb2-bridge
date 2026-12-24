"""Control automatic runs."""

from fastapi import APIRouter

from ...agent.workspace import check_workspace
from ...auto import results, runs
from ...auto.allowlist import get_commands, save_commands
from ...auto.presence import message_queued, reply_received
from ...database import SessionLocal
from ...services.errors import Conflict
from ..agent_requests import CommandsIn, RestoreIn, ResumeIn
from ..deps import Db
from .agent import detail

router = APIRouter(prefix="/agent", tags=["auto"])


@router.get("/commands")
def read_commands(workspace: str, s: Db):
    return {"commands": get_commands(s, _folder(workspace))}


@router.put("/commands")
def write_commands(body: CommandsIn, s: Db):
    return {"commands": save_commands(s, _folder(body.workspace), body.commands)}


@router.post("/sessions/{session_id}/run/stop")
def stop(session_id: int):
    with SessionLocal.begin() as s:
        runs.stop(s, session_id)
    return detail(session_id)


@router.post("/sessions/{session_id}/run/unlock")
def unlock(session_id: int):
    with SessionLocal.begin() as s:
        runs.unlock(s, session_id)
    return detail(session_id)


@router.post("/sessions/{session_id}/run/resume")
def resume(session_id: int, body: ResumeIn):
    with SessionLocal.begin() as s:
        runs.resume(s, session_id, body.send_again)
    message_queued.set()
    reply_received.set()
    return detail(session_id)


@router.post("/sessions/{session_id}/run/undo")
def undo_all(session_id: int):
    return {"kept": results.undo_all(session_id)}


@router.get("/sessions/{session_id}/run/changes")
def list_changes(session_id: int):
    return results.list_changes(session_id)


@router.post("/sessions/{session_id}/run/restore")
def restore(session_id: int, body: RestoreIn):
    results.restore(session_id, body.paths)
    return results.list_changes(session_id)


def _folder(text: str) -> str:
    try:
        return str(check_workspace(text))
    except ValueError as exc:
        raise Conflict(str(exc)) from None
