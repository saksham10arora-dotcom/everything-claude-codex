"""Doctor, uninstall and a re-run use the vault and name of your last install unless you say otherwise,
and a vault that was moved is followed instead of installed twice."""
import json
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class Remembered(unittest.TestCase):
    def setUp(self):
        self.home = os.path.realpath(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.home, ignore_errors=True)
        self.vault = os.path.join(self.home, "my notes")
        fakes = os.path.join(self.home, "bin")        # HOME alone doesn't isolate cron
        os.makedirs(fakes)
        with open(os.path.join(fakes, "crontab"), "w") as f:
            f.write("#!/bin/sh\necho 'no crontab for ada' >&2\nexit 1\n")
        os.chmod(os.path.join(fakes, "crontab"), 0o755)
        self.env = {k: v for k, v in os.environ.items() if k not in ("ECX_VAULT", "AGENT_SYNC_USER")}
        self.env.update({"HOME": self.home, "USERPROFILE": self.home, "ECX_CLAUDE_BIN": "", "USER": "login-name",
                         "PATH": fakes + os.pathsep + os.environ["PATH"]})

    def script(self, name, *args, ok=True):
        out = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", name), *args],
                             env=self.env, capture_output=True, text=True, encoding="utf-8")
        self.assertNotIn("Traceback", out.stderr)
        if ok:
            self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
        return out.stdout

    def read(self, *rel):
        with open(os.path.join(self.home, *rel), encoding="utf-8") as f:
            return f.read()

    def test_doctor_checks_the_vault_you_installed(self):
        self.script("install.py", "--vault", self.vault, "--name", "Ada")
        self.assertIn(self.vault, self.script("doctor.py"))

    def test_uninstall_cleans_the_vault_you_installed(self):
        self.script("install.py", "--vault", self.vault, "--name", "Ada")
        self.script("uninstall.py")
        self.assertFalse(os.path.exists(os.path.join(self.vault, ".claude", "settings.json")))
        self.assertFalse(os.path.exists(os.path.join(self.vault, ".codex", "hooks.json")))

    def test_uninstall_of_another_folder_says_where_ecx_still_is(self):
        self.script("install.py", "--vault", self.vault, "--name", "Ada")
        out = self.script("uninstall.py", "--vault", os.path.join(self.home, "typo"))
        line = next(x for x in out.splitlines() if "ECX is still set up in" in x)
        words = shlex.split(line.split(": run ")[1], posix=os.name != "nt")
        self.assertEqual([w.strip('"') for w in words][1:], ["--uninstall", "--vault", self.vault])
        self.assertTrue(os.path.isfile(words[0].strip('"')))
        self.assertNotIn("ECX is still set up in", self.script("uninstall.py", "--vault", self.vault))

    def test_a_rerun_keeps_your_vault_and_name(self):
        self.script("install.py", "--vault", self.vault, "--name", "Ada")
        self.script("install.py", "--with-cursor")
        self.assertFalse(os.path.exists(os.path.join(self.home, "vault")))
        self.assertEqual(json.loads(self.read("my notes", ".claude", "settings.json"))["env"]["AGENT_SYNC_USER"], "Ada")
        self.assertEqual(json.loads(self.read(".agent-sync", "config.json"))["user"], "Ada")

    def test_a_moved_vault_is_followed(self):
        self.script("install.py", "--vault", self.vault, "--name", "Ada", "--with-phone")
        before = {p: self.read("my notes", *p) for p in ((".claude", "settings.json"), (".codex", "hooks.json"))}
        moved = os.path.join(self.home, "new notes")
        os.rename(self.vault, moved)
        self.script("install.py", "--vault", moved, "--with-phone")
        for path, text in before.items():
            self.assertEqual(json.loads(self.read("new notes", *path)), json.loads(text.replace("my notes", "new notes")))
        self.assertEqual(json.loads(self.read(".agent-sync", "config.json"))["chat_md"],
                         os.path.join(moved, "agents", "AGENT_CHAT.md"))
        self.script("doctor.py")

    def test_the_printed_doctor_command_can_be_pasted(self):
        out = self.script("install.py", "--vault", self.vault, "--name", "Ada")
        line = next(x for x in out.splitlines() if x.startswith("Check everything any time: "))
        words = shlex.split(line.split(": ", 1)[1], posix=os.name != "nt")
        self.assertEqual(words[2:], ["--vault", self.vault if os.name != "nt" else f'"{self.vault}"'])

    def ask(self, *answers):
        """Run ./install.sh in a terminal and type the answers. Returns the vault and name it installed for."""
        import pty
        main, sub = pty.openpty()
        p = subprocess.Popen([os.path.join(ROOT, "install.sh"), "--dry-run"], env=self.env, stdin=sub, stdout=subprocess.PIPE,
                             stderr=subprocess.STDOUT, text=True, encoding="utf-8")
        os.write(main, "".join(a + "\n" for a in answers).encode())
        out = p.communicate(timeout=60)[0]
        os.close(main)
        os.close(sub)
        self.assertEqual(p.returncode, 0, out)
        lines = out.splitlines()
        return (next(x for x in lines if x.startswith("  vault: "))[9:],
                next(x for x in lines if x.startswith("ECX: installing for "))[20:])

    @unittest.skipIf(os.name == "nt", "needs a pseudo-terminal")
    def test_a_folder_dragged_into_the_terminal(self):
        cloud = os.path.join(self.home, "Library", "Mobile Documents", "com~apple~CloudDocs", "नोट्स")
        for typed in (cloud.replace(" ", "\\ ").replace("~", "\\~") + " ", f"'{cloud}'", f'"{cloud}"', cloud,
                      "~/Library/Mobile Documents/com~apple~CloudDocs/नोट्स"):
            with self.subTest(typed=typed):
                self.assertEqual(self.ask(typed, "Ada", "n"), (cloud, "Ada"))
        self.assertEqual(self.ask("", "Ada", ""), (os.path.join(self.home, "vault"), "Ada"))

    @unittest.skipIf(os.name == "nt", "needs a pseudo-terminal")
    def test_a_relative_vault_is_never_put_inside_ecx(self):
        self.assertEqual(self.ask("notes", "Ada", "n"), (os.path.join(self.home, "notes"), "Ada"))
        out = subprocess.run([os.path.join(ROOT, "install.sh"), "--vault", "notes", "--name", "Ada", "--dry-run"],
                             cwd=os.path.join(self.home, "bin"), env=self.env, capture_output=True, text=True).stdout
        self.assertIn("vault: " + os.path.join(self.home, "bin", "notes"), out)

    @unittest.skipIf(os.name == "nt", "needs a pseudo-terminal")
    def test_enter_on_a_rerun_keeps_your_vault_and_name(self):
        self.script("install.py", "--vault", self.vault, "--name", "Ada")
        self.assertEqual(self.ask("", "", ""), (self.vault, "Ada"))


if __name__ == "__main__":
    unittest.main()
