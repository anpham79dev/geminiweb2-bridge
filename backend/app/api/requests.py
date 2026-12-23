"""API request data."""

from typing import Literal

from pydantic import BaseModel, Field

from ..domain.common import Stage

ReplyKind = Literal["initial", "revision", "critic"]
PromptKind = Literal["concept", "initial", "revision", "critic"]
MAX_NOTE = 5000


class ProjectIn(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    prompt: str = Field(min_length=1, max_length=5000)
    kind: Literal["hard", "organic"] = "hard"


class ProjectPatch(BaseModel):
    stage: Stage | None = None
    locked_parts: list[str] | None = Field(None, max_length=200)


class ReplyIn(BaseModel):
    kind: ReplyKind
    version_id: int | None = None
    text: str = Field(min_length=1, max_length=2_000_000)


class DecisionIn(BaseModel):
    approved: bool
    note: str = Field("", max_length=MAX_NOTE)
