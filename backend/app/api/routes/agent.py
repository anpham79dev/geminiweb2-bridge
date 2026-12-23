from typing import Annotated, Literal

from fastapi import APIRouter
from pydantic import BaseModel, StringConstraints

from ...agent import queries, review, sessions
from ...agent.prompts import build_prompt
from ...agent.replies import submit_reply
from ...database import SessionLocal
from ...services.errors import Conflict
from ..agent_responses import session_detail, session_summary
from ..deps import Db

Mode = Literal["ask", "edit"]
Message = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=50_000)]
router = APIRouter(prefix="/agent", tags=["agent"])


class SessionIn(BaseModel):
    workspace: Annotated[str, StringConstraints(min_length=1, max_length=1000)]
    mode: Mode = "edit"
    message: Message


class ModeIn(BaseModel):
    mode: Mode


class MessageIn(BaseModel):
    text: Message


class ReplyIn(BaseModel):
    text: Annotated[str, StringConstraints(min_length=1, max_length=5_000_000)]


class RejectIn(BaseModel):
    reason: Annotated[str, StringConstraints(max_length=5000)] = ""


@router.get("/sessions")
def list_sessions(s: Db):
    return [session_summary(x) for x in queries.list_sessions(s)]


@router.post("/sessions", status_code=201)
def create_session(body: SessionIn, s: Db):
    return session_summary(sessions.create_session(s, body.workspace, body.mode, body.message))


@router.get("/sessions/{session_id}")
def read_session(session_id: int):
    return _detail(session_id)


@router.patch("/sessions/{session_id}")
def set_mode(session_id: int, body: ModeIn):
    with SessionLocal.begin() as s:
        sessions.set_mode(s, session_id, body.mode)
    return _detail(session_id)


@router.post("/sessions/{session_id}/messages")
def send_message(session_id: int, body: MessageIn):
    with SessionLocal.begin() as s:
        sessions.send_message(s, session_id, body.text)
    return _detail(session_id)


@router.get("/sessions/{session_id}/prompt")
def read_prompt(session_id: int, s: Db, fresh: bool = False):
    session = queries.get_session(s, session_id)
    turn = queries.find_open_turn(session)
    if turn is None:
        raise Conflict("Nothing to send to Gemini yet")
    return {"text": build_prompt(session, turn, fresh)}


@router.post("/sessions/{session_id}/replies")
def create_reply(session_id: int, body: ReplyIn):
    with SessionLocal.begin() as s:
        invalid = submit_reply(s, session_id, body.text)
    if invalid:
        raise invalid
    return _detail(session_id)


@router.post("/sessions/{session_id}/approve-changes")
def approve_changes(session_id: int):
    review.approve_changes(session_id)
    return _detail(session_id)


@router.post("/actions/{action_id}/approve")
def approve(action_id: int):
    return _detail(review.approve(action_id))


@router.post("/actions/{action_id}/reject")
def reject(action_id: int, body: RejectIn):
    return _detail(review.reject(action_id, body.reason))


@router.post("/actions/{action_id}/undo")
def undo(action_id: int):
    return _detail(review.undo(action_id))


def _detail(session_id: int) -> dict:
    with SessionLocal() as s:
        return session_detail(queries.get_session(s, session_id))
