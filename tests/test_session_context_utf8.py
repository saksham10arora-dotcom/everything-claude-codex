"""session_context.sh gives the agent your notes as they are written, whatever Python's default encoding is.

On Windows Python decodes a pipe as cp1252, so "—" reached the agent as "â€”" and "ō" as "Å" plus a lone
surrogate. This test runs the hook where Python's default isn't UTF-8: ASCII under the C locale on macOS and
Linux, the ANSI code page on Windows.
"""
import json
import os
import subprocess
import tempfile
import unittest

from tests import git_bash

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOOK = os.path.join(ROOT, "hooks", "session_context.sh")
TEXT = "Trip — Kyōto, then → home ✓"


class SessionContextUtf8(unittest.TestCase):
    def test_hot_md_reaches_the_agent_unchanged(self):
        home = tempfile.mkdtemp()
        remember = os.path.join(home, "vault", ".remember")
        os.makedirs(remember)
        with open(os.path.join(remember, "hot.md"), "w", encoding="utf-8") as f:
            f.write(TEXT + "\n")
        env = {**os.environ, "HOME": home, "USERPROFILE": home, "ECX_VAULT": os.path.join(home, "vault"),
               "LC_ALL": "C", "LANG": "C", "PYTHONUTF8": "0", "PYTHONCOERCECLOCALE": "0"}
        env.pop("PYTHONIOENCODING", None)
        r = subprocess.run([git_bash.BASH, HOOK], input=b"{}", env=env, capture_output=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr.decode("utf-8", "replace"))
        context = json.loads(r.stdout)["hookSpecificOutput"]["additionalContext"]
        self.assertIn(TEXT, context)


if __name__ == "__main__":
    unittest.main()
