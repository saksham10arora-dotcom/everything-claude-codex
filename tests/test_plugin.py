"""The Claude Code and Codex plugins ship a copy of the danger guard and a setup skill."""

import filecmp
import json
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")


class Plugin(unittest.TestCase):
    def test_plugin_guard_is_the_same_file_as_the_hook(self):
        self.assertTrue(filecmp.cmp(os.path.join(ROOT, "hooks", "guard_dangerous.py"),
                                    os.path.join(ROOT, "plugin", "hooks", "guard_dangerous.py"), shallow=False),
                        "copy hooks/guard_dangerous.py to plugin/hooks/ after changing it")

    def test_manifests_parse_and_point_at_the_plugin(self):
        load = lambda *p: json.load(open(os.path.join(ROOT, *p), encoding="utf-8"))
        self.assertEqual(load(".claude-plugin", "marketplace.json")["plugins"][0]["source"], "./plugin")
        self.assertEqual(load(".agents", "plugins", "marketplace.json")["plugins"][0]["source"]["path"], "./plugin")
        version = open(os.path.join(ROOT, "VERSION")).read().strip().split("+")[0]
        for manifest in ((".claude-plugin", "plugin.json"), (".codex-plugin", "plugin.json")):
            self.assertEqual(load("plugin", *manifest)["version"], version, manifest)
        hook = load("plugin", "hooks", "hooks.json")["hooks"]["PreToolUse"][0]
        self.assertEqual(hook["matcher"], "Bash")
        self.assertIn("${CLAUDE_PLUGIN_ROOT}/hooks/guard_dangerous.py", hook["hooks"][0]["command"])
        self.assertTrue(os.path.isfile(os.path.join(ROOT, "plugin", "skills", "setup", "SKILL.md")))

    def run_plugin_hook(self, home, path=None):
        """The plugin's hook command, run the way Claude Code runs it, on a command the guard denies."""
        command = json.load(open(os.path.join(ROOT, "plugin", "hooks", "hooks.json"),
                                 encoding="utf-8"))["hooks"]["PreToolUse"][0]["hooks"][0]["command"]
        env = {**os.environ, "HOME": home, "USERPROFILE": home, "CLAUDE_PLUGIN_ROOT": os.path.join(ROOT, "plugin"),
               "ECX_GUARD_LOG": os.path.join(home, "guard.jsonl")}
        if path:
            env["PATH"] = path
        r = subprocess.run(["bash", "-c", command], input=json.dumps(
            {"tool_name": "Bash", "tool_input": {"command": "rm -rf ~"}, "cwd": home}),
            env=env, capture_output=True, text=True, timeout=30)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout

    @unittest.skipIf(os.name == "nt", "runs the hook through bash")
    def test_plugin_guard_steps_aside_when_the_installed_guard_is_on(self):
        home = tempfile.mkdtemp()
        self.assertIn("deny", self.run_plugin_hook(home))           # plugin on its own: it guards
        os.makedirs(os.path.join(home, ".claude"))
        with open(os.path.join(home, ".claude", "settings.json"), "w") as f:
            json.dump({"hooks": {"PreToolUse": [{"matcher": "Bash", "hooks": [
                {"type": "command", "command": "python3 /x/ecx/hooks/guard_dangerous.py"}]}]}}, f)
        os.remove(os.path.join(home, "guard.jsonl"))
        self.assertEqual(self.run_plugin_hook(home), "")             # install.py's guard already does it
        self.assertFalse(os.path.exists(os.path.join(home, "guard.jsonl")), "logged twice")

    @unittest.skipIf(os.name == "nt", "runs the hook through bash")
    def test_plugin_hook_skips_a_python3_that_does_not_run(self):
        # Windows: python3 is often the Microsoft Store placeholder, which exits 9009; python works
        home, bin_dir = tempfile.mkdtemp(), tempfile.mkdtemp()
        with open(os.path.join(bin_dir, "python3"), "w") as f:
            f.write("#!/bin/sh\necho 'Python was not found' >&2\nexit 9009\n")
        os.chmod(os.path.join(bin_dir, "python3"), 0o755)
        os.symlink(sys.executable, os.path.join(bin_dir, "python"))
        self.assertIn("deny", self.run_plugin_hook(home, path=bin_dir + os.pathsep + "/usr/bin:/bin"))

    @unittest.skipUnless(os.name == "nt", "commandWindows is for Windows")
    def test_guard_runs_in_powershell_and_cmd(self):
        # Codex uses commandWindows on Windows and runs it with PowerShell or cmd, neither of which reads Bash syntax.
        with open(os.path.join(ROOT, "plugin", "hooks", "hooks.json"), encoding="utf-8") as f:
            command = json.load(f)["hooks"]["PreToolUse"][0]["hooks"][0]["commandWindows"]
        command = command.replace("${CLAUDE_PLUGIN_ROOT}", os.path.join(os.path.abspath(ROOT), "plugin"))
        for shell in (["powershell", "-NoProfile", "-Command", command], f'cmd.exe /C "{command}"'):
            r = subprocess.run(shell, capture_output=True, text=True, timeout=60,
                               input=json.dumps({"tool_name": "Bash", "tool_input": {"command": "rm -rf ~"}}))
            self.assertIn('"deny"', r.stdout, r.stderr)

    def test_directory_listing_is_the_setup_skill_without_hooks(self):
        # The Claude plugin directory takes hooks and scripts only from Verified organizations,
        # and refuses set-up steps that fetch unpinned code, so directory/ ships a guide that points to the
        # install page; plugin/ keeps the guard and the hands-on setup for GitHub installs.
        guide = open(os.path.join(ROOT, "directory", "skills", "setup", "SKILL.md"), encoding="utf-8").read()
        self.assertIn("https://github.com/saksham10arora-dotcom/everything-claude-codex#install-in-30-seconds", guide)
        self.assertNotIn("git clone", guide)
        self.assertNotIn("install.sh", guide)
        with open(os.path.join(ROOT, "README.md"), encoding="utf-8") as f:
            self.assertIn("## Install in 30 seconds", f.read())
        manifest = json.load(open(os.path.join(ROOT, "directory", ".claude-plugin", "plugin.json"), encoding="utf-8"))
        self.assertEqual(manifest["version"], open(os.path.join(ROOT, "VERSION")).read().strip().split("+")[0])
        self.assertFalse(os.path.exists(os.path.join(ROOT, "directory", "hooks")))

    def test_guard_only_plugin_ships_the_same_guard(self):
        self.assertTrue(filecmp.cmp(os.path.join(ROOT, "hooks", "guard_dangerous.py"),
                                    os.path.join(ROOT, "guard", "hooks", "guard_dangerous.py"), shallow=False))
        self.assertTrue(filecmp.cmp(os.path.join(ROOT, "plugin", "hooks", "hooks.json"),   # so the tests above cover both
                                    os.path.join(ROOT, "guard", "hooks", "hooks.json"), shallow=False))
        with open(os.path.join(ROOT, ".claude-plugin", "marketplace.json"), encoding="utf-8") as f:
            sources = {p["name"]: p["source"] for p in json.load(f)["plugins"]}
        self.assertEqual(sources["ecx-guard"], "./guard")
        with open(os.path.join(ROOT, "guard", ".claude-plugin", "plugin.json"), encoding="utf-8") as f:
            manifest = json.load(f)
        with open(os.path.join(ROOT, "VERSION"), encoding="utf-8") as f:
            self.assertEqual(manifest["version"], f.read().strip().split("+")[0])
