"""tests_before_done finds a repo's test command when package.json or pyproject.toml has non-ASCII text.

On Windows the default encoding is cp1252, which can't decode some UTF-8 (the "Ł" in an author's name is
byte 0x81 there), and the error quietly turned the hook off for that repo. These tests run the hook's code
in a Python whose default file encoding isn't UTF-8: ASCII under the C locale on macOS and Linux, the ANSI
code page on Windows.
"""
import json
import os
import subprocess
import sys
import tempfile
import textwrap
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOOK = os.path.join(ROOT, "hooks", "tests_before_done.py")
AUTHOR = "Łukasz → Kyōto"


def test_command_in_legacy_locale(repo):
    home = tempfile.mkdtemp()
    env = {**os.environ, "HOME": home, "USERPROFILE": home, "LC_ALL": "C", "LANG": "C", "PYTHONUTF8": "0",
           "PYTHONCOERCECLOCALE": "0", "PYTHONIOENCODING": "utf-8"}
    env.pop("ECX_TEST_CMD", None)
    code = textwrap.dedent(f"""
        import importlib.util, json
        spec = importlib.util.spec_from_file_location("tests_before_done", {HOOK!r})
        hook = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(hook)
        print(json.dumps(hook.test_command({repo!r})))
    """)
    r = subprocess.run([sys.executable, "-c", code], env=env, capture_output=True, text=True, encoding="utf-8",
                       timeout=60)
    if r.returncode:
        raise AssertionError(r.stderr[-2000:])
    return json.loads(r.stdout)


def write(path, text):
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


class NonAsciiProjectFiles(unittest.TestCase):
    def test_pyproject_with_a_non_ascii_author(self):
        repo = tempfile.mkdtemp()
        write(os.path.join(repo, "pyproject.toml"),
              f'[project]\nname = "demo"\nauthors = [{{name = "{AUTHOR}"}}]\n\n[tool.pytest.ini_options]\naddopts = "-q"\n')
        cmd = test_command_in_legacy_locale(repo)
        self.assertIsNotNone(cmd)
        self.assertIn("pytest", cmd)

    def test_package_json_with_a_non_ascii_author(self):
        repo = tempfile.mkdtemp()
        write(os.path.join(repo, "package.json"),
              json.dumps({"name": "demo", "author": AUTHOR, "scripts": {"test": "jest"}}, ensure_ascii=False))
        self.assertEqual(test_command_in_legacy_locale(repo), "npm test --silent")


if __name__ == "__main__":
    unittest.main()
