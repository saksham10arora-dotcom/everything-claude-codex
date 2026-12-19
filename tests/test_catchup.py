"""Tests for plugin/skills/catchup/catchup.py: fake session transcripts in a temp folder."""

import importlib.util
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
import warnings
from contextlib import redirect_stdout

CATCHUP = os.path.join(os.path.dirname(__file__), "..", "plugin", "skills", "catchup", "catchup.py")

_spec = importlib.util.spec_from_file_location("catchup", CATCHUP)
catchup = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(catchup)


def write_session(path, text, mtime):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    row = {"type": "user", "message": {"content": text}}
    with open(path, "w", encoding="utf-8") as f:
        f.write(json.dumps(row) + "\n")
    os.utime(path, (mtime, mtime))


class CatchupTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.proj = os.path.join(self.tmp, "proj-vault")
        now = time.time()
        # Newest file is the current session (the one /catchup was typed into).
        write_session(os.path.join(self.proj, "current.jsonl"), "current pineapple chat", now)
        write_session(os.path.join(self.proj, "older-a.jsonl"), "first topic about apples", now - 600)
        write_session(os.path.join(self.proj, "older-b.jsonl"), "second topic about pineapple", now - 1200)
        self._old_glob = catchup.PROJECT_GLOB
        catchup.PROJECT_GLOB = os.path.join(self.tmp, "proj*")
        self._old_sid = os.environ.pop("CLAUDE_CODE_SESSION_ID", None)   # set when the tests run inside Claude Code

    def tearDown(self):
        catchup.PROJECT_GLOB = self._old_glob
        os.environ.pop("CLAUDE_CODE_SESSION_ID", None)
        if self._old_sid is not None:
            os.environ["CLAUDE_CODE_SESSION_ID"] = self._old_sid
        shutil.rmtree(self.tmp, ignore_errors=True)

    def run_main(self, *args):
        old_argv = sys.argv
        sys.argv = ["catchup.py", *args]
        buf = io.StringIO()
        try:
            with redirect_stdout(buf):
                catchup.main()
        finally:
            sys.argv = old_argv
        return buf.getvalue()

    def test_list_skips_current_session(self):
        out = self.run_main("list")
        self.assertIn("Found 2 past session(s)", out)
        self.assertNotIn("current.jsonl", out)
        self.assertNotIn("current pineapple chat", out)
        self.assertIn("first topic about apples", out)
        self.assertIn("second topic about pineapple", out)

    def test_keyword_search_returns_only_matching_other_sessions(self):
        out = self.run_main("pineapple")
        self.assertIn("1 session(s) mention 'pineapple'", out)
        self.assertIn("second topic about pineapple", out)
        self.assertNotIn("first topic about apples", out)
        # The current session also mentions pineapple but must never be read back.
        self.assertNotIn("current pineapple chat", out)

    def test_default_reads_most_recent_other_session(self):
        out = self.run_main()
        self.assertIn("first topic about apples", out)
        self.assertNotIn("current pineapple chat", out)
        self.assertNotIn("second topic about pineapple", out)

    def test_excludes_its_own_session_by_id_even_when_another_is_newer(self):
        # Two surfaces open: the other one wrote last, so "newest file" would be the wrong one to drop.
        write_session(os.path.join(self.proj, "live-other.jsonl"), "the other window, still writing", time.time() + 5)
        out = self.run_main("--session", "current")
        self.assertIn("the other window, still writing", out)
        self.assertNotIn("current pineapple chat", out)

    def test_session_id_from_the_environment(self):
        write_session(os.path.join(self.proj, "live-other.jsonl"), "the other window, still writing", time.time() + 5)
        os.environ["CLAUDE_CODE_SESSION_ID"] = "current"
        out = self.run_main("list")
        self.assertIn("Found 3 past session(s)", out)
        self.assertNotIn("current pineapple chat", out)

    def test_list_shows_each_session_id_for_claude_resume(self):
        out = self.run_main("list")
        self.assertIn("older-a", out)
        self.assertIn("claude --resume", out)

    def test_a_dump_says_tool_calls_are_left_out(self):
        self.assertIn("text messages only", self.run_main().lower())

    def test_a_long_vault_path_matches_claude_codes_shortened_folder(self):
        home = tempfile.mkdtemp()
        vault = os.path.join(home, "v" * 230)
        name = re.sub(r"[^A-Za-z0-9]", "-", os.path.realpath(vault))
        folder = os.path.join(home, ".claude", "projects", name[:200] + "-1a2b3c")
        write_session(os.path.join(folder, "older.jsonl"), "found the long one", time.time() - 60)
        self.assertEqual(catchup.project_glob(vault, home), os.path.join(home, ".claude", "projects", name[:200] + "*"))
        shutil.rmtree(home, ignore_errors=True)

    def test_a_transcript_with_invalid_utf8_is_still_read(self):
        path = os.path.join(self.proj, "older-a.jsonl")
        with open(path, "ab") as f:
            f.write(b'{"type": "assistant", "message": {"content": "bad \xff byte here"}}\n')
        os.utime(path, (time.time() - 600, time.time() - 600))
        out = self.run_main()
        self.assertIn("first topic about apples", out)
        self.assertIn("byte here", out)

    def test_prints_text_a_pipe_in_the_default_encoding_cannot_hold(self):
        # Claude Code reads /catchup through a pipe, and on Windows a pipe defaults to cp1252, which has no "→".
        # The C locale with UTF-8 mode off does the same on macOS and Linux (ASCII).
        home = tempfile.mkdtemp()
        vault = os.path.join(home, "vault")
        os.makedirs(vault)
        proj = os.path.join(home, ".claude", "projects", re.sub(r"[^A-Za-z0-9]", "-", os.path.realpath(vault)))
        now = time.time()
        write_session(os.path.join(proj, "current.jsonl"), "current chat", now)
        write_session(os.path.join(proj, "older.jsonl"), "done → next ✓", now - 600)
        env = {**os.environ, "HOME": home, "USERPROFILE": home, "ECX_VAULT": vault,
               "LC_ALL": "C", "LANG": "C", "PYTHONUTF8": "0", "PYTHONCOERCECLOCALE": "0"}
        env.pop("PYTHONIOENCODING", None)
        env.pop("CLAUDE_CODE_SESSION_ID", None)
        r = subprocess.run([sys.executable, CATCHUP], env=env, capture_output=True, timeout=60)
        shutil.rmtree(home, ignore_errors=True)
        self.assertEqual(r.returncode, 0, r.stderr.decode("utf-8", "replace")[-2000:])
        self.assertIn("done → next ✓", r.stdout.decode("utf-8"))

    def test_keyword_search_closes_session_files(self):
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            self.run_main("pineapple")
        resource_warnings = [w for w in caught if issubclass(w.category, ResourceWarning)]
        self.assertEqual(resource_warnings, [])


if __name__ == "__main__":
    unittest.main()
