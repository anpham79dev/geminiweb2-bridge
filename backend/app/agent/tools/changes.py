"""Prepare, apply and undo file changes."""

from dataclasses import dataclass
from difflib import unified_diff
from pathlib import Path

from ..actions import CreateFile, DeleteFile, EditFile
from ..errors import ToolError
from ..secret_scan import REMOVED
from ..workspace import Workspace
from .text_files import match_newlines, read_text, to_unix, write_text


@dataclass
class Change:
    before: str | None
    after: str | None
    diff: str


def prepare(workspace: Workspace, action: EditFile | CreateFile | DeleteFile) -> Change:
    """Compute the new content and diff without writing anything to disk."""
    path = workspace.resolve(action.path)
    if isinstance(action, CreateFile):
        if path.exists():
            raise ToolError(f"{action.path} already exists, use edit_file")
        before, after = None, action.content
    elif isinstance(action, DeleteFile):
        before, after = read_text(path), None
    else:
        before = read_text(path)
        after = _apply_edits(action, before)
    _require_no_placeholder(action.path, before, after)
    return Change(before, after, _diff(action.path, before, after))


def write_change(workspace: Workspace, path: str, expected: str | None, content: str | None) -> None:
    """Write only if the file on disk is unchanged since the diff was made. content=None deletes the file."""
    target = workspace.resolve(path)
    if _current(target) != expected:
        raise ToolError(f"{path} has changed since the diff was made, so it was not overwritten")
    if content is None:
        target.unlink()
    else:
        write_text(target, content)


def _require_no_placeholder(path: str, before: str | None, after: str | None) -> None:
    """Gemini saw a placeholder instead of the secret, writing it back would lose the real value."""
    if (after or "").count(REMOVED) > (before or "").count(REMOVED):
        raise ToolError(f"{path}: {REMOVED} stands for a hidden secret and cannot be written to a file")


def _current(path: Path) -> str | None:
    return read_text(path) if path.exists() else None


def _apply_edits(action: EditFile, original: str) -> str:
    text = to_unix(original)
    for index, edit in enumerate(action.edits, 1):
        old = to_unix(edit.old_text)
        count = text.count(old)
        if count != 1:
            problem = "not found" if count == 0 else f"appears {count} times"
            raise ToolError(f"{action.path}, edit {index}: old_text {problem}. Reread the file and use a unique snippet.")
        text = text.replace(old, to_unix(edit.new_text))
    result = match_newlines(text, original)
    if result == original:
        raise ToolError(f"{action.path}: the edit changes nothing")
    return result


def _diff(path: str, before: str | None, after: str | None) -> str:
    old, new = (to_unix(text or "").split("\n") if text else [] for text in (before, after))
    names = ("/dev/null" if before is None else path, "/dev/null" if after is None else path)
    return "\n".join(unified_diff(old, new, *names, lineterm=""))
