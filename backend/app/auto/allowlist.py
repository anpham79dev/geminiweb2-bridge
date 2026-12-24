"""Commands that may run without approval, chosen by the user for each project folder."""

from fnmatch import fnmatch

from sqlalchemy.orm import Session

from ..database import WorkspaceSettings

# Editing one of these changes what an allowed command does
COMMAND_FILES = (
    "package.json", "makefile", "justfile", "taskfile.*", "pyproject.toml", "setup.py", "setup.cfg", "tox.ini",
    "noxfile.py", "pytest.ini", "conftest.py", "composer.json", "phpunit.xml*", "cargo.toml", "build.rs",
    "build.gradle*", "settings.gradle*", "pom.xml", "gemfile", "rakefile", "*.config.js", "*.config.ts", "*.config.mjs",
    "*.config.cjs", "*.config.mts", ".eslintrc*", "*.csproj", "*.targets", "*.props", "*.ps1", "*.sh", "*.bat", "*.cmd",
)  # fmt: skip


def get_commands(s: Session, workspace: str) -> list[str]:
    settings = s.get(WorkspaceSettings, workspace)
    return settings.commands if settings else []


def save_commands(s: Session, workspace: str, commands: list[str]) -> list[str]:
    cleaned = list(dict.fromkeys(line.strip() for line in commands if line.strip()))
    s.merge(WorkspaceSettings(workspace=workspace, commands=cleaned))
    return cleaned


def defines_commands(path: str) -> bool:
    name = path.replace("\\", "/").rsplit("/", 1)[-1].lower()
    return any(fnmatch(name, pattern) for pattern in COMMAND_FILES)
