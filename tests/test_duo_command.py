"""ECX_DUO_CLAUDE_BIN / ECX_DUO_CODEX_BIN are split into arguments the way each system writes paths."""

import unittest
from unittest import mock

from duo import agents


class Command(unittest.TestCase):
    def test_windows_paths_keep_their_backslashes(self):
        with mock.patch.object(agents.os, "name", "nt"):
            self.assertEqual(agents.command(r'C:\py\python.exe "C:\my tools\fake_codex.py"'),
                             [r"C:\py\python.exe", r"C:\my tools\fake_codex.py"])
            self.assertEqual(agents.command("codex"), ["codex"])

    def test_posix_keeps_shell_rules(self):
        with mock.patch.object(agents.os, "name", "posix"):
            self.assertEqual(agents.command("/usr/bin/python3 '/Users/ada/my tools/fake.py'"),
                             ["/usr/bin/python3", "/Users/ada/my tools/fake.py"])


if __name__ == "__main__":
    unittest.main()
