"""Automatic run tables: runs, messages for the extension and settings of each project folder."""

from datetime import datetime

from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.dialects.mysql import LONGTEXT
from sqlalchemy.orm import Mapped, mapped_column

from .models import Base, now


class WorkspaceSettings(Base):
    __tablename__ = "workspace_settings"

    workspace: Mapped[str] = mapped_column(String(500), primary_key=True)
    commands: Mapped[list] = mapped_column(default=list)


class AutoRun(Base):
    """From one user message until the work stops."""

    __tablename__ = "auto_runs"

    id: Mapped[int] = mapped_column(primary_key=True)
    session_id: Mapped[int] = mapped_column(ForeignKey("agent_sessions.id"), index=True)
    # running | paused | locked | stopped | done
    status: Mapped[str] = mapped_column(String(16), default="running", index=True)
    phase: Mapped[str] = mapped_column(String(16), default="work")  # work | review
    reason: Mapped[str] = mapped_column(String(32), default="")
    detail: Mapped[str] = mapped_column(Text, default="")
    first_turn: Mapped[int]
    sends: Mapped[int] = mapped_column(default=0)
    max_sends: Mapped[int]
    repairs: Mapped[int] = mapped_column(default=0)
    reminded: Mapped[bool] = mapped_column(default=False)
    # Git commit holding the files as they were, None outside git
    snapshot: Mapped[str | None] = mapped_column(String(64))
    chat_url: Mapped[str | None] = mapped_column(String(500))
    created_at: Mapped[datetime] = mapped_column(default=now)
    finished_at: Mapped[datetime | None]


class GeminiMessage(Base):
    """One prompt for the extension to send. It may only be sent once."""

    __tablename__ = "gemini_messages"

    id: Mapped[int] = mapped_column(primary_key=True)
    run_id: Mapped[int] = mapped_column(ForeignKey("auto_runs.id"), index=True)
    turn_id: Mapped[int] = mapped_column(ForeignKey("agent_turns.id"))
    text: Mapped[str] = mapped_column(LONGTEXT)
    chat_url: Mapped[str | None] = mapped_column(String(500))
    # queued | claimed | sending | sent | answered | handled | failed
    status: Mapped[str] = mapped_column(String(16), default="queued", index=True)
    # Only read the reply of a prompt that was already sent
    collect: Mapped[bool] = mapped_column(default=False)
    reply: Mapped[str | None] = mapped_column(LONGTEXT)
    changed_at: Mapped[datetime] = mapped_column(default=now)
