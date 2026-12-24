"""Undo a run, and compare or restore files from its snapshot."""

from dataclasses import asdict
from pathlib import Path

from ..agent import review
from ..agent.actions import FILE_CHANGES
from ..agent.errors import ToolError
from ..agent.queries import get_session
from ..database import SessionLocal
from ..services.errors import Conflict
from .git import GitError
from .queries import require_run, run_actions
from .snapshot import changed_files, restore_file

ENDED = ("paused", "locked", "stopped", "done")


def undo_all(session_id: int) -> list[str]:
    """Undo the run's file changes, newest first. Return the files changed since, which are left alone."""
    kept = []
    for action_id, path in _applied_changes(session_id):
        try:
            review.undo(action_id)
        except Conflict:
            kept.append(path)
    return sorted(set(kept))


def list_changes(session_id: int) -> list[dict]:
    """Files that differ from the snapshot, whoever changed them."""
    by_gemini = {path.replace("\\", "/").removeprefix("./") for _, path in _applied_changes(session_id)}
    root, snapshot = _snapshot(session_id)
    try:
        return [{**asdict(file), "by_gemini": file.path in by_gemini} for file in changed_files(root, snapshot)]
    except GitError as exc:
        raise Conflict(f"Could not compare with the snapshot: {exc}") from None


def restore(session_id: int, paths: list[str]) -> None:
    root, snapshot = _snapshot(session_id)
    try:
        for path in paths:
            restore_file(root, snapshot, path)
    except (GitError, ToolError, OSError) as exc:
        raise Conflict(f"Could not restore: {exc}") from None


def _applied_changes(session_id: int) -> list[tuple[int, str]]:
    with SessionLocal() as s:
        run = require_run(s, session_id, *ENDED)
        actions = run_actions(run, get_session(s, session_id))
        return [(a.id, a.payload["path"]) for a in reversed(actions) if a.type in FILE_CHANGES and a.status == "done"]


def _snapshot(session_id: int) -> tuple[Path, str]:
    with SessionLocal() as s:
        run = require_run(s, session_id, *ENDED)
        if run.snapshot is None:
            raise Conflict("There is no snapshot because the project does not use git")
        return Path(get_session(s, session_id).workspace), run.snapshot
