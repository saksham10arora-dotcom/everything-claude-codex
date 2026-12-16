"""Bridge commands may run without a shell, so they're quoted for the system that runs them. Bash runs the hooks."""

import subprocess
import unittest
from unittest import mock

from scripts import install
from tests.git_bash import BASH


class CommandLine(unittest.TestCase):
    def test_windows_uses_double_quotes_only_where_needed(self):
        with mock.patch.object(install.os, "name", "nt"):
            line = install.command_line(r"C:\Program Files\Python\python.exe", r"C:\ecx\agent-sync\ecx_bridge.py")
        self.assertEqual(line, r'"C:\Program Files\Python\python.exe" C:\ecx\agent-sync\ecx_bridge.py')

    def test_posix_uses_shell_quoting(self):
        with mock.patch.object(install.os, "name", "posix"):
            line = install.command_line("/usr/bin/python3", "/Users/ada/my ecx/agent-sync/ecx_bridge.py")
        self.assertEqual(line, "/usr/bin/python3 '/Users/ada/my ecx/agent-sync/ecx_bridge.py'")

    def test_bash_reads_the_python_of_a_hook_unchanged(self):
        for python in ("/usr/bin/python3", "/Users/ada/my tools/bin/python3", "/opt/$x/python3", r"C:\Users\Ada Lovelace\python.exe"):
            with mock.patch.object(install, "PY", python):
                out = subprocess.run([BASH, "-c", "printf %s " + install.hook_python()], capture_output=True, text=True)
            self.assertEqual(out.stdout, python)
        with mock.patch.object(install, "PY", "/usr/bin/python3"):
            self.assertEqual(install.hook_python(), "/usr/bin/python3")   # nothing to quote, so hooks stay as they were


if __name__ == "__main__":
    unittest.main()
