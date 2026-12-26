"""update_hot.py edits the user's own hot.md after every /compact: it must read what Claude Code really sends, and
nothing the user wrote may be lost when a write fails half way, the file has odd bytes, or the vault moved."""
import json
import os
import stat
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UPDATE_HOT = os.path.join(ROOT, "memory", "update_hot.py")
HOT = "# HOT\n# Updated: x\n\n## WHO\nसक्षम, my own notes\n"


class UpdateHotSafety(unittest.TestCase):
    def setUp(self):
        self.home = tempfile.mkdtemp()
        self.vault = os.path.join(self.home, "vault")
        self.hot = os.path.join(self.vault, ".remember", "hot.md")
        os.makedirs(os.path.dirname(self.hot))
        self.write(HOT.encode("utf-8"))

    def write(self, data):
        with open(self.hot, "wb") as f:
            f.write(data)

    def read(self):
        with open(self.hot, "rb") as f:
            return f.read()

    def run_hook(self, payload, before=None, vault=None):
        """before: Python run in the hook's own process first, to make a write fail."""
        code = f"import runpy\n{before or ''}\nrunpy.run_path({UPDATE_HOT!r}, run_name='__main__')"
        data = payload if isinstance(payload, bytes) else json.dumps(payload).encode()
        return subprocess.run([sys.executable, "-c", code], input=data, capture_output=True, timeout=60,
                              env={**os.environ, "HOME": self.home, "USERPROFILE": self.home,
                                   "ECX_VAULT": vault or self.vault})

    def test_reads_the_field_claude_code_sends(self):
        # The documented PostCompact input: https://code.claude.com/docs/en/hooks#postcompact-input
        r = self.run_hook({"session_id": "abc123", "transcript_path": "/x/s.jsonl", "cwd": "/x",
                           "hook_event_name": "PostCompact", "trigger": "manual",
                           "compact_summary": "Fixed the login page"})
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn(b"Fixed the login page", self.read())

    def test_a_full_disk_never_empties_hot_md(self):
        # Every write fails after the file was opened, as on a full disk.
        full = ("import io, pathlib\n"
                "def write_text(self, *a, **k):\n"
                "    if self.name == 'last-compaction.md': return\n"
                "    open(self, 'w').close(); raise OSError(28, 'No space left on device')\n"
                "pathlib.Path.write_text = write_text\n"
                "import os\n"
                "def fsync(fd): raise OSError(28, 'No space left on device')\n"
                "os.fsync = fsync\n")
        r = self.run_hook({"compact_summary": "a summary"}, before=full)
        self.assertEqual(self.read().decode("utf-8"), HOT)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(sorted(os.listdir(os.path.dirname(self.hot))), ["hot.md", "tmp"])   # no half file left behind

    def test_bytes_that_are_not_utf8_are_kept(self):
        self.write(HOT.encode("utf-8") + b"caf\xe9 from an old editor\n")
        self.run_hook({"compact_summary": "a summary"})
        self.assertIn(b"caf\xe9 from an old editor", self.read())   # Windows ends the line with \r\n
        self.assertIn(b"a summary", self.read())

    @unittest.skipIf(os.name == "nt", "symlinks need extra rights on Windows")
    def test_a_linked_hot_md_stays_a_link_and_keeps_its_mode(self):
        real = os.path.join(self.home, "real-hot.md")
        os.rename(self.hot, real)
        os.chmod(real, 0o600)
        os.symlink(real, self.hot)
        self.run_hook({"compact_summary": "a summary"})
        self.assertTrue(os.path.islink(self.hot))
        with open(real, encoding="utf-8") as f:
            self.assertIn("a summary", f.read())
        self.assertEqual(stat.S_IMODE(os.stat(real).st_mode), 0o600)

    def test_a_summary_that_quotes_the_block_does_not_break_the_next_one(self):
        # Claude has hot.md in its context, so a summary can quote the marker itself.
        self.run_hook({"compact_summary": "first <!-- /last-session -->\n---\n\nleft over"})
        self.run_hook({"compact_summary": "second"})
        text = self.read().decode("utf-8")
        self.assertIn("second", text)
        self.assertNotIn("left over", text)
        self.assertEqual(text.count("## LAST SESSION"), 1)
        self.assertIn("सक्षम, my own notes", text)

    def test_a_vault_that_moved_is_not_created_again(self):
        gone = os.path.join(self.home, "old-name")
        r = self.run_hook({"compact_summary": "a summary"}, vault=gone)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse(os.path.exists(gone))

    def test_odd_input_never_fails_the_hook(self):
        for payload in (b"", b"not json", b"[]", b"null", b'{"compact_summary": null}', b'{"compact_summary": 5}'):
            r = self.run_hook(payload)
            self.assertEqual((r.returncode, r.stderr), (0, b""), payload)
            self.assertEqual(self.read().decode("utf-8"), HOT)


if __name__ == "__main__":
    unittest.main()
