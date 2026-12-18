"""The ten skills ship inside the ECX plugin: Claude Code loads them as /ecx:<name> (no clash with its own
/ship), Codex gets them as folder links. Runs in a temp HOME with a fake claude command."""
import json
import os
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fake_tools import SKIP_WINDOWS, FakeTools  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SETUP = os.path.join(ROOT, "scripts", "ecx_setup.py")
UNINSTALL = os.path.join(ROOT, "scripts", "uninstall.py")
PLUGIN_SKILLS = os.path.join(ROOT, "plugin", "skills")
SKILLS = sorted(s for s in os.listdir(PLUGIN_SKILLS) if s != "setup")


class Layout(unittest.TestCase):
    def test_the_ten_skills_live_in_the_plugin(self):
        self.assertFalse(os.path.exists(os.path.join(ROOT, "skills")))
        self.assertEqual(SKILLS, ["boot", "catchup", "changelog", "debug-loop", "explain-diff", "handoff",
                                  "pr-description", "review-before-push", "ship", "watchdog"])

    def test_skills_find_their_files_from_the_plugin_or_the_codex_link(self):
        catchup = open(os.path.join(PLUGIN_SKILLS, "catchup", "SKILL.md"), encoding="utf-8").read()
        self.assertIn("${CLAUDE_SKILL_DIR}/catchup.py", catchup)
        self.assertIn("~/.agents/skills/catchup/catchup.py", catchup)
        watchdog = open(os.path.join(PLUGIN_SKILLS, "watchdog", "SKILL.md"), encoding="utf-8").read()
        self.assertIn("readlink ~/.agents/skills/watchdog)\")/../..", watchdog)


@SKIP_WINDOWS
class Install(unittest.TestCase):
    def setUp(self):
        self.home = os.path.realpath(tempfile.mkdtemp())
        self.vault = os.path.join(self.home, "notes")
        os.makedirs(self.vault)
        self.fake = FakeTools(self.home, tools=("qmd", "npm", "gh", "git", "claude"))
        self.env = self.fake.env({**os.environ, "HOME": self.home, "USERPROFILE": self.home,
                                  "PYTHONIOENCODING": "utf-8"})
        self.env["ECX_CLAUDE_BIN"] = os.path.join(self.fake.bin, "claude")

    def run_py(self, *args):
        r = subprocess.run([sys.executable, *args], env=self.env, capture_output=True, text=True,
                           encoding="utf-8", timeout=300)
        self.assertEqual(r.returncode, 0, r.stdout[-3000:] + r.stderr[-3000:])
        return r.stdout

    def install(self, *extra):
        out = self.run_py(SETUP, "run", "--vault", self.vault, "--mode", "open", "--name", "Ada", *extra)
        self.assertEqual(json.loads(out.splitlines()[-1])["status"], "done", out[-2000:])
        return out

    def claude_calls(self):
        return [c[1:] for c in self.fake.calls("claude") if c[1:3] != ["plugin", "list"]
                and c[1:4] != ["plugin", "marketplace", "list"]]

    def links(self, agent):
        d = os.path.join(self.home, agent, "skills")
        return sorted(os.listdir(d)) if os.path.isdir(d) else []

    def test_registers_the_plugin_and_links_skills_for_codex_only(self):
        self.install()
        self.assertEqual(self.claude_calls(), [["plugin", "marketplace", "add", ROOT],
                                               ["plugin", "install", "ecx@ecx", "--scope", "user"]])
        self.assertEqual(self.links(".claude"), [])
        self.assertEqual(self.links(".agents"), SKILLS)

    def test_old_claude_links_move_to_the_plugin_and_your_own_skills_stay(self):
        skills = os.path.join(self.home, ".claude", "skills")
        os.makedirs(os.path.join(skills, "mine"))
        os.symlink(os.path.join(ROOT, "skills", "boot"), os.path.join(skills, "boot"))           # before the move
        os.symlink(os.path.join(PLUGIN_SKILLS, "ship"), os.path.join(skills, "ship"))
        self.install()
        self.assertEqual(self.links(".claude"), ["mine"])

    def test_an_ecx_plugin_you_already_have_is_left_alone(self):
        self.env["FAKE_CLAUDE_PLUGINS"] = "ecx@claude-plugins-official"
        self.install()
        self.assertEqual(self.claude_calls(), [])
        self.assertEqual(self.links(".claude"), [])

    def test_a_marketplace_already_added_is_not_added_again(self):
        self.install()
        self.run_py(os.path.join(ROOT, "scripts", "uninstall.py"), "--vault", self.vault)
        self.fake.calls()  # (log kept; only new calls matter below)
        before = len(self.claude_calls())
        st = os.path.join(self.fake.state, "plugins.json")
        data = json.load(open(st))
        data["markets"]["ecx"] = ROOT
        json.dump(data, open(st, "w"))
        self.install()
        self.assertEqual(self.claude_calls()[before:], [["plugin", "install", "ecx@ecx", "--scope", "user"]])

    def test_without_claude_skills_are_linked_as_before(self):
        self.env["ECX_CLAUDE_BIN"] = ""
        self.install()
        self.assertEqual(self.links(".claude"), SKILLS)
        self.assertEqual(self.links(".agents"), SKILLS)

    def test_a_failing_claude_falls_back_to_links(self):
        self.env["FAKE_CLAUDE_FAILS"] = "1"
        out = self.install()
        self.assertEqual(self.links(".claude"), SKILLS)
        self.assertIn("linked into", out)

    def test_dry_run_registers_nothing(self):
        out = self.run_py(os.path.join(ROOT, "scripts", "install.py"), "--vault", self.vault, "--name", "Ada",
                          "--dry-run")
        self.assertIn("would register the ECX plugin", out)
        self.assertEqual(self.claude_calls(), [])

    def test_status_reports_the_plugin(self):
        self.install()
        out = json.loads(self.run_py(SETUP, "status", "--vault", self.vault))
        core = next(p for p in out["parts"] if p["id"] == "core")
        self.assertIn("skills: ECX plugin", core["detail"])

    def test_uninstall_removes_the_plugin_it_registered(self):
        self.install()
        self.run_py(UNINSTALL, "--vault", self.vault)
        self.assertEqual(self.claude_calls()[-2:], [["plugin", "uninstall", "ecx@ecx", "--scope", "user"],
                                                    ["plugin", "marketplace", "remove", "ecx"]])
        self.assertEqual(self.links(".agents"), [])

    def test_uninstall_leaves_a_plugin_from_the_directory_alone(self):
        self.env["FAKE_CLAUDE_PLUGINS"] = "ecx@claude-plugins-official"
        self.install()
        self.run_py(UNINSTALL, "--vault", self.vault)
        self.assertEqual(self.claude_calls(), [])


if __name__ == "__main__":
    unittest.main()
