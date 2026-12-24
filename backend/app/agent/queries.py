"""Load sessions and actions, with locks so that two operations cannot collide."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import AgentAction, AgentSession, AgentTurn
from ..services.errors import Conflict, NotFound


def list_sessions(s: Session) -> list[AgentSession]:
    return list(s.scalars(select(AgentSession).order_by(AgentSession.updated_at.desc())))


def get_session(s: Session, session_id: int, lock: bool = False) -> AgentSession:
    session = s.get(AgentSession, session_id, with_for_update=lock)
    if session is None:
        raise NotFound("Session not found")
    return session


def session_of_action(s: Session, action_id: int) -> int:
    session_id = s.scalar(select(AgentTurn.session_id).join(AgentAction).where(AgentAction.id == action_id))
    if session_id is None:
        raise NotFound("Action not found")
    return session_id


def lock_action(s: Session, action_id: int, status: str) -> AgentAction:
    """Lock the session before reading the status, so a double click does not run twice."""
    get_session(s, session_of_action(s, action_id), lock=True)
    action = s.get_one(AgentAction, action_id, with_for_update=True)
    if action.status != status:
        raise Conflict("This action has already been handled")
    return action


def find_open_turn(session: AgentSession) -> AgentTurn | None:
    """The turn waiting for a pasted reply."""
    last = session.turns[-1] if session.turns else None
    return last if last and last.reply_status is None else None


def is_reviewing(session: AgentSession) -> bool:
    return bool(session.turns) and any(a.status in ("pending", "running") for a in session.turns[-1].actions)
