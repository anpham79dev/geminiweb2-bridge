from fastapi import APIRouter

from ...agent import queries, review, sessions
from ...agent.prompts import PromptOptions, build_prompt
from ...agent.replies import submit_reply
from ...auto import runs
from ...auto.allowlist import get_commands
from ...auto.presence import message_queued
from ...auto.queries import require_manual
from ...database import SessionLocal
from ...services.errors import Conflict
from ..agent_requests import AgentReplyIn, MessageIn, ModeIn, RejectIn, SessionIn
from ..agent_responses import session_detail, session_summary
from ..deps import Db

router = APIRouter(prefix="/agent", tags=["agent"])


@router.get("/sessions")
def list_sessions(s: Db):
    return [session_summary(x) for x in queries.list_sessions(s)]


@router.post("/sessions", status_code=201)
def create_session(body: SessionIn):
    with SessionLocal.begin() as s:
        session = sessions.create_session(s, body.workspace, body.mode, body.message)
        _start_if_auto(s, session)
        result = session_summary(session)
    message_queued.set()
    return result


@router.get("/sessions/{session_id}")
def read_session(session_id: int):
    return detail(session_id)


@router.patch("/sessions/{session_id}")
def set_mode(session_id: int, body: ModeIn):
    with SessionLocal.begin() as s:
        require_manual(s, session_id)
        sessions.set_mode(s, session_id, body.mode)
    return detail(session_id)


@router.post("/sessions/{session_id}/messages")
def send_message(session_id: int, body: MessageIn):
    with SessionLocal.begin() as s:
        require_manual(s, session_id)
        sessions.send_message(s, session_id, body.text)
        _start_if_auto(s, queries.get_session(s, session_id))
    message_queued.set()
    return detail(session_id)


@router.get("/sessions/{session_id}/prompt")
def read_prompt(session_id: int, s: Db, fresh: bool = False):
    require_manual(s, session_id)
    session = queries.get_session(s, session_id)
    turn = queries.find_open_turn(session)
    if turn is None:
        raise Conflict("Nothing to send to Gemini yet")
    commands = get_commands(s, session.workspace)
    return {"text": build_prompt(session, turn, PromptOptions(fresh=fresh, commands=commands))}


@router.post("/sessions/{session_id}/replies")
def create_reply(session_id: int, body: AgentReplyIn):
    with SessionLocal.begin() as s:
        require_manual(s, session_id)
        invalid = submit_reply(s, session_id, body.text)
    if invalid:
        raise invalid
    return detail(session_id)


@router.post("/sessions/{session_id}/approve-changes")
def approve_changes(session_id: int):
    with SessionLocal() as s:
        require_manual(s, session_id)
    review.approve_changes(session_id)
    return detail(session_id)


@router.post("/actions/{action_id}/approve")
def approve(action_id: int):
    _require_manual_action(action_id)
    return detail(review.approve(action_id))


@router.post("/actions/{action_id}/reject")
def reject(action_id: int, body: RejectIn):
    _require_manual_action(action_id)
    return detail(review.reject(action_id, body.reason))


@router.post("/actions/{action_id}/undo")
def undo(action_id: int):
    _require_manual_action(action_id)
    return detail(review.undo(action_id))


def detail(session_id: int) -> dict:
    with SessionLocal() as s:
        return session_detail(s, queries.get_session(s, session_id))


def _start_if_auto(s, session) -> None:
    if session.mode == "auto":
        runs.start(s, session)


def _require_manual_action(action_id: int) -> None:
    with SessionLocal() as s:
        require_manual(s, queries.session_of_action(s, action_id))
