"""Test database and temporary projects."""

import os
import subprocess
import tempfile
import unittest
from pathlib import Path

from sqlalchemy import create_engine, text
from sqlalchemy.exc import OperationalError

from app.config import DATABASE_URL
from app.database import SessionLocal, engine, init_db
from app.database.models import Base

from . import TEST_DATABASE


def create_test_database() -> None:
    url = DATABASE_URL.set(username="root", password=os.getenv("MYSQL_ROOT_PASSWORD", ""), database="mysql")
    root = create_engine(url)
    try:
        with root.begin() as connection:
            connection.execute(text(f"CREATE DATABASE IF NOT EXISTS {TEST_DATABASE}"))
            connection.execute(text(f"GRANT ALL ON {TEST_DATABASE}.* TO :user"), {"user": DATABASE_URL.username})
    except OperationalError as exc:
        raise unittest.SkipTest(f"MySQL is not available: {exc.orig}") from None
    finally:
        root.dispose()


class DatabaseTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        assert engine.url.database == TEST_DATABASE
        create_test_database()
        init_db()

    @classmethod
    def tearDownClass(cls):
        engine.dispose()

    def setUp(self):
        with SessionLocal.begin() as s:
            for table in reversed(Base.metadata.sorted_tables):
                s.execute(table.delete())


class TemporaryProject:
    """A folder with a few files, in git unless told otherwise."""

    def __init__(self, test: unittest.TestCase, files: dict[str, str], use_git: bool = True):
        folder = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        test.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve()
        for name, content in files.items():
            self.write(name, content)
        if use_git:
            self.git("init", "-q")
            self.git("add", "-A")
            self.git("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "first")

    def git(self, *arguments: str) -> str:
        return subprocess.run(["git", "-C", self.root, *arguments], check=True, capture_output=True, text=True).stdout

    def read(self, name: str) -> str:
        return (self.root / name).read_bytes().decode()

    def write(self, name: str, content: str) -> None:
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content.encode())
