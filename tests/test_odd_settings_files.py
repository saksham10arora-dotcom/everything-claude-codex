"""Settings files ECX can't merge into (not JSON, an unexpected shape, read only): install stops before it
changes anything and says which file and why, and uninstall never stops halfway."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MINE = {"type": "command", "command": "echo mine"}


class OddSettings(unittest.TestCase):
    def setUp(self):
        self.new_home()

    def new_home(self):
        self.home = os.path.realpath(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.home, ignore_errors=True)
        self.vault = os.path.join(self.home, "vault")
        fakes = os.path.join(self.home, "bin")        # HOME alone doesn't isolate cron
        os.makedirs(fakes)
        with open(os.path.join(fakes, "crontab"), "w") as f:
            f.write("#!/bin/sh\necho 'no crontab for ada' >&2\nexit 1\n")
        os.chmod(os.path.join(fakes, "crontab"), 0o755)
        self.env = {**os.environ, "HOME": self.home, "USERPROFILE": self.home, "ECX_CLAUDE_BIN": "",
                    "PATH": fakes + os.pathsep + os.environ["PATH"]}

    def script(self, name, *args):
        out = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", name), "--vault", self.vault, *args],
                             env=self.env, capture_output=True, text=True, encoding="utf-8")
        self.assertNotIn("Traceback", out.stderr)
        return out

    def write(self, rel, data):
        path = os.path.join(self.home, *rel.split("/"))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(data if isinstance(data, str) else json.dumps(data))
        return path

    def files(self):
        return sorted(os.path.join(d, n) for d, _, names in os.walk(self.home) for n in names)

    def refused(self, rel, data, *args):
        self.new_home()
        path = self.write(rel, data)
        before = self.files()
        out = self.script("install.py", "--name", "Ada", *args)
        self.assertEqual(out.returncode, 1, out.stdout)
        self.assertIn("ECX didn't change anything", out.stdout)
        self.assertIn(rel, out.stdout.replace("\\", "/"))
        self.assertEqual(self.files(), before)
        with open(path, encoding="utf-8") as f:
            self.assertEqual(f.read(), data if isinstance(data, str) else json.dumps(data))
        self.assertEqual(self.script("uninstall.py").returncode, 0)

    def test_install_stops_before_changing_anything(self):
        shapes = ("[]", "null", {"hooks": None}, {"hooks": []}, {"hooks": {"Stop": None}}, {"hooks": {"Stop": {}}},
                  {"hooks": {"Stop": ["x"]}}, {"hooks": {"Stop": [{"hooks": None}]}}, {"hooks": {"Stop": [{"hooks": [None]}]}},
                  {"hooks": {"Stop": [{"hooks": [{"command": 5}]}]}}, {"env": None})
        for rel in (".claude/settings.json", "vault/.codex/hooks.json"):
            for data in shapes:
                with self.subTest(rel=rel, data=data):
                    self.refused(rel, data)

    def test_the_files_of_the_other_agents_are_checked_first_too(self):
        for rel, flag in ((".cursor/hooks.json", "--with-cursor"), (".gemini/config/hooks.json", "--with-agy")):
            for data in ("", '{ // mine\n "version": 1 }', "[]"):
                with self.subTest(rel=rel, data=data):
                    self.refused(rel, data, flag)
        self.refused(".cursor/hooks.json", {"version": 1, "hooks": None}, "--with-cursor")
        self.refused(".gemini/config/hooks.json", {"ecx-session-start": None}, "--with-agy")
        self.refused(".agent-sync/config.json", "[]")

    @unittest.skipIf(os.name == "nt" or (hasattr(os, "geteuid") and os.geteuid() == 0), "needs a file this user can't write")
    def test_read_only_settings(self):
        path = self.write(".claude/settings.json", {"model": "opus"})
        os.chmod(path, 0o400)
        before = self.files()
        out = self.script("install.py", "--name", "Ada")
        self.assertEqual(out.returncode, 1, out.stdout)
        self.assertIn(".claude/settings.json", out.stdout)
        self.assertEqual(self.files(), before)
        os.chmod(path, 0o600)
        self.assertEqual(self.script("install.py", "--name", "Ada").returncode, 0)
        os.chmod(path, 0o400)
        out = self.script("uninstall.py")             # says so, and still cleans the other files
        self.assertIn("can't write", out.stdout)
        with open(path) as f:
            self.assertIn("guard_dangerous.py", f.read())
        self.assertFalse(os.path.exists(os.path.join(self.vault, ".claude", "settings.json")))

    def test_uninstall_skips_entries_it_does_not_know(self):
        self.script("install.py", "--name", "Ada")
        path = os.path.join(self.home, ".claude", "settings.json")
        with open(path) as f:
            cfg = json.load(f)
        odd = [{"hooks": None}, {"hooks": [None, "text", {"command": 5}, MINE]}, "text", None]
        cfg["hooks"]["Stop"] = odd + cfg["hooks"]["Stop"]
        cfg["hooks"]["Notification"] = None
        with open(path, "w") as f:
            json.dump(cfg, f)
        self.assertEqual(self.script("uninstall.py").returncode, 0)
        with open(path) as f:
            self.assertEqual(json.load(f), {"hooks": {"Stop": odd, "Notification": None}})

    def test_cursor_keeps_its_version(self):
        for mine in ({"version": 1}, {"version": 1, "hooks": {}}, {"version": 1, "hooks": {"sessionStart": []}},
                     {"version": 1, "hooks": {"stop": [{"command": "echo mine"}]}}):
            with self.subTest(mine=mine):
                self.new_home()
                path = self.write(".cursor/hooks.json", mine)
                self.script("install.py", "--name", "Ada", "--with-cursor")
                self.script("uninstall.py")
                with open(path) as f:
                    self.assertEqual(json.load(f), mine)


if __name__ == "__main__":
    unittest.main()
