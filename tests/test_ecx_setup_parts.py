"""ecx_setup.py status and remove, the engine behind the app's Setup page, and the re-run that adds
a part. Everything runs in a temp HOME with fake gh / qmd / npm on a PATH of their own."""
import collections
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fake_tools import SKIP_WINDOWS, FakeTools  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from scripts import ecx_setup  # noqa: E402
SETUP = os.path.join(ROOT, "scripts", "ecx_setup.py")
SKILLS = sorted(s for s in os.listdir(os.path.join(ROOT, "plugin", "skills")) if s != "setup")
PACKS = ["pack:superpowers", "pack:mattpocock", "pack:anthropic", "pack:openai", "pack:wshobson", "pack:trailofbits"]
REMOVABLE = ["agy", "opencode", "cursor", "copilot", "cline", "amp", "search", "phone", "mcp",
             "wake", "personal_os"] + PACKS


def hook_commands(path):
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as f:
        cfg = json.load(f)
    return [h["command"] for groups in cfg.get("hooks", {}).values() for g in groups for h in g.get("hooks", [])]


@SKIP_WINDOWS
class SetupParts(unittest.TestCase):
    def setUp(self):
        self.home = os.path.realpath(tempfile.mkdtemp())
        self.vault = os.path.join(self.home, "notes")
        os.makedirs(self.vault)
        self.fake = FakeTools(self.home)
        self.env = self.fake.env({**os.environ, "HOME": self.home, "USERPROFILE": self.home,
                                  "PYTHONIOENCODING": "utf-8"})

    def call(self, *args, ok=True):
        r = subprocess.run([sys.executable, SETUP, *args], env=self.env, capture_output=True, text=True,
                           encoding="utf-8", timeout=300)
        if ok:
            self.assertEqual(r.returncode, 0, r.stdout[-3000:] + r.stderr[-3000:])
        return r

    def install(self, *extra):
        r = self.call("run", "--vault", self.vault, "--mode", "open", "--name", "Ada", *extra)
        self.assertEqual(json.loads(r.stdout.splitlines()[-1])["status"], "done", r.stdout[-2000:])

    def status(self):
        out = json.loads(self.call("status", "--vault", self.vault).stdout)
        self.assertEqual(out["vault"], self.vault)
        return {p["id"]: p for p in out["parts"]}

    def remove(self, part, *extra, ok=True):
        r = self.call("remove", "--vault", self.vault, "--part", part, *extra, ok=ok)
        events = [json.loads(line) for line in r.stdout.splitlines()]
        for e in events:
            self.assertEqual(set(e), {"step", "status", "message"}, e)
        self.assertEqual(events[-1]["step"], "done", events)
        return r, events

    def snapshot(self):
        """Every path under HOME (the fake tools' own state aside) with its type, content and mtime."""
        out = {}
        for d, dirs, files in os.walk(self.home):
            if os.path.relpath(d, self.home).split(os.sep)[0] == "fakestate":
                continue
            for name in dirs + files:
                p = os.path.join(d, name)
                if os.path.islink(p):
                    out[p] = ("link", os.readlink(p))
                elif os.path.isfile(p):
                    with open(p, "rb") as f:
                        out[p] = ("file", hashlib.sha256(f.read()).hexdigest(), os.stat(p).st_mtime_ns)
                else:
                    out[p] = ("dir",)
        return out

    def contents(self):
        return {p: v[:2] for p, v in self.snapshot().items()}

    def personal_os(self):
        """A fake ecx-personal-os checkout with two skills linked, next to your own skills."""
        checkout = os.path.join(self.home, "code", "ecx-personal-os", "skills")
        for s in ("daily", "weekly"):
            os.makedirs(os.path.join(checkout, s))
            with open(os.path.join(checkout, s, "SKILL.md"), "w") as f:
                f.write(f"# {s}\n")
        claude, agents = os.path.join(self.home, ".claude", "skills"), os.path.join(self.home, ".agents", "skills")
        os.makedirs(claude, exist_ok=True)
        os.makedirs(agents, exist_ok=True)
        os.symlink(os.path.join(checkout, "daily"), os.path.join(claude, "daily"))
        os.symlink(os.path.join(checkout, "weekly"), os.path.join(agents, "weekly"))
        mine = os.path.join(self.home, "mystuff", "mine")
        os.makedirs(mine)
        os.symlink(mine, os.path.join(claude, "mine"))
        os.makedirs(os.path.join(claude, "own"))
        return checkout

    # status

    def test_status_on_a_fresh_home_then_after_install(self):
        parts = self.status()
        self.assertEqual(list(parts), ["core", "claude", "codex", "agy", "opencode", "cursor", "copilot",
                                       "cline", "amp", "search", "phone", "mcp", "wake", "personal_os"] + PACKS)
        self.assertFalse(any(p["installed"] for p in parts.values()), parts)
        self.assertEqual([i for i, p in parts.items() if p["removable"]], REMOVABLE)
        self.assertEqual(parts["search"]["level"], "none")
        self.assertIn(f"core skills 0/{len(SKILLS)} linked", parts["core"]["detail"])

        self.install()
        parts = self.status()
        self.assertEqual([i for i, p in parts.items() if p["installed"]], ["core", "claude", "codex"])
        self.assertIn(f"core skills {len(SKILLS)}/{len(SKILLS)} linked", parts["core"]["detail"])
        self.assertIn("danger guard on", parts["core"]["detail"])
        self.assertIn("status line on", parts["core"]["detail"])

        self.install("--agents", "claude,codex,agy,amp", "--search", "smart", "--mcp")
        parts = self.status()
        self.assertTrue(parts["agy"]["installed"] and parts["amp"]["installed"])
        self.assertFalse(parts["cursor"]["installed"])
        self.assertEqual(parts["search"]["level"], "smart")
        self.assertIn("smart search with qmd", parts["search"]["detail"])
        self.assertTrue(parts["mcp"]["installed"])
        self.assertIn("Cursor", parts["mcp"]["detail"])

    def test_existing_vault_hooks_are_visible_but_not_managed(self):
        # The vault predates the packaged installer. Paths can contain spaces.
        self.vault = os.path.join(self.home, "My notes")
        def write(relative, contents):
            path = os.path.join(self.home, relative)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w") as f:
                f.write(contents if isinstance(contents, str) else json.dumps(contents))
            return path

        sync = write("My notes/scripts/vault-sync/sync.sh", "exit 1")
        bridge = write("My notes/scripts/agent-sync/ecx_bridge.py", "raise SystemExit(1)")
        agy = ".gemini/config/hooks.json"
        plugin = ".config/opencode/plugin/ecx.js"
        write(agy, {"ecx-session-start": {"SessionStart": [
            {"type": "command", "command": f'python3 "{bridge}" --me agy --format agy'}]}})
        write(plugin, f'// ECX for OpenCode\nconst BRIDGE = {json.dumps(bridge)}\n')
        for settings in ("My notes/.claude/settings.json", "My notes/.codex/hooks.json"):
            cmd = f'(nohup /bin/bash "{sync}" >/dev/null 2>&1 &)'
            write(settings, {"hooks": {"Stop": [{"hooks": [{"type": "command", "command": cmd}]}]}})
            before = self.snapshot()
            parts = self.status()
            for key in ("phone", "agy", "opencode"):
                self.assertTrue(parts[key]["installed"], parts[key])
                self.assertFalse(parts[key]["removable"], parts[key])
            self.assertIn("no origin", parts["phone"]["detail"])
            self.assertEqual(before, self.snapshot())
            write(settings, {})

        # An existing file or a command that only mentions it does not activate sync.
        write(settings, {"hooks": {"Stop": [{"hooks": [{"command": f'echo "{sync}"'}]}]}})
        self.assertFalse(self.status()["phone"]["installed"])
        self.vault = os.path.join(self.home, "notes")
        for key in ("agy", "opencode"):
            part = self.status()[key]
            self.assertFalse(part["installed"], part)
            self.assertFalse(part["removable"], part)

    def test_broken_local_paths_and_wrong_events_do_not_enable_sync_or_agy(self):
        def configure(folder, name, config):
            os.makedirs(folder, exist_ok=True)
            with open(os.path.join(folder, name), "w") as f:
                json.dump(config, f)

        cmd = f'bash "{self.vault}/scripts/vault-sync/sync.sh"'
        bridge = f'python3 "{self.vault}/scripts/agent-sync/ecx_bridge.py" --me agy --format agy'
        for event in ("Stop", "SessionStart"):
            configure(os.path.join(self.vault, ".codex"), "hooks.json",
                      {"hooks": {event: [{"hooks": [{"command": cmd}, {"command": "bash '"}]}]}})
            configure(os.path.join(self.home, ".gemini/config"), "hooks.json",
                      {"ecx-session-start": {event: [{"command": bridge}]}})
            parts = self.status()
            self.assertFalse(parts["phone"]["installed"])
            self.assertFalse(parts["agy"]["installed"])
            for relative in ("vault-sync/sync.sh", "agent-sync/ecx_bridge.py"):
                path = os.path.join(self.vault, "scripts", relative)
                os.makedirs(os.path.dirname(path), exist_ok=True)
                open(path, "a").close()
            bridge = bridge.replace("--me agy", "--me other")

    def test_status_changes_nothing_and_calls_no_network_tool(self):
        self.install("--agents", "claude,codex,agy", "--search", "keyword", "--mcp")
        self.personal_os()
        before, calls = self.snapshot(), len(self.fake.calls())
        parts = self.status()
        self.assertTrue(parts["personal_os"]["installed"])
        self.assertIn("2 skill links", parts["personal_os"]["detail"])
        self.assertEqual(self.snapshot(), before)
        self.assertEqual(len(self.fake.calls()), calls)   # no gh, qmd or npm call

    # adding a part is a re-run of install

    def test_a_rerun_with_more_parts_keeps_everything_and_duplicates_nothing(self):
        self.install()
        files = [os.path.join(self.home, ".claude", "settings.json"), os.path.join(self.home, ".codex", "hooks.json"),
                 os.path.join(self.vault, ".claude", "settings.json"), os.path.join(self.vault, ".codex", "hooks.json")]
        first = {p: sorted(hook_commands(p)) for p in files}
        with open(os.path.join(self.vault, "CLAUDE.md"), "a") as f:
            f.write("my own line\n")

        self.install("--agents", "claude,codex,agy", "--search", "keyword")
        for p in files:
            cmds = hook_commands(p)
            self.assertEqual(sorted(set(cmds)), sorted(cmds), f"a hook was added twice to {p}")
            self.assertEqual(sorted(cmds), first[p], f"hooks changed in {p}")
        with open(os.path.join(self.vault, "CLAUDE.md")) as f:
            self.assertTrue(f.read().endswith("my own line\n"))
        for d in (".claude", ".agents"):
            linked = os.listdir(os.path.join(self.home, d, "skills"))
            self.assertEqual(sorted(linked), SKILLS)
        with open(os.path.join(self.home, ".gemini", "config", "hooks.json")) as f:
            agy = json.load(f)
        self.assertEqual(len(agy["ecx-session-start"]["SessionStart"]), 1)
        self.assertEqual(list(self.fake.collections()), ["ecx-vault"])
        with open(os.path.join(self.home, ".codex", "config.toml")) as f:
            self.assertEqual(f.read().count("[mcp_servers.qmd]"), 1)
        parts = self.status()
        self.assertEqual([i for i, p in parts.items() if p["installed"]], ["core", "claude", "codex", "agy", "search"])

        # the same run again changes no file's content
        before = self.contents()
        self.install("--agents", "claude,codex,agy", "--search", "keyword")
        self.assertEqual(self.contents(), before)
        adds = [c for c in self.fake.calls("qmd") if c[1:3] == ["collection", "add"]]
        self.assertEqual(len(adds), 1)

    # remove

    def test_remove_an_agent_keeps_the_others_and_your_own_hooks(self):
        cursor = os.path.join(self.home, ".cursor", "hooks.json")
        os.makedirs(os.path.dirname(cursor))
        mine = {"command": "echo mine"}
        with open(cursor, "w") as f:
            json.dump({"version": 1, "hooks": {"stop": [mine]}}, f)
        self.install("--agents", "claude,codex,agy,cursor")
        _r, events = self.remove("agy")
        self.assertEqual(events[0], {"step": "agy", "status": "started", "message": "Removing Antigravity"})
        self.assertEqual(events[-1]["status"], "done")
        self.assertFalse(os.path.exists(os.path.join(self.home, ".gemini", "config", "hooks.json")))
        parts = self.status()
        self.assertFalse(parts["agy"]["installed"])
        self.assertTrue(parts["cursor"]["installed"])

        self.remove("cursor")
        with open(cursor) as f:
            self.assertEqual(json.load(f), {"version": 1, "hooks": {"stop": [mine]}})
        _r, events = self.remove("cursor")   # again: nothing left
        self.assertIn("was not installed", events[-1]["message"])

    def test_remove_search_takes_out_what_ecx_added_and_keeps_qmd(self):
        self.install("--search", "keyword")
        self.assertIn("ecx-vault", self.fake.collections())
        _r, events = self.remove("search")
        self.assertEqual(events[-1]["status"], "done")
        self.assertEqual(self.fake.collections(), {})
        self.assertFalse(os.path.exists(os.path.join(self.vault, ".mcp.json")))
        self.assertFalse(os.path.exists(os.path.join(self.home, ".codex", "config.toml")))
        self.assertFalse(os.path.exists(os.path.join(self.home, ".ecx", "search.json")))
        self.assertTrue(os.path.exists(os.path.join(self.fake.bin, "qmd")))
        self.assertFalse(any(c[1:2] == ["uninstall"] for c in self.fake.calls("npm")))
        parts = self.status()
        self.assertFalse(parts["search"]["installed"])
        self.assertEqual(parts["search"]["level"], "none")
        self.assertTrue(parts["core"]["installed"])

    def test_remove_phone_takes_out_only_the_sync_hooks_and_keeps_the_repo(self):
        self.env["FAKE_GH_AUTH"] = "1"
        self.install("--phone")
        parts = self.status()
        self.assertTrue(parts["phone"]["installed"])
        self.assertIn("github.com/someone/notes-vault", parts["phone"]["detail"])
        gh_calls = len(self.fake.calls("gh"))

        _r, events = self.remove("phone")
        self.assertTrue(any("kept the vault's git repo" in e["message"] for e in events), events)
        self.assertEqual(len(self.fake.calls("gh")), gh_calls)
        vault_cmds = " ".join(hook_commands(os.path.join(self.vault, ".claude", "settings.json")))
        codex_cmds = " ".join(hook_commands(os.path.join(self.vault, ".codex", "hooks.json")))
        self.assertNotIn("phone-vault/sync.sh", vault_cmds + codex_cmds)
        self.assertIn("inject --me claude", vault_cmds)
        self.assertIn("remember_on_stop.sh", vault_cmds)
        self.assertIn("--me codex", codex_cmds)
        self.assertTrue(os.path.isdir(os.path.join(self.vault, ".git")))
        self.assertTrue(os.path.isfile(os.path.join(self.vault, ".github", "workflows", "inbox-automerge.yml")))
        url = subprocess.run(["git", "-C", self.vault, "remote", "get-url", "origin"], env=self.env,
                             capture_output=True, text=True).stdout
        self.assertIn("notes-vault", url)
        parts = self.status()
        self.assertFalse(parts["phone"]["installed"])
        self.assertIn("github.com/someone/notes-vault", parts["phone"]["detail"])

    def test_remove_mcp_keeps_your_own_servers(self):
        cursor = os.path.join(self.home, ".cursor", "mcp.json")
        os.makedirs(os.path.dirname(cursor))
        with open(cursor, "w") as f:
            json.dump({"mcpServers": {"mine": {"command": "mine"}}}, f)
        self.install("--mcp")
        self.assertTrue(self.status()["mcp"]["installed"])
        self.remove("mcp")
        with open(cursor) as f:
            self.assertEqual(json.load(f), {"mcpServers": {"mine": {"command": "mine"}}})
        self.assertFalse(os.path.exists(os.path.join(self.home, ".codeium", "windsurf", "mcp_config.json")))
        self.assertFalse(self.status()["mcp"]["installed"])

    def test_plan_lists_the_wake_service_only_when_asked(self):
        plan = json.loads(self.call("plan", "--vault", self.vault, "--mode", "open").stdout)
        self.assertFalse(plan["wake"])
        plan = json.loads(self.call("plan", "--vault", self.vault, "--mode", "open", "--wake").stdout)
        self.assertTrue(plan["wake"])
        self.assertTrue(any("wake" in c for c in plan["changes"]), plan["changes"])

    def test_wake_part_shows_installed_when_its_service_file_exists(self):
        self.assertFalse(self.status()["wake"]["installed"])
        if sys.platform == "darwin":
            path = os.path.join(self.home, "Library", "LaunchAgents", "dev.ecx.wake.plist")
        else:
            path = os.path.join(self.home, ".config", "systemd", "user", "ecx-wake.service")
        os.makedirs(os.path.dirname(path))
        open(path, "w").close()
        self.assertTrue(self.status()["wake"]["installed"])

    def test_rerun_refreshes_the_wake_service_copy(self):
        self.install()
        path = os.path.join(self.home, "Library", "LaunchAgents", "dev.ecx.wake.plist") if sys.platform == "darwin" \
            else os.path.join(self.home, ".config", "systemd", "user", "ecx-wake.service")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        open(path, "w").close()
        self.install()
        self.assertTrue(os.path.isfile(os.path.join(self.home, ".agent-sync", "bin", "wake.py")))

    def test_remove_wake_dry_run_changes_nothing(self):
        before = self.snapshot()
        r, events = self.remove("wake", "--dry-run")
        self.assertEqual(events[-1]["status"], "done", events)
        self.assertEqual(self.snapshot(), before)

    def test_remove_personal_os_takes_only_its_links(self):
        self.install()
        checkout = self.personal_os()
        self.remove("personal_os")
        claude, agents = os.path.join(self.home, ".claude", "skills"), os.path.join(self.home, ".agents", "skills")
        self.assertFalse(os.path.lexists(os.path.join(claude, "daily")))
        self.assertFalse(os.path.lexists(os.path.join(agents, "weekly")))
        self.assertEqual(sorted(os.listdir(checkout)), ["daily", "weekly"])
        self.assertTrue(os.path.isfile(os.path.join(checkout, "daily", "SKILL.md")))
        self.assertTrue(os.path.islink(os.path.join(claude, "mine")))
        self.assertTrue(os.path.isdir(os.path.join(claude, "own")))
        self.assertTrue(all(os.path.islink(os.path.join(claude, s)) for s in SKILLS))
        self.assertFalse(self.status()["personal_os"]["installed"])

    def test_dry_run_changes_nothing(self):
        self.env["FAKE_GH_AUTH"] = "1"
        self.install("--phone", "--agents", "claude,codex,agy,cursor,opencode,amp", "--search", "keyword", "--mcp")
        self.personal_os()
        before, cols, calls = self.snapshot(), self.fake.collections(), len(self.fake.calls())
        installed = {i for i, p in self.status().items() if p["installed"]}
        self.assertTrue({"agy", "cursor", "opencode", "amp", "search", "phone", "mcp", "personal_os"} <= installed)
        for part in REMOVABLE:
            _r, events = self.remove(part, "--dry-run")
            self.assertEqual(events[-1], {"step": "done", "status": "done",
                                          "message": "Dry run finished. Nothing was changed."})
            if part in installed:
                self.assertTrue(any("would" in e["message"] for e in events), (part, events))
        self.assertEqual(self.snapshot(), before)
        self.assertEqual(self.fake.collections(), cols)
        self.assertEqual(len(self.fake.calls()), calls)

    def test_claude_codex_and_core_point_to_the_full_uninstall(self):
        self.install()
        before = self.snapshot()
        for part in ("claude", "codex", "core"):
            r, events = self.remove(part, ok=False)
            self.assertEqual(r.returncode, 2)
            self.assertEqual(events[0]["step"], "check")
            self.assertEqual(events[0]["status"], "error")
            self.assertIn("--uninstall", events[0]["message"])
            self.assertEqual(events[-1]["status"], "error")
        r, events = self.remove("nope", ok=False)
        self.assertIn("Unknown part", events[0]["message"])
        self.assertEqual(self.snapshot(), before)

    def test_every_event_status_is_one_the_app_knows(self):
        self.install("--agents", "claude,codex,agy")
        statuses = collections.Counter()
        for part in REMOVABLE:
            _r, events = self.remove(part)
            statuses.update(e["status"] for e in events)
        self.assertLessEqual(set(statuses), {"started", "progress", "warning", "done", "error"})


class VaultSyncForwardSlashes(unittest.TestCase):
    def test_recognizes_vault_sync_with_forward_slashes_and_ignores_other_sync(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault = os.path.join(tmp, "vault")
            sync_path = os.path.join(vault, "scripts", "vault-sync", "sync.sh")
            os.makedirs(os.path.dirname(sync_path))
            with open(sync_path, "w", encoding="utf-8") as f:
                f.write("#!/bin/sh\n")

            other_sync = os.path.join(tmp, "other", "sync.sh")
            os.makedirs(os.path.dirname(other_sync))
            with open(other_sync, "w", encoding="utf-8") as f:
                f.write("#!/bin/sh\n")

            vault_fwd = vault.replace("\\", "/")
            other_fwd = other_sync.replace("\\", "/")
            vault_cmd = f"bash {vault_fwd}/scripts/vault-sync/sync.sh"
            other_cmd = f"bash {other_fwd}"
            own_cfg = {"hooks": {"Stop": [{"hooks": [{"command": vault_cmd}]}]}}
            other_cfg = {"hooks": {"Stop": [{"hooks": [{"command": other_cmd}]}]}}

            self.assertTrue(ecx_setup.vault_sync(own_cfg, vault))
            self.assertFalse(ecx_setup.vault_sync(other_cfg, vault))


if __name__ == "__main__":
    unittest.main()
