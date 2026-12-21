import json
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SETUP = os.path.join(ROOT, "scripts", "ecx_setup.py")


class EcxSetup(unittest.TestCase):
    def setUp(self):
        self.home = tempfile.mkdtemp()
        self.env = {**os.environ, "HOME": self.home, "USERPROFILE": self.home}

    def call(self, *args):
        return subprocess.run([sys.executable, SETUP, *args], env=self.env, capture_output=True, text=True)

    def test_detect_reports_agents_from_folders_without_reading_them(self):
        os.makedirs(os.path.join(self.home, ".codex"))
        bin_dir = os.path.join(self.home, "bin")
        os.makedirs(bin_dir)
        agy = os.path.join(bin_dir, "agy.cmd" if os.name == "nt" else "agy")   # Windows finds commands by extension
        with open(agy, "w") as f:
            f.write("@echo off\n" if os.name == "nt" else "#!/bin/sh\n")
        os.chmod(agy, 0o755)
        self.env["PATH"] = bin_dir
        r = self.call("detect")
        self.assertEqual(r.returncode, 0, r.stderr)
        agents = {a["id"]: a for a in json.loads(r.stdout)["agents"]}
        self.assertIn("folder ~/.codex", agents["codex"]["found"])
        self.assertIn("command agy", agents["agy"]["found"])
        self.assertFalse(agents["amp"]["installed"])
        self.assertFalse(any(a["required"] for a in agents.values()))

    def test_new_refuses_a_folder_with_files_and_open_refuses_a_missing_one(self):
        full = os.path.join(self.home, "notes")
        os.makedirs(full)
        open(os.path.join(full, "mine.md"), "w").close()
        r = self.call("plan", "--vault", full, "--mode", "new")
        self.assertFalse(json.loads(r.stdout)["ok"])
        self.assertIn("Open folder", json.loads(r.stdout)["error"])
        r = self.call("plan", "--vault", os.path.join(self.home, "nope"), "--mode", "open")
        self.assertIn("Create new", json.loads(r.stdout)["error"])

    def test_plan_is_a_dry_run_that_changes_nothing(self):
        vault = os.path.join(self.home, "fresh")
        r = self.call("plan", "--vault", vault, "--mode", "new", "--agents", "claude,codex,agy")
        out = json.loads(r.stdout)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["agents"], ["claude", "codex", "agy"])
        self.assertTrue(any("CLAUDE.md" in c for c in out["changes"]))
        self.assertFalse(os.path.exists(vault))
        self.assertFalse(os.path.exists(os.path.join(self.home, ".claude")))

    def test_run_open_adds_ecx_and_leaves_existing_files_alone(self):
        vault = os.path.join(self.home, "my vault")
        os.makedirs(vault)
        mine = os.path.join(vault, "CLAUDE.md")
        with open(mine, "w") as f:
            f.write("my own rules\n")
        r = self.call("run", "--vault", vault, "--mode", "open", "--agents", "claude,agy", "--name", "Ada")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        events = [json.loads(line) for line in r.stdout.splitlines()]
        self.assertEqual(events[-1], {"step": "done", "status": "done", "message": "ECX is set up."})
        self.assertIn("vault", {e["step"] for e in events})
        with open(mine) as f:
            self.assertEqual(f.read(), "my own rules\n")
        self.assertTrue(os.path.exists(os.path.join(vault, "AGENTS.md")))
        with open(os.path.join(self.home, ".claude", "settings.json")) as f:
            self.assertIn("guard_dangerous.py", f.read())

    def test_run_steps_are_install_sections_and_the_closing_lines_are_finish(self):
        vault = os.path.join(self.home, "v")
        r = self.call("run", "--vault", vault, "--mode", "new")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        events = [json.loads(line) for line in r.stdout.splitlines()]
        steps = {e["step"] for e in events}
        self.assertLessEqual(steps, {"check", "start", "cleanup of retired parts", "vault", "skills", "hooks", "search",
                                     "other agents", "phone vault", "install count", "finish", "done"}, steps)
        finish = [e for e in events if e["step"] == "finish"]
        self.assertEqual([e["status"] for e in finish], ["progress", "progress"])
        self.assertTrue(finish[0]["message"].startswith("Done. Open Claude Code in"))
        self.assertTrue(finish[1]["message"].startswith("Check everything any time:"))
        self.assertEqual(events[-1]["step"], "done")

    def test_plan_defaults_to_claude_and_codex(self):
        out = json.loads(self.call("plan", "--vault", os.path.join(self.home, "fresh"), "--mode", "new").stdout)
        self.assertEqual(out["agents"], ["claude", "codex"])

    def test_codex_only_setup_leaves_claude_untouched(self):
        vault = os.path.join(self.home, "v")
        out = json.loads(self.call("plan", "--vault", vault, "--mode", "new", "--agents", "codex").stdout)
        self.assertEqual(out["agents"], ["codex"])
        r = self.call("run", "--vault", vault, "--mode", "new", "--agents", "codex")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertFalse(os.path.exists(os.path.join(self.home, ".claude")))
        self.assertFalse(os.path.exists(os.path.join(vault, ".claude")))
        with open(os.path.join(vault, ".codex", "hooks.json")) as f:
            self.assertIn("inject --me codex", f.read())
        events = [json.loads(line) for line in r.stdout.splitlines()]
        finish = [e["message"] for e in events if e["step"] == "finish"]
        self.assertTrue(finish[0].startswith("Done. Open Codex in"), finish)

    def test_claude_only_setup_leaves_codex_untouched(self):
        vault = os.path.join(self.home, "v")
        r = self.call("run", "--vault", vault, "--mode", "new", "--agents", "claude")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertFalse(os.path.exists(os.path.join(self.home, ".codex")))
        self.assertFalse(os.path.exists(os.path.join(vault, ".codex")))
        with open(os.path.join(vault, ".claude", "settings.json")) as f:
            self.assertIn("inject --me claude", f.read())

    def test_plan_passes_the_phone_and_memory_server_extras(self):
        vault = os.path.join(self.home, "fresh")
        out = json.loads(self.call("plan", "--vault", vault, "--mode", "new", "--mcp").stdout)
        self.assertTrue(out["ok"], out)
        self.assertTrue(any("ecx-memory" in c or "MCP" in c or "mcp" in c for c in out["changes"]), out["changes"])

    def test_run_reports_a_bad_choice_as_an_event(self):
        r = self.call("run", "--vault", os.path.join(self.home, "nope"), "--mode", "open")
        self.assertEqual(r.returncode, 2)
        self.assertEqual(json.loads(r.stdout)["status"], "error")


if __name__ == "__main__":
    unittest.main()
