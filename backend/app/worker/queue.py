"""Background thread that builds models, one job at a time."""

import logging
import threading

from ..storage import MODEL_FILE, create_version_dir, file_hash
from . import jobs
from .blender import run_blender
from .errors import JobError
from .scoring import find_leftover_primitives
from .sheets import build_sheets

log = logging.getLogger("studio.worker")
IDLE_SECONDS = 10


class Worker:
    def __init__(self) -> None:
        self._wake = threading.Event()
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._loop, name="blender-worker", daemon=True)

    def start(self) -> None:
        jobs.requeue_interrupted()
        self._thread.start()

    def stop(self) -> None:
        self._stop.set()
        self._wake.set()

    def notify(self) -> None:
        """Signal a new job; call after the transaction has committed."""
        self._wake.set()

    def _loop(self) -> None:
        while not self._stop.is_set():
            self._wake.clear()
            if not self._try_next():
                self._wake.wait(IDLE_SECONDS)

    def _try_next(self) -> bool:
        """Return False when there is no work or MySQL is temporarily unresponsive."""
        try:
            claimed = jobs.claim_next()
            if claimed is None:
                return False
            self._process(claimed)
            return True
        except Exception:
            log.exception("Worker loop error")
            return False

    def _process(self, claimed: jobs.ClaimedJob) -> None:
        try:
            output = _build(claimed)
        except Exception as exc:
            if not isinstance(exc, JobError):
                log.exception("Job %s failed", claimed.id)
            jobs.fail(claimed, exc)
        else:
            jobs.complete(claimed, output)


def _build(claimed: jobs.ClaimedJob) -> jobs.BuildOutput:
    version = claimed.version
    folder = create_version_dir(version)
    result = run_blender(claimed.payload, folder)
    report = {
        "metrics": result["metrics"],
        "findings": result["findings"] + find_leftover_primitives(version.scene, version.stage),
        "sheets": build_sheets(folder, result["images"]),
    }
    return jobs.BuildOutput(report=report, sha256=file_hash(folder / MODEL_FILE))


worker = Worker()
