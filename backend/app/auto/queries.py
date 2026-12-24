"""Load runs and messages."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import AgentAction, AgentSession, AutoRun, GeminiMessage
from ..services.errors import Conflict, NotFound

BLOCKING = ("running", "locked")


def latest_run(s: Session, session_id: int, lock: bool = False) -> AutoRun | None:
    query = select(AutoRun).where(AutoRun.session_id == session_id).order_by(AutoRun.id.desc()).limit(1)
    return s.scalar(query.with_for_update() if lock else query)


def require_run(s: Session, session_id: int, *statuses: str) -> AutoRun:
    run = latest_run(s, session_id, lock=True)
    if run is None:
        raise NotFound("This session has no automatic run")
    if run.status not in statuses:
        raise Conflict(f"The run is {run.status}")
    return run


def require_none_active(s: Session) -> None:
    """One run at a time, and none at all after a Google warning."""
    active = s.scalar(select(AutoRun).where(AutoRun.status.in_(BLOCKING)).limit(1))
    if active and active.status == "locked":
        raise Conflict(f"Automatic runs are locked after a warning in session {active.session_id}. Unlock it there first")
    if active:
        raise Conflict(f"Session {active.session_id} is still running")


def require_manual(s: Session, session_id: int) -> None:
    """Keep manual steps from colliding with a run in progress."""
    run = latest_run(s, session_id)
    if run and run.status == "running":
        raise Conflict("Stop the automatic run first")


def latest_message(s: Session, run: AutoRun) -> GeminiMessage | None:
    query = select(GeminiMessage).where(GeminiMessage.run_id == run.id).order_by(GeminiMessage.id.desc()).limit(1)
    return s.scalar(query)


def find_running(s: Session, *statuses: str) -> list[int]:
    """Ids of messages of running runs, oldest first. Read without locks, so check again after locking."""
    query = select(GeminiMessage.id).join(AutoRun, AutoRun.id == GeminiMessage.run_id)
    return list(
        s.scalars(query.where(AutoRun.status == "running", GeminiMessage.status.in_(statuses)).order_by(GeminiMessage.id))
    )


def lock_message(s: Session, message_id: int) -> tuple[GeminiMessage, AutoRun]:
    """Always lock the run first, so two threads cannot wait for each other."""
    message = s.get(GeminiMessage, message_id)
    if message is None:
        raise NotFound("Message not found")
    run = s.get_one(AutoRun, message.run_id, with_for_update=True)
    s.refresh(message, with_for_update=True)
    return message, run


def lock_running(s: Session, *statuses: str) -> tuple[GeminiMessage, AutoRun] | None:
    """The oldest message of a running run with one of these statuses."""
    for message_id in find_running(s, *statuses):
        message, run = lock_message(s, message_id)
        if run.status == "running" and message.status in statuses:
            return message, run
    return None


def run_actions(run: AutoRun, session: AgentSession) -> list[AgentAction]:
    return [action for turn in session.turns if turn.number >= run.first_turn for action in turn.actions]
