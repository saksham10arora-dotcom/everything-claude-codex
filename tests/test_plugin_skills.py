"""The ten skills ship inside the ECX plugin: Claude Code loads them as /ecx:<name> (no clash with its own
/ship), Codex gets them as folder links. Runs in a temp HOME with a fake claude command."""
import contextlib
import io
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
        self.assertIn('python3 "${CLAUDE_SKILL_DIR}/watchdog.py" on', watchdog)
        self.assertIn('"$HOME/.agents/skills/watchdog/watchdog.py"', watchdog)

    def test_the_watchdog_line_works_through_the_link(self):
        sys.path.insert(0, os.path.join(ROOT, "scripts"))
        import install
        home = tempfile.mkdtemp()
        link = os.path.join(home, ".agents", "skills", "watchdog")
        os.makedirs(os.path.dirname(link))
        install.link_dir(os.path.join(PLUGIN_SKILLS, "watchdog"), link)
        self.addCleanup(install.unlink_dir, link)
        env = {**os.environ, "HOME": home, "USERPROFILE": home, "PY": sys.executable}
        env["HOMEDRIVE"], env["HOMEPATH"] = os.path.splitdrive(home)   # where Windows PowerShell gets $HOME from
        # sync.py answers an unknown word with its usage and changes nothing
        script = '"$HOME/.agents/skills/watchdog/watchdog.py" nonsense'
        argv = ["sh", "-c", f'"$PY" {script}']
        if os.name == "nt":
            argv = ["powershell", "-NoProfile", "-Command", f"& $env:PY {script}; exit $LASTEXITCODE"]
        r = subprocess.run(argv, cwd=home, env=env, capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("usage: sync.py watchdog", r.stdout)

    def test_only_the_full_ecx_plugin_counts_as_on(self):
        sys.path.insert(0, os.path.join(ROOT, "scripts"))
        import ecx_plugin
        home = tempfile.mkdtemp()
        os.makedirs(os.path.join(home, ".claude"))
        for on, want in (({"ecx@claude-plugins-official": True}, False), ({"ecx@ecx": False}, False),
                         ({"ecx@ecx": True}, True)):
            with open(os.path.join(home, ".claude", "settings.json"), "w") as f:
                json.dump({"enabledPlugins": on}, f)
            self.assertEqual(ecx_plugin.enabled(home), want, on)

    def test_uninstall_leaves_no_empty_plugin_keys_in_settings_you_already_had(self):
        # `claude plugin uninstall` empties these two keys but keeps them
        sys.path.insert(0, os.path.join(ROOT, "scripts"))
        import uninstall
        emptied = {"enabledPlugins": {}, "extraKnownMarketplaces": {}}
        for before in ({"theme": "dark"}, {"theme": "dark", "enabledPlugins": {}}):
            path = os.path.join(tempfile.mkdtemp(), "settings.json")
            for name, cfg in ((path + ".ecx-bak", before), (path, {**before, **emptied, "ecx": 1})):
                with open(name, "w", encoding="utf-8") as f:
                    json.dump(cfg, f)
            with contextlib.redirect_stdout(io.StringIO()):
                uninstall.clean_file(path, lambda cfg: [f"ecx {cfg.pop('ecx')}"])
            with open(path, encoding="utf-8") as f:
                self.assertEqual(json.load(f), before)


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
        self.env["FAKE_CLAUDE_PLUGINS"] = "ecx@ecx"
        self.env["FAKE_CLAUDE_MARKETS"] = json.dumps({"ecx": ROOT})
        self.install()
        self.assertEqual(self.claude_calls(), [])
        self.assertEqual(self.links(".claude"), [])

    def test_the_setup_only_plugin_from_the_directory_still_gets_the_full_one(self):
        self.env["FAKE_CLAUDE_PLUGINS"] = "ecx@claude-plugins-official"
        self.install()
        self.assertEqual(self.claude_calls(), [["plugin", "marketplace", "add", ROOT],
                                               ["plugin", "install", "ecx@ecx", "--scope", "user"]])
        self.assertEqual(self.links(".claude"), [])

    def test_a_turned_off_ecx_plugin_falls_back_to_links(self):
        self.env["FAKE_CLAUDE_PLUGINS"] = "ecx@ecx"
        self.env["FAKE_CLAUDE_DISABLED"] = "ecx@ecx"
        self.env["FAKE_CLAUDE_MARKETS"] = json.dumps({"ecx": ROOT})
        out = self.install()
        self.assertEqual(self.claude_calls(), [])
        self.assertEqual(self.links(".claude"), SKILLS)
        self.assertIn("turned off", out)

    def test_a_moved_checkout_repoints_the_marketplace(self):
        self.env["FAKE_CLAUDE_PLUGINS"] = "ecx@ecx"
        self.env["FAKE_CLAUDE_MARKETS"] = json.dumps({"ecx": os.path.join(self.home, "gone")})
        self.install()
        self.assertEqual(self.claude_calls(), [["plugin", "marketplace", "remove", "ecx"],
                                               ["plugin", "marketplace", "add", ROOT],
                                               ["plugin", "install", "ecx@ecx", "--scope", "user"]])
        self.assertEqual(self.links(".claude"), [])

    def test_a_fresh_machine_backs_up_nothing_and_uninstall_removes_the_settings(self):
        self.install()
        settings = os.path.join(self.home, ".claude", "settings.json")
        self.assertFalse(os.path.exists(settings + ".ecx-bak"))
        self.assertTrue(os.path.exists(settings + ".ecx-new"))
        self.run_py(UNINSTALL, "--vault", self.vault)
        self.assertFalse(os.path.exists(settings), open(settings).read() if os.path.exists(settings) else "")

    def test_the_settings_backup_is_taken_before_the_plugin_is_added(self):
        settings = os.path.join(self.home, ".claude", "settings.json")
        os.makedirs(os.path.dirname(settings))
        with open(settings, "w") as f:
            json.dump({"theme": "dark"}, f)
        self.install()
        self.assertEqual(json.load(open(settings + ".ecx-bak")), {"theme": "dark"})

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
        state = json.load(open(os.path.join(self.fake.state, "plugins.json")))
        self.assertEqual(state["plugins"], ["ecx@claude-plugins-official"])

    def test_uninstall_leaves_an_ecx_plugin_from_another_marketplace_alone(self):
        other = tempfile.mkdtemp()
        self.env["FAKE_CLAUDE_PLUGINS"] = "ecx@ecx"
        self.env["FAKE_CLAUDE_MARKETS"] = json.dumps({"ecx": other})
        self.install()
        self.run_py(UNINSTALL, "--vault", self.vault)
        self.assertNotIn(["plugin", "uninstall", "ecx@ecx", "--scope", "user"], self.claude_calls())


if __name__ == "__main__":
    unittest.main()
