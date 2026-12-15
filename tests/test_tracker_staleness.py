"""Tests for jobs/tracker_staleness.py (check_staleness).

The module reads ECX_VAULT and ECX_STALE_DAYS at import time, so each test
loads a fresh copy of it with the environment pointed at a temp vault.
"""

import contextlib
import importlib.util
import io
import os
import tempfile
import time
import unittest

JOB = os.path.join(os.path.dirname(__file__), "..", "jobs", "tracker_staleness.py")
DAY = 86400


def _load(vault, stale_days="7"):
    env = {"ECX_VAULT": vault, "ECX_STALE_DAYS": stale_days}
    saved = {k: os.environ.get(k) for k in env}
    os.environ.update(env)
    try:
        spec = importlib.util.spec_from_file_location("tracker_staleness_under_test", JOB)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod
    finally:
        for k, v in saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


def _make(vault, rel, age_days):
    path = os.path.join(vault, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write("# tracker\n")
    mtime = time.time() - age_days * DAY
    os.utime(path, (mtime, mtime))
    return path


class CheckStaleness(unittest.TestCase):

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.vault = self._tmp.name

    def tearDown(self):
        self._tmp.cleanup()

    def _run(self, mod):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            mod.check_staleness()
        return out.getvalue()

    def _alert(self):
        with open(os.path.join(self.vault, "personal", "tracker-staleness.md"), encoding="utf-8") as f:
            return f.read()

    def test_old_tracker_is_reported_and_fresh_one_is_not(self):
        _make(self.vault, "personal/networking_tracker.md", age_days=30)
        _make(self.vault, "personal/jobs_tracker.md", age_days=1)
        mod = _load(self.vault)
        out = self._run(mod)
        alert = self._alert()
        self.assertIn("Staleness alert written", out)
        self.assertIn("(1 trackers)", out)
        self.assertIn("**Networking**", alert)
        self.assertIn("`%s`" % os.path.join("personal", "networking_tracker.md"), alert)
        self.assertNotIn("Jobs", alert)

    def test_alert_preserves_unicode_tracker_names_as_utf8(self):
        _make(self.vault, "personal/café_tracker.md", age_days=30)
        _make(self.vault, "personal/日本語_tracker.md", age_days=30)
        self._run(_load(self.vault))
        with open(os.path.join(self.vault, "personal", "tracker-staleness.md"), "rb") as f:
            alert = f.read().decode("utf-8")
        self.assertIn("café_tracker.md", alert)
        self.assertIn("日本語_tracker.md", alert)

    def test_all_fresh_writes_no_alert(self):
        _make(self.vault, "personal/networking_tracker.md", age_days=2)
        mod = _load(self.vault)
        out = self._run(mod)
        self.assertIn("All trackers fresh.", out)
        self.assertFalse(os.path.exists(os.path.join(self.vault, "personal", "tracker-staleness.md")))

    def test_threshold_is_configurable(self):
        _make(self.vault, "personal/networking_tracker.md", age_days=3)
        mod = _load(self.vault, stale_days="2")
        out = self._run(mod)
        self.assertIn("(1 trackers)", out)

    def test_archive_hidden_and_non_tracker_files_are_ignored(self):
        _make(self.vault, "archive/old_tracker.md", age_days=60)
        _make(self.vault, ".hidden/old_tracker.md", age_days=60)
        _make(self.vault, "personal/notes.md", age_days=60)
        mod = _load(self.vault)
        self.assertEqual(mod.TRACKERS, [])
        self.assertIn("All trackers fresh.", self._run(mod))

    def test_worst_tracker_listed_first(self):
        _make(self.vault, "personal/a_tracker.md", age_days=10)
        _make(self.vault, "personal/b_tracker.md", age_days=40)
        mod = _load(self.vault)
        self._run(mod)
        alert = self._alert()
        self.assertLess(alert.index("**B**"), alert.index("**A**"))


if __name__ == "__main__":
    unittest.main()
