"""Material gathered for the first prompt, so Gemini needs fewer turns to get started."""

import re

from .errors import ToolError
from .tools.listing import iter_files
from .tools.reading import read_file
from .workspace import Workspace

NOTE_FILES = ("AGENTS.md", "GEMINI.md", "CLAUDE.md", "CONTRIBUTING.md", "README.md")
MAX_NOTE_CHARS = 8_000
MAX_NOTES = 2
MAX_MENTIONED = 6
MAX_MENTIONED_CHARS = 40_000


def project_notes(workspace: Workspace) -> str:
    """Conventions and commands the project already documents."""
    found = [name for name in NOTE_FILES if (workspace.root / name).is_file()][:MAX_NOTES]
    return "\n\n".join(_read(workspace, name)[:MAX_NOTE_CHARS] for name in found)


def mentioned_files(workspace: Workspace, message: str) -> str:
    """Files the user names, by path or by file name."""
    words = {word.strip(".,:;").replace("\\", "/").lower() for word in re.split(r"[\s\"'`()]+", message)}
    names = [workspace.relative(path) for path in iter_files(workspace)]
    matches = [name for name in names if name.lower() in words or name.rsplit("/", 1)[-1].lower() in words]
    return "\n\n".join(_read(workspace, name) for name in matches[:MAX_MENTIONED])[:MAX_MENTIONED_CHARS]


def _read(workspace: Workspace, name: str) -> str:
    try:
        return read_file(workspace, name, 1, None)
    except (ToolError, OSError):
        return ""
