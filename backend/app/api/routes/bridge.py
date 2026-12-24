"""Used by the Chrome extension: take a message, report progress, return the reply."""

from fastapi import APIRouter

from ...auto import outbox
from ...auto.presence import extension, message_queued, reply_received
from ...database import SessionLocal
from ..bridge_requests import FailureIn, GeminiReplyIn, ProgressIn, TooLongIn

# Chrome stops an extension whose request takes 30 seconds
WAIT_SECONDS = 20
router = APIRouter(prefix="/bridge", tags=["bridge"])


@router.get("/status")
def read_status():
    return {"online": extension.is_online()}


@router.post("/next")
def next_message():
    """Wait a while for a message, so the extension does not have to ask constantly."""
    extension.touch()
    message_queued.clear()
    message = _claim()
    if message is None and message_queued.wait(WAIT_SECONDS):
        message = _claim()
    return {"message": message}


@router.post("/messages/{message_id}/heartbeat")
def heartbeat(message_id: int):
    """Sent while waiting for Gemini, tells the extension whether to go on waiting."""
    extension.touch()
    with SessionLocal() as s:
        return {"wanted": outbox.is_wanted(s, message_id)}


@router.post("/messages/{message_id}/progress", status_code=204)
def report_progress(message_id: int, body: ProgressIn):
    extension.touch()
    with SessionLocal.begin() as s:
        outbox.report_progress(s, message_id, body.status, body.chat_url)


@router.post("/messages/{message_id}/reply", status_code=204)
def save_reply(message_id: int, body: GeminiReplyIn):
    extension.touch()
    with SessionLocal.begin() as s:
        outbox.save_reply(s, message_id, body.text, body.chat_url)
    reply_received.set()


@router.post("/messages/{message_id}/too-long", status_code=204)
def send_shorter(message_id: int, body: TooLongIn):
    extension.touch()
    with SessionLocal.begin() as s:
        outbox.send_shorter(s, message_id, body.limit)
    message_queued.set()


@router.post("/messages/{message_id}/failure", status_code=204)
def report_failure(message_id: int, body: FailureIn):
    extension.touch()
    with SessionLocal.begin() as s:
        outbox.report_failure(s, message_id, body.reason, body.sent, body.detail)


def _claim() -> dict | None:
    with SessionLocal.begin() as s:
        return outbox.claim(s)
