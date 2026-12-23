"""Receive Gemini's reply: read files right away, hold changes and commands for approval."""

from sqlalchemy.orm import Session

from ..database import AgentAction, AgentSession, AgentTurn, now
from ..services.errors import Conflict, InvalidReply
from ..services.reply_json import describe_error, extract_json
from .actions import FILE_CHANGES, Action, AgentReply, ListFiles, ReadFile, RunCommand, require_allowed
from .errors import ToolError
from .queries import find_open_turn, get_session
from .sessions import continue_if_ready
from .tools.changes import prepare
from .tools.listing import list_files
from .tools.reading import read_file, search
from .workspace import Workspace


def submit_reply(s: Session, session_id: int, text: str) -> InvalidReply | None:
    """Return the error instead of raising it, so a bad paste is still saved."""
    session = get_session(s, session_id, lock=True)
    turn = find_open_turn(session)
    if turn is None:
        raise Conflict("No turn is waiting for a reply")
    turn.raw_reply = text
    try:
        reply = AgentReply.model_validate(extract_json(text))
        require_allowed(reply, session.mode)
    except ValueError as exc:
        turn.error = describe_error(exc)
        return InvalidReply(turn.error)
    _accept(session, turn, reply)
    return None


def _accept(session: AgentSession, turn: AgentTurn, reply: AgentReply) -> None:
    turn.error = None
    turn.reply_status, turn.reply_message, turn.plan = reply.status, reply.message, reply.plan
    workspace = Workspace(session.workspace)
    turn.actions = [_create_action(workspace, action, i) for i, action in enumerate(reply.actions)]
    session.updated_at = now()
    continue_if_ready(session)


def _create_action(workspace: Workspace, action: Action, position: int) -> AgentAction:
    row = AgentAction(
        type=action.type, payload=action.model_dump(mode="json"), position=position, status="pending", result="", diff=""
    )
    try:
        if action.type in FILE_CHANGES:
            change = prepare(workspace, action)
            row.before, row.after, row.diff = change.before, change.after, change.diff
        elif not isinstance(action, RunCommand):
            row.result = _read(workspace, action)
            row.status = "done"
    except (ToolError, OSError) as exc:
        row.status, row.result = "failed", str(exc)
    return row


def _read(workspace: Workspace, action: Action) -> str:
    if isinstance(action, ListFiles):
        return list_files(workspace, action.path)
    if isinstance(action, ReadFile):
        return read_file(workspace, action.path, action.start_line, action.end_line)
    return search(workspace, action.text, action.glob)
