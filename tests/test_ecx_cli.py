"""bin/ecx front door: version, help, doctor and unknown commands."""
import os
import re
import subprocess
import tempfile
import unittest

from tests.git_bash import BASH

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ECX = os.path.join(ROOT, "bin", "ecx")


def run(*args, cwd=None):
    home = tempfile.mkdtemp()   # no ~/.config/ecx/env from the person running the tests
    env = {k: v for k, v in os.environ.items() if not k.startswith("ECX_")}
    env["HOME"] = env["USERPROFILE"] = home
    return subprocess.run([BASH, ECX, *args], capture_output=True, text=True, env=env, timeout=60, cwd=cwd)


class EcxCli(unittest.TestCase):
    def test_version_matches_version_file(self):
        with open(os.path.join(ROOT, "VERSION")) as f:
            version = f.read().strip()
        self.assertRegex(version, r"^\d+\.\d+\.\d+")
        for flag in ("--version", "-V", "version"):
            r = run(flag)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(r.stdout.strip(), f"ecx {version}")

    def test_changelog_names_the_released_part_of_the_version(self):
        with open(os.path.join(ROOT, "VERSION")) as f:
            base = re.match(r"\d+\.\d+\.\d+", f.read()).group(0)
        with open(os.path.join(ROOT, "CHANGELOG.md")) as f:
            self.assertIn(f"## {base}", f.read())

    def test_help_exits_zero_and_lists_every_command(self):
        for flag in ("help", "--help", "-h"):
            r = run(flag)
            self.assertEqual(r.returncode, 0, r.stderr)
            for cmd in ("ecx trust", "ecx doctor", "ecx --version"):
                self.assertIn(cmd, r.stdout)

    def test_no_command_shows_help_and_fails(self):
        r = run()
        self.assertEqual(r.returncode, 1)
        self.assertIn("ecx doctor", r.stdout)

    def test_duo_points_to_the_desktop_app(self):
        r = run("duo", "goal")
        self.assertEqual(r.returncode, 1)
        self.assertIn("desktop app: https://github.com/saksham10arora-dotcom/ecx-releases", r.stderr)

    def test_unknown_command_names_it(self):
        r = run("bogus")
        self.assertEqual(r.returncode, 1)
        self.assertIn("unknown command 'bogus'", r.stderr)

    def test_doctor_passes_arguments_through(self):
        r = run("doctor", "--help")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("--json", r.stdout)

    def test_trust_runs_in_a_repo_with_tests(self):
        # Like doctor, trust starts Python: `python` on Windows, where `python3` is
        # the Microsoft Store placeholder.
        repo = tempfile.mkdtemp()
        subprocess.run(["git", "init", "-q", repo], check=True)
        open(os.path.join(repo, "pytest.ini"), "w").close()
        r = run("trust", cwd=repo)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("Trusted", r.stdout)


if __name__ == "__main__":
    unittest.main()
