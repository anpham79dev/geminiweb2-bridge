"""Run Blender: one process per job, so a hang or crash does not affect the app."""

import json
import subprocess
from pathlib import Path

from ..config import BLENDER_TIMEOUT, WORKER_SCRIPT, find_blender
from .errors import JobError

LOG_FILE = "blender.log"
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)


def run_blender(payload: dict, folder: Path) -> dict:
    blender = find_blender()
    if not blender:
        raise JobError("Blender not found. Install Blender 4.5 LTS or set BLENDER_PATH in .env.")
    job_file, result_file = folder / "job.json", folder / "result.json"
    result_file.unlink(missing_ok=True)
    job_file.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
    _execute(_command(blender, job_file, folder), folder / LOG_FILE)
    return _read_result(result_file)


def _command(blender: str, job_file: Path, folder: Path) -> list[str]:
    return [blender, "-b", "--factory-startup", "--python", str(WORKER_SCRIPT), "--", str(job_file), str(folder)]


def _execute(command: list[str], log_file: Path) -> None:
    with open(log_file, "w", encoding="utf-8") as output:
        try:
            subprocess.run(
                command,
                stdin=subprocess.DEVNULL,
                stdout=output,
                stderr=subprocess.STDOUT,
                timeout=BLENDER_TIMEOUT,
                creationflags=NO_WINDOW,
            )
        except subprocess.TimeoutExpired:
            raise JobError(f"Blender ran longer than {BLENDER_TIMEOUT} seconds and was stopped.") from None


def _read_result(result_file: Path) -> dict:
    if not result_file.is_file():
        raise JobError(f"Blender stopped unexpectedly, see {result_file.with_name(LOG_FILE)}", retry=True)
    result = json.loads(result_file.read_text(encoding="utf-8"))
    if not result["ok"]:
        raise JobError(result["error"])
    return result
