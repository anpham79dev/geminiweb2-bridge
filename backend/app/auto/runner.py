"""Background thread that handles replies and watches for stuck messages."""

import logging
import threading

from ..database import AutoRun, SessionLocal
from .presence import message_queued, reply_received
from .status import pause
from .steps import handle_next_reply
from .watchdog import check_waiting_message

log = logging.getLogger("studio.auto")
CHECK_SECONDS = 5


class Runner:
    def __init__(self) -> None:
        self._stopping = threading.Event()
        self._thread = threading.Thread(target=self._loop, name="auto-runner", daemon=True)

    def start(self) -> None:
        self._thread.start()

    def stop(self) -> None:
        self._stopping.set()
        reply_received.set()

    def _loop(self) -> None:
        while not self._stopping.is_set():
            reply_received.clear()
            try:
                self._work()
            except Exception:
                log.exception("Automatic run failed")
                _pause_after_error()
            reply_received.wait(CHECK_SECONDS)

    def _work(self) -> None:
        while not self._stopping.is_set() and handle_next_reply():
            message_queued.set()
        check_waiting_message()


def _pause_after_error() -> None:
    try:
        with SessionLocal.begin() as s:
            for run in s.query(AutoRun).filter(AutoRun.status == "running"):
                pause(run, "internal", "Unexpected error, see the backend log")
    except Exception:
        log.exception("Could not pause the run")


runner = Runner()
