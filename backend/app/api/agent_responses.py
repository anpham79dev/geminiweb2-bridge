"""Agent response data."""

from ..agent.queries import find_open_turn, is_reviewing
from ..database import AgentAction, AgentSession, AgentTurn
from .responses import pick, utc


def session_summary(session: AgentSession) -> dict:
    return {**pick(session, ("id", "title", "workspace", "mode")), "updated_at": utc(session.updated_at)}


def session_detail(session: AgentSession) -> dict:
    return {
        **session_summary(session),
        "state": _state(session),
        "turns": [_turn(turn) for turn in session.turns],
    }


def _state(session: AgentSession) -> str:
    if is_reviewing(session):
        return "reviewing"
    return "waiting_reply" if find_open_turn(session) else "waiting_user"


def _turn(turn: AgentTurn) -> dict:
    fields = ("id", "number", "user_message", "reply_status", "reply_message", "plan", "error")
    return {**pick(turn, fields), "actions": [_action(a) for a in turn.actions]}


def _action(action: AgentAction) -> dict:
    return pick(action, ("id", "type", "payload", "status", "result", "diff"))
