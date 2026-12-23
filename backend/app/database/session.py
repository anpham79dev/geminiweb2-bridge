"""MySQL connection."""

import time

from sqlalchemy import create_engine
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import sessionmaker

from ..config import DATABASE_URL
from .models import Base

RETRY_SECONDS = 2

engine = create_engine(DATABASE_URL, pool_pre_ping=True, pool_recycle=1800)
SessionLocal = sessionmaker(engine, expire_on_commit=False)


def init_db(wait_seconds: int = 60) -> None:
    """Wait for the MySQL container to be ready, then create any missing tables."""
    deadline = time.monotonic() + wait_seconds
    while True:
        try:
            Base.metadata.create_all(engine)
            return
        except OperationalError:
            if time.monotonic() > deadline:
                raise
            time.sleep(RETRY_SECONDS)
