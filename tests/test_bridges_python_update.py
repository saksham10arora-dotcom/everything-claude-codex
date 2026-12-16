"""ECX knows its own bridges and memory server entries after a Python update, when the path in them is an old one."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

from scripts import ecx_bridges, install, uninstall

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AGENTS = ["gemini", "copilot", "amp"] + (["cline"] if os.name != "nt" else [])   # Cline's bridge needs a POSIX shell


class PythonUpdate(unittest.TestCase):
    def setUp(self):
        self.home = os.path.realpath(tempfile.mkdtemp(prefix="ecx home "))
        self.vault = os.path.join(self.home, "notes")
        self.env = {k: v for k, v in os.environ.items()
                    if k not in ("XDG_CONFIG_HOME", "CLAUDE_CONFIG_DIR", "CODEX_HOME", "ECX_VAULT", "AGENT_SYNC_DIR")}
        self.env.update(HOME=self.home, USERPROFILE=self.home, APPDATA=os.path.join(self.home, "AppData"),
                        PYTHONIOENCODING="utf-8")
        with mock.patch.dict(os.environ):
            os.environ.pop("XDG_CONFIG_HOME", None)
            paths = ecx_bridges.paths(self.home)
        self.files = {**{a: str(paths[a]) for a in AGENTS}, "mcp": os.path.join(self.home, ".cursor", "mcp.json")}

    def script(self, name, *args, code=0):
        r = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", name), *args], env=self.env, cwd=self.home,
                           capture_output=True, text=True, encoding="utf-8", timeout=120)
        self.assertEqual(r.returncode, code, r.stdout[-2000:] + r.stderr[-2000:])
        return r

    def install(self, code=0):
        return self.script("install.py", "--vault", self.vault, "--name", "Ada", "--with-mcp",
                           *("--with-" + a for a in AGENTS), code=code)

    def contents(self):
        out = {}
        for name, path in self.files.items():
            with open(path, encoding="utf-8") as f:
                out[name] = f.read()
        return out

    def use_old_python(self):
        """Change only Python's path in every file, as if another Python had installed them."""
        for name, text in self.contents().items():
            python = sys.executable if name == "cline" else json.dumps(sys.executable)[1:-1]
            self.assertIn(python, text, name)
            with open(self.files[name], "w", encoding="utf-8", newline="\n") as f:
                f.write(text.replace(python, "/old/python3.9"))

    def status(self):
        parts = json.loads(self.script("ecx_setup.py", "status", "--vault", self.vault).stdout)["parts"]
        return {p["id"]: p["installed"] for p in parts if p["id"] in self.files}

    def test_install_updates_them_in_place(self):
        self.install()
        first = self.contents()
        self.use_old_python()
        self.assertEqual(self.status(), dict.fromkeys(self.files, True))
        self.install()
        self.assertEqual(self.contents(), first)

    @unittest.skipUnless(os.name == "nt", "Gemini CLI runs hooks in PowerShell on Windows only")
    def test_gemini_hook_starts_in_powershell_and_replaces_the_old_command(self):
        self.install()
        installed = json.loads(self.contents()["gemini"])
        command = installed["hooks"]["SessionStart"][0]["hooks"][0]["command"]
        r = subprocess.run(["powershell.exe", "-NoProfile", "-Command", command], input="{}", env=self.env,
                           capture_output=True, text=True, encoding="utf-8", timeout=60)
        self.assertIn("--me gemini", json.loads(r.stdout)["hookSpecificOutput"]["additionalContext"], r.stderr)

        bridge = os.path.join(ROOT, "agent-sync", "ecx_bridge.py")
        for python in (sys.executable, r"C:\Program Files\Python39\python.exe"):   # without and with quotes
            old = json.loads(json.dumps(installed))
            old["hooks"]["SessionStart"][0]["hooks"][0]["command"] = subprocess.list2cmdline(
                [python, bridge, "--me", "gemini", "--format", "gemini"])
            with open(self.files["gemini"], "w", encoding="utf-8") as f:
                json.dump(old, f)
            self.assertTrue(self.status()["gemini"])
            self.install()
            self.assertEqual(json.loads(self.contents()["gemini"]), installed)

    def test_uninstall_takes_them_out(self):
        self.install()
        self.use_old_python()
        self.script("uninstall.py", "--vault", self.vault)
        for name, path in self.files.items():
            self.assertFalse(os.path.exists(path), name)

    def test_a_file_that_is_not_from_ecx_is_left_alone(self):
        self.install()
        for name in ("copilot", "amp"):
            with open(self.files[name], "a", encoding="utf-8") as f:
                f.write("// mine\n")
        before = self.contents()
        self.assertIn("already contains a different hook or plugin", self.install(code=2).stderr)
        self.assertEqual(self.contents(), before)
        self.script("uninstall.py", "--vault", self.vault)
        self.assertTrue(os.path.exists(self.files["copilot"]) and os.path.exists(self.files["amp"]))

    def test_only_links_into_ecx_personal_os_are_listed(self):
        skills = os.path.join(self.home, "skills")
        os.makedirs(skills)
        for name, checkout in (("daily", "ecx-personal-os"), ("weekly", "ecx-personal-os-main"), ("mine", "my-ecx-personal-os-notes")):
            target = os.path.join(self.home, checkout, "skills", name)
            os.makedirs(target)
            install.link_dir(target, os.path.join(skills, name))
        with mock.patch.object(uninstall, "SKILL_DIRS", [skills]):
            self.assertEqual([os.path.basename(p) for p in uninstall.personal_os_links()], ["daily", "weekly"])


if __name__ == "__main__":
    unittest.main()
