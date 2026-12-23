"""Entry point run inside Blender:

    blender -b --factory-startup --python worker.py -- <job.json> <output directory>

Always writes result.json, even on failure.
"""

import json
import os
import sys
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from studio.errors import BuildError  # noqa: E402
from studio.pipeline import run_job  # noqa: E402


def execute(job_path, out_dir):
    try:
        with open(job_path, encoding="utf-8") as file:
            return run_job(json.load(file), out_dir)
    except BuildError as exc:
        return {"ok": False, "error": str(exc)}
    except Exception as exc:
        traceback.print_exc()
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def main():
    job_path, out_dir = sys.argv[sys.argv.index("--") + 1 :][:2]
    result = execute(job_path, out_dir)
    with open(os.path.join(out_dir, "result.json"), "w", encoding="utf-8") as file:
        json.dump(result, file, ensure_ascii=False, indent=2)


main()
