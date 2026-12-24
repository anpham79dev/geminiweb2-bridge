"""Handle one reply from Gemini: apply its actions, then decide what happens next."""

from sqlalchemy.orm import Session

from ..agent import review
from ..agent.actions import FILE_CHANGES
from ..agent.queries import find_open_turn, get_session
from ..agent.replies import submit_reply
from ..agent.sessions import open_turn
from ..database import AgentAction, AgentSession, AutoRun, SessionLocal
from ..services.errors import InvalidReply
from ..services.reply_json import MissingJson
from .allowlist import defines_commands, get_commands
from .outbox import queue, send_turn
from .queries import lock_running, run_actions
from .reply_kinds import classify
from .status import finish, pause

MAX_REPAIRS = 2
MAX_SAME_FAILURES = 3
REVIEW_REQUEST = """\
Review the changes listed above, made for the earlier request by someone else.
Look for bugs, missed parts of the request, broken callers and code that does not fit the project. Read files to be sure.
Fix real problems with edit actions and check again. Do not restyle or extend the work.
If everything is right, return status done without actions and repeat the summary of the work for the user."""


def handle_next_reply() -> int | None:
    """Return the id of the run that was advanced, None if there is nothing to do."""
    with SessionLocal.begin() as s:
        found = lock_running(s, "answered")
        if found is None:
            return None
        message, run = found
        message.status = "handled"
        run_id = run.id
        session = get_session(s, run.session_id, lock=True)
        if invalid := submit_reply(s, session.id, message.reply):
            _recover(s, run, session, invalid, message.reply)
            return run_id
        run.repairs = 0
        s.flush()
        pending = [a.id for a in session.turns[-1].actions if a.status == "pending"]
    for action_id in pending:
        _perform(run_id, action_id)
    with SessionLocal.begin() as s:
        run = s.get_one(AutoRun, run_id, with_for_update=True)
        if run.status == "running":
            _decide_next(s, run, get_session(s, run.session_id, lock=True))
    return run_id


def _recover(s: Session, run: AutoRun, session: AgentSession, invalid: InvalidReply, text: str) -> None:
    """Ask again only when the cause is known, otherwise send nothing more."""
    turn = find_open_turn(session)
    kind = classify(text) if isinstance(invalid.cause, MissingJson) else "broken"
    if kind == "broken" and run.repairs < MAX_REPAIRS:
        run.repairs += 1
        queue(s, run, turn, invalid.repair_prompt)
    elif kind == "broken":
        finish(run, "stopped", "bad_json", str(invalid))
    elif kind == "refusal" and not run.reminded:
        run.reminded = True
        queue(s, run, turn, invalid.repair_prompt)
    elif kind == "refusal":
        finish(run, "stopped", "refused", text)
    else:
        pause(run, "quota" if kind == "quota" else "unknown_reply", text)


def _perform(run_id: int, action_id: int) -> None:
    with SessionLocal() as s:
        run = s.get_one(AutoRun, run_id)
        if run.status != "running":
            return
        refusal = _refusal(s, run, s.get_one(AgentAction, action_id))
    if refusal:
        review.reject(action_id, refusal, "skipped")
    else:
        review.approve(action_id)


def _refusal(s: Session, run: AutoRun, action: AgentAction) -> str:
    """Why this action may not run, empty if it may."""
    if action.type != "run_command":
        return ""
    if run.snapshot is None:
        return "commands only run in a git project"
    session = action.turn.session
    if action.payload["command"].strip() not in get_commands(s, session.workspace):
        return "this command is not in the list of allowed commands"
    if edited := _edited_command_files(session):
        return f"commands stopped because {', '.join(edited)} was edited, which can change what they do"
    return ""


def _edited_command_files(session: AgentSession) -> list[str]:
    changed = {a.payload["path"] for t in session.turns for a in t.actions if a.type in FILE_CHANGES and a.status == "done"}
    return sorted(path for path in changed if defines_commands(path))


def _decide_next(s: Session, run: AutoRun, session: AgentSession) -> None:
    replied = [turn for turn in session.turns if turn.reply_status]
    if replied[-1].reply_status == "question":
        finish(run, "stopped", "question")
    elif _keeps_failing(run_actions(run, session)):
        finish(run, "stopped", "same_failure")
    elif find_open_turn(session):
        send_turn(s, run, session)
    elif run.phase == "work" and _has_changes(run, session):
        _start_review(s, run, session)
    else:
        finish(run, "done")


def _keeps_failing(actions: list[AgentAction]) -> bool:
    commands = [a for a in actions if a.type == "run_command" and a.status in ("done", "failed")][-MAX_SAME_FAILURES:]
    outcomes = {(a.payload["command"].strip(), a.result.split("\n", 1)[0]) for a in commands}
    return len(commands) == MAX_SAME_FAILURES and len(outcomes) == 1 and commands[-1].status == "failed"


def _has_changes(run: AutoRun, session: AgentSession) -> bool:
    return any(a.type in FILE_CHANGES and a.status == "done" for a in run_actions(run, session))


def _start_review(s: Session, run: AutoRun, session: AgentSession) -> None:
    """A new chat judges the work without the first chat's blind spots."""
    run.phase, run.chat_url = "review", None
    open_turn(session, REVIEW_REQUEST)
    s.flush()
    send_turn(s, run, session)
