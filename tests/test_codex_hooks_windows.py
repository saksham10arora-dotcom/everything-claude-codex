"""Codex on Windows runs hook commands in PowerShell. These run the installed commands the same way."""
import json
import os
import subprocess
import sys
import tempfile
import unittest

from sync_env import sync_env

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SYNC = os.path.join(ROOT, "agent-sync", "sync.py")
SYSTEM32 = os.path.join(os.environ.get("SystemRoot", r"C:\Windows"), "System32")
POWERSHELL = os.path.join(SYSTEM32, "WindowsPowerShell", "v1.0", "powershell.exe")


@unittest.skipUnless(os.name == "nt", "PowerShell hooks are Windows only")
class CodexHooks(unittest.TestCase):
    def setUp(self):
        # a space, like many Windows user folders; realpath because the installer writes C:\Users\RUNNER~1 out in full
        self.home = os.path.join(os.path.realpath(tempfile.mkdtemp()), "a home")
        self.project = os.path.join(self.home, "project")
        os.makedirs(self.project)
        self.env = {**sync_env(self.home), "ECX_CLAUDE_BIN": ""}

    def powershell(self, command, **env):
        return subprocess.run([POWERSHELL, "-NoProfile", "-Command", command], env={**self.env, **env}, cwd=self.project,
                              input=json.dumps({"session_id": "s1", "cwd": self.project, "prompt": "hi"}),
                              capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60)

    def commands(self, folder, event):
        with open(os.path.join(folder, ".codex", "hooks.json"), encoding="utf-8") as f:
            return [h["command"] for g in json.load(f)["hooks"][event] for h in g["hooks"]]

    def install_project(self):
        return subprocess.run([sys.executable, SYNC, "install", self.project], env=self.env, check=True,
                              capture_output=True, text=True, encoding="utf-8").stdout

    def test_the_project_hook_starts(self):
        self.install_project()
        [command] = self.commands(self.project, "UserPromptSubmit")
        r = self.powershell(command)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue(os.path.exists(os.path.join(self.home, ".agent-sync", "sessions", "codex-s1.json")), r.stderr)

    def test_a_project_hook_from_before_is_updated_once(self):
        path = os.path.join(self.project, ".codex", "hooks.json")
        os.makedirs(os.path.dirname(path))
        old = f'"{sys.executable}" "{SYNC}" inject --me codex'
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"hooks": {"UserPromptSubmit": [{"hooks": [{"type": "command", "command": old}]}]}}, f)
        self.assertIn("hooks.json: hook updated", self.install_project())
        self.assertEqual(self.commands(self.project, "UserPromptSubmit"), ["& " + old])
        self.assertIn("hooks.json: already installed", self.install_project())

    def test_phone_sync_finds_git_bash_when_only_gits_cmd_folder_is_on_path(self):
        vault = os.path.join(self.home, "vault")
        subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "install.py"), "--vault", vault, "--name", "Ada",
                        "--no-claude", "--with-phone"], env=self.env, check=True, capture_output=True)
        [command] = [c for c in self.commands(vault, "Stop") if "sync.sh" in c]
        # The same command with a harmless script in place of sync.sh, which would push.
        script, out = os.path.join(self.home, "say.sh"), os.path.join(self.home, "out.txt")
        with open(script, "w", encoding="utf-8", newline="\n") as f:
            f.write('printf %s "$ECX_VAULT" > "$OUT"\n')
        real = ROOT + "/phone-vault/sync.sh"
        self.assertIn(real, command)
        r = self.powershell(command.replace(real, script), PATH=SYSTEM32, OUT=out)
        self.assertEqual(r.returncode, 0, r.stderr)
        with open(out, encoding="utf-8") as f:
            self.assertEqual(f.read(), vault)


if __name__ == "__main__":
    unittest.main()
