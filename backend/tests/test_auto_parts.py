import unittest

from app.agent.actions import EditFile
from app.agent.errors import ToolError
from app.agent.prompt_limits import PromptTooLong, fit
from app.agent.secret_scan import REMOVED, remove_secrets
from app.agent.tools.changes import prepare
from app.agent.workspace import Workspace
from app.auto.allowlist import defines_commands
from app.auto.reply_kinds import classify
from app.auto.snapshot import changed_files, restore_file, take_snapshot

from .support import TemporaryProject


class SecretScanTest(unittest.TestCase):
    def test_removes_secrets(self):
        secrets = (
            "AKIA" + "ABCDEFGHIJKLMNOP",
            "ghp_" + "a1" * 20,
            "AIza" + "a" * 35,
            "-----BEGIN RSA PRIVATE KEY-----\nabc\n-----END RSA PRIVATE KEY-----",
        )
        for secret in secrets:
            with self.subTest(secret[:8]):
                self.assertEqual(remove_secrets(f"a {secret} b"), f"a {REMOVED} b")

    def test_removes_only_the_value(self):
        self.assertEqual(remove_secrets('DB_PASSWORD = "hunter22"'), f'DB_PASSWORD = "{REMOVED}"')
        self.assertEqual(remove_secrets("'apiKey': 'k3y-value'"), f"'apiKey': '{REMOVED}'")
        self.assertEqual(remove_secrets("mysql://root:pa55@db/x"), f"mysql://root:{REMOVED}@db/x")

    def test_keeps_ordinary_code(self):
        for text in (
            'password: "Password"',
            'password = os.getenv("DB_PASSWORD")',
            'password: "${DB_PASSWORD}"',
            "https://example.com/a:b@c",
            "def reset_password(token): ...",
        ):
            with self.subTest(text):
                self.assertEqual(remove_secrets(text), text)

    def test_placeholder_is_never_written(self):
        project = TemporaryProject(self, {"a.py": 'password = "hunter22"\nx = 1\n'}, use_git=False)
        edit = {"old_text": "x = 1", "new_text": f'x = "{REMOVED}"'}
        with self.assertRaises(ToolError):
            prepare(Workspace(project.root), EditFile(type="edit_file", path="a.py", edits=[edit]))


class PromptLimitTest(unittest.TestCase):
    def test_order(self):
        def build(cut):
            return ("H" * 60_000 if cut.history else "") + cut.read("R" * 60_000) + cut.command("C" * 60_000)

        text = fit(build)
        self.assertNotIn("H", text)
        self.assertEqual(text.count("C"), 60_000)
        self.assertLess(text.count("R"), 60_000)
        self.assertEqual(fit(lambda cut: "short"), "short")

    def test_gives_up_instead_of_cutting_the_request(self):
        with self.assertRaises(PromptTooLong):
            fit(lambda cut: "x" * 200_000)


class ReplyKindTest(unittest.TestCase):
    def test_kinds(self):
        cases = {
            "You've reached your Carbon limit. It resets at 5 PM.": "quota",
            "Bạn đã đạt đến giới hạn của mình.": "quota",
            "I can't access files on your computer.": "refusal",
            "Tôi không thể truy cập tệp trên máy của bạn.": "refusal",
            "Something went wrong.": "unknown",
            "The rate limit code resets the counter. " * 60: "unknown",
        }
        for text, kind in cases.items():
            with self.subTest(text[:40]):
                self.assertEqual(classify(text), kind)


class AllowlistTest(unittest.TestCase):
    def test_files_that_define_commands(self):
        for path in ("package.json", "web/package.json", "Makefile", "vite.config.ts", "tests/conftest.py", "a\\b.csproj"):
            self.assertTrue(defines_commands(path), path)
        for path in ("src/app.ts", "package-lock.json.md", "config.ts"):
            self.assertFalse(defines_commands(path), path)


class SnapshotTest(unittest.TestCase):
    def test_restores_uncommitted_new_and_deleted_files(self):
        project = TemporaryProject(self, {"a.txt": "1\n", "b.txt": "b\r\n", "[id].ts": "id\n", ".gitignore": "ignored\n", ".gitattributes": "* text=auto\n"})
        project.write("a.txt", "2\n")
        project.write("new.txt", "new\n")
        project.git("add", "a.txt")
        before = project.git("status", "--porcelain"), project.git("rev-parse", "HEAD"), project.git("branch")
        snapshot = take_snapshot(project.root, 1)
        after = project.git("status", "--porcelain"), project.git("rev-parse", "HEAD"), project.git("branch")
        self.assertEqual(before, after)
        self.assertEqual(changed_files(project.root, snapshot), [])

        project.write("a.txt", "3\n")
        project.write("[id].ts", "changed\n")
        project.write("extra.txt", "x\n")
        project.write("ignored", "x")
        (project.root / "new.txt").unlink()
        (project.root / "b.txt").unlink()
        changes = {file.path: file for file in changed_files(project.root, snapshot)}
        self.assertEqual(
            {path: file.status for path, file in changes.items()},
            {"a.txt": "M", "[id].ts": "M", "extra.txt": "A", "new.txt": "D", "b.txt": "D"},
        )
        self.assertIn("-2\n+3", changes["a.txt"].diff)
        for path in changes:
            restore_file(project.root, snapshot, path)
        self.assertEqual(changed_files(project.root, snapshot), [])
        self.assertEqual((project.read("a.txt"), project.read("new.txt")), ("2\n", "new\n"))
        self.assertEqual(project.read("b.txt"), "b\r\n")
        self.assertFalse((project.root / "extra.txt").exists())

    def test_tracked_but_ignored_file_and_repository_without_commits(self):
        project = TemporaryProject(self, {"dist/a.js": "1"})
        project.write(".gitignore", "dist\n")
        snapshot = take_snapshot(project.root, 1)
        project.write("dist/a.js", "2")
        self.assertEqual([file.path for file in changed_files(project.root, snapshot)], ["dist/a.js"])

        empty = TemporaryProject(self, {"a.txt": "1"}, use_git=False)
        empty.git("init", "-q")
        self.assertEqual(changed_files(empty.root, take_snapshot(empty.root, 1)), [])

    def test_subfolder_of_a_repository(self):
        project = TemporaryProject(self, {"web/a.txt": "1\n", "other.txt": "1\n"})
        web = project.root / "web"
        snapshot = take_snapshot(web, 1)
        project.write("web/a.txt", "2\n")
        project.write("other.txt", "2\n")
        self.assertEqual([file.path for file in changed_files(web, snapshot)], ["a.txt"])
        restore_file(web, snapshot, "a.txt")
        self.assertEqual((project.read("web/a.txt"), project.read("other.txt")), ("1\n", "2\n"))

    def test_no_snapshot_outside_git(self):
        project = TemporaryProject(self, {"a.txt": "1"}, use_git=False)
        self.assertIsNone(take_snapshot(project.root, 1))

    def test_does_not_restore_secrets_or_outside_files(self):
        project = TemporaryProject(self, {"a.txt": "1"})
        snapshot = take_snapshot(project.root, 1)
        for path in (".env", "../a.txt"):
            with self.assertRaises(ToolError):
                restore_file(project.root, snapshot, path)
