"""Messages waiting for the extension. The backend decides if and when each one may be sent."""

from sqlalchemy.orm import Session

from ..agent.actions import FILE_CHANGES
from ..agent.prompt_limits import PromptTooLong
from ..agent.prompts import PromptOptions, build_prompt
from ..agent.queries import find_open_turn, get_session
from ..database import AgentSession, AgentTurn, AutoRun, GeminiMessage, now
from ..services.errors import Conflict
from .allowlist import get_commands
from .composer import composer
from .queries import lock_message, lock_running, run_actions
from .status import finish, lock_all, pause

MAX_REVIEW_DIFF = 50_000
# Reasons that mean Google may be objecting to the account's use
ACCOUNT_REASONS = ("blocked", "signed_out")
WITH_EXTENSION = ("claimed", "sending", "sent")
# New status -> status the message must have now
PROGRESS = {"sending": ("claimed",), "sent": ("sending", "claimed")}


def send_turn(s: Session, run: AutoRun, session: AgentSession) -> None:
    """Queue the prompt of the open turn, in a new chat if the run has none yet."""
    turn = find_open_turn(session)
    options = PromptOptions(
        fresh=run.chat_url is None,
        commands=get_commands(s, session.workspace) if run.snapshot else (),
        changes=_diffs(run, session) if run.phase == "review" else "",
        limit=composer.limit,
    )
    try:
        text = build_prompt(session, turn, options)
    except PromptTooLong as exc:
        pause(run, "too_long", str(exc))
        return
    queue(s, run, turn, text)


def queue(s: Session, run: AutoRun, turn: AgentTurn, text: str) -> None:
    if run.sends >= run.max_sends:
        finish(run, "stopped", "limit")
        return
    run.sends += 1
    s.add(GeminiMessage(run_id=run.id, turn_id=turn.id, text=text, chat_url=run.chat_url))


def claim(s: Session) -> dict | None:
    """Also offers a message claimed before: its connection was lost, or the extension would not be asking.

    This cannot send twice, because report_progress allows 'sending' only once.
    """
    found = lock_running(s, "claimed", "queued")
    if found is None:
        return None
    message, _ = found
    _set_status(message, "claimed")
    return {"id": message.id, "text": message.text, "chat_url": message.chat_url, "collect": message.collect}


def report_progress(s: Session, message_id: int, status: str, chat_url: str | None) -> None:
    """The extension must get a yes for 'sending' before it presses send."""
    message, run = lock_message(s, message_id)
    if run.status != "running" or message.status not in PROGRESS[status]:
        raise Conflict("This message must not be sent any more")
    _set_status(message, status)
    if chat_url:
        message.chat_url = run.chat_url = chat_url


def save_reply(s: Session, message_id: int, text: str, chat_url: str | None) -> None:
    """Kept even if the run was paused meanwhile, so resuming can use it."""
    message, run = lock_message(s, message_id)
    if message.status not in WITH_EXTENSION:
        raise Conflict("This message is not waiting for a reply")
    message.reply = text
    run.chat_url = chat_url or run.chat_url
    _set_status(message, "answered")


def report_failure(s: Session, message_id: int, reason: str, sent: bool, detail: str) -> None:
    message, run = lock_message(s, message_id)
    if message.status in WITH_EXTENSION:
        _set_status(message, "sent" if sent else "failed")
    if reason in ACCOUNT_REASONS:
        lock_all(run, reason, detail)
    elif run.status == "running":
        pause(run, reason, detail)


def send_shorter(s: Session, message_id: int, limit: int) -> None:
    """The input box did not take the whole prompt, so nothing was sent. Build a shorter one."""
    message, run = lock_message(s, message_id)
    if message.status != "claimed":
        raise Conflict("This message was already sent")
    _set_status(message, "failed")
    run.sends -= 1
    if run.status != "running":
        return
    if composer.lower_limit(limit):
        send_turn(s, run, get_session(s, run.session_id, lock=True))
    else:
        pause(run, "too_long", f"Gemini accepts at most {limit} characters")


def is_wanted(s: Session, message_id: int) -> bool:
    """Whether the extension should go on with this message. A paused run can still use a late reply."""
    message, run = lock_message(s, message_id)
    return message.status in WITH_EXTENSION and run.status in ("running", "paused")


def _set_status(message: GeminiMessage, status: str) -> None:
    message.status, message.changed_at = status, now()


def _diffs(run: AutoRun, session: AgentSession) -> str:
    diffs = [a.diff for a in run_actions(run, session) if a.type in FILE_CHANGES and a.status == "done"]
    return "\n\n".join(diffs)[:MAX_REVIEW_DIFF]
