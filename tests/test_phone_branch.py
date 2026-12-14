"""Phone sync only runs on master: on any other branch sync.sh logs "skip: not on master" and never syncs.
install --with-phone warns about it, and doctor fails a check for it, so it isn't silent."""
import json
import os
import subprocess
import sys
import tempfile
import textwrap
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INSTALL = os.path.join(ROOT, "scripts", "install.py")
DOCTOR = os.path.join(ROOT, "scripts", "doctor.py")
CHECK = "vault is on master (phone sync only runs there)"


class PhoneSyncBranch(unittest.TestCase):
    def setUp(self):
        self.home = tempfile.mkdtemp()
        self.env = {**os.environ, "HOME": self.home, "USERPROFILE": self.home, "PYTHONIOENCODING": "utf-8"}
        for k in ("ECX_VAULT", "ECX_DATA", "AGENT_SYNC_USER", "AGENT_SYNC_DIR", "CLAUDE_CONFIG_DIR", "CODEX_HOME",
                  "ECX_ALLOW_PUBLIC_VAULT"):
            self.env.pop(k, None)
        self.vault = os.path.join(self.home, "vault")

    def vault_repo(self, branch):
        subprocess.run(["git", "init", "-q", "-b", branch, self.vault], check=True)
        subprocess.run(["git", "-C", self.vault, "remote", "add", "origin", "https://github.com/someone/vault.git"],
                       check=True)

    def install(self):
        r = subprocess.run([sys.executable, INSTALL, "--vault", self.vault, "--name", "Ada", "--with-phone"],
                           env=self.env, capture_output=True, text=True, encoding="utf-8", timeout=180)
        self.assertEqual(r.returncode, 0, r.stdout[-2000:] + r.stderr[-2000:])
        return r.stdout

    def doctor_checks(self):
        code = textwrap.dedent(f"""
            import importlib.util, json, sys
            sys.path.insert(0, {os.path.dirname(DOCTOR)!r})   # doctor imports ecx_search from there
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

    def test_a_vault_on_main_is_flagged(self):
        self.vault_repo("main")
        self.assertIn("phone sync only runs on master", self.install())
        self.assertIs(self.doctor_checks().get(CHECK), False)

    def test_a_vault_on_master_passes(self):
        self.vault_repo("master")
        self.assertNotIn("phone sync only runs on master", self.install())
        self.assertIs(self.doctor_checks().get(CHECK), True)


if __name__ == "__main__":
    unittest.main()
