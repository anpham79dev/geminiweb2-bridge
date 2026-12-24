"""Agent request data."""

from typing import Annotated, Literal

from pydantic import BaseModel, StringConstraints

Mode = Literal["ask", "edit"]
Message = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=50_000)]


class SessionIn(BaseModel):
    workspace: Annotated[str, StringConstraints(min_length=1, max_length=1000)]
    mode: Mode = "edit"
    message: Message


class ModeIn(BaseModel):
    mode: Mode


class MessageIn(BaseModel):
    text: Message


class AgentReplyIn(BaseModel):
    text: Annotated[str, StringConstraints(min_length=1, max_length=5_000_000)]


class RejectIn(BaseModel):
    reason: Annotated[str, StringConstraints(max_length=5000)] = ""
