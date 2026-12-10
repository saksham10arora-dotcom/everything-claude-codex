"""tests_before_done: a test runner that isn't installed is reported, not treated as failing tests.

A POSIX shell exits 127 for a missing command. cmd.exe (Windows) exits 1, the same as a failing
test run, with a message in the system language that quotes the command's name.
"""

import importlib.util
import os
import subprocess
import unittest
from unittest import mock

HOOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "hooks", "tests_before_done.py")


def load():
    spec = importlib.util.spec_from_file_location("tests_before_done", HOOK)
    hook = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(hook)
    return hook


class MissingCommand(unittest.TestCase):
    def setUp(self):
        self.hook = load()

    def missing(self, code, stderr, system="nt", on_path=None, cmd="pytest -q"):
        p = subprocess.CompletedProcess(cmd, code, "", stderr)
        with mock.patch.object(self.hook.os, "name", system), \
                mock.patch("shutil.which", return_value=on_path):
            return self.hook.command_missing(p)

    def test_exit_127_is_missing_everywhere(self):
        self.assertTrue(self.missing(127, "", system="posix"))
        self.assertTrue(self.missing(127, ""))

    def test_cmd_exe_message_in_any_language(self):
        self.assertTrue(self.missing(1, "'pytest' is not recognized as an internal or external command,"))
        self.assertTrue(self.missing(1, "'pytest' n'est pas reconnu en tant que commande interne"))
        self.assertTrue(self.missing(1, "'my runner' is not recognized", cmd='"my runner" --all'))

    def test_failing_tests_still_count_as_failing(self):
        self.assertFalse(self.missing(1, "1 failed, 3 passed", on_path=r"C:\py\Scripts\pytest.exe"))
        self.assertFalse(self.missing(1, "'pytest' mentioned in output", on_path=r"C:\py\Scripts\pytest.exe"))
        self.assertFalse(self.missing(1, "1 failed", cmd="cd app && pytest"))   # builtin first word, no quoted name
        self.assertFalse(self.missing(1, "'pytest' is not recognized", system="posix"))
        self.assertFalse(self.missing(0, ""))


if __name__ == "__main__":
    unittest.main()
