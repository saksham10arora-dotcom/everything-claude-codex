"""Curated skill packs (scripts/ecx_packs.py): fetched at a pinned commit, linked, never run.
Every test fetches from local bare repos over file:// in a temp folder and uses a temp HOME, so
nothing goes over the network and nothing is written to the real home folder."""
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pack_fixtures  # noqa: E402
from fake_tools import SKIP_WINDOWS, FakeTools  # noqa: E402

from scripts import ecx_packs  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SETUP = os.path.join(ROOT, "scripts", "ecx_setup.py")
UNINSTALL = os.path.join(ROOT, "scripts", "uninstall.py")


def snapshot(root, skip=("remote", "work", "fakestate")):
    out = {}
    for d, dirs, files in os.walk(root):
        if os.path.relpath(d, root).split(os.sep)[0] in skip:
            continue
        for name in dirs + files:
            p = os.path.join(d, name)
            if os.path.islink(p):
                out[p] = ("link", os.readlink(p))
            elif os.path.isfile(p):
                with open(p, "rb") as f:
                    out[p] = ("file", hashlib.sha256(f.read()).hexdigest())
            else:
                out[p] = ("dir",)
    return out


class Table(unittest.TestCase):
    def test_default_packs_are_trimmed_to_a_short_list(self):
        for pack in ecx_packs.PACKS:
            self.assertEqual(len(pack.get("skip", [])), len(set(pack.get("skip", []))), pack["id"])
        self.assertIn("handoff", ecx_packs.BY_ID["mattpocock"]["skip"])          # ECX ships its own
        self.assertIn("slack-gif-creator", ecx_packs.BY_ID["anthropic"]["skip"])
        self.assertIn("winui-app", ecx_packs.BY_ID["openai"]["skip"])

    def test_every_pack_is_pinned_to_a_full_commit(self):
        self.assertEqual([p["id"] for p in ecx_packs.PACKS],
                         ["superpowers", "mattpocock", "anthropic", "openai", "wshobson", "trailofbits"])
        for p in ecx_packs.PACKS:
            self.assertRegex(p["commit"], r"^[0-9a-f]{40}$", p["id"])
            self.assertRegex(p["repo"], r"^[\w.-]+/[\w.-]+$")
            self.assertIn(p["default"], ("on", "codex", "off"))
            self.assertIn(p["target"], ("claude", "agents", "both"))
            self.assertTrue(p["skills"] and p["license"] and p["adds"])
        self.assertEqual(ecx_packs.BY_ID["openai"]["target"], "agents")
        self.assertEqual(ecx_packs.BY_ID["wshobson"]["agents"], ["plugins/*/agents/*.md"])

    def test_default_and_explicit_choices(self):
        self.assertEqual(ecx_packs.resolve("default"), ["superpowers", "mattpocock", "anthropic", "openai"])
        self.assertEqual(ecx_packs.resolve("default", codex=False), ["superpowers", "mattpocock", "anthropic"])
        self.assertEqual(ecx_packs.resolve("none"), [])
        self.assertEqual(ecx_packs.resolve(""), [])
        self.assertEqual(ecx_packs.resolve("trailofbits,superpowers"), ["superpowers", "trailofbits"])   # list order
        with self.assertRaises(ValueError):
            ecx_packs.resolve("superpowers,nope")

    def test_overrides_only_apply_to_a_local_base(self):
        with mock.patch.dict(os.environ, {"ECX_PACKS_BASE_URL": "https://example.com",
                                          "ECX_PACKS_PINS": "superpowers=" + "0" * 40}):
            base, pins = ecx_packs.source()
        self.assertEqual(base, "https://github.com")
        self.assertEqual(pins["superpowers"], ecx_packs.BY_ID["superpowers"]["commit"])


@SKIP_WINDOWS   # symlinks need Developer Mode there, and the fixtures use POSIX file:// paths
class Packs(unittest.TestCase):
    def setUp(self):
        self.root = os.path.realpath(tempfile.mkdtemp())
        self.home = os.path.join(self.root, "home")
        os.makedirs(self.home)
        self.base, self.shas, self.works = pack_fixtures.build(self.root)
        self.env = mock.patch.dict(os.environ, {"HOME": self.home, "USERPROFILE": self.home,
                                                "ECX_PACKS_BASE_URL": self.base,
                                                "ECX_PACKS_PINS": self.pins(*ecx_packs.BY_ID)})
        self.env.start()
        self.addCleanup(self.env.stop)
        self.said = []

    def pins(self, *ids):
        return pack_fixtures.pins(self.shas, ids)

    def say(self, sym, msg):
        self.said.append((sym, msg))

    def text(self):
        return "\n".join(m for _s, m in self.said)

    def install(self, *ids, dry=False):
        self.said = []
        ecx_packs.install(list(ids), self.home, dry, self.say)

    def install_as_windows(self, *ids):
        """install() where Windows refuses file symlinks, so subagents are copied."""
        real = os.symlink

        def no_file_links(src, dst, target_is_directory=False):
            if not target_is_directory:
                raise OSError("symlinks need Developer Mode")
            real(src, dst, target_is_directory=True)

        with mock.patch.object(ecx_packs.os, "symlink", no_file_links), \
                mock.patch.object(ecx_packs.os, "name", "nt"):
            self.install(*ids)

    def drop(self, repo, *files):
        """A newer commit of the repo without these files, and the pin moved to it."""
        for rel in files:
            os.remove(os.path.join(self.works[repo][0], *rel.split("/")))
        self.shas[repo].append(pack_fixtures.more_commit(self.works, repo, {}))
        os.environ["ECX_PACKS_PINS"] = self.pins(*ecx_packs.BY_ID)

    def path(self, *parts):
        return os.path.join(self.home, *parts)

    def into(self, link):
        return os.path.realpath(link)

    def test_links_each_pack_where_it_belongs_and_runs_nothing(self):
        os.makedirs(self.path(".claude", "skills", "mine"))     # your own skill with a pack's name
        self.install("superpowers", "mattpocock", "anthropic", "openai", "wshobson", "trailofbits")
        claude, agents = self.path(".claude", "skills"), self.path(".agents", "skills")
        packs = self.path(".ecx", "packs")
        for target in (claude, agents):
            for name in ("brainstorming", "shared", "tdd", "pdf", "python-testing", "semgrep"):
                self.assertTrue(os.path.islink(os.path.join(target, name)), (target, name))
            # trimmed from the default packs: handoff is ECX's own, scaffold-exercises is course tooling
            for name in ("notaskill", "half-done", "template", "skill-creator", "panel-review",
                         "handoff", "scaffold-exercises"):
                self.assertFalse(os.path.lexists(os.path.join(target, name)), name)
        # superpowers is first in the list: its "shared" wins everywhere
        self.assertEqual(self.into(os.path.join(claude, "shared")), os.path.join(packs, "superpowers", "skills", "shared"))
        # openai goes to ~/.agents/skills only, and anthropic (earlier) keeps pdf there
        self.assertFalse(os.path.lexists(os.path.join(claude, "gh-fix-ci")))
        self.assertTrue(os.path.islink(os.path.join(agents, "gh-fix-ci")))
        self.assertEqual(self.into(os.path.join(agents, "pdf")), os.path.join(packs, "anthropic", "skills", "pdf"))
        # your own folder stays; the same name in ~/.agents/skills is free, so it is linked there
        self.assertFalse(os.path.islink(os.path.join(claude, "mine")))
        self.assertTrue(os.path.islink(os.path.join(agents, "mine")))
        self.assertIn("skipped ~/.claude/skills/mine (already there and not a pack link, left as is)", self.text())
        self.assertIn("skipped ~/.claude/skills/shared (already linked from superpowers)", self.text())
        # wshobson subagents: one link per name, the first plugin wins
        sub = self.path(".claude", "agents")
        self.assertEqual(sorted(os.listdir(sub)), ["debugger.md", "reviewer.md"])
        self.assertEqual(self.into(os.path.join(sub, "reviewer.md")),
                         os.path.join(packs, "wshobson", "plugins", "a", "agents", "reviewer.md"))
        # every checkout is at its pin, and nothing in a pack ran
        for pid in ecx_packs.BY_ID:
            self.assertEqual(ecx_packs.head_of(os.path.join(packs, pid)), ecx_packs.source()[1][pid])
        self.assertFalse(os.path.exists(self.path("PACK_CODE_RAN")))
        state = ecx_packs.load_state(self.home)
        self.assertEqual(sorted(state), sorted(ecx_packs.BY_ID))
        self.assertEqual(ecx_packs.counts(state["superpowers"]), (2, 0))
        self.assertEqual(ecx_packs.counts(state["wshobson"]), (1, 2))

    def test_a_commit_that_does_not_match_the_pin_links_nothing(self):
        real = ecx_packs.git_run

        def lying(git, *args, cwd=None):
            if args[-2:] == ("rev-parse", "HEAD"):
                return subprocess.CompletedProcess(args, 0, "1" * 40 + "\n", "")
            return real(git, *args, cwd=cwd)

        with mock.patch.object(ecx_packs, "git_run", lying):
            self.install("superpowers")
        self.assertIn("not the pinned", self.text())
        self.assertFalse(os.path.lexists(self.path(".claude", "skills", "brainstorming")))
        self.assertEqual(ecx_packs.load_state(self.home), {})

    def test_a_pin_the_remote_does_not_have_stops_only_that_pack(self):
        with mock.patch.dict(os.environ, {"ECX_PACKS_PINS": self.pins("anthropic") + ",superpowers=" + "2" * 40}):
            self.install("superpowers", "anthropic")
        self.assertRegex(self.text(), r"superpowers: git fetch of 2222222 failed")
        self.assertFalse(os.path.lexists(self.path(".claude", "skills", "brainstorming")))
        self.assertTrue(os.path.islink(self.path(".claude", "skills", "pdf")))
        self.assertEqual(sorted(ecx_packs.load_state(self.home)), ["anthropic"])

    def test_an_unreachable_repo_is_a_warning_and_the_rest_installs(self):
        with mock.patch.dict(os.environ, {"ECX_PACKS_BASE_URL": self.base + "-missing"}):
            self.install("superpowers")
        self.assertIn("superpowers: could not fetch", self.text())
        self.assertFalse(os.path.exists(self.path(".ecx", "packs", "superpowers")))
        self.install("superpowers", "anthropic")
        self.assertTrue(os.path.islink(self.path(".claude", "skills", "brainstorming")))

    def test_dry_run_writes_nothing_and_runs_no_git(self):
        before = snapshot(self.home)
        with mock.patch.object(ecx_packs.subprocess, "run", side_effect=AssertionError("git ran")):
            self.install("superpowers", "wshobson", dry=True)
        self.assertEqual(snapshot(self.home), before)
        self.assertIn("superpowers: would fetch file://", self.text())
        self.assertIn("would link its skill folders (skills/*)", self.text())
        self.assertIn("subagents (plugins/*/agents/*.md) into ~/.claude/agents", self.text())

        self.install("superpowers")
        before = snapshot(self.home)
        with mock.patch.object(ecx_packs.subprocess, "run", side_effect=AssertionError("git ran")):
            self.install("superpowers", dry=True)
        self.assertEqual(snapshot(self.home), before)
        self.assertIn("superpowers: nothing new to link (2 skills already linked)", self.text())

        os.makedirs(self.path(".claude", "skills", "mine"))
        self.install("anthropic")
        os.remove(self.path(".agents", "skills", "pdf"))
        with mock.patch.object(ecx_packs.subprocess, "run", side_effect=AssertionError("git ran")):
            self.install("anthropic", dry=True)
        self.assertIn("anthropic: would link 1 new skill into ~/.claude/skills, ~/.agents/skills; "
                      "1 already linked; 1 skipped because a skill of yours or an earlier pack has the name",
                      self.text())

    def test_a_rerun_changes_nothing(self):
        self.install("superpowers", "anthropic", "openai", "wshobson")
        before, state = snapshot(self.home, skip=(".ecx",)), ecx_packs.load_state(self.home)
        self.install("superpowers", "anthropic", "openai", "wshobson")
        self.assertEqual(snapshot(self.home, skip=(".ecx",)), before)
        self.assertEqual(ecx_packs.load_state(self.home), state)
        self.assertIn("superpowers: ~/.ecx/packs/superpowers is already at", self.text())
        self.assertIn("superpowers: 2 skills already linked, nothing changed", self.text())
        self.assertNotIn("fetching", self.text())

    def enable_plugin(self, claude=None, codex=None):
        if claude is not None:
            os.makedirs(self.path(".claude"), exist_ok=True)
            with open(self.path(".claude", "settings.json"), "w") as f:
                json.dump({"enabledPlugins": {"superpowers@claude-plugins-official": claude}}, f)
        if codex is not None:
            os.makedirs(self.path(".codex"), exist_ok=True)
            with open(self.path(".codex", "config.toml"), "w") as f:
                f.write('model = "x"\n\n[plugins."superpowers@openai-curated"]\n'
                        f"enabled = {'true' if codex else 'false'}\n\n[plugins.\"other@x\"]\nenabled = true\n")

    def test_setup_shows_a_pack_your_agents_already_have_as_a_plugin(self):
        status = lambda: {p["id"]: p for p in ecx_packs.status_parts(self.home)}["pack:superpowers"]
        self.assertFalse(status()["installed"])

        self.enable_plugin(claude=True, codex=False)
        part = status()
        self.assertFalse(part["installed"])
        self.assertEqual(part["detail"], "Claude Code already has it as a plugin; installing adds it to Codex")

        self.enable_plugin(claude=True, codex=True)
        part = status()
        self.assertTrue(part["installed"])
        self.assertFalse(part["removable"])
        self.assertEqual(part["detail"], "already in Claude Code and Codex as a plugin")

    def test_a_pack_your_agent_already_has_as_a_plugin_is_not_linked_twice(self):
        self.enable_plugin(claude=True, codex=False)
        self.install("superpowers")
        self.assertFalse(os.path.lexists(self.path(".claude", "skills", "brainstorming")))
        self.assertTrue(os.path.islink(self.path(".agents", "skills", "brainstorming")))
        self.assertIn("superpowers: Claude Code already has the superpowers plugin, so ~/.claude/skills was left out",
                      self.text())
        self.assertIn("superpowers: 2 skills linked into ~/.agents/skills", self.text())

        self.enable_plugin(claude=False, codex=True)
        self.install("superpowers")
        self.assertTrue(os.path.islink(self.path(".claude", "skills", "brainstorming")))
        self.assertFalse(os.path.lexists(self.path(".agents", "skills", "brainstorming")))

        self.enable_plugin(claude=True, codex=True)
        self.install("superpowers")
        for target in (".claude", ".agents"):
            self.assertFalse(os.path.lexists(self.path(target, "skills", "brainstorming")))
        self.assertIn("superpowers: Claude Code and Codex already have the superpowers plugin, "
                      "so ECX links nothing from it", self.text())
        self.assertNotIn("superpowers", ecx_packs.load_state(self.home))

    def test_a_bumped_pin_moves_the_checkout_and_relinks(self):
        self.install("superpowers")
        new = pack_fixtures.more_commit(self.works, "obra/superpowers", {"skills/writing-plans/SKILL.md": "# plans\n"})
        with mock.patch.dict(os.environ, {"ECX_PACKS_PINS": f"superpowers={new}"}):
            self.install("superpowers")
            self.assertEqual(ecx_packs.head_of(self.path(".ecx", "packs", "superpowers")), new)
        self.assertTrue(os.path.islink(self.path(".claude", "skills", "writing-plans")))
        self.assertEqual(ecx_packs.counts(ecx_packs.load_state(self.home)["superpowers"]), (3, 0))

    def test_an_earlier_pack_takes_a_name_from_a_later_one(self):
        self.install("openai")
        self.assertIn("openai", os.path.realpath(self.path(".agents", "skills", "pdf")))
        self.install("anthropic")
        self.assertIn(os.sep + "anthropic" + os.sep, os.path.realpath(self.path(".agents", "skills", "pdf")))
        self.said = []
        ecx_packs.remove("openai", self.home, False, self.say)
        self.assertTrue(os.path.islink(self.path(".agents", "skills", "pdf")))
        self.assertFalse(os.path.lexists(self.path(".agents", "skills", "gh-fix-ci")))

    def test_remove_one_pack_keeps_the_others_and_your_own(self):
        os.makedirs(self.path(".claude", "skills", "mine"))
        self.install("superpowers", "anthropic", "wshobson")
        before = snapshot(self.home)
        ecx_packs.remove("anthropic", self.home, True, self.say)      # dry
        self.assertEqual(snapshot(self.home), before)
        self.assertIn("would remove", self.text())

        ecx_packs.remove("anthropic", self.home, False, self.say)
        self.assertFalse(os.path.lexists(self.path(".claude", "skills", "pdf")))
        self.assertFalse(os.path.exists(self.path(".ecx", "packs", "anthropic")))
        self.assertTrue(os.path.isdir(self.path(".claude", "skills", "mine")))
        self.assertTrue(os.path.islink(self.path(".claude", "skills", "shared")))     # superpowers' own
        self.assertEqual(sorted(ecx_packs.load_state(self.home)), ["superpowers", "wshobson"])
        parts = {p["id"]: p for p in ecx_packs.status_parts(self.home)}
        self.assertFalse(parts["pack:anthropic"]["installed"])
        self.assertTrue(parts["pack:wshobson"]["installed"])
        self.assertRegex(parts["pack:wshobson"]["detail"], r"^1 skills and 2 subagents linked at [0-9a-f]{7}$")

        ecx_packs.remove_all(self.home, False, self.say)
        self.assertFalse(os.path.exists(self.path(".ecx", "packs")))
        self.assertFalse(os.path.exists(self.path(".ecx", "packs.json")))
        self.assertEqual(os.listdir(self.path(".claude", "skills")), ["mine"])
        self.assertEqual(os.listdir(self.path(".claude", "agents")), [])

    def test_subagent_copies_when_windows_refuses_file_symlinks(self):
        self.install_as_windows("wshobson")
        sub = self.path(".claude", "agents")
        reviewer = os.path.join(sub, "reviewer.md")
        self.assertTrue(os.path.isfile(reviewer) and not os.path.islink(reviewer))
        copies = ecx_packs.load_state(self.home)["wshobson"]["copies"]
        self.assertEqual(sorted(copies), [os.path.join(sub, "debugger.md"), reviewer])

        self.install_as_windows("wshobson")     # a re-run takes its own copies back, not as yours
        self.assertNotIn("not a pack link", self.text())
        self.assertIn("wshobson: 1 skill already linked, nothing changed", self.text())

        with open(os.path.join(sub, "debugger.md"), "a") as f:
            f.write("my edit\n")               # a copy you changed is yours now
        ecx_packs.remove("wshobson", self.home, False, self.say)
        self.assertFalse(os.path.lexists(reviewer))
        self.assertTrue(os.path.isfile(os.path.join(sub, "debugger.md")))

    def test_an_update_says_which_skills_it_removed(self):
        self.install("superpowers")
        self.drop("obra/superpowers", "skills/shared/SKILL.md")
        self.install("superpowers")
        for agent in (".claude", ".agents"):
            self.assertEqual(os.listdir(self.path(agent, "skills")), ["brainstorming"])
        self.assertIn(("-", "superpowers: removed old links: shared"), self.said)
        self.assertIn(("=", "superpowers: 1 skill already linked"), self.said)
        self.assertNotIn("nothing changed", self.text())

        self.install("superpowers")             # said once, not on every run after
        self.assertNotIn("removed", self.text())
        self.assertIn("nothing changed", self.text())

    def test_an_update_removes_subagent_copies_the_pack_dropped(self):
        self.install_as_windows("wshobson")
        self.drop("wshobson/agents", "plugins/b/agents/debugger.md")
        self.install_as_windows("wshobson")
        sub = self.path(".claude", "agents")
        self.assertEqual(os.listdir(sub), ["reviewer.md"])
        self.assertIn(("-", "wshobson: removed old links: debugger"), self.said)
        self.assertNotIn("nothing changed", self.text())
        self.assertEqual(list(ecx_packs.load_state(self.home)["wshobson"]["copies"]),
                         [os.path.join(sub, "reviewer.md")])

    def test_an_update_keeps_a_subagent_copy_you_changed(self):
        self.install_as_windows("wshobson")
        debugger = self.path(".claude", "agents", "debugger.md")
        with open(debugger, "a") as f:
            f.write("my edit\n")
        self.drop("wshobson/agents", "plugins/b/agents/debugger.md")
        self.install_as_windows("wshobson")
        with open(debugger) as f:
            self.assertEqual(f.read(), "debugger\nmy edit\n")
        self.assertNotIn("removed", self.text())

    def test_a_link_you_replaced_is_not_removed(self):
        self.install("superpowers")
        link = self.path(".claude", "skills", "brainstorming")
        os.unlink(link)
        os.makedirs(link)
        ecx_packs.remove("superpowers", self.home, False, self.say)
        self.assertTrue(os.path.isdir(link) and not os.path.islink(link))

    def test_doctor(self):
        self.install("superpowers")
        checks, warns = [], []
        ecx_packs.doctor(self.home, lambda ok, name, fix="": checks.append((ok, name)),
                         lambda name, note: warns.append(name))
        self.assertEqual(warns, [])
        self.assertTrue(checks and checks[0][0] and checks[0][1].startswith("skill pack at its pinned commit"))
        with mock.patch.dict(os.environ, {"ECX_PACKS_PINS": "superpowers=" + "3" * 40}):
            ecx_packs.doctor(self.home, lambda *a: None, lambda name, note: warns.append(name))
        self.assertEqual(warns, ["skill pack not at its pinned commit (superpowers)"])
        warns.clear()
        broken = self.path(".claude", "skills", "shared")
        os.unlink(broken)
        os.symlink(os.path.join(self.path(".ecx", "packs", "superpowers"), "gone"), broken)
        ecx_packs.doctor(self.home, lambda *a: None, lambda name, note: warns.append(name))
        self.assertEqual(warns, ["broken skill pack links (superpowers: 1)"])


@SKIP_WINDOWS
class SetupAndUninstall(unittest.TestCase):
    """The app's contract: ecx_setup.py plan/run --packs, status parts pack:<id>, remove --part pack:<id>,
    and the full uninstall."""

    def setUp(self):
        self.root = os.path.realpath(tempfile.mkdtemp())
        self.home = os.path.join(self.root, "home")
        self.vault = os.path.join(self.home, "notes")
        os.makedirs(self.vault)
        base, shas, _works = pack_fixtures.build(self.root, ["obra/superpowers", "anthropics/skills", "openai/skills",
                                                             "mattpocock/skills"])
        self.fake = FakeTools(self.home)
        self.env = self.fake.env({**os.environ, "HOME": self.home, "USERPROFILE": self.home,
                                  "PYTHONIOENCODING": "utf-8"})
        self.env.update({"ECX_PACKS_BASE_URL": base,
                         "ECX_PACKS_PINS": pack_fixtures.pins(shas, ["superpowers", "anthropic", "openai", "mattpocock"])})

    def call(self, script, *args, ok=True):
        r = subprocess.run([sys.executable, script, *args], env=self.env, capture_output=True, text=True,
                           encoding="utf-8", timeout=300)
        if ok:
            self.assertEqual(r.returncode, 0, r.stdout[-3000:] + r.stderr[-3000:])
        return r

    def status(self):
        return {p["id"]: p for p in json.loads(self.call(SETUP, "status", "--vault", self.vault).stdout)["parts"]}

    def test_plan_lists_the_packs_and_changes_nothing(self):
        before = snapshot(self.home, skip=("fakestate",))
        r = self.call(SETUP, "plan", "--vault", self.vault, "--mode", "open", "--packs", "default")
        out = json.loads(r.stdout)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["packs"], ["superpowers", "mattpocock", "anthropic", "openai"])
        fetches = [c for c in out["changes"] if "would fetch" in c]
        self.assertEqual(len(fetches), 4, out["changes"])
        self.assertEqual(snapshot(self.home, skip=("fakestate",)), before)

        r = self.call(SETUP, "plan", "--vault", self.vault, "--mode", "open")
        self.assertEqual(json.loads(r.stdout)["packs"], [])
        self.assertFalse(any("would fetch" in c for c in json.loads(r.stdout)["changes"]))

        r = self.call(SETUP, "plan", "--vault", self.vault, "--mode", "open", "--packs", "nope", ok=False)
        self.assertEqual(r.returncode, 2)
        self.assertIn("Unknown skill pack: nope", json.loads(r.stdout)["error"])

    def test_run_status_remove_and_uninstall(self):
        parts = self.status()
        packs = [i for i in parts if i.startswith("pack:")]
        self.assertEqual(packs, ["pack:" + p for p in ecx_packs.BY_ID])
        self.assertFalse(any(parts[i]["installed"] for i in packs))
        self.assertTrue(all(parts[i]["removable"] for i in packs))
        self.assertIn("not installed (obra/superpowers at 522986d, MIT)", parts["pack:superpowers"]["detail"])
        self.assertEqual(parts["pack:openai"]["default"], "codex")

        r = self.call(SETUP, "run", "--vault", self.vault, "--mode", "open", "--name", "Ada",
                      "--packs", "superpowers,anthropic,openai")
        events = [json.loads(line) for line in r.stdout.splitlines()]
        self.assertEqual(events[-1]["status"], "done", events[-5:])
        self.assertIn({"step": "skill packs", "status": "started", "message": "Skill packs"},
                      [{k: e[k] for k in ("step", "status", "message")} for e in events])
        parts = self.status()
        self.assertEqual([i for i in parts if i.startswith("pack:") and parts[i]["installed"]],
                         ["pack:superpowers", "pack:anthropic", "pack:openai"])
        self.assertRegex(parts["pack:superpowers"]["detail"], r"^2 skills linked at [0-9a-f]{7}$")
        self.assertRegex(parts["pack:openai"]["detail"], r"^1 skills linked at [0-9a-f]{7}$")   # pdf: anthropic's
        skills = os.path.join(self.home, ".claude", "skills")
        self.assertTrue(os.path.islink(os.path.join(skills, "boot")))        # ECX's own core skills too

        r = self.call(SETUP, "remove", "--vault", self.vault, "--part", "pack:anthropic")
        events = [json.loads(line) for line in r.stdout.splitlines()]
        self.assertEqual(events[0], {"step": "pack:anthropic", "status": "started",
                                     "message": "Removing the Anthropic skills skill pack"})
        self.assertEqual(events[-1]["status"], "done")
        self.assertFalse(os.path.lexists(os.path.join(skills, "pdf")))
        self.assertTrue(os.path.islink(os.path.join(skills, "brainstorming")))
        self.assertFalse(self.status()["pack:anthropic"]["installed"])

        self.call(UNINSTALL, "--vault", self.vault)
        self.assertFalse(os.path.exists(os.path.join(self.home, ".ecx", "packs")))
        self.assertFalse(os.path.exists(os.path.join(self.home, ".ecx", "packs.json")))
        for d in (skills, os.path.join(self.home, ".agents", "skills")):
            left = [n for n in os.listdir(d) if os.path.islink(os.path.join(d, n))] if os.path.isdir(d) else []
            self.assertEqual(left, [], d)
        self.assertFalse(any(re.match(r"pack:.*", i) and p["installed"] for i, p in self.status().items()))


if __name__ == "__main__":
    unittest.main()
