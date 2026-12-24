"""Change the status of a run."""

from ..database import AutoRun, now


def pause(run: AutoRun, reason: str, detail: str = "") -> None:
    """Can be resumed. Nothing more is sent until then."""
    run.status, run.reason, run.detail = "paused", reason, detail


def lock_all(run: AutoRun, reason: str, detail: str = "") -> None:
    """No session may run until the user unlocks this one."""
    run.status, run.reason, run.detail = "locked", reason, detail


def finish(run: AutoRun, status: str, reason: str = "", detail: str = "") -> None:
    run.status, run.reason, run.detail, run.finished_at = status, reason, detail, now()


def set_running(run: AutoRun) -> None:
    run.status, run.reason, run.detail, run.finished_at = "running", "", "", None
