"""List files, skipping libraries, build output and secret files."""

import os
import subprocess
from collections.abc import Iterator
from pathlib import Path

from ..errors import ToolError
from ..workspace import Workspace, is_private

MAX_FILES = 800
IGNORED_DIRS = {
    "node_modules", ".venv", "venv", "vendor", "__pycache__", "dist", "build", "target", "coverage",
    ".next", ".nuxt", ".idea", ".vs", ".gradle", ".cache", ".pytest_cache", "bin", "obj",
}  # fmt: skip
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)


def list_files(workspace: Workspace, path: str = ".") -> str:
    folder = workspace.resolve(path)
    if not folder.is_dir():
        raise ToolError(f"not a folder: {path}")
    names = sorted(workspace.relative(p) for p in iter_files(workspace) if p.is_relative_to(folder))
    if not names:
        return "(no files)"
    extra = len(names) - MAX_FILES
    return "\n".join(names[:MAX_FILES]) + (f"\n… and {extra} more files" if extra > 0 else "")


def iter_files(workspace: Workspace) -> Iterator[Path]:
    candidates = _git_files(workspace.root)
    for path in _walk(workspace.root) if candidates is None else candidates:
        if not is_private(path.relative_to(workspace.root)) and path.is_file() and not path.is_symlink():
            yield path


def _git_files(root: Path) -> list[Path] | None:
    """Use git when available, to respect .gitignore. None if this is not a repo."""
    command = ["git", "-C", str(root), "ls-files", "-z", "--cached", "--others", "--exclude-standard"]
    try:
        output = subprocess.run(command, capture_output=True, timeout=20, creationflags=NO_WINDOW)
    except (OSError, subprocess.TimeoutExpired):
        return None
    if output.returncode != 0:
        return None
    names = {name for name in output.stdout.decode("utf-8", "replace").split("\0") if name}
    return [root / name for name in names]


def _walk(root: Path) -> Iterator[Path]:
    for folder, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d.lower() not in IGNORED_DIRS]
        yield from (Path(folder) / name for name in files)
