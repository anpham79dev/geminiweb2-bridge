"""Whole runs with a scripted Gemini in place of the extension."""

import json
import unittest
from datetime import timedelta

from app.agent import queries, review
from app.agent.sessions import create_session, send_message
from app.auto import outbox, results, runs
from app.auto.allowlist import save_commands
from app.auto.composer import composer
from app.auto.presence import extension
from app.auto.queries import latest_message, latest_run
from app.auto.steps import handle_next_reply
from app.auto.watchdog import check_waiting_message
from app.database import GeminiMessage, SessionLocal
from app.services.errors import Conflict

from .support import DatabaseTest, TemporaryProject

# Without -B Python may reuse the compiled file when two edits happen within a second
CHECK = "python -B check.py"
CHAT = "https://gemini.google.com/app/abc"


def edit(path: str, old: str, new: str) -> dict:
    return {"type": "edit_file", "path": path, "edits": [{"old_text": old, "new_text": new}]}


def command(text: str = CHECK) -> dict:
    return {"type": "run_command", "command": text}


def reply(status: str, *actions: dict, message: str = "ok") -> str:
    return "```json\n" + json.dumps({"message": message, "actions": actions, "status": status}) + "\n```"


class AutoRunTest(DatabaseTest):
    def setUp(self):
        super().setUp()
        extension.touch()
        self.prompts: list[dict] = []

    def begin(self, commands=(CHECK,), use_git=True, max_sends=15, **files):
        contents = {"a.py": "x = 1\n", "check.py": "import a; raise SystemExit(a.x != 2)\n", "package.json": "{}\n", **files}
        self.project = TemporaryProject(self, contents, use_git)
        with SessionLocal.begin() as s:
            save_commands(s, str(self.project.root), list(commands))
            session = create_session(s, str(self.project.root), "auto", "Make x 2 in a.py")
            runs.start(s, session, max_sends)
            self.id = session.id

    def send(self, sent=True) -> int:
        """Act as the extension up to the point where Gemini is answering."""
        with SessionLocal.begin() as s:
            message = outbox.claim(s)
        self.assertIsNotNone(message, "nothing was queued")
        self.prompts.append(message)
        if sent and not message["collect"]:
            for status in ("sending", "sent"):
                with SessionLocal.begin() as s:
                    outbox.report_progress(s, message["id"], status, CHAT)
        return message["id"]

    def answer(self, *texts: str):
        for text in texts:
            message_id = self.send()
            with SessionLocal.begin() as s:
                outbox.save_reply(s, message_id, text, CHAT)
            handle_next_reply()

    def call(self, function, *arguments):
        with SessionLocal.begin() as s:
            return function(s, self.id, *arguments)

    def assertRun(self, status: str, reason: str = ""):
        with SessionLocal() as s:
            run = latest_run(s, self.id)
            self.assertEqual((run.status, run.reason), (status, reason), run.detail)
            queued = latest_message(s, run).status == "queued"
            self.assertEqual(queued, status == "running")
            return run

    def statuses(self) -> list[str]:
        with SessionLocal() as s:
            return [a.status for t in queries.get_session(s, self.id).turns for a in t.actions]

    def test_works_checks_and_reviews(self):
        self.begin()
        self.answer(
            reply("continue", edit("a.py", "x = 1", "x = 3"), command()),
            reply("continue", edit("a.py", "x = 3", "x = 2"), command()),
            reply("done"),
        )
        self.assertEqual(self.statuses(), ["done", "failed", "done", "done"])
        self.assertEqual(self.assertRun("running").phase, "review")
        self.answer(reply("done", message="summary"))
        self.assertEqual(self.assertRun("done").sends, 4)
        first, second, third, last = self.prompts
        self.assertIn("x = 1", first["text"])
        self.assertIn(f"- {CHECK}", first["text"])
        self.assertIsNone(first["chat_url"])
        self.assertIn("exit code 1", second["text"])
        self.assertEqual(third["chat_url"], CHAT)
        self.assertIsNone(last["chat_url"], "the review needs a new chat")
        self.assertIn("+x = 2", last["text"])

    def test_shortens_a_prompt_the_page_cuts_off(self):
        self.addCleanup(setattr, composer, "limit", composer.limit)
        self.begin(**{"big.py": "y = 1\n" * 20_000})
        self.answer(reply("continue", {"type": "read_file", "path": "big.py"}))
        first = self.send(sent=False)
        self.assertGreater(len(self.prompts[-1]["text"]), 32_000)
        self.shorten(first, 32_000)
        self.assertEqual(self.assertRun("running").sends, 2, "nothing was sent, so it does not count")
        second = self.send(sent=False)
        self.assertLess(len(self.prompts[-1]["text"]), 32_000)
        self.shorten(second, 32_000)
        self.assertRun("paused", "too_long")

    def shorten(self, message_id: int, limit: int):
        with SessionLocal.begin() as s:
            outbox.send_shorter(s, message_id, limit)

    def test_message_handed_to_a_dead_connection_is_offered_again(self):
        self.begin()
        lost = self.send(sent=False)
        self.assertEqual(self.send(), lost)
        with self.assertRaises(Conflict), SessionLocal.begin() as s:
            outbox.report_progress(s, lost, "sending", None)
        with SessionLocal.begin() as s:
            self.assertIsNone(outbox.claim(s), "a sent message is never offered again")

    def test_reply_is_not_wanted_after_stop(self):
        self.begin()
        message_id = self.send()
        with SessionLocal() as s:
            self.assertTrue(outbox.is_wanted(s, message_id))
        self.call(runs.stop)
        with SessionLocal() as s:
            self.assertFalse(outbox.is_wanted(s, message_id))

    def test_answer_without_changes_needs_no_review(self):
        self.begin()
        self.answer(reply("done"))
        self.assertRun("done")

    def test_only_exact_allowed_commands_run(self):
        self.begin()
        marker = 'python -c "open(\'bad\',\'w\')"'
        self.answer(reply("continue", command(marker), command(f"{CHECK}; {marker}"), command(f"{CHECK}\n{marker}")))
        self.assertEqual(self.statuses(), ["skipped"] * 3)
        self.assertFalse((self.project.root / "bad").exists())
        with SessionLocal() as s:
            self.assertIn("not in the list", latest_message(s, latest_run(s, self.id)).text)

    def test_no_commands_after_editing_what_defines_them(self):
        self.begin()
        self.answer(reply("continue", edit("package.json", "{}", '{"a": 1}'), command()))
        self.assertEqual(self.statuses(), ["done", "skipped"])

    def test_no_commands_outside_git(self):
        self.begin(use_git=False)
        self.answer(reply("continue", edit("a.py", "x = 1", "x = 2"), command()))
        self.assertEqual(self.statuses(), ["done", "skipped"])

    def test_stops_at_the_send_limit(self):
        self.begin(max_sends=2)
        look = reply("continue", {"type": "read_file", "path": "a.py"})
        self.answer(look, look)
        self.assertRun("stopped", "limit")

    def test_stops_when_a_command_keeps_failing(self):
        self.begin()
        self.answer(*[reply("continue", command())] * 3)
        self.assertRun("stopped", "same_failure")

    def test_stops_for_a_question(self):
        self.begin()
        self.answer(reply("question"))
        self.assertRun("stopped", "question")

    def test_broken_json_is_repaired_twice(self):
        self.begin()
        self.answer('{"message": oops}', '{"message": oops}')
        self.assertIn("syntax error", self.prompts[-1]["text"])
        self.answer('{"message": oops}')
        self.assertRun("stopped", "bad_json")

    def test_refusal_is_reminded_once(self):
        self.begin()
        self.answer("I cannot access your files.")
        self.assertRun("running")
        self.answer("I cannot access your files.")
        self.assertRun("stopped", "refused")
        self.assertIn("had no JSON", self.prompts[-1]["text"])

    def test_unknown_reply_and_quota_send_nothing_more(self):
        for text, reason in (("Something went wrong", "unknown_reply"), ("You've reached your limit", "quota")):
            with self.subTest(reason):
                self.begin()
                self.answer(text)
                self.assertRun("paused", reason)
                self.assertIsNone(handle_next_reply())

    def test_warning_locks_every_session(self):
        self.begin()
        message_id = self.send()
        with SessionLocal.begin() as s:
            outbox.report_failure(s, message_id, "blocked", True, "captcha")
        self.assertRun("locked", "blocked")
        locked = self.id
        with self.assertRaisesRegex(Conflict, "locked"):
            self.begin()
        self.id = locked
        with self.assertRaises(Conflict):
            self.call(runs.resume, False)
        self.call(runs.unlock)
        self.call(runs.resume, False)
        self.assertRun("running")

    def test_only_one_run_at_a_time(self):
        self.begin()
        with self.assertRaisesRegex(Conflict, "still running"):
            self.begin()

    def test_stopped_run_is_not_sent(self):
        self.begin()
        message_id = self.send(sent=False)
        self.call(runs.stop)
        with self.assertRaises(Conflict), SessionLocal.begin() as s:
            outbox.report_progress(s, message_id, "sending", None)

    def test_uncertain_message_is_read_back_not_sent_again(self):
        self.begin()
        message_id = self.send()
        with SessionLocal.begin() as s:
            outbox.report_failure(s, message_id, "uncertain", True, "")
        self.assertRun("paused", "uncertain")
        self.call(runs.resume, False)
        self.answer(reply("done"))
        self.assertTrue(self.prompts[-1]["collect"])
        self.assertEqual(self.prompts[-1]["chat_url"], CHAT)
        self.assertEqual(self.assertRun("done").sends, 1)

    def test_unsent_message_is_sent_after_resuming(self):
        self.begin()
        message_id = self.send(sent=False)
        with SessionLocal.begin() as s:
            outbox.report_failure(s, message_id, "wrong_model", False, "")
        self.call(runs.resume, False)
        self.answer(reply("done"))
        self.assertFalse(self.prompts[-1]["collect"])
        self.assertEqual(self.assertRun("done").sends, 1)

    def test_reply_that_arrives_while_paused_is_used(self):
        self.begin()
        message_id = self.send()
        runs.pause_interrupted()
        with SessionLocal.begin() as s:
            outbox.save_reply(s, message_id, reply("done"), CHAT)
        self.assertIsNone(handle_next_reply())
        self.call(runs.resume, False)
        handle_next_reply()
        self.assertRun("done")

    def test_watchdog(self):
        for age, reason in ((timedelta(minutes=16), "slow"), (timedelta(minutes=5), None)):
            self.begin()
            message_id = self.send()
            with SessionLocal.begin() as s:
                message = s.get(GeminiMessage, message_id)
                message.changed_at -= age
            check_waiting_message()
            with SessionLocal() as s:
                self.assertEqual(latest_run(s, self.id).reason, reason or "")
        extension._seen = 0
        check_waiting_message()
        with SessionLocal() as s:
            self.assertEqual(latest_run(s, self.id).reason, "extension_lost")

    def test_undo_all_keeps_files_changed_since(self):
        self.begin(**{"b.py": "b = 1\n"})
        self.answer(
            reply("continue", edit("a.py", "x = 1", "x = 2"), edit("b.py", "b = 1", "b = 2")),
            reply("continue", edit("a.py", "x = 2", "x = 3"), {"type": "create_file", "path": "c.py", "content": "c"}),
            reply("done"),
            reply("done"),
        )
        self.project.write("b.py", "mine\n")
        self.assertEqual({f["path"]: f["by_gemini"] for f in results.list_changes(self.id)}, dict.fromkeys(("a.py", "b.py", "c.py"), True))
        self.assertEqual(results.undo_all(self.id), ["b.py"])
        self.assertEqual((self.project.read("a.py"), self.project.read("b.py")), ("x = 1\n", "mine\n"))
        self.assertFalse((self.project.root / "c.py").exists())
        results.restore(self.id, ["b.py"])
        self.assertEqual(self.project.read("b.py"), "b = 1\n")

    def test_follow_up_is_a_new_run(self):
        self.begin()
        self.answer(reply("done"))
        with SessionLocal.begin() as s:
            send_message(s, self.id, "Now more")
            runs.start(s, queries.get_session(s, self.id))
        run = self.assertRun("running")
        self.assertEqual((run.first_turn, run.sends), (2, 1))

    def test_manual_work_during_a_pause(self):
        self.begin()
        self.answer("Something went wrong")
        with SessionLocal.begin() as s:
            queries.get_session(s, self.id).mode = "edit"
        from app.agent.replies import submit_reply

        self.call(submit_reply, reply("continue", edit("a.py", "x = 1", "x = 2")))
        with self.assertRaisesRegex(Conflict, "Approve or reject"):
            self.call(runs.resume, False)
        with SessionLocal() as s:
            action_id = queries.get_session(s, self.id).turns[-1].actions[0].id
        review.approve(action_id)
        self.call(runs.resume, False)
        self.answer(reply("done"))
        self.assertIsNone(self.prompts[-1]["chat_url"])


if __name__ == "__main__":
    unittest.main()
