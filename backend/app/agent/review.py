"""Approve, reject and undo actions."""

from sqlalchemy import select

from ..database import AgentAction, SessionLocal
from ..services.errors import Conflict
from .actions import FILE_CHANGES
from .errors import ToolError
from .queries import get_session, lock_action
from .sessions import continue_if_ready
from .tools.changes import write_change
from .tools.commands import run_command
from .workspace import Workspace


def approve(action_id: int) -> int:
    """Return the session id. Commands run outside the transaction because they can take minutes."""
    with SessionLocal.begin() as s:
        action = lock_action(s, action_id, "pending")
        session = action.turn.session
        if action.type in FILE_CHANGES:
            _apply(Workspace(session.workspace), action)
            continue_if_ready(session)
            return session.id
        action.status = "running"
        session_id, workspace, command = session.id, session.workspace, action.payload["command"]
    _finish_command(action_id, *_run(Workspace(workspace), command))
    return session_id


def approve_changes(session_id: int) -> None:
    """Approve all pending file changes. Commands must still be approved one by one."""
    with SessionLocal.begin() as s:
        session = get_session(s, session_id, lock=True)
        workspace = Workspace(session.workspace)
        for action in session.turns[-1].actions:
            if action.status == "pending" and action.type in FILE_CHANGES:
                _apply(workspace, action)
        continue_if_ready(session)


def reject(action_id: int, reason: str, status: str = "rejected") -> int:
    with SessionLocal.begin() as s:
        action = lock_action(s, action_id, "pending")
        action.status, action.result = status, reason
        continue_if_ready(action.turn.session)
        return action.turn.session_id


def undo(action_id: int) -> int:
    with SessionLocal.begin() as s:
        action = lock_action(s, action_id, "done")
        if action.type not in FILE_CHANGES:
            raise Conflict("Only file changes can be undone")
        try:
            write_change(Workspace(action.turn.session.workspace), action.payload["path"], action.after, action.before)
        except (ToolError, OSError) as exc:
            raise Conflict(str(exc)) from None
        action.status = "undone"
        return action.turn.session_id


def fail_interrupted() -> None:
    """If the app stopped while a command was running, its result is unknown; do not rerun it."""
    with SessionLocal.begin() as s:
        for action in s.scalars(select(AgentAction).where(AgentAction.status == "running")):
            action.status, action.result = "failed", "the app was stopped while the command was running"
            continue_if_ready(action.turn.session)


def _apply(workspace: Workspace, action: AgentAction) -> None:
    try:
        write_change(workspace, action.payload["path"], action.before, action.after)
        action.status, action.result = "done", "written"
    except (ToolError, OSError) as exc:
        action.status, action.result = "failed", str(exc)


def _run(workspace: Workspace, command: str) -> tuple[bool, str]:
    try:
        return run_command(workspace, command)
    except Exception as exc:  # do not leave the action stuck in the running state
        return False, str(exc)


def _finish_command(action_id: int, ok: bool, result: str) -> None:
    with SessionLocal.begin() as s:
        action = lock_action(s, action_id, "running")
        action.status, action.result = "done" if ok else "failed", result
        continue_if_ready(action.turn.session)
