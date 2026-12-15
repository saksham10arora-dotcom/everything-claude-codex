"""install, uninstall and doctor read and write settings files as UTF-8, whatever the system's default is.

On Windows the default is cp1252. Non-ASCII text in ~/.claude/settings.json (say, a permission rule for a
folder like C:\\Users\\Jörg) came back as mojibake after install or uninstall, or the file was reported as
invalid JSON. These tests run the scripts in a Python whose default file encoding isn't UTF-8: ASCII under
the C locale on macOS and Linux, the ANSI code page on Windows.
"""
import json
import os
import subprocess
import sys
import tempfile
import textwrap
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RULE = "Read(~/Ky\u014dto/J\u00f6rg/**)"   # "ō" is byte 0x8d in UTF-8, which cp1252 can't decode


def legacy_env(home):
    env = {**os.environ, "HOME": home, "USERPROFILE": home, "LC_ALL": "C", "LANG": "C", "PYTHONUTF8": "0",
           "PYTHONCOERCECLOCALE": "0", "PYTHONIOENCODING": "utf-8"}
    for k in ("ECX_VAULT", "ECX_DATA", "AGENT_SYNC_USER", "AGENT_SYNC_DIR", "CLAUDE_CONFIG_DIR", "CODEX_HOME"):
        env.pop(k, None)
    return env


def python(args, home):
    r = subprocess.run([sys.executable, *args], env=legacy_env(home), capture_output=True, text=True,
                       encoding="utf-8", timeout=180)
    return r, r.stdout[-2000:] + r.stderr[-2000:]


class SettingsKeepTheirText(unittest.TestCase):
    def setUp(self):
        self.home = tempfile.mkdtemp()
        self.vault = os.path.join(self.home, "vault")
        self.settings = os.path.join(self.home, ".claude", "settings.json")

    def install(self, name="Ada"):
        r, out = python([os.path.join(ROOT, "scripts", "install.py"), "--vault", self.vault, "--name", name], self.home)
        self.assertEqual(r.returncode, 0, out)

    def add_rule(self):
        cfg = {}
        if os.path.exists(self.settings):
            with open(self.settings, encoding="utf-8") as f:
                cfg = json.load(f)
        cfg.setdefault("permissions", {}).setdefault("allow", []).append(RULE)
        os.makedirs(os.path.dirname(self.settings), exist_ok=True)
        with open(self.settings, "w", encoding="utf-8") as f:
            json.dump(cfg, f, ensure_ascii=False)

    def rules(self):
        with open(self.settings, encoding="utf-8") as f:
            return json.load(f)["permissions"]["allow"]

    def test_install_and_uninstall_keep_your_non_ascii_settings(self):
        self.add_rule()
        self.install()
        self.assertEqual(self.rules(), [RULE])
        r, out = python([os.path.join(ROOT, "scripts", "uninstall.py"), "--vault", self.vault], self.home)
        self.assertEqual(r.returncode, 0, out)
        self.assertEqual(self.rules(), [RULE])

    def test_uninstall_puts_back_your_empty_keys_when_settings_have_non_ascii_text(self):
        # Uninstall reads the .ecx-bak copy to put back empty keys you had, like "Stop": [].
        before = {"hooks": {"Stop": []}, "permissions": {"allow": [RULE]}}
        os.makedirs(os.path.dirname(self.settings))
        with open(self.settings, "w", encoding="utf-8") as f:
            json.dump(before, f, ensure_ascii=False)
        self.install()
        r, out = python([os.path.join(ROOT, "scripts", "uninstall.py"), "--vault", self.vault], self.home)
        self.assertEqual(r.returncode, 0, out)
        with open(self.settings, encoding="utf-8") as f:
            self.assertEqual(json.load(f), before)

    def test_doctor_sees_the_hooks_in_a_settings_file_with_non_ascii_text(self):
        self.install()
        self.add_rule()
        code = textwrap.dedent(f"""
            import importlib.util, json, sys
            sys.path.insert(0, {os.path.join(ROOT, "scripts")!r})   # doctor imports ecx_search from there
            spec = importlib.util.spec_from_file_location("doctor", {os.path.join(ROOT, "scripts", "doctor.py")!r})
            doctor = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(doctor)
            doctor.run({self.vault!r}, quick=True)
            print("CHECKS " + json.dumps(doctor._checks_log))
        """)
        r, out = python(["-c", code], self.home)
        line = next((ln for ln in r.stdout.splitlines() if ln.startswith("CHECKS ")), None)
        self.assertIsNotNone(line, out)
        checks = {c["name"]: c["ok"] for c in json.loads(line[len("CHECKS "):])}
        self.assertTrue(checks.get("global: guard_dangerous.py"), checks)

    @unittest.skipUnless(os.name == "nt", "in the C locale the command line can't carry non-ASCII text either, and "
                                          "macOS and Linux default to UTF-8, so the bug is Windows-only")
    def test_a_name_with_letters_outside_cp1252_is_written_as_utf8(self):
        self.install(name="\u0141ukasz")   # "Ł" has no cp1252 byte
        with open(os.path.join(self.vault, "CLAUDE.md"), encoding="utf-8") as f:
            self.assertIn("\u0141ukasz", f.read())


if __name__ == "__main__":
    unittest.main()
