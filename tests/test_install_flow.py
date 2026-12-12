"""Run the public shell entry point offline, with a private home and a fake search venv."""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


@unittest.skipIf(os.name == "nt", "POSIX installer and fake venv")
class InstallFlow(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="ecx home ")
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name).resolve()
        self.vault = self.home / "my notes"
        self.mcp = self.vault / ".mcp.json"
        self.python = self.home / ".ecx/venv/bin/python"
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("ECX_")}
        self.env.update(HOME=str(self.home), USERPROFILE=str(self.home), PIP_NO_INDEX="1")

    def invoke(self, *args, success=True):
        result = subprocess.run([ROOT / "install.sh", *args], cwd=self.home, env=self.env,
                                input="", text=True, capture_output=True, timeout=30)
        self.assertEqual(result.returncode == 0, success, result.stdout + result.stderr)
        return result

    def install(self, *args, **kwargs):
        return self.invoke("--vault", self.vault, "--name", "Ada", *args, **kwargs)

    def fake_pip(self):
        self.python.parent.mkdir(parents=True)
        self.python.write_text('#!/bin/sh\n[ "$1 $2 $3" = "-m pip install" ] || exit 7\nexit "${PIP_RESULT:-0}"\n')
        self.python.chmod(0o700)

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

    def test_cron_undo_only_exact_jobs_for_this_vault(self):
        tab = self.fake_crontab()
        original = b"# \xff user jobs\n\n0 9 * * * /opt/ingest.py\n"
        tab.write_bytes(original)
        self.install("--with-cron")
        before = tab.read_bytes()
        self.assertTrue(before.startswith(original))
        jobs = before[len(original):].decode().splitlines()
        self.assertEqual(len(jobs), 4)
        other = jobs[0].replace(str(self.vault), str(self.home / "other"))
        with tab.open("ab") as f:
            f.write((other + "\n").encode())
        saved = tab.read_bytes()
        args = ("--uninstall", "--vault", self.vault)
        preview = self.invoke(*args, "--dry-run").stdout
        for job in jobs:
            self.assertIn(job, preview)
        self.assertEqual(tab.read_bytes(), saved)
        self.invoke(*args)
        self.assertEqual(tab.read_bytes(), original + (other + "\n").encode())

    def test_keep_custom_cron_and_warn_about_shared_index(self):
        tab = self.fake_crontab()
        self.install("--with-cron")
        jobs = tab.read_text().splitlines()
        weekend = "0 14 * * 6 " + jobs[0].split(None, 5)[5]
        tab.write_text(weekend + "\n")
        self.install("--with-cron")
        self.assertEqual(tab.read_text().splitlines(), [weekend] + jobs[1:])
        before = tab.read_bytes()
        result = self.invoke("--vault", self.home / "other", "--name", "Ada", "--with-cron")
        self.assertIn("another vault", result.stdout)
        self.assertEqual(tab.read_bytes(), before)
        out = self.invoke("--uninstall", "--vault", self.vault).stdout
        self.assertIn(weekend, out)
        self.assertIn("crontab -e", out)
        self.assertEqual(tab.read_text(), weekend + "\n")

    def test_failed_cron_read_never_replaces_table(self):
        tab = self.fake_crontab()
        original = b"0 9 * * * /opt/my-job\n"
        tab.write_bytes(original)
        self.env["FAIL_READ"] = "1"
        self.assertIn("crontab -l", self.install("--with-cron").stdout)
        self.assertIn("crontab -l", self.invoke("--uninstall", "--vault", self.vault).stdout)
        self.assertEqual(tab.read_bytes(), original)

    def test_noninteractive_help_and_missing_vault(self):
        for flag in ("--help", "-h"):
            self.assertIn("--with-search", self.invoke(flag).stdout)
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
        self.fake_pip()
        self.env["PIP_RESULT"] = "1"
        self.install("--with-search", success=False)
        self.install()
        self.assertFalse(self.mcp.exists())
        self.assertIn("vault-rag", self.install("--with-search", "--dry-run").stdout)
        self.assertFalse(self.mcp.exists())
        self.env["PIP_RESULT"] = "0"
        self.install("--with-search")
        servers = json.loads(self.mcp.read_text())["mcpServers"]
        self.assertEqual(set(servers), {"vault-rag", "vault-graph", "vault-router"})
        for entry in servers.values():
            self.assertEqual(entry["command"], str(self.python))
            self.assertTrue(Path(entry["args"][0]).is_file())
        self.invoke("--uninstall", "--vault", self.vault)
        self.assertFalse(self.mcp.exists())
        self.assertEqual(json.loads(settings.read_text()), {"theme": "dark"})
        self.assertTrue((self.vault / ".remember/hot.md").is_file())

    def test_upgrade_legacy_python_and_keep_custom_server(self):
        self.install()
        self.fake_pip()
        python = subprocess.check_output(["python3", "-c", "import sys; print(sys.executable)"],
                                         env=self.env, text=True).strip()
        legacy = {"command": python, "args": [str(ROOT / "vault-search/mcp_server.py")],
                  "env": {"ECX_VAULT": str(self.vault), "ECX_DATA": str(self.home / ".ecx/index"),
                          "AGENT_SYNC_USER": "Ada"}}
        custom = dict(legacy, args=[str(ROOT / "vault-search/smart_router_mcp_server.py")], timeout=30)
        moved = dict(legacy, command="/usr/local/bin/python3.9", args=[str(ROOT / "vault-search/lightrag_mcp_server.py")])
        self.mcp.write_text(json.dumps({"mcpServers": {"vault-rag": legacy, "vault-graph": moved, "vault-router": custom}}))
        self.install("--with-search")
        servers = json.loads(self.mcp.read_text())["mcpServers"]
        self.assertEqual(servers["vault-rag"]["command"], str(self.python))
        self.assertEqual(servers["vault-graph"]["command"], str(self.python))   # written by a python3 that has since moved
        self.assertEqual(servers["vault-router"], custom)
        self.invoke("--uninstall", "--vault", self.vault)
        self.assertEqual(json.loads(self.mcp.read_text()), {"mcpServers": {"vault-router": custom}})
