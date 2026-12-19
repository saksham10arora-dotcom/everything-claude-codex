"""Run the public shell entry point offline, with a private home and a fake crontab."""
import json
import os
import shlex
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


@unittest.skipIf(os.name == "nt", "POSIX installer and fake crontab")
class InstallFlow(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="ecx home ")
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name).resolve()
        self.vault = self.home / "my notes"
        self.mcp = self.vault / ".mcp.json"
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("ECX_")}
        self.env.update(HOME=str(self.home), USERPROFILE=str(self.home))
        self.env["ECX_CLAUDE_BIN"] = ""   # no claude command: skills are linked (tests/test_plugin_skills.py covers the plugin)

    def invoke(self, *args, success=True):
        result = subprocess.run([ROOT / "install.sh", *args], cwd=self.home, env=self.env,
                                input="", text=True, capture_output=True, timeout=30)
        self.assertEqual(result.returncode == 0, success, result.stdout + result.stderr)
        return result

    def install(self, *args, **kwargs):
        return self.invoke("--vault", self.vault, "--name", "Ada", *args, **kwargs)

    def fake_crontab(self):
        tab = self.home / "tab"
        tab.write_bytes(b"")
        cron = self.home / "crontab"
        cron.write_text("""#!/bin/sh
if [ "$1" = -l ]; then
    if [ -n "$FAIL_READ" ]; then echo 'permission denied' >&2; exit 1; fi
    cat "$HOME/tab"
elif [ "$1" = - ]; then
    cat > "$HOME/tab"
else
    exit 2
fi
""")
        cron.chmod(0o700)
        self.env["PATH"] = str(self.home) + os.pathsep + self.env["PATH"]
        return tab

    def old_jobs(self, vault):
        """The nightly lines --with-cron used to add, written the way the old installer wrote them."""
        q, data = shlex.quote, str(self.home / ".ecx/index")
        envs = f"ECX_VAULT={q(str(vault))} ECX_DATA={q(data)}"
        script = lambda path: q(str(ROOT / path))
        return [f"30 20 * * * {envs} python3 {script('vault-search/ingest.py')} >> {q(data + '/ingest.log')} 2>&1",
                f"0 21 * * * {envs} python3 {script('vault-search/lightrag_ingest.py')} --folder research >> x 2>&1",
                f"0 22 * * * {envs} python3 {script('vault-search/multimodal_ingest.py')} >> x 2>&1",
                f"0 9 * * * ECX_VAULT={q(str(vault))} python3 {script('jobs/tracker_staleness.py')} >> x 2>&1"]

    def test_install_removes_old_nightly_jobs_for_this_vault_only(self):
        tab = self.fake_crontab()
        original = b"# \xff user jobs\n\n0 9 * * * /opt/ingest.py\n"
        other = self.old_jobs(self.home / "other")
        tab.write_bytes(original + "\n".join(self.old_jobs(self.vault) + other).encode() + b"\n")
        preview = self.install("--dry-run").stdout
        for job in self.old_jobs(self.vault):
            self.assertIn(job, preview)
        self.install()
        self.assertEqual(tab.read_bytes(), original + "\n".join(other).encode() + b"\n")
        self.invoke("--uninstall", "--vault", self.home / "other")
        self.assertEqual(tab.read_bytes(), original)

    def test_failed_cron_read_never_replaces_table(self):
        tab = self.fake_crontab()
        original = b"0 9 * * * /opt/my-job\n"
        tab.write_bytes(original)
        self.env["FAIL_READ"] = "1"
        self.assertIn("crontab -l", self.install().stdout)
        self.assertIn("crontab -l", self.invoke("--uninstall", "--vault", self.vault).stdout)
        self.assertEqual(tab.read_bytes(), original)

    def test_noninteractive_help_and_missing_vault(self):
        for flag in ("--help", "-h"):
            self.assertIn("--with-phone", self.invoke(flag).stdout)
        self.assertIn("--vault", self.invoke(success=False).stderr)
        self.assertEqual(list(self.home.iterdir()), [])

    def test_preview_install_rerun_upgrade_and_uninstall(self):
        self.assertIn("Nothing was changed", self.install("--dry-run").stdout)
        self.assertEqual(list(self.home.iterdir()), [])
        settings = self.home / ".claude/settings.json"
        settings.parent.mkdir()
        settings.write_text('{"theme":"dark"}')
        self.install()
        self.assertTrue((self.vault / ".remember/hot.md").is_file())
        self.assertIn("0 global hooks added", self.install().stdout)
        self.assertFalse(self.mcp.exists())
        self.invoke("--uninstall", "--vault", self.vault)
        self.assertFalse(self.mcp.exists())
        self.assertEqual(json.loads(settings.read_text()), {"theme": "dark"})
        self.assertTrue((self.vault / ".remember/hot.md").is_file())

    def test_install_removes_old_search_servers_and_keeps_custom_ones(self):
        self.install()
        python = subprocess.check_output(["python3", "-c", "import sys; print(sys.executable)"],
                                         env=self.env, text=True).strip()
        legacy = {"command": python, "args": [str(ROOT / "vault-search/mcp_server.py")],
                  "env": {"ECX_VAULT": str(self.vault), "ECX_DATA": str(self.home / ".ecx/index"),
                          "AGENT_SYNC_USER": "Ada"}}
        custom = dict(legacy, args=[str(ROOT / "vault-search/smart_router_mcp_server.py")], timeout=30)
        moved = dict(legacy, command="/usr/local/bin/python3.9", args=[str(ROOT / "vault-search/lightrag_mcp_server.py")])
        self.mcp.write_text(json.dumps({"mcpServers": {"vault-rag": legacy, "vault-graph": moved, "vault-router": custom}}))
        out = self.install().stdout
        self.assertIn("vault-rag, vault-graph", out)
        self.assertEqual(json.loads(self.mcp.read_text()), {"mcpServers": {"vault-router": custom}})
