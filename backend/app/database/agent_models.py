"""Coding agent tables: sessions, turns and actions."""

from datetime import datetime

from sqlalchemy import ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.dialects.mysql import LONGTEXT
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .models import Base, now


class AgentSession(Base):
    __tablename__ = "agent_sessions"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(120))
    workspace: Mapped[str] = mapped_column(String(1000))
    mode: Mapped[str] = mapped_column(String(8), default="edit")  # ask | edit | auto
    created_at: Mapped[datetime] = mapped_column(default=now)
    updated_at: Mapped[datetime] = mapped_column(default=now, onupdate=now)

    turns: Mapped[list["AgentTurn"]] = relationship(order_by="AgentTurn.number", back_populates="session")


class AgentTurn(Base):
    """One prompt sent to Gemini and the reply received. No reply_status yet means waiting for a paste."""

    __tablename__ = "agent_turns"
    __table_args__ = (UniqueConstraint("session_id", "number"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    session_id: Mapped[int] = mapped_column(ForeignKey("agent_sessions.id"), index=True)
    number: Mapped[int]
    user_message: Mapped[str] = mapped_column(LONGTEXT, default="")
    raw_reply: Mapped[str | None] = mapped_column(LONGTEXT)
    reply_status: Mapped[str | None] = mapped_column(String(16))  # continue | question | done
    reply_message: Mapped[str] = mapped_column(LONGTEXT, default="")
    plan: Mapped[list] = mapped_column(default=list)
    error: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(default=now)

    session: Mapped[AgentSession] = relationship(back_populates="turns")
    actions: Mapped[list["AgentAction"]] = relationship(order_by="AgentAction.position", back_populates="turn")


class AgentAction(Base):
    __tablename__ = "agent_actions"

    id: Mapped[int] = mapped_column(primary_key=True)
    turn_id: Mapped[int] = mapped_column(ForeignKey("agent_turns.id"), index=True)
    position: Mapped[int]
    type: Mapped[str] = mapped_column(String(24))
    payload: Mapped[dict]
    # pending | running | done | failed | rejected | skipped | undone
    status: Mapped[str] = mapped_column(String(16), default="pending", index=True)
    result: Mapped[str] = mapped_column(LONGTEXT, default="")
    diff: Mapped[str] = mapped_column(LONGTEXT, default="")
    # Content before and after the edit, None means the file does not exist
    before: Mapped[str | None] = mapped_column(LONGTEXT)
    after: Mapped[str | None] = mapped_column(LONGTEXT)

    turn: Mapped[AgentTurn] = relationship(back_populates="actions")
