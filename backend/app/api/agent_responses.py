"""Agent response data."""

from sqlalchemy.orm import Session

from ..agent.queries import find_open_turn, is_reviewing
from ..auto.presence import extension
from ..auto.queries import latest_message, latest_run
from ..auto.runs import MAYBE_SENT
from ..database import AgentAction, AgentSession, AgentTurn, AutoRun
from .responses import pick, utc


def session_summary(session: AgentSession) -> dict:
    return {**pick(session, ("id", "title", "workspace", "mode")), "updated_at": utc(session.updated_at)}


def session_detail(s: Session, session: AgentSession) -> dict:
    run = latest_run(s, session.id)
    return {
        **session_summary(session),
        "state": "running" if run and run.status == "running" else _state(session),
        "run": _run(s, run) if run else None,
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


def _run(s: Session, run: AutoRun) -> dict:
    fields = ("id", "status", "phase", "reason", "detail", "first_turn", "sends", "max_sends")
    message = latest_message(s, run)
    return {
        **pick(run, fields),
        "has_snapshot": run.snapshot is not None,
        "maybe_sent": run.status == "paused" and message is not None and message.status in MAYBE_SENT,
        "extension_online": extension.is_online(),
    }
