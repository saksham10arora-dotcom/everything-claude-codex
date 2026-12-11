import json
import os
import re
import tempfile
import unittest
from datetime import datetime, timezone
from unittest import mock

from duo import context
from tests.sync_env import sync_env


class Context(unittest.TestCase):
    def brief(self, **env):
        home = tempfile.mkdtemp()
        with mock.patch.dict(os.environ, {**sync_env(home), **env}, clear=True):
            return context.brief("Claude", "Codex", "fix the bug", "Saksham", "/w/.duo/r1")

    def test_brief_has_no_roles(self):
        b = self.brief(ECX_DUO_CONTEXT="").lower()
        for w in ("lead", "builder", "reviewer"):
            self.assertNotIn(w, b)

    def test_brief_mentions_both_signals_and_rules(self):
        b = self.brief(ECX_DUO_CONTEXT="")
        for s in ("[[READY: plan]]", "[[READY: done]]", "[Codex]", "[Saksham to you]", "[Saksham to both]",
                  os.path.join("/w/.duo/r1", "plan.md"), os.path.join("/w/.duo/r1", "summary.md"),
                  "git add -A", "fix the bug"):
            self.assertIn(s, b)

    def test_brief_includes_context_file(self):
        f = tempfile.NamedTemporaryFile("w", suffix=".md", delete=False)
        f.write("SECRET-CONTEXT-LINE"); f.close()
        self.assertIn("SECRET-CONTEXT-LINE", self.brief(ECX_DUO_CONTEXT=f.name))

    def test_brief_reads_every_file_in_the_list(self):
        files = []
        for line in ("FIRST-CONTEXT-LINE", "SECOND-CONTEXT-LINE"):
            with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False) as f:
                f.write(line)
            files.append(f.name)   # C:\... on Windows
        b = self.brief(ECX_DUO_CONTEXT=os.pathsep.join(files))
        self.assertIn("FIRST-CONTEXT-LINE", b)
        self.assertIn("SECOND-CONTEXT-LINE", b)

    def _fake_home(self):
        home = tempfile.mkdtemp()
        d = os.path.join(home, ".claude", "projects", "x")
        os.makedirs(d)
        now = datetime.now(timezone.utc).isoformat()
        with open(os.path.join(d, "s.jsonl"), "w") as f:
            for i in range(20):
                f.write(json.dumps({"type": "user", "timestamp": now,
                                    "message": {"role": "user", "content": f"hello number {i} " * 5}}) + "\n")
        return home

    def test_catchup_does_not_touch_cursors(self):
        home = self._fake_home()
        with mock.patch.dict(os.environ, sync_env(home), clear=True):
            out = context.catchup()
        self.assertIn("hello number", out)
        self.assertFalse(os.path.exists(os.path.join(home, ".agent-sync")))

    def test_catchup_truncates(self):
        home = self._fake_home()
        with mock.patch.dict(os.environ, sync_env(home), clear=True):
            out = context.catchup(limit_chars=100)
        self.assertLessEqual(len(out), 100)

    def test_vault_memory_found_for_a_path_with_spaces_dots_and_tildes(self):
        home = tempfile.mkdtemp()
        vault = os.path.join(tempfile.mkdtemp(), "Mobile Documents", "iCloud~md~obsidian", "my vault.v2")   # like iCloud
        os.makedirs(vault)
        # Claude Code names a project's folder after its real path, every character but letters and digits as "-"
        mem = os.path.join(home, ".claude", "projects", re.sub(r"[^A-Za-z0-9]", "-", os.path.realpath(vault)), "memory")
        os.makedirs(mem)
        with open(os.path.join(mem, "MEMORY.md"), "w") as f:
            f.write("VAULT-MEMORY-LINE")
        with mock.patch.dict(os.environ, {"HOME": home, "USERPROFILE": home, "ECX_VAULT": vault}):
            os.environ.pop("ECX_DUO_CONTEXT", None)
            files = [os.path.normcase(os.path.normpath(p)) for p in context.context_files()]
        self.assertEqual(files, [os.path.normcase(os.path.normpath(os.path.join(mem, "MEMORY.md")))])


if __name__ == "__main__":
    unittest.main()
