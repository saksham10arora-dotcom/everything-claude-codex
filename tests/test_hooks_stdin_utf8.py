"""Hooks read the JSON Claude Code sends them as UTF-8, whatever Python's default encoding is.

On Windows Python decodes a pipe as cp1252. A /compact summary with "ō" or an emoji then stopped update_hot.py
before it updated hot.md, and a path with "ö" in it (a Windows user named Jörg) reached the hooks garbled,
so usage_tracker and tests_before_done couldn't find the transcript or the repo.
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UPDATE_HOT = os.path.join(ROOT, "memory", "update_hot.py")
USAGE_TRACKER = os.path.join(ROOT, "hooks", "usage_tracker.py")
TESTS_BEFORE_DONE = os.path.join(ROOT, "hooks", "tests_before_done.py")
WINDOWS_ONLY = "a path with non-ASCII letters can't be opened at all under the C locale, and macOS and Linux " \
               "default to UTF-8, so this one is Windows-only"


def hook(script, payload, home, **env):
    env = {**os.environ, "HOME": home, "USERPROFILE": home, **env}
    env.pop("PYTHONIOENCODING", None)
    return subprocess.run([sys.executable, script], input=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
                          env=env, capture_output=True, timeout=60)


class HooksReadUtf8(unittest.TestCase):
    def test_update_hot_takes_a_summary_with_emoji_and_o_macron(self):
        home = tempfile.mkdtemp()
        vault = os.path.join(home, "vault")
        hot = os.path.join(vault, ".remember", "hot.md")
        os.makedirs(os.path.dirname(hot))
        with open(hot, "w", encoding="utf-8") as f:
            f.write("# Updated: never\n\n## WHO\nAda — Kyōto\n")
        summary = "Fixed the \U0001F3CF score bot → done, Kyōto notes filed"
        # where Python's default isn't UTF-8: ASCII under the C locale on macOS and Linux, cp1252 on Windows
        r = hook(UPDATE_HOT, {"summary": summary}, home, ECX_VAULT=vault, LC_ALL="C", LANG="C", PYTHONUTF8="0",
                 PYTHONCOERCECLOCALE="0")
        self.assertEqual(r.returncode, 0, r.stderr.decode("utf-8", "replace"))
        with open(hot, encoding="utf-8") as f:
            text = f.read()
        self.assertIn(summary, text)
        self.assertIn("Ada — Kyōto", text)   # the rest of hot.md is kept as written

    @unittest.skipUnless(os.name == "nt", WINDOWS_ONLY)
    def test_usage_tracker_finds_a_transcript_under_a_non_ascii_folder(self):
        home = tempfile.mkdtemp()
        transcript = os.path.join(home, "Jörg", "projects", "p", "s.jsonl")
        os.makedirs(os.path.dirname(transcript))
        with open(transcript, "w", encoding="utf-8") as f:
            f.write(json.dumps({"type": "assistant", "message": {"id": "m1", "model": "claude-x",
                                                                  "usage": {"input_tokens": 5, "output_tokens": 7}}}) + "\n")
        r = hook(USAGE_TRACKER, {"session_id": "s1", "transcript_path": transcript, "cwd": home}, home)
        log = os.path.join(home, ".claude", "metrics", "usage.jsonl")
        self.assertTrue(os.path.exists(log), r.stderr.decode("utf-8", "replace"))
        with open(log, encoding="utf-8") as f:
            row = json.loads(f.read().splitlines()[-1])
        self.assertEqual(row["models"]["claude-x"]["output_tokens"], 7)

    @unittest.skipUnless(os.name == "nt", WINDOWS_ONLY)
    def test_tests_before_done_finds_a_repo_under_a_non_ascii_folder(self):
        home = tempfile.mkdtemp()
        repo = os.path.join(home, "Jörg", "proj")
        os.makedirs(repo)
        subprocess.run(["git", "init", "-q", repo], check=True)
        with open(os.path.join(repo, "package.json"), "w", encoding="utf-8") as f:
            json.dump({"name": "demo", "scripts": {"test": "jest"}}, f)
        r = hook(TESTS_BEFORE_DONE, {"cwd": repo, "session_id": "s"}, home)
        # the repo isn't trusted yet, so the hook says how to turn it on, naming the repo's test command
        self.assertIn("npm test --silent", r.stdout.decode("utf-8", "replace"), r.stderr.decode("utf-8", "replace"))


if __name__ == "__main__":
    unittest.main()
