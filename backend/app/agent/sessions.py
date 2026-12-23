"""Sessions: create a session, send messages, switch modes and open new turns."""

from sqlalchemy.orm import Session

from ..database import AgentSession, AgentTurn, now
from ..services.errors import Conflict
from .queries import find_open_turn, get_session, is_reviewing
from .workspace import check_workspace

TITLE_LENGTH = 80


def create_session(s: Session, workspace: str, mode: str, message: str) -> AgentSession:
    try:
        root = check_workspace(workspace)
    except ValueError as exc:
        raise Conflict(str(exc)) from None
    session = AgentSession(title=message.strip().splitlines()[0][:TITLE_LENGTH], workspace=str(root), mode=mode)
    s.add(session)
    open_turn(session, message)
    s.flush()
    return session


def send_message(s: Session, session_id: int, message: str) -> None:
    """Append to the turn waiting for a paste, or open a new turn if Gemini has already replied."""
    session = get_session(s, session_id, lock=True)
    if is_reviewing(session):
        raise Conflict("Approve or reject the pending actions first")
    turn = find_open_turn(session)
    if turn is None:
        open_turn(session, message)
    else:
        turn.user_message = f"{turn.user_message}\n\n{message}".strip()
    session.updated_at = now()


def set_mode(s: Session, session_id: int, mode: str) -> None:
    session = get_session(s, session_id, lock=True)
    if is_reviewing(session):
        raise Conflict("Approve or reject the pending actions first")
    session.mode = mode


def open_turn(session: AgentSession, message: str = "") -> AgentTurn:
    turn = AgentTurn(number=len(session.turns) + 1, user_message=message)
    session.turns.append(turn)
    return turn


def continue_if_ready(session: AgentSession) -> None:
    """When nothing is left to approve, open the next turn to send the results to Gemini."""
    if is_reviewing(session) or find_open_turn(session):
        return
    last = session.turns[-1]
    if last.reply_status == "continue" or any(a.status == "failed" for a in last.actions):
        open_turn(session)
