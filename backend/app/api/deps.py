from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from ..database import SessionLocal


def _session():
    with SessionLocal.begin() as session:
        yield session


# scope="function": commit before returning the result to the browser
Db = Annotated[Session, Depends(_session, scope="function")]
