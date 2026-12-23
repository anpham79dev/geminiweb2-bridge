"""Read and write text files, preserving line endings and BOM."""

from pathlib import Path

from ..errors import ToolError

MAX_BYTES = 1_000_000
BOM = b"\xef\xbb\xbf"


def read_text(path: Path) -> str:
    """Return the original content, including \\r\\n."""
    if not path.is_file():
        raise ToolError(f"file not found: {path.name}")
    if path.stat().st_size > MAX_BYTES:
        raise ToolError(f"file is too large: {path.name}")
    data = path.read_bytes()
    if b"\0" in data:
        raise ToolError(f"not a text file: {path.name}")
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        raise ToolError(f"file is not UTF-8: {path.name}") from None


def write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(content.encode("utf-8"))


def to_unix(text: str) -> str:
    return text.replace("\r\n", "\n")


def match_newlines(text: str, original: str) -> str:
    """Write back with \\r\\n if the original file used \\r\\n."""
    text = to_unix(text)
    return text.replace("\n", "\r\n") if "\r\n" in original else text
