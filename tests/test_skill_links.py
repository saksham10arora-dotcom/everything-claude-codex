"""Skill links: a symlink where allowed, a directory junction on Windows when symlinks need admin rights."""

import os
import sys
import tempfile
import types
import unittest
from unittest import mock

from scripts import install, uninstall


def no_symlink_privilege(*args, **kwargs):
    e = OSError(22, "A required privilege is not held by the client")
    e.winerror = 1314
    raise e


class LinkDir(unittest.TestCase):
    def setUp(self):
        self.src, self.dst = os.path.join(tempfile.mkdtemp(), "boot"), os.path.join(tempfile.mkdtemp(), "boot")

    def test_falls_back_to_a_junction_when_windows_refuses_a_symlink(self):
        made = []
        fake = types.SimpleNamespace(CreateJunction=lambda src, dst: made.append((src, dst)))
        with mock.patch.object(install.os, "symlink", no_symlink_privilege), \
                mock.patch.object(install.os, "name", "nt"), mock.patch.dict(sys.modules, {"_winapi": fake}):
            install.link_dir(self.src, self.dst)
        self.assertEqual(made, [(self.src, self.dst)])

    def test_other_errors_are_not_hidden(self):
        def exists(*args, **kwargs):
            raise FileExistsError(17, "exists")
        with mock.patch.object(install.os, "symlink", exists), mock.patch.object(install.os, "name", "nt"):
            with self.assertRaises(FileExistsError):
                install.link_dir(self.src, self.dst)
        with mock.patch.object(install.os, "symlink", no_symlink_privilege), mock.patch.object(install.os, "name", "posix"):
            with self.assertRaises(OSError):
                install.link_dir(self.src, self.dst)

    @unittest.skipUnless(os.name == "nt", "directory junctions are Windows only")
    def test_a_junction_counts_as_a_link_for_install_and_uninstall(self):
        import _winapi
        skills = os.path.join(uninstall.ECX, "plugin", "skills")
        name = sorted(os.listdir(skills))[0]
        link = os.path.join(tempfile.mkdtemp(), name)
        _winapi.CreateJunction(os.path.join(skills, name), link)
        self.assertTrue(install.is_link(link))
        self.assertTrue(uninstall.points_into_ecx(link))
        uninstall.remove_link(link)
        self.assertFalse(os.path.lexists(link))
        self.assertTrue(os.path.isdir(os.path.join(skills, name)))   # the skill itself is untouched

    def test_a_plain_folder_is_not_a_link(self):
        os.makedirs(self.src)
        self.assertFalse(install.is_link(self.src))
        self.assertFalse(uninstall.points_into_ecx(self.src))
        self.assertFalse(install.is_link(self.dst))   # missing


if __name__ == "__main__":
    unittest.main()
