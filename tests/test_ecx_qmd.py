"""--with-search keyword|smart: qmd search, set up with fake qmd / npm / bun on a PATH of their own."""
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import textwrap
import time
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fake_tools import SKIP_WINDOWS, FakeTools  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INSTALL = os.path.join(ROOT, "scripts", "install.py")
UNINSTALL = os.path.join(ROOT, "scripts", "uninstall.py")
DOCTOR = os.path.join(ROOT, "scripts", "doctor.py")
spec = importlib.util.spec_from_file_location("ecx_qmd", os.path.join(ROOT, "scripts", "ecx_qmd.py"))
ecx_qmd = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ecx_qmd)

USER_TOML = '# my codex settings\nmodel = "gpt-5"\n\n[mcp_servers.other]\ncommand = "other"\n'
REG = {"command": "qmd", "args": ["mcp"]}


class CodexToml(unittest.TestCase):
    def test_add_appends_one_block_and_remove_takes_exactly_it_out(self):
        added = ecx_qmd.codex_add(USER_TOML)
        self.assertTrue(added.startswith(USER_TOML))
        self.assertIs(ecx_qmd.codex_has_qmd(added), True)
        self.assertEqual(ecx_qmd.codex_remove(added), USER_TOML)
        self.assertEqual(ecx_qmd.codex_remove(ecx_qmd.codex_add("")), "")

    def test_a_qmd_table_of_your_own_counts_and_broken_toml_is_unknown(self):
        self.assertIs(ecx_qmd.codex_has_qmd('[mcp_servers.qmd]\ncommand = "/opt/qmd"\n'), True)
        self.assertIs(ecx_qmd.codex_has_qmd(USER_TOML), False)
        if sys.version_info >= (3, 11):
            self.assertIsNone(ecx_qmd.codex_has_qmd("[broken"))

    def test_mcp_add_never_replaces_a_different_qmd_server(self):
        cfg = {"mcpServers": {"qmd": {"command": "/my/qmd", "args": ["mcp"]}}}
        self.assertEqual(ecx_qmd.mcp_add(cfg), "other")
        self.assertEqual(ecx_qmd.mcp_strip(cfg), [])
        self.assertEqual(cfg["mcpServers"]["qmd"]["command"], "/my/qmd")


@SKIP_WINDOWS
class Search(unittest.TestCase):
    def setUp(self):
        self.home = tempfile.mkdtemp()
        self.home = os.path.realpath(self.home)   # install.py resolves the vault path (macOS: /var is /private/var)
        self.vault = os.path.join(self.home, "vault")
        self.fake = FakeTools(self.home, tools=("npm", "git"))
        self.env = self.fake.env({**os.environ, "HOME": self.home, "USERPROFILE": self.home,
                                  "PYTHONIOENCODING": "utf-8"})
        self.mcp = os.path.join(self.vault, ".mcp.json")
        self.toml = os.path.join(self.home, ".codex", "config.toml")

    def run_py(self, script, *args):
        r = subprocess.run([sys.executable, script, "--vault", self.vault, *args], env=self.env,
                           capture_output=True, text=True, encoding="utf-8", timeout=180)
        self.assertEqual(r.returncode, 0, r.stdout[-3000:] + r.stderr[-3000:])
        return r.stdout

    def install(self, *args):
        return self.run_py(INSTALL, "--name", "Ada", *args)

    def own_settings(self):
        os.makedirs(self.vault)
        with open(self.mcp, "w") as f:
            json.dump({"mcpServers": {"mine": {"command": "mine"}}}, f)
        os.makedirs(os.path.dirname(self.toml))
        with open(self.toml, "w") as f:
            f.write(USER_TOML)

    def read_mcp(self):
        with open(self.mcp) as f:
            return json.load(f)

    def read_toml(self):
        with open(self.toml) as f:
            return f.read()

    def test_keyword_installs_qmd_adds_the_collection_and_registers_both_agents(self):
        self.own_settings()
        out = self.install("--with-search", "keyword")
        self.assertIn(["npm", "install", "-g", "@tobilu/qmd"], self.fake.calls("npm"))
        self.assertIn(["qmd", "collection", "add", self.vault, "--name", "ecx-vault"], self.fake.calls("qmd"))
        self.assertEqual(self.fake.collections(), {"ecx-vault": self.vault})
        self.assertEqual(self.read_mcp()["mcpServers"], {"mine": {"command": "mine"}, "qmd": REG})
        toml = self.read_toml()
        self.assertTrue(toml.startswith(USER_TOML), toml)
        self.assertIn('[mcp_servers.qmd]\ncommand = "qmd"\nargs = ["mcp"]\n', toml)
        self.assertNotIn(["qmd", "embed"], self.fake.calls("qmd"))
        self.assertNotIn("embed", out)

    def test_a_bare_with_search_means_keyword_and_reruns_add_nothing_twice(self):
        self.install("--with-search")
        self.install("--with-search")
        adds = [c for c in self.fake.calls("qmd") if c[1:3] == ["collection", "add"]]
        self.assertEqual(len(adds), 1)
        self.assertEqual(len([c for c in self.fake.calls("npm")]), 1)   # qmd is on PATH the second time
        self.assertEqual(self.read_toml().count("[mcp_servers.qmd]"), 1)
        self.assertEqual(self.read_mcp()["mcpServers"], {"qmd": REG})

    def test_smart_starts_embed_in_the_background(self):
        self.fake.add("qmd")
        out = self.install("--with-search", "smart")
        self.assertEqual(self.fake.calls("npm"), [])            # qmd was already there
        self.assertIn("in the background", out)
        self.assertIn("300 MB", out)
        for _ in range(100):
            if ["qmd", "embed"] in self.fake.calls("qmd"):
                break
            time.sleep(0.1)
        self.assertIn(["qmd", "embed"], self.fake.calls("qmd"))

    def test_bun_is_used_when_npm_is_missing(self):
        self.fake.remove("npm")
        self.fake.add("bun")
        self.install("--with-search", "keyword")
        self.assertIn(["bun", "install", "-g", "@tobilu/qmd"], self.fake.calls("bun"))
        self.assertIn("ecx-vault", self.fake.collections())

    def test_without_npm_or_bun_search_is_skipped_and_the_rest_installs(self):
        self.fake.remove("npm")
        out = self.install("--with-search", "smart")
        self.assertIn("needs Node.js (npm) or Bun", out)
        self.assertTrue(os.path.exists(os.path.join(self.vault, "AGENTS.md")))
        self.assertFalse(os.path.exists(self.mcp))
        self.assertFalse(os.path.exists(self.toml))
        self.assertEqual(self.fake.calls(), [])

    def test_a_failed_qmd_install_is_said_and_skipped(self):
        self.env["FAKE_INSTALL_FAILS"] = "1"
        out = self.install("--with-search", "keyword")
        self.assertIn("could not install qmd", out)
        self.assertFalse(os.path.exists(self.mcp))

    def test_dry_run_changes_nothing_and_runs_nothing(self):
        self.own_settings()
        before = sorted(os.path.join(d, n) for d, ds, fs in os.walk(self.home) for n in ds + fs)
        mcp_before, toml_before = self.read_mcp(), self.read_toml()
        out = self.install("--with-search", "smart", "--dry-run")
        self.assertIn("would install qmd: npm install -g @tobilu/qmd", out)
        self.assertIn("would add [mcp_servers.qmd]", out)
        self.assertIn("would start `qmd embed`", out)
        self.assertEqual(self.fake.calls(), [])
        after = sorted(os.path.join(d, n) for d, ds, fs in os.walk(self.home) for n in ds + fs)
        self.assertEqual(after, before)
        self.assertEqual((self.read_mcp(), self.read_toml()), (mcp_before, toml_before))

    def test_uninstall_removes_only_what_ecx_added_and_keeps_qmd(self):
        self.own_settings()
        self.install("--with-search", "keyword")
        self.run_py(UNINSTALL)
        self.assertEqual(self.read_mcp(), {"mcpServers": {"mine": {"command": "mine"}}})
        self.assertEqual(self.read_toml(), USER_TOML)
        self.assertIn(["qmd", "collection", "remove", "ecx-vault"], self.fake.calls("qmd"))
        self.assertEqual(self.fake.collections(), {})
        self.assertTrue(os.path.exists(os.path.join(self.fake.bin, "qmd")))   # qmd itself stays
        self.assertFalse(any(c[1:2] == ["uninstall"] for c in self.fake.calls("npm")))
        self.assertFalse(os.path.exists(ecx_qmd.state_path(self.home)))

    def test_uninstall_leaves_a_qmd_entry_you_had_before_ecx(self):
        os.makedirs(self.vault)
        with open(self.mcp, "w") as f:
            json.dump({"mcpServers": {"qmd": REG}}, f)
        os.makedirs(os.path.dirname(self.toml))
        own = '[mcp_servers.qmd]\ncommand = "qmd"\nargs = ["mcp"]\n'
        with open(self.toml, "w") as f:
            f.write(own)
        out = self.install("--with-search", "keyword")
        self.assertIn("already registered for Claude Code", out)
        self.assertIn("already in ~/.codex/config.toml", out)
        self.run_py(UNINSTALL)
        self.assertEqual(self.read_mcp(), {"mcpServers": {"qmd": REG}})
        self.assertEqual(self.read_toml(), own)

    def test_uninstall_removes_files_ecx_created_from_nothing(self):
        self.install("--with-search", "keyword")
        self.run_py(UNINSTALL)
        self.assertFalse(os.path.exists(self.toml))
        self.assertFalse(os.path.exists(self.mcp))

    def doctor_checks(self):
        code = textwrap.dedent(f"""
            import importlib.util, json, sys
            sys.path.insert(0, {os.path.dirname(DOCTOR)!r})
            spec = importlib.util.spec_from_file_location("doctor", {DOCTOR!r})
            doctor = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(doctor)
            doctor.run({self.vault!r}, quick=True)
            print("CHECKS " + json.dumps(doctor._checks_log))
        """)
        r = subprocess.run([sys.executable, "-c", code], env=self.env, capture_output=True, text=True,
                           encoding="utf-8", timeout=180)
        line = next((ln for ln in r.stdout.splitlines() if ln.startswith("CHECKS ")), None)
        self.assertIsNotNone(line, r.stdout[-2000:] + r.stderr[-2000:])
        return {c["name"]: c["ok"] for c in json.loads(line[len("CHECKS "):])}

    def test_doctor_checks_qmd_and_the_collection_only_when_search_is_on(self):
        os.makedirs(self.vault)
        self.assertNotIn("qmd on PATH (vault search)", self.doctor_checks())
        self.install("--with-search", "keyword")
        checks = self.doctor_checks()
        self.assertIs(checks["qmd on PATH (vault search)"], True)
        self.assertIs(checks["qmd collection ecx-vault"], True)
        os.remove(os.path.join(self.fake.state, "collections.json"))
        self.assertIs(self.doctor_checks()["qmd collection ecx-vault"], False)
        self.fake.remove("qmd")
        self.assertIs(self.doctor_checks()["qmd on PATH (vault search)"], False)


if __name__ == "__main__":
    unittest.main()
