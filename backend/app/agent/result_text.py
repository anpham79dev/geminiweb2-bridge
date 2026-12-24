"""Describe actions and their results to Gemini."""

from ..database import AgentAction, AgentTurn
from .prompt_limits import Cut

STATUS_TEXT = {
    "pending": "not approved yet",
    "running": "running",
    "done": "done",
    "failed": "failed",
    "rejected": "rejected by the user",
    "skipped": "skipped, not run",
    "undone": "undone by the user",
}


def results_text(actions: list[AgentAction], cut: Cut) -> str:
    return "\n\n".join(_result(action, cut) for action in actions)


def history_entry(turn: AgentTurn, cut: Cut) -> str:
    lines = [f"[Turn {turn.number}]"]
    if turn.user_message:
        lines.append(f"User: {turn.user_message}")
    lines.append(f"You: {turn.reply_message}")
    lines.append(results_text(turn.actions, cut))
    return "\n".join(line for line in lines if line)


def _result(action: AgentAction, cut: Cut) -> str:
    target = action.payload.get("path") or action.payload.get("text") or action.payload.get("command") or ""
    text = cut.command(action.result) if action.type == "run_command" else cut.read(action.result)
    return f"## {action.type} {target} → {STATUS_TEXT[action.status]}\n{text}".strip()
