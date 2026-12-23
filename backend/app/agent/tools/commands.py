"""Run commands in the project, only after the user approves."""

import os
import subprocess
import tempfile

from ..errors import ToolError
from ..workspace import Workspace

TIMEOUT_SECONDS = 180
MAX_OUTPUT = 20_000
# The tool's own variables, not to be exposed to project commands
PRIVATE_ENV_PREFIXES = ("MYSQL_",)
FLAGS = getattr(subprocess, "CREATE_NO_WINDOW", 0)
UTF8_OUTPUT = "[Console]::OutputEncoding=[Text.Encoding]::UTF8;"


def run_command(workspace: Workspace, command: str) -> tuple[bool, str]:
    """Return (success, result). A failed command still has a result for Gemini to read."""
    # Write to a temp file: a surviving child process cannot hold the pipe and hang the tool
    with tempfile.TemporaryFile() as output:
        code = _execute(_shell(command), workspace, output)
        output.seek(0)
        text = output.read().decode("utf-8", "replace").replace("\r\n", "\n").strip()
    if len(text) > MAX_OUTPUT:
        text = "… (beginning truncated)\n" + text[-MAX_OUTPUT:]
    status = f"exit code {code}" if code is not None else f"stopped after {TIMEOUT_SECONDS} seconds"
    return code == 0, f"{status}\n{text}".strip()


def _shell(command: str) -> list[str]:
    if os.name != "nt":
        return ["sh", "-c", command]
    # A failing external command does not make PowerShell return an error code by itself
    script = f"{UTF8_OUTPUT}\n{command}\nif (-not $?) {{ if ($LASTEXITCODE) {{ exit $LASTEXITCODE }}; exit 1 }}"
    return ["powershell", "-NoProfile", "-NonInteractive", "-Command", script]


def _execute(command: list[str], workspace: Workspace, output) -> int | None:
    try:
        process = subprocess.Popen(
            command,
            cwd=workspace.root,
            env=_clean_env(),
            stdin=subprocess.DEVNULL,
            stdout=output,
            stderr=subprocess.STDOUT,
            creationflags=FLAGS,
        )
    except OSError as exc:
        raise ToolError(f"could not run the command: {exc}") from None
    try:
        return process.wait(TIMEOUT_SECONDS)
    except subprocess.TimeoutExpired:
        _kill_tree(process)
        return None


def _kill_tree(process: subprocess.Popen) -> None:
    if os.name == "nt":
        subprocess.run(["taskkill", "/PID", str(process.pid), "/T", "/F"], capture_output=True, creationflags=FLAGS)
    process.kill()
    process.wait()


def _clean_env() -> dict[str, str]:
    return {k: v for k, v in os.environ.items() if not k.upper().startswith(PRIVATE_ENV_PREFIXES)}
