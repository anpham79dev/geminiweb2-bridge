"""Data sent by the Chrome extension."""

from typing import Annotated, Literal

from pydantic import BaseModel, Field, StringConstraints

ChatUrl = Annotated[str, StringConstraints(pattern=r"^https://gemini\.google\.com/", max_length=500)]
# Why a message could not be delivered or read
FailureReason = Literal["blocked", "signed_out", "wrong_account", "wrong_model", "layout", "uncertain", "slow"]


class ProgressIn(BaseModel):
    status: Literal["sending", "sent"]
    chat_url: ChatUrl | None = None


class GeminiReplyIn(BaseModel):
    text: Annotated[str, StringConstraints(min_length=1, max_length=5_000_000)]
    chat_url: ChatUrl | None = None


class TooLongIn(BaseModel):
    limit: int = Field(ge=1000, le=1_000_000)


class FailureIn(BaseModel):
    reason: FailureReason
    sent: bool
    detail: Annotated[str, StringConstraints(max_length=5000)] = ""
