import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from src.shell import Shell
from src.vfs import VFS


class VFSTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name)
        (self.path / "a/b/c").mkdir(parents=True)
        self.log = self.path / "log"
        self.log.write_bytes(b"1\n2\n3\n")
        self.shell = Shell(VFS(self.path))
        self.run_cmd = self.shell.execute

    def test_navigation(self):
        self.run_cmd("cd /a/b/c")
        self.run_cmd("cd ../.")
        self.assertEqual(self.run_cmd("pwd"), "/a/b")
        self.run_cmd("cd ../../../../")
        self.assertEqual(self.run_cmd("ls"), "a\nlog")
        self.run_cmd("cd")
        self.assertEqual(self.run_cmd("ls log"), "log")

    def test_snapshot_and_tail(self):
        self.log.write_bytes(b"changed")
        self.assertEqual(self.run_cmd("tail log"), "1\n2\n3")
        self.assertEqual(self.run_cmd("tail -n 2 log"), "2\n3")
        self.assertEqual(self.run_cmd("tail -n 0 log"), "")

    def test_tail_default_limit(self):
        self.log.write_text("\n".join(map(str, range(14))), encoding="utf-8")
        result = Shell(VFS(self.path)).execute("tail log")
        self.assertEqual(result.splitlines(), list(map(str, range(4, 14))))

    def test_chown_in_memory(self):
        before = os.stat(self.log)
        self.run_cmd("chown tester log")
        self.assertEqual(self.run_cmd("ls -l log"), "- tester log")
        self.assertEqual(self.log.stat().st_uid, before.st_uid)
        self.assertEqual(Shell(VFS(self.path)).execute("ls -l log"),
                         "- user log")

    def test_clear_preserves_state(self):
        self.run_cmd("cd a")
        self.run_cmd("clear")
        self.assertEqual(self.run_cmd("pwd"), "/a")

    def test_errors(self):
        for line in ["cd log", "ls missing/..", "ls log/..", "tail /",
                     "tail -n x log", "pwd a", "clear a", "vfs-init x",
                     "chown a", "chown a missing", "exit x"]:
            with self.subTest(line=line), self.assertRaises(ValueError):
                self.run_cmd(line)
        self.assertFalse(self.shell.closed)

    def test_reset(self):
        self.run_cmd("cd a")
        self.run_cmd("vfs-init")
        self.assertEqual(self.run_cmd("pwd"), "/")
        self.assertEqual(self.run_cmd("ls"), "")
        self.assertEqual(list(self.path.iterdir()), [])
