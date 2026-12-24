"""Save the project's files in git before a run, and compare or restore them afterwards."""

import tempfile
from dataclasses import dataclass
from pathlib import Path

from ..agent.workspace import Workspace, is_private
from .git import GitError, git, git_text

REF_PREFIX = "refs/gemini-bridge/session-"


@dataclass
class ChangedFile:
    path: str
    status: str  # A added | M modified | D deleted since the snapshot
    diff: str


def is_git_project(root: Path) -> bool:
    try:
        return git_text(root, "rev-parse", "--is-inside-work-tree") == "true"
    except GitError:
        return False


def take_snapshot(root: Path, session_id: int) -> str | None:
    """Return the snapshot commit, None outside git. The ref keeps git from cleaning it up."""
    if not is_git_project(root):
        return None
    commit = git_text(root, "commit-tree", _write_tree(root), "-m", "Before a Gemini Bridge run")
    git(root, "update-ref", f"{REF_PREFIX}{session_id}-{commit[:12]}", commit)
    return commit


def changed_files(root: Path, snapshot: str) -> list[ChangedFile]:
    current = _write_tree(root)
    fields = git_text(root, "diff", "--name-status", "--no-renames", "--relative", "-z", snapshot, current).split("\0")
    pairs = zip(fields[1::2], fields[::2])
    return [
        ChangedFile(path, status, git_text(root, "diff", "--no-ext-diff", "--no-renames", "--relative", snapshot, current, "--", path))
        for path, status in pairs
        if not is_private(Path(path))
    ]


def restore_file(root: Path, snapshot: str, path: str) -> None:
    target = Workspace(root).resolve(path)
    if git_text(root, "ls-tree", snapshot, "--", path):
        content = git(root, "cat-file", "blob", f"{snapshot}:./{path}")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content)
    else:
        target.unlink(missing_ok=True)


def _write_tree(root: Path) -> str:
    """Store the current files, including uncommitted and new ones, through a temporary index."""
    with tempfile.TemporaryDirectory() as folder:
        index = Path(folder) / "index"
        if _has_commits(root):
            # Tracked files stay included even when .gitignore matches them
            git(root, "read-tree", "HEAD", index=index)
        git(root, "add", "--all", "--", ".", index=index)
        return git_text(root, "write-tree", index=index)


def _has_commits(root: Path) -> bool:
    try:
        git(root, "rev-parse", "--verify", "HEAD")
        return True
    except GitError:
        return False
