"""Install and uninstall leave your own hooks and status line alone, even when a script of yours has the
same folder and file name as one of ECX's (~/.claude/hooks/notify_done.py)."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# folder/name of ECX scripts, today's and retired ones, that a user can have too
MINE = ("hooks/guard_dangerous.py", "hooks/notify_done.py", "hooks/tests_before_done.py", "hooks/usage_tracker.py",
        "hooks/auto_allow_reads.py", "hooks/ai_tell_guard.sh", "scripts/doctor.py", "statusline/statusline.sh")


def hook(command, **more):
    return {"type": "command", "command": command, **more}


class OwnHooks(unittest.TestCase):
    def setUp(self):
        self.home = os.path.realpath(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.home, ignore_errors=True)
        self.vault = os.path.join(self.home, "vault")
        self.settings = os.path.join(self.home, ".claude", "settings.json")
        fakes = os.path.join(self.home, "bin")        # HOME alone doesn't isolate cron
        os.makedirs(fakes)
        with open(os.path.join(fakes, "crontab"), "w") as f:
            f.write("#!/bin/sh\necho 'no crontab for ada' >&2\nexit 1\n")
        os.chmod(os.path.join(fakes, "crontab"), 0o755)
        self.env = {**os.environ, "HOME": self.home, "USERPROFILE": self.home, "ECX_CLAUDE_BIN": "",
                    "PATH": fakes + os.pathsep + os.environ["PATH"]}
        self.claude = os.path.join(self.home, ".claude").replace("\\", "/")
        for name in MINE:
            path = os.path.join(self.home, ".claude", *name.split("/"))
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w") as f:
                f.write("# mine\n")

    def script(self, name, *args):
        out = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", name), "--vault", self.vault, *args],
                             env=self.env, capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
        return out.stdout

    def write(self, cfg):
        with open(self.settings, "w", encoding="utf-8") as f:
            json.dump(cfg, f, indent=2)

    def read(self):
        with open(self.settings, encoding="utf-8") as f:
            return json.load(f)

    def mine(self):
        c = self.claude
        return {
            "model": "opus", "unknownKey": {"a": [1, None, 1.5]},
            "statusLine": hook(f"bash {c}/statusline/statusline.sh", padding=0),
            "hooks": {
                "PreToolUse": [
                    {"matcher": "Bash", "hooks": [hook("echo before"), hook(f'python3 "{c}/hooks/guard_dangerous.py"', timeout=3),
                                                  hook("echo after")]},
                    {"matcher": "Edit", "hooks": [hook("npx prettier --write")]}],
                "Stop": [{"hooks": [hook(f'python3 "{c}/hooks/notify_done.py"')]},
                         {"hooks": [hook(f"python3 {c}/hooks/tests_before_done.py"), hook("say done")]},
                         {"hooks": [hook('python3 "$HOME/.claude/hooks/usage_tracker.py"')]}],
                "PermissionRequest": [{"hooks": [hook(f"python3 {c}/hooks/auto_allow_reads.py")]}],
                "PostToolUse": [{"matcher": "Write", "hooks": [hook("bash ~/.claude/hooks/ai_tell_guard.sh"),
                                                               hook('"$CLAUDE_PROJECT_DIR"/hooks/mcp_health.py')]}],
                "SessionStart": [{"hooks": [hook(f"bash -c '/usr/bin/python3 {c}/scripts/doctor.py'")]}],
                "Notification": []}}

    def test_install_keeps_your_hooks_with_the_same_names(self):
        mine = self.mine()
        self.write(mine)
        self.script("install.py", "--name", "Ada")
        after = self.read()
        self.assertEqual(after["statusLine"], mine["statusLine"])
        for event, groups in mine["hooks"].items():
            self.assertEqual(after["hooks"][event][:len(groups)], groups, event)
        guards = [h["command"] for g in after["hooks"]["PreToolUse"] for h in g["hooks"] if "guard_dangerous" in h["command"]]
        self.assertEqual(len(guards), 2, guards)      # yours and ECX's

    def test_uninstall_gives_back_the_settings_you_had(self):
        mine = self.mine()
        self.write(mine)
        self.script("install.py", "--name", "Ada")
        cfg = self.read()                             # edited after install: before, between and after ECX's
        for event, groups in cfg["hooks"].items():
            for g in groups:
                g["hooks"].append(hook(f"echo late {event}"))
        self.write(cfg)
        self.script("uninstall.py")
        after = self.read()
        for event, groups in after["hooks"].items():
            for g in groups:
                g["hooks"] = [h for h in g["hooks"] if not h["command"].startswith("echo late ")]
            after["hooks"][event] = [g for g in groups if g["hooks"]]
        after["hooks"] = {e: g for e, g in after["hooks"].items() if g or e in mine["hooks"]}
        self.assertEqual(after, mine)

    def test_hooks_of_a_deleted_or_second_ecx_still_go(self):
        other = os.path.join(self.home, "o'brien's we$ird `ecx`")
        os.makedirs(os.path.join(other, "agent-sync"))
        open(os.path.join(other, "agent-sync", "sync.py"), "w").close()
        quoted = other.replace("$", "\\$").replace("`", "\\`")
        self.write({"hooks": {"Stop": [{"hooks": [
            hook('python3 "/deleted/ecx/hooks/notify_done.py"'), hook("python3 /deleted/ecx/hooks/usage_tracker.py"),
            hook(f'python3 "{quoted}/hooks/tests_before_done.py"'),
            hook('python3 "/deleted/ecx/hooks/auto_allow_reads.py"'), hook("echo mine")]}]}})
        self.script("uninstall.py")
        self.assertEqual(self.read(), {"hooks": {"Stop": [{"hooks": [hook("echo mine")]}]}})


if __name__ == "__main__":
    unittest.main()
