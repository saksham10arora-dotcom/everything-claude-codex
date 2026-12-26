"""Doctor tells the truth: a healthy install of any size gives no failure, and a hook that can't run is one."""
import json
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PARTS = ("VERSION", "agent-sync", "guard", "hooks", "memory", "phone-vault", "plugin", "scripts", "statusline", "templates")


class DoctorTruth(unittest.TestCase):
    ecx = ROOT

    def setUp(self):
        self.new_home()

    def new_home(self):
        self.home = os.path.realpath(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.home, ignore_errors=True)
        self.vault = os.path.join(self.home, "my vault")
        fakes = os.path.join(self.home, "bin")        # HOME alone doesn't isolate cron
        os.makedirs(fakes)
        with open(os.path.join(fakes, "crontab"), "w") as f:
            f.write("#!/bin/sh\necho 'no crontab for ada' >&2\nexit 1\n")
        os.chmod(os.path.join(fakes, "crontab"), 0o755)
        self.env = {k: v for k, v in os.environ.items() if k not in ("ECX_VAULT", "AGENT_SYNC_USER")}
        self.env.update({"HOME": self.home, "USERPROFILE": self.home, "ECX_CLAUDE_BIN": "",
                         "PATH": fakes + os.pathsep + os.environ["PATH"]})

    def script(self, name, *args):
        out = subprocess.run([sys.executable, os.path.join(self.ecx, "scripts", name), "--vault", self.vault, *args],
                             env=self.env, capture_output=True, text=True, encoding="utf-8")
        self.assertNotIn("Traceback", out.stderr)
        return out.stdout

    def failed(self):
        out = json.loads(self.script("doctor.py", "--json"))
        return {c["name"]: c["fix"] for c in out["checks"] if c["ok"] is False}

    def edit(self, change, *rel):
        path = os.path.join(self.home, *rel)
        with open(path, encoding="utf-8") as f:
            cfg = json.load(f)
        changed = change(cfg)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(cfg if changed is None else changed, f)

    def test_no_false_alarm_for_any_size_of_install(self):
        for own_settings in (False, True):
            for plugin in (False, True):
                for flags in ((), ("--core",), ("--no-claude",), ("--no-codex",), ("--no-claude", "--no-codex"),
                              ("--core", "--no-claude"), ("--core", "--no-codex")):
                    with self.subTest(flags=flags, plugin=plugin, own_settings=own_settings):
                        self.new_home()
                        if own_settings:              # a vault that was a Claude Code and Codex project already
                            for folder, name in ((".claude", "settings.json"), (".codex", "hooks.json")):
                                os.makedirs(os.path.join(self.vault, folder))
                                with open(os.path.join(self.vault, folder, name), "w") as f:
                                    f.write("{}")
                        self.script("install.py", "--name", "Ada", *flags)
                        if plugin and "--no-claude" not in flags:   # what claude writes when install registers it
                            self.edit(lambda cfg: cfg.update(enabledPlugins={"ecx@ecx": True}), ".claude", "settings.json")
                            shutil.rmtree(os.path.join(self.home, ".claude", "skills"))
                        self.assertEqual(self.failed(), {})
                        self.assertEqual(self.script("doctor.py", "--hook"), "")

    def test_the_full_install_after_core_is_checked_in_full(self):
        self.script("install.py", "--name", "Ada", "--core")
        self.script("install.py", "--name", "Ada")
        self.script("install.py", "--name", "Ada", "--core")          # takes nothing out, so it is still the full one
        self.edit(lambda cfg: cfg["hooks"].__delitem__("Stop"), ".claude", "settings.json")
        self.edit(lambda cfg: cfg["hooks"].__delitem__("Stop"), ".codex", "hooks.json")
        self.assertEqual(set(self.failed()), {"global: usage_tracker.py", "global: notify_done.py",
                                              "global: tests_before_done.py", "Codex: tests before done"})

    def test_a_hook_whose_script_is_gone_fails(self):
        self.ecx = os.path.join(self.home, "ecx")
        os.makedirs(self.ecx)
        for part in PARTS:
            src = os.path.join(ROOT, part)
            (shutil.copytree if os.path.isdir(src) else shutil.copy)(src, os.path.join(self.ecx, part))
        self.script("install.py", "--name", "Ada")
        self.assertEqual(self.failed(), {})
        moved = os.path.join(self.home, "ecx-moved")
        os.rename(self.ecx, moved)
        self.ecx = moved
        failed = self.failed()
        for name in ("global: guard_dangerous.py", "vault: session context", "vault: agent-sync"):
            self.assertIn(name, failed)
        if os.name != "nt":
            self.assertIn("Codex: agent-sync", failed)
            self.assertIn("Codex: tests before done", failed)
        words = shlex.split(failed["vault: agent-sync"][len("run "):], posix=os.name != "nt")   # the fix, pasted
        subprocess.run([sys.executable] + [w.strip('"') for w in words[1:]], env=self.env, check=True, capture_output=True)
        self.assertEqual(self.failed(), {})

    @unittest.skipIf(os.name == "nt", "Codex's hooks are PowerShell there")
    def test_a_codex_hook_whose_python_is_gone_fails(self):
        self.script("install.py", "--name", "Ada")
        for rel, name in ((("my vault", ".codex", "hooks.json"), "Codex: agent-sync"),
                          ((".codex", "hooks.json"), "Codex: tests before done")):
            self.edit(lambda cfg: json.loads(json.dumps(cfg).replace(json.dumps(sys.executable)[1:-1], "/gone/python3")), *rel)
            self.assertIn(name, self.failed())

    def test_hooks_that_are_turned_off_are_reported(self):
        self.script("install.py", "--name", "Ada")
        for rel in ((".claude", "settings.json"), ("my vault", ".claude", "settings.json")):
            self.edit(lambda cfg: cfg.update(disableAllHooks=True), *rel)
            self.assertIn("Claude Code hooks are on (disableAllHooks)", self.failed())
            self.edit(lambda cfg: cfg.update(disableAllHooks=False), *rel)
            self.assertEqual(self.failed(), {})

    def test_odd_settings_do_not_silence_doctor(self):
        self.script("install.py", "--name", "Ada")
        for odd in ([], None, {"hooks": None}, {"hooks": []}, {"hooks": {"Stop": [None, {"hooks": None}, {"hooks": [None, {"command": 5}]}]}}):
            for rel in ((".claude", "settings.json"), ("my vault", ".codex", "hooks.json")):
                with self.subTest(odd=odd, rel=rel), open(os.path.join(self.home, *rel), "w") as f:
                    json.dump(odd, f)
            self.assertIn("global: guard_dangerous.py", self.failed())
            self.assertIn("Codex: agent-sync", self.failed())
            self.assertIn("things to fix", self.script("doctor.py", "--hook"))


if __name__ == "__main__":
    unittest.main()
