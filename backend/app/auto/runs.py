"""Start, stop, resume and unlock runs."""

from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..agent.queries import find_open_turn, get_session, is_reviewing
from ..database import AgentSession, AutoRun, GeminiMessage, SessionLocal
from ..services.errors import Conflict
from .git import GitError
from .outbox import queue, send_turn
from .queries import latest_message, require_none_active, require_run
from .snapshot import take_snapshot
from .status import finish, pause, set_running

MAX_SENDS = 15
MAYBE_SENT = ("sending", "sent")


def start(s: Session, session: AgentSession, max_sends: int = MAX_SENDS) -> None:
    """Work on the open turn of a session in Auto mode."""
    require_none_active(s)
    try:
        snapshot = take_snapshot(Path(session.workspace), session.id)
    except GitError as exc:
        raise Conflict(f"Could not save a snapshot in git, so nothing was started: {exc}") from None
    turn = find_open_turn(session)
    run = AutoRun(session_id=session.id, first_turn=turn.number, max_sends=max_sends, snapshot=snapshot, sends=0)
    s.add(run)
    s.flush()
    send_turn(s, run, session)


def stop(s: Session, session_id: int) -> None:
    finish(require_run(s, session_id, "running", "paused"), "stopped", "user")


def unlock(s: Session, session_id: int) -> None:
    """The user has dealt with the warning. The run still has to be resumed separately."""
    run = require_run(s, session_id, "locked")
    pause(run, run.reason, run.detail)


def resume(s: Session, session_id: int, send_again: bool) -> None:
    run = require_run(s, session_id, "paused")
    session = get_session(s, session_id, lock=True)
    if is_reviewing(session):
        raise Conflict("Approve or reject the pending actions first")
    require_none_active(s)
    set_running(run)
    message = latest_message(s, run)
    if message and message.status == "answered":
        return
    if find_open_turn(session) is None:
        finish(run, "done")
    else:
        _send_open_turn(s, run, session, message, send_again)


def pause_interrupted() -> None:
    """After a restart nothing continues by itself."""
    with SessionLocal.begin() as s:
        for run in s.scalars(select(AutoRun).where(AutoRun.status == "running")):
            pause(run, "restarted")


def _send_open_turn(
    s: Session, run: AutoRun, session: AgentSession, message: GeminiMessage | None, send_again: bool
) -> None:
    turn = find_open_turn(session)
    same_turn = message is not None and message.turn_id == turn.id
    if same_turn and message.status in MAYBE_SENT and not send_again:
        message.status, message.collect = "queued", True
        return
    never_sent = same_turn and message.status in ("queued", "claimed", "failed")
    if never_sent:
        message.status = "failed"
        run.sends -= 1
    elif message is not None and not same_turn:
        # The user went on by hand, possibly in another chat
        run.chat_url = None
    if never_sent and turn.error:
        queue(s, run, turn, message.text)
    else:
        send_turn(s, run, session)
