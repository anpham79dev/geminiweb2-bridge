"""Confine the agent to the folder the user chose and block secret files."""

from fnmatch import fnmatch
from pathlib import Path

from .errors import ToolError

SECRET_PATTERNS = (
    ".env", ".env.*", "*.pem", "*.key", "*.pfx", "*.p12", "*.kdbx", "id_rsa*", "id_ed25519*",
    "credentials*", "secrets.*", ".npmrc", ".pypirc", ".netrc", ".git-credentials",
)  # fmt: skip
SECRET_EXCEPTIONS = (".env.example", ".env.sample", ".env.template")
PRIVATE_DIRS = {".git", ".ssh", ".aws", ".gnupg"}


def check_workspace(text: str) -> Path:
    path = Path(text.strip().strip('"'))
    if not path.is_absolute() or not path.is_dir():
        raise ValueError("Folder does not exist, enter the full path")
    path = path.resolve()
    if path == Path(path.anchor) or path == Path.home():
        raise ValueError("Choose a project folder, not a whole drive or your user folder")
    return path


def is_secret(name: str) -> bool:
    name = name.lower()
    return name not in SECRET_EXCEPTIONS and any(fnmatch(name, pattern) for pattern in SECRET_PATTERNS)


def is_private(relative: Path) -> bool:
    return is_secret(relative.name) or any(part.lower() in PRIVATE_DIRS for part in relative.parts)


class Workspace:
    def __init__(self, root: str | Path):
        self.root = Path(root).resolve()

    def resolve(self, text: str) -> Path:
        """Turn Gemini's path into a real path, following symlinks before checking it."""
        # A ':' means a drive or a hidden NTFS data stream
        parts = text.replace("\\", "/").split("/")
        if ":" in text or any(part not in (".", "..") and part.endswith((".", " ")) for part in parts):
            raise ToolError(f"invalid path: {text}")
        path = (self.root / text).resolve()
        if not path.is_relative_to(self.root):
            raise ToolError(f"path is outside the project: {text}")
        if is_private(path.relative_to(self.root)):
            raise ToolError(f"access to secret or internal files is not allowed: {text}")
        return path

    def relative(self, path: Path) -> str:
        return path.relative_to(self.root).as_posix()
