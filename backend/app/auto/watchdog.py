"""Pause runs whose message is stuck. Nothing is ever sent twice."""

from datetime import timedelta

from ..database import GeminiMessage, SessionLocal, now
from .presence import OFFLINE_AFTER, extension
from .queries import lock_running
from .status import pause

# Status of the message -> how long it may take, and the reason if it takes longer
LIMITS = {
    "claimed": (timedelta(minutes=3), "layout"),
    "sending": (timedelta(minutes=1), "uncertain"),
    "sent": (timedelta(minutes=15), "slow"),
}
WAITING = ("queued", *LIMITS)


def check_waiting_message() -> None:
    with SessionLocal.begin() as s:
        found = lock_running(s, *WAITING)
        if found and (reason := _problem(found[0])):
            pause(found[1], reason)


def _problem(message: GeminiMessage) -> str:
    waited = now() - message.changed_at
    if not extension.is_online() and waited > timedelta(seconds=OFFLINE_AFTER):
        return "extension_lost"
    limit, reason = LIMITS.get(message.status, (None, ""))
    return reason if limit and waited > limit else ""
