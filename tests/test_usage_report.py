"""Tests for hooks/usage_report.py."""
import json
import os
import runpy
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SCRIPT = os.path.join(ROOT, "hooks", "usage_report.py")


class UsageReport(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        # Windows finds the home folder through USERPROFILE, macOS and Linux through HOME
        self.env = {**os.environ, "HOME": tmp.name, "USERPROFILE": tmp.name}
        metrics = os.path.join(tmp.name, ".claude", "metrics")
        os.makedirs(metrics)
        row = {
            "session": "s1",
            "ts": time.strftime("%Y-%m-%dT%H:%M:%S"),
            "project": "demo-project",
            "models": {"demo-model": {
                "input_tokens": 1000,
                "cache_creation_input_tokens": 500,
                "cache_read_input_tokens": 2500000,
                "output_tokens": 42000,
            }},
        }
        with open(os.path.join(metrics, "usage.jsonl"), "w", encoding="utf-8") as f:
            f.write(json.dumps(row) + "\n")

    def load_fmt(self):
        # The script does its work at import time, so run it against the temp log
        with mock.patch.dict(os.environ, self.env), \
                mock.patch.object(sys, "argv", [SCRIPT]), \
                mock.patch("builtins.print"):
            return runpy.run_path(SCRIPT)["fmt"]

    def test_fmt_small_thousands_and_millions(self):
        fmt = self.load_fmt()
        cases = {0: "0k", 200: "0k", 1000: "1k", 42000: "42k",
                 1000000: "1.0M", 2500000: "2.5M"}
        for number, expected in cases.items():
            with self.subTest(number=number):
                self.assertEqual(fmt(number), expected)

    def test_script_reports_usage_without_traceback(self):
        result = subprocess.run([sys.executable, SCRIPT], env=self.env,
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        for expected in ("demo-project", "demo-model", "2k", "2.5M", "42k"):
            self.assertIn(expected, result.stdout)


if __name__ == "__main__":
    unittest.main()
