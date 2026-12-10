"""Bridge commands may run without a shell, so they're quoted for the system that runs them."""

import os
import unittest
from unittest import mock

from scripts import install


class CommandLine(unittest.TestCase):
    def test_windows_uses_double_quotes_only_where_needed(self):
        with mock.patch.object(install.os, "name", "nt"):
            line = install.command_line(r"C:\Program Files\Python\python.exe", r"C:\ecx\agent-sync\ecx_bridge.py")
        self.assertEqual(line, r'"C:\Program Files\Python\python.exe" C:\ecx\agent-sync\ecx_bridge.py')

    def test_posix_uses_shell_quoting(self):
        with mock.patch.object(install.os, "name", "posix"):
            line = install.command_line("/usr/bin/python3", "/Users/ada/my ecx/agent-sync/ecx_bridge.py")
        self.assertEqual(line, "/usr/bin/python3 '/Users/ada/my ecx/agent-sync/ecx_bridge.py'")


if __name__ == "__main__":
    unittest.main()
