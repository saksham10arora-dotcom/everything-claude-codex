"""The tests run hooks with Git Bash on Windows, never the WSL launcher in System32."""
import os
import tempfile
import unittest
from unittest import mock

from tests import git_bash


@unittest.skipUnless(os.name == "nt", "only Windows has two bash.exe")
class GitBash(unittest.TestCase):
    def test_never_the_wsl_launcher(self):
        system32 = os.path.join(os.environ.get("SystemRoot", r"C:\Windows"), "System32")
        self.assertNotEqual(os.path.normcase(os.path.dirname(git_bash.BASH)), os.path.normcase(system32))

    def test_finds_bash_from_any_git_folder(self):
        root = tempfile.mkdtemp()
        os.makedirs(os.path.join(root, "bin"))
        open(os.path.join(root, "bin", "bash.exe"), "w").close()
        for git in (("cmd", "git.exe"), ("bin", "git.exe"), ("mingw64", "bin", "git.exe")):
            with mock.patch("shutil.which", return_value=os.path.join(root, *git)):
                self.assertEqual(git_bash.find(), os.path.join(root, "bin", "bash.exe"), git)


if __name__ == "__main__":
    unittest.main()
