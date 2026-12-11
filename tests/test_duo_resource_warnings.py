import os
import re
import subprocess
import sys
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Duo test modules whose file handles must be closed with `with` blocks.
MODULES = [
    "test_duo_claude", "test_duo_codex", "test_duo_council", "test_duo_events",
    "test_duo_evidence", "test_duo_orchestrator", "test_duo_power",
    "test_duo_report", "test_duo_review_codex",
]


class DuoTestsCloseTheirFiles(unittest.TestCase):
    def test_no_unclosed_file_warnings_from_duo_tests(self):
        names = ["tests." + m for m in MODULES]
        proc = subprocess.run(
            [sys.executable, "-W", "default", "-m", "unittest", *names],
            cwd=REPO, capture_output=True, text=True, timeout=600,
        )
        stderr = proc.stderr
        self.assertIn("Ran ", stderr, "the duo test modules did not run:\n" + stderr)
        pattern = re.compile(r"tests[\\/]test_duo_\w+\.py:\d+: ResourceWarning: unclosed file")
        leaks = [line for line in stderr.splitlines() if pattern.search(line)]
        self.assertEqual(leaks, [], "unclosed files left open by duo tests:\n" + "\n".join(leaks))


if __name__ == "__main__":
    unittest.main()
