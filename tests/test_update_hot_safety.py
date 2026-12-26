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

    def last_compaction(self):
        with open(os.path.join(self.vault, ".remember", "tmp", "last-compaction.md"), encoding="utf-8") as f:
            return f.read()

    def test_keys_in_a_summary_are_never_saved(self):
        # Made-up keys, put together here so that no scanner takes this file for a leak.
        x = "hunter2" + "A1b2C3d4" * 5
        lines = ["sk-" + "ant-api03-" + x, "sk-" + "proj-" + x, "gh" + "p_" + x, "github" + "_pat_" + x, "gl" + "pat-" + x,
                 "AI" + "za" + x, "hf" + "_" + x, "npm" + "_" + x, "gs" + "k_" + x, "sk" + "_live_" + x, "xox" + "b-" + x,
                 "eyJ" + "hunter2abc.hunter2def.hunter2ghi", "AK" + "IA" + "HUNTER2ABCDEFGHI",
                 "https://hooks.slack.com/services/T0/B0/" + x, "postgres://admin:hunter2@db.example.com/app",
                 "https://" + x + "@github.com/a/b.git", "Authorization: Bearer " + x, "Authorization: Basic hunter2==",
                 "`curl -u me:hunter2 https://x.y`", "mysql -u root -phunter2 app", "DB_PASSWORD=hunter2",
                 'password: "hunter2 with spaces"', "- **Password:** hunter2", "password: `hunter2`", "the password is hunter2",
                 'api_key = "hunter2abc"', '"client_secret": "hunter2abc"', "ACCESS_TOKEN=hunter2abc",
                 "**API key**: `hunter2abc`", "the token is hunter2abc",
                 "-----BEGIN " + "RSA PRIVATE KEY-----\nhunter2\nhunter2\n-----END RSA PRIVATE KEY-----"]
        for line in lines:
            with self.subTest(line=line):
                self.run_hook({"compact_summary": f"before\n{line}\nafter"})
                hot = self.read().decode("utf-8").replace("\r\n", "\n")   # Windows line endings
                for text in (hot, self.last_compaction()):
                    self.assertNotIn("hunter2", text.lower())
                    self.assertIn("***", text)
                    self.assertIn("before\n", text)
                    self.assertIn("\nafter", text)

    def test_a_key_at_the_cut_is_not_left_in_half(self):
        self.run_hook({"compact_summary": "x" * 2480 + " sk-" + "ant-" + "hunter2" * 8})
        self.assertNotIn("hunter2", self.read().decode("utf-8"))

    def test_odd_long_summaries_are_quick(self):
        for part in ("sk-", "curl -x ", "mysql x ", "://a", "password ", "token: a", "eyJ", "-----BEGIN PRIVATE KEY"):
            with self.subTest(part=part):   # run_hook gives up after 60 seconds
                self.assertEqual(self.run_hook({"compact_summary": part * (100_000 // len(part))}).returncode, 0)

    def test_ordinary_text_is_kept(self):
        text = """Fixed the auth flow and the token refresh. Token usage: 45000 tokens, max_tokens=4096.
Token: expired after an hour, so login failed. Basic authentication stays. Bearer token auth works.
Read the key from `API_KEY=$OPENAI_API_KEY`, `apiKey: process.env.API_KEY` or api_key = os.environ["KEY"].
Password reset page done, the password is required. Secret: none found.
It was stuck at the `Password:` prompt, then `ssh` worked. WHERE name = ? AND password = ?
Commit 20263eb5c0ffee00112233445566778899aabbcc, id 30b473f7-4b7f-486d-b218-4263a964db9f.
from huggingface_hub import hf_hub_download, npm_config_registry, task-risk-assessment-2026-plan
git@github.com:a/b.git, ssh://git@github.com/a/b.git, https://medium.com/@someone, http://localhost:4320/x
docker run -u 1000:1000 app, key: value, primary key = user_id2, keyboard: qwerty12345"""
        self.run_hook({"compact_summary": text})
        self.assertIn(text, self.last_compaction())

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
