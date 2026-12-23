"""Settings read from .env in the root folder."""

import os
import shutil
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import URL

ROOT = Path(__file__).resolve().parents[2]
load_dotenv(ROOT / ".env")

DATA_DIR = ROOT / "data"
PROJECTS_DIR = DATA_DIR / "projects"
WORKER_SCRIPT = ROOT / "blender" / "worker.py"
FRONTEND_DIST = ROOT / "frontend" / "dist"

APP_HOST = "127.0.0.1"
APP_PORT = int(os.getenv("APP_PORT") or 8787)
BLENDER_TIMEOUT = int(os.getenv("BLENDER_TIMEOUT") or 600)

DATABASE_URL = URL.create(
    "mysql+pymysql",
    username=os.getenv("MYSQL_USER", "studio"),
    password=os.getenv("MYSQL_PASSWORD", ""),
    host=os.getenv("MYSQL_HOST", "127.0.0.1"),
    port=int(os.getenv("MYSQL_PORT") or 3309),
    database=os.getenv("MYSQL_DATABASE", "ai_3d_studio"),
    query={"charset": "utf8mb4"},
)


def find_blender() -> str | None:
    if configured := os.getenv("BLENDER_PATH"):
        return configured if Path(configured).is_file() else None
    if found := shutil.which("blender"):
        return found
    candidates: list[Path] = []
    for base in (os.getenv("ProgramFiles", r"C:\Program Files"), r"D:\Program Files"):
        candidates += Path(base, "Blender Foundation").glob("Blender */blender.exe")
    # Prefer 4.5 LTS, then the newest version
    candidates.sort(key=lambda p: ("4.5" in p.parent.name, p.parent.name), reverse=True)
    return str(candidates[0]) if candidates else None
