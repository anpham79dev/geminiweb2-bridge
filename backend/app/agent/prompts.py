"""Agent prompts. The first turn or a new chat gets the full context, later turns only the results."""

from collections.abc import Sequence
from dataclasses import dataclass

from ..database import AgentSession, AgentTurn
from ..prompts.shared import join_sections, section
from .context import mentioned_files, project_notes
from .prompt_limits import MAX_PROMPT, Cut, fit
from .result_text import history_entry, results_text
from .secret_scan import remove_secrets
from .tools.listing import list_files
from .workspace import Workspace

FORMAT = """\
Each turn, return exactly one ```json block in the chat itself (no Canvas) and write nothing outside it:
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
- [SECRET REMOVED] stands for a hidden secret. Never write it to a file, and leave the lines around it unchanged.
- Write message and plan in the language the user writes in."""

MODES = {
    "ask": "Ask mode: only read code and answer. Use only list_files, read_file, search.",
    "edit": "Edit mode: you may propose file changes and run commands. The user approves each one. "
    "If an action is rejected, ask or change approach, do not repeat it as is.",
}
AUTO_MODE = """\
Auto mode: your file changes are applied at once and nobody is there to answer questions.
Choose a sensible option yourself and write your assumptions in message. Use status question only if you cannot go on.
Check your work before status done. The last message must say what changed, how it was checked and what was assumed."""
FOLLOW_UP = "Continue, keeping the rules and JSON format given at the start of the chat."


@dataclass(frozen=True)
class PromptOptions:
    fresh: bool = False  # a new chat needs the full context again
    commands: Sequence[str] = ()  # allowed in Auto mode
    changes: str = ""  # diffs to review
    limit: int = MAX_PROMPT


def build_prompt(session: AgentSession, turn: AgentTurn, options: PromptOptions) -> str:
    """Shortened to what Gemini accepts, without secrets."""
    earlier = [t for t in session.turns if t.number < turn.number]
    mode = _mode_text(session.mode, options.commands)
    if options.fresh or not earlier:
        text = _full_prompt(session, turn, earlier, mode, options)
    else:
        text = fit(lambda cut: _follow_up(turn, earlier[-1], mode, cut), options.limit)
    return remove_secrets(text)


def _mode_text(mode: str, commands: Sequence[str]) -> str:
    if mode != "auto":
        return MODES[mode]
    if not commands:
        return f"{AUTO_MODE}\nNo command may run in this project, so do not use run_command."
    allowed = "\n".join(f"- {command}" for command in commands)
    return f"{AUTO_MODE}\nOnly these commands run, written exactly like this. Any other command is skipped:\n{allowed}"


def _full_prompt(
    session: AgentSession, turn: AgentTurn, earlier: list[AgentTurn], mode: str, options: PromptOptions
) -> str:
    workspace = Workspace(session.workspace)
    head = (
        "You are a coding agent working on a real project on the user's machine, through the actions below.",
        section("Mode", mode),
        section("Rules", RULES),
        section("Format", FORMAT),
        section("Project files", list_files(workspace)),
        section("Project notes", project_notes(workspace)),
    )
    request = section("User request", turn.user_message or "Continue the work based on the results above.")
    if not earlier:
        return fit(
            lambda cut: join_sections(
                *head, section("Files named in the request", cut.read(mentioned_files(workspace, turn.user_message))), request
            ),
            options.limit,
        )
    return fit(
        lambda cut: join_sections(
            *head, section("Earlier conversation", _history(earlier, cut)), section("Changes to review", options.changes), request
        ),
        options.limit,
    )


def _history(earlier: list[AgentTurn], cut: Cut) -> str:
    older = [history_entry(turn, cut.for_history()) for turn in earlier[:-1]] if cut.history else ["(older turns left out)"]
    return "\n\n".join([*older, history_entry(earlier[-1], cut)])


def _follow_up(turn: AgentTurn, previous: AgentTurn, mode: str, cut: Cut) -> str:
    return join_sections(
        section("Action results", results_text(previous.actions, cut)),
        section("User says", turn.user_message),
        f"{mode}\n{FOLLOW_UP}",
    )
