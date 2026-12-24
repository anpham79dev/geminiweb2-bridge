"""Run git without touching the user's branch, index or working files."""

import os
import subprocess
from pathlib import Path

from ..processes import NO_WINDOW

TIMEOUT_SECONDS = 60
# Snapshot commits need an author even if git is not configured
IDENTITY = {
    f"GIT_{role}_{field}": value
    for role in ("AUTHOR", "COMMITTER")
    for field, value in (("NAME", "Gemini Bridge"), ("EMAIL", "gemini-bridge@localhost"))
}


# Store and restore exact bytes: no line ending conversion and no filters from .gitattributes
EMPTY_TREE = "4b825dc642cb6eb9a060e54bf8d69288fbee4904"
EXACT = ("--literal-pathspecs", f"--attr-source={EMPTY_TREE}", "-c", "core.autocrlf=false", "-c", "core.safecrlf=false")


class GitError(Exception):
    pass


def git(root: Path, *arguments: str, index: Path | None = None) -> bytes:
    env = {**os.environ, **IDENTITY, **({"GIT_INDEX_FILE": str(index)} if index else {})}
    command = ["git", "-C", str(root), *EXACT, *arguments]
    try:
        done = subprocess.run(command, capture_output=True, timeout=TIMEOUT_SECONDS, env=env, creationflags=NO_WINDOW)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise GitError(str(exc)) from None
    if done.returncode:
        raise GitError(done.stderr.decode("utf-8", "replace").strip())
    return done.stdout


def git_text(root: Path, *arguments: str, index: Path | None = None) -> str:
    return git(root, *arguments, index=index).decode("utf-8", "replace").strip()
