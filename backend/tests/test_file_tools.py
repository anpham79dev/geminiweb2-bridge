import tempfile
import unittest
from pathlib import Path

from app.agent.actions import CreateFile, DeleteFile, EditFile
from app.agent.errors import ToolError
from app.agent.tools.changes import prepare, write_change
from app.agent.tools.glob_match import compile_glob
from app.agent.tools.reading import search
from app.agent.workspace import Workspace


class GlobTest(unittest.TestCase):
    PATHS = ("a.ts", "src/b.ts", "src/c.vue", "src/deep/er/d.ts", "src/[id].ts", "test/e.py")

    def test_globs(self):
        cases = {
            "*": self.PATHS,
            "**/*": self.PATHS,
            "*.ts": ("a.ts", "src/b.ts", "src/deep/er/d.ts", "src/[id].ts"),
            "src/**/*.ts": ("src/b.ts", "src/deep/er/d.ts", "src/[id].ts"),
            "src/*.ts": ("src/b.ts", "src/[id].ts"),
            "src/*": ("src/b.ts", "src/c.vue", "src/deep/er/d.ts", "src/[id].ts"),
            "./src/**": ("src/b.ts", "src/c.vue", "src/deep/er/d.ts", "src/[id].ts"),
            "*.{vue,py}": ("src/c.vue", "test/e.py"),
            "{src,test}/**/*.{vue,p?}": ("src/c.vue", "test/e.py"),
            "[!a-c].ts": ("src/deep/er/d.ts",),
            "*.{ts": (),
            "[z-a]": (),
        }
        for glob, expected in cases.items():
            with self.subTest(glob):
                self.assertEqual(tuple(filter(compile_glob(glob), self.PATHS)), tuple(expected))


class WorkspaceTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.workspace = Workspace(self.root)

    def _apply(self, action):
        change = prepare(self.workspace, action)
        write_change(self.workspace, action.path, change.before, change.after)
        return change

    def _undo(self, path, change):
        write_change(self.workspace, path, change.after, change.before)

    def test_search_finds_files_directly_in_the_folder(self):
        (self.root / "src").mkdir()
        (self.root / "src/a.ts").write_text("needle")
        (self.root / ".env").write_text("needle")
        self.assertEqual(search(self.workspace, "needle", "src/**/*.{ts,vue}"), "src/a.ts:1: needle")
        self.assertNotIn(".env", search(self.workspace, "needle", "*"))

    def test_search_says_how_many_files_it_covered(self):
        (self.root / "a.ts").write_text("x")
        self.assertEqual(search(self.workspace, "needle", "*.ts"), "No matches found in 1 files.")
        self.assertEqual(search(self.workspace, "needle", "*.py"), "No matches found in 0 files.")

    def test_edit_keeps_crlf_and_can_be_undone(self):
        file = self.root / "a.txt"
        file.write_bytes(b"one\r\ntwo\r\n")
        edit = EditFile(type="edit_file", path="a.txt", edits=[{"old_text": "one\ntwo", "new_text": "1\n2"}])
        change = self._apply(edit)
        self.assertEqual(file.read_bytes(), b"1\r\n2\r\n")
        self._undo("a.txt", change)
        self.assertEqual(file.read_bytes(), b"one\r\ntwo\r\n")

    def test_create_and_delete_can_be_undone(self):
        file = self.root / "new/a.txt"
        created = self._apply(CreateFile(type="create_file", path="new/a.txt", content="x"))
        deleted = self._apply(DeleteFile(type="delete_file", path="new/a.txt"))
        self.assertFalse(file.exists())
        self._undo("new/a.txt", deleted)
        self.assertEqual(file.read_text(), "x")
        self._undo("new/a.txt", created)
        self.assertFalse(file.exists())

    def test_undo_keeps_later_edits_by_the_user(self):
        change = self._apply(CreateFile(type="create_file", path="a.txt", content="x"))
        (self.root / "a.txt").write_text("mine")
        with self.assertRaises(ToolError):
            self._undo("a.txt", change)
        self.assertEqual((self.root / "a.txt").read_text(), "mine")

    def test_blocks_paths_outside_and_secrets(self):
        for path in ("../a.txt", "C:/a.txt", ".env", "sub/.git/config", "server.key", "a.txt."):
            with self.subTest(path), self.assertRaises(ToolError):
                self.workspace.resolve(path)
