"""Whether the extension is connected, and signals that wake up waiting threads."""

import threading
import time

OFFLINE_AFTER = 60


class Presence:
    def __init__(self) -> None:
        self._seen = 0.0

    def touch(self) -> None:
        self._seen = time.monotonic()

    def is_online(self) -> bool:
        return self._seen > 0 and time.monotonic() - self._seen < OFFLINE_AFTER


extension = Presence()
message_queued = threading.Event()
reply_received = threading.Event()
