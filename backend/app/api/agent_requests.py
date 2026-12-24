"""Agent request data."""

from typing import Annotated, Literal

from pydantic import BaseModel, Field, StringConstraints

Mode = Literal["ask", "edit", "auto"]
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


class CommandsIn(BaseModel):
    workspace: Annotated[str, StringConstraints(min_length=1, max_length=1000)]
    commands: list[Annotated[str, StringConstraints(max_length=1000)]] = Field(max_length=50)


class ResumeIn(BaseModel):
    send_again: bool = False


class RestoreIn(BaseModel):
    paths: list[Annotated[str, StringConstraints(min_length=1, max_length=500)]] = Field(min_length=1, max_length=2000)
