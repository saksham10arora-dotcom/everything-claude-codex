"""One search index per vault: the shared path helper used by install, doctor and vault-search."""
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import ecx_search  # noqa: E402


class IndexDir(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.home = os.path.join(self.tmp.name, "my home")
        self.a = os.path.join(self.tmp.name, "notes vault")
        self.b = os.path.join(self.tmp.name, "work", "notes vault")   # same name, other place
        for d in (self.home, self.a, self.b):
            os.makedirs(d)

    def tearDown(self):
        self.tmp.cleanup()

    def test_each_vault_gets_its_own_dir_under_indexes(self):
        da, db = ecx_search.index_dir(self.home, self.a), ecx_search.index_dir(self.home, self.b)
        self.assertNotEqual(da, db)
        for d in (da, db):
            self.assertEqual(os.path.dirname(d), os.path.join(self.home, ".ecx", "indexes"))
            self.assertTrue(os.path.basename(d).startswith("notes-vault-"))
        self.assertNotEqual(da, ecx_search.legacy_index(self.home))

    def test_aliases_of_one_vault_share_a_dir(self):
        link = os.path.join(self.tmp.name, "alias")
        try:
            os.symlink(self.a, link)
        except OSError:   # Windows without symlink rights: a directory junction resolves the same way
            import _winapi
            _winapi.CreateJunction(self.a, link)
        want = ecx_search.index_dir(self.home, self.a)
        for alias in (link, self.a + os.sep, os.path.join(self.a, "..", "notes vault")):
            self.assertEqual(ecx_search.index_dir(self.home, alias), want, alias)

    def test_custom_data_wins_but_old_default_maps_to_the_vault(self):
        own = ecx_search.index_dir(self.home, self.a)
        self.assertEqual(ecx_search.data_dir(self.home, self.a, {}), own)
        self.assertEqual(ecx_search.data_dir(self.home, self.a, {"ECX_DATA": ""}), own)
        legacy = ecx_search.legacy_index(self.home)
        self.assertEqual(ecx_search.data_dir(self.home, self.a, {"ECX_DATA": legacy + os.sep}), own)
        custom = os.path.join(self.tmp.name, "elsewhere")
        self.assertEqual(ecx_search.data_dir(self.home, self.a, {"ECX_DATA": custom}), custom)

    def test_generated_server_accepts_legacy_and_own_dir_only(self):
        script = "mcp_server.py"
        def entry(data):
            return {"command": ecx_search.interpreter(self.home),
                    "args": [os.path.join(ROOT, "vault-search", script)],
                    "env": {"ECX_VAULT": self.a, "ECX_DATA": data, "AGENT_SYNC_USER": "me"}}
        for data in (ecx_search.legacy_index(self.home), ecx_search.index_dir(self.home, self.a)):
            self.assertTrue(ecx_search.generated(entry(data), script, self.home, self.a), data)
        for data in (ecx_search.index_dir(self.home, self.b), os.path.join(self.tmp.name, "custom"), 7):
            self.assertFalse(ecx_search.generated(entry(data), script, self.home, self.a), data)

    def test_tracker_job_defaults_to_the_vault_index(self):
        # Standalone consumers import the helper from scripts/ without the installer.
        env = {k: v for k, v in os.environ.items() if k not in ("ECX_DATA",)}
        env.update(HOME=self.home, USERPROFILE=self.home, ECX_VAULT=self.a)
        code = "import runpy,sys; g=runpy.run_path(sys.argv[1]); print(g['ECX_DATA'])"
        out = subprocess.run([sys.executable, "-c", code, os.path.join(ROOT, "jobs", "tracker_staleness.py")],
                             env=env, capture_output=True, text=True, cwd=self.tmp.name)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertEqual(out.stdout.strip().splitlines()[-1], ecx_search.index_dir(self.home, self.a))


if __name__ == "__main__":
    unittest.main()
