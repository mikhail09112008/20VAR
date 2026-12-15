import unittest

from src.shell import Shell


class ReplTests(unittest.TestCase):
    def test_exit(self):
        shell = Shell()
        shell.execute("exit")
        self.assertTrue(shell.closed)

    def test_unknown(self):
        with self.assertRaises(ValueError):
            Shell().execute("missing")
