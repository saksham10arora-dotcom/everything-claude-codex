"""On Windows, ECX starts git and the doctor's programs from PATH, never from the project folder.

Windows looks for a bare name like "git" in the current folder before PATH, and the current folder is often the
project. The Windows-only tests put programs that can't run in a project's top folder: Windows picks them for a
bare name, and starting them fails. The others run everywhere, with PATH pointing at throwaway folders.
"""
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import textwrap
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOOK = os.path.join(ROOT, "hooks", "tests_before_done.py")
GUARD = os.path.join(ROOT, "hooks", "guard_dangerous.py")


def load(path):
    spec = importlib.util.spec_from_file_location(os.path.basename(path)[:-3], path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def folder_with(*names):
    folder = os.path.realpath(tempfile.mkdtemp())
    for name in names:
        open(os.path.join(folder, name), "w").close()
    return folder


def run_in(folder, *args):
    """Run Python in folder, with Windows's own lookup rules: some programs turn the current folder off for their children."""
    home = tempfile.mkdtemp()
    env = {**os.environ, "HOME": home, "USERPROFILE": home, "PYTHONPATH": ROOT, "PYTHONIOENCODING": "utf-8"}
    env = {k: v for k, v in env.items() if k.upper() != "NODEFAULTCURRENTDIRECTORYINEXEPATH"}
    return subprocess.run([sys.executable, *args], cwd=folder, env=env, capture_output=True, text=True,
                          encoding="utf-8", timeout=120)


@unittest.skipUnless(os.name == "nt", "only Windows looks in the current folder")
class ProgramsInTheProjectFolder(unittest.TestCase):
    def setUp(self):
        self.project = folder_with("git.exe", "gh.exe", "qmd.exe")
        elsewhere = tempfile.gettempdir()   # so that setting up the repo uses the real git
        subprocess.run(["git", "init", "-q", self.project], cwd=elsewhere, check=True)
        subprocess.run(["git", "-C", self.project, "remote", "add", "origin", "https://example.com/notes.git"],
                       cwd=elsewhere, check=True)

    def test_the_lookup_this_guards_against(self):
        r = run_in(self.project, "-c", "import subprocess; subprocess.run(['git', '--version'], check=True)")
        self.assertNotEqual(r.returncode, 0, "Windows ran the real git, so the tests below would prove nothing")

    def test_watchdog_takes_codex_from_path_only(self):
        wake = os.path.join(ROOT, "agent-sync", "wake.py")
        code = textwrap.dedent(f"""
            import importlib.util, os, sys
            spec = importlib.util.spec_from_file_location("wake", {wake!r})
            wake = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(wake)
            for path in sys.argv[1:]:
                os.environ["PATH"] = path
                print(wake._codex_bin())
        """)
        entry = os.path.join("node_modules", "@openai", "codex", "bin")
        os.makedirs(os.path.join(self.project, entry))
        for name in ("codex.exe", "codex.cmd", "node.exe", os.path.join(entry, "codex.js")):
            open(os.path.join(self.project, name), "w").close()
        real = folder_with("codex.exe")
        r = run_in(self.project, "-c", code, ".", real)
        self.assertEqual(r.stdout.splitlines(), ["None", os.path.join(real, "codex.exe")], r.stderr[-2000:])

    def test_stop_hook_runs_the_real_git(self):
        r = run_in(self.project, "-c", textwrap.dedent(f"""
            import importlib.util
            spec = importlib.util.spec_from_file_location("hook", {HOOK!r})
            hook = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(hook)
            print(hook.toplevel("."))
            print(hook.git(".", "remote").decode().strip())
        """))
        self.assertEqual(r.returncode, 0, r.stderr[-2000:])
        top, remote = r.stdout.splitlines()
        self.assertTrue(os.path.samefile(top, self.project))
        self.assertEqual(remote, "origin")

    def test_guard_asks_the_real_git_about_changes(self):
        for args in (["add", "-A"], ["-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-q", "-m", "all"]):
            subprocess.run(["git", "-C", self.project, *args], cwd=tempfile.gettempdir(), capture_output=True, check=True)
        r = run_in(self.project, "-c", textwrap.dedent(f"""
            import importlib.util
            spec = importlib.util.spec_from_file_location("guard", {GUARD!r})
            guard = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(guard)
            print(guard._tree_dirty("git reset --hard", "."))
        """))
        self.assertEqual(r.stdout.strip(), "False", r.stderr[-2000:])   # True if git didn't start

    def test_doctor_runs_the_real_programs(self):
        r = run_in(self.project, os.path.join(ROOT, "scripts", "doctor.py"), "--vault", self.project, "--json")
        self.assertEqual(r.stderr, "")
        names = [c["name"] for c in json.loads(r.stdout)["checks"]]
        self.assertIn("remote: https://example.com/notes.git", names)


class OnlyFromPath(unittest.TestCase):
    """Windows's rules, checked on every system."""

    def setUp(self):
        self.project, self.bin = folder_with("git.exe"), folder_with("git.exe")
        back = os.getcwd()
        os.chdir(self.project)
        self.addCleanup(os.chdir, back)
        self.hook, self.guard = load(HOOK), load(GUARD)

    def lookup(self, find, *path):
        with mock.patch.dict(os.environ, {"PATH": os.pathsep.join(path)}), mock.patch.object(os, "name", "nt"):
            return find()

    def test_finds_the_one_on_path(self):
        for find in (self.hook.git_program, self.guard.git_program):
            with self.subTest(find):
                self.assertEqual(self.lookup(find, folder_with(), self.bin), os.path.join(self.bin, "git.exe"))

    def test_quoted_path_entry(self):
        self.assertEqual(self.lookup(self.guard.git_program, f'"{self.bin}"'), os.path.join(self.bin, "git.exe"))

    def test_never_falls_back_to_the_current_folder(self):
        for find in (self.hook.git_program, self.guard.git_program):
            for path in ((folder_with(),), ("", "."), ()):
                with self.subTest(path=path), self.assertRaises(FileNotFoundError):
                    self.lookup(find, *path)

    def test_other_systems_are_unchanged(self):
        with mock.patch.object(os, "name", "posix"):
            self.assertEqual((self.hook.git_program(), self.guard.git_program()), ("git", "git"))


if __name__ == "__main__":
    unittest.main()
