"""remember_on_stop.sh hands the session id to the remember plugin after each reply, so it can save a summary.
On Windows it read the id with python3, which is the Microsoft Store placeholder there, so it never did."""
import json
import os
import subprocess
import tempfile
import time
import unittest

from tests import git_bash

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOOK = os.path.join(ROOT, "phone-vault", "remember_on_stop.sh")


class RememberOnStop(unittest.TestCase):
    def test_hands_the_session_id_to_the_plugin(self):
        home = tempfile.mkdtemp()
        scripts = os.path.join(home, ".claude", "plugins", "cache", "claude-plugins-official", "remember", "1.2.0",
                               "scripts")
        os.makedirs(scripts)
        saved = os.path.join(home, "saved.txt").replace("\\", "/")
        with open(os.path.join(scripts, "save-session.sh"), "w", newline="\n") as f:
            f.write(f'#!/bin/bash\necho "$1" > "{saved}"\n')   # the plugin's script: note what it was given
        env = {**os.environ, "HOME": home, "USERPROFILE": home, "ECX_VAULT": os.path.join(home, "vault")}
        r = subprocess.run([git_bash.BASH, HOOK], input=json.dumps({"session_id": "abc123"}), env=env,
                           capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)
        deadline = time.time() + 10   # the hook starts the plugin in the background
        while time.time() < deadline and not os.path.exists(saved):
            time.sleep(0.1)
        self.assertTrue(os.path.exists(saved), "the plugin's save-session.sh was never run")
        with open(saved) as f:
            self.assertEqual(f.read().strip(), "abc123")


if __name__ == "__main__":
    unittest.main()
