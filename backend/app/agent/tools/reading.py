"""Read-only tools: view files and search text."""

from ..errors import ToolError
from ..workspace import Workspace
from .glob_match import compile_glob
from .listing import iter_files
from .text_files import read_text, to_unix

MAX_CHARS = 40_000
MAX_MATCHES = 100
MAX_LINE = 240


def read_file(workspace: Workspace, path: str, start_line: int, end_line: int | None) -> str:
    lines = to_unix(read_text(workspace.resolve(path))).split("\n")
    if start_line > len(lines):
        raise ToolError(f"{path} has only {len(lines)} lines")
    end = min(end_line or len(lines), len(lines))
    body = "\n".join(lines[start_line - 1 : end])
    if len(body) > MAX_CHARS:
        body = body[:MAX_CHARS] + "\n… (truncated, continue reading with start_line and end_line)"
    return f"{path}, lines {start_line}-{end} of {len(lines)}:\n{body}"


def search(workspace: Workspace, text: str, glob: str) -> str:
    is_match = compile_glob(glob)
    matches: list[str] = []
    searched = 0
    for path in iter_files(workspace):
        name = workspace.relative(path)
        if not is_match(name):
            continue
        searched += 1
        matches.extend(_search_file(path, name, text.lower()))
        if len(matches) >= MAX_MATCHES:
            return "\n".join(matches[:MAX_MATCHES]) + f"\n… stopped at {MAX_MATCHES} results"
    return "\n".join(matches) or f"No matches found in {searched} files."


def _search_file(path, name: str, needle: str) -> list[str]:
    try:
        lines = to_unix(read_text(path)).split("\n")
    except (ToolError, OSError):
        return []
    return [f"{name}:{i}: {line.strip()[:MAX_LINE]}" for i, line in enumerate(lines, 1) if needle in line.lower()]
