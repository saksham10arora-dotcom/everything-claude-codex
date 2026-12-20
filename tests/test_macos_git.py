"""On a Mac without Apple's developer tools, /usr/bin/git is only a stub: running it opens the
"install command line developer tools" dialog. ECX treats that git as missing and never runs it."""
import os
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

from scripts import ecx_packs, ecx_setup

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class FindGit(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.bin = os.path.join(self.tmp, "usr", "bin")
        os.makedirs(self.bin)
        self.shim = os.path.join(self.bin, "git")
        with open(self.shim, "w") as f:
            f.write("#!/bin/sh\necho ran >> \"$(dirname \"$0\")/ran\"\nexit 1\n")
        os.chmod(self.shim, 0o755)
        self.tools = os.path.join(self.tmp, "CommandLineTools")
        self.link = os.path.join(self.tmp, "xcode_select_link")
        self.env = {"PATH": self.bin}

    def find(self, env=None, platform="darwin"):
        return ecx_packs.find_git(env or self.env, platform=platform, shim=self.shim,
                                  select_link=self.link, default_dir=self.tools)

    def tools_git(self, folder):
        os.makedirs(os.path.join(folder, "usr", "bin"), exist_ok=True)
        open(os.path.join(folder, "usr", "bin", "git"), "w").close()

    def test_the_stub_counts_as_missing_without_developer_tools(self):
        self.assertIsNone(self.find())
        self.assertFalse(os.path.exists(os.path.join(self.bin, "ran")))

    def test_the_stub_is_used_once_the_tools_are_installed(self):
        self.tools_git(self.tools)
        self.assertEqual(self.find(), self.shim)

    def test_xcode_select_choice_and_developer_dir_are_honored(self):
        xcode = os.path.join(self.tmp, "Xcode.app")
        self.tools_git(os.path.join(xcode, "Contents", "Developer"))
        os.symlink(os.path.join(xcode, "Contents", "Developer"), self.link)
        self.assertEqual(self.find(), self.shim)
        os.remove(self.link)
        self.assertIsNone(self.find())
        self.assertEqual(self.find({**self.env, "DEVELOPER_DIR": xcode}), self.shim)

    def test_another_git_and_other_systems_are_unchanged(self):
        brew = os.path.join(self.tmp, "brew")
        os.makedirs(brew)
        os.symlink(self.shim, os.path.join(brew, "git"))   # a link to the stub is still the stub
        self.assertIsNone(self.find({"PATH": brew}))
        real = os.path.join(self.tmp, "real")
        os.makedirs(real)
        with open(os.path.join(real, "git"), "w") as f:
            f.write("#!/bin/sh\n")
        os.chmod(os.path.join(real, "git"), 0o755)
        self.assertEqual(self.find({"PATH": real}), os.path.join(real, "git"))
        self.assertEqual(self.find(platform="linux"), self.shim)

    def test_status_does_not_run_the_stub(self):
        vault = os.path.join(self.tmp, "vault")
        os.makedirs(vault)
        with mock.patch.object(ecx_setup.ecx_packs, "find_git", return_value=None), \
                mock.patch.object(ecx_setup.shutil, "which", side_effect=AssertionError("which(git) used")):
            self.assertEqual(ecx_setup.origin(vault, ecx_setup.ecx_packs.find_git()), "")

    def test_no_engine_script_looks_up_git_by_name(self):
        out = subprocess.run(["grep", "-rnE", r"shutil\.which\(\"git\"\)|\[\"git\",", "scripts"], cwd=ROOT,
                             capture_output=True, text=True).stdout
        self.assertEqual(out, "", "use ecx_packs.find_git(), which skips Apple's git stub:\n" + out)


if sys.platform == "win32":
    FindGit = unittest.skip("macOS and POSIX paths")(FindGit)
