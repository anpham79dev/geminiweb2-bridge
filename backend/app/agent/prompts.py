"""Agent prompts. The first turn or a new chat gets the full context, later turns only the results."""

from ..database import AgentAction, AgentSession, AgentTurn
from .tools.listing import list_files
from .workspace import Workspace

FORMAT = """\
Each turn, return exactly one ```json block and write nothing outside it:
{"message":"what to tell the user","plan":["step 1","step 2"],"actions":[...],"status":"continue|question|done"}

Actions:
- {"type":"list_files","path":"."}
- {"type":"read_file","path":"src/a.py","start_line":1,"end_line":200}  (omit end_line to read to the end)
- {"type":"search","text":"text to find","glob":"*.py"}
- {"type":"edit_file","path":"src/a.py","edits":[{"old_text":"old snippet","new_text":"new snippet"}]}
- {"type":"create_file","path":"src/b.py","content":"..."}
- {"type":"delete_file","path":"src/c.py"}
- {"type":"run_command","command":"npm test","reason":"why it is needed"}  (PowerShell on Windows, runs in the root folder)

status:
- continue: you need the action results before going on.
- question: you need an answer from the user.
- done: the work is finished or the question is answered. Actions may still be included."""

RULES = """\
- Read a file before editing it. Do not guess the content of files you have not read.
- Combine multiple actions in one turn, especially reads, to reduce round trips.
- Copy old_text verbatim from the file, long enough to appear exactly once. Only one changing action per file per turn.
- Stay within the scope of the request and follow the existing code style.
- Split code into files and functions by responsibility, do not pile everything in one place.
- After editing, run the project's relevant check command if there is one.
- The user approves each change. If an action is rejected, ask or change approach, do not repeat it as is.
- Write message and plan in the language the user writes in."""

MODES = {
    "ask": "Ask mode: only read code and answer. Use only list_files, read_file, search.",
    "edit": "Edit mode: you may propose file changes and run commands.",
}
HISTORY_RESULT_LIMIT = 1500


def build_prompt(session: AgentSession, turn: AgentTurn, fresh: bool) -> str:
    earlier = [t for t in session.turns if t.number < turn.number]
    if fresh or not earlier:
        return _full_prompt(session, turn, earlier)
    return _follow_up(session, turn, earlier[-1])


def _full_prompt(session: AgentSession, turn: AgentTurn, earlier: list[AgentTurn]) -> str:
    history = "\n\n".join(_history_entry(t) for t in earlier[:-1])
    if earlier:
        history = f"{history}\n\n{_history_entry(earlier[-1], full=True)}".strip()
    return _join(
        "You are a coding agent working on a real project on the user's machine, through the actions below.",
        _section("Mode", MODES[session.mode]),
        _section("Rules", RULES),
        _section("Format", FORMAT),
        _section("Project files", list_files(Workspace(session.workspace))),
        _section("Earlier conversation", history),
        _section("User request", turn.user_message or "Continue the work based on the results above."),
    )


def _follow_up(session: AgentSession, turn: AgentTurn, previous: AgentTurn) -> str:
    return _join(
        _section("Action results", _results(previous.actions)),
        _section("User says", turn.user_message),
        f"{MODES[session.mode]}\nContinue, keeping the rules and JSON format given at the start of the chat.",
    )


def _history_entry(turn: AgentTurn, full: bool = False) -> str:
    lines = [f"[Turn {turn.number}]"]
    if turn.user_message:
        lines.append(f"User: {turn.user_message}")
    lines.append(f"You: {turn.reply_message}")
    lines.append(_results(turn.actions, None if full else HISTORY_RESULT_LIMIT))
    return "\n".join(line for line in lines if line)


def _results(actions: list[AgentAction], limit: int | None = None) -> str:
    return "\n\n".join(_result(action, limit) for action in actions)


def _result(action: AgentAction, limit: int | None) -> str:
    target = action.payload.get("path") or action.payload.get("text") or action.payload.get("command") or ""
    text = action.result
    if limit and len(text) > limit:
        text = text[:limit] + "\n… (shortened)"
    return f"## {action.type} {target} → {STATUS_TEXT[action.status]}\n{text}".strip()


STATUS_TEXT = {
    "pending": "not approved yet",
    "running": "running",
    "done": "done",
    "failed": "failed",
    "rejected": "rejected by the user",
    "undone": "undone by the user",
}


def _section(title: str, body: str) -> str:
    return f"# {title}\n{body}" if body else ""


def _join(*parts: str) -> str:
    return "\n\n".join(part for part in parts if part)
