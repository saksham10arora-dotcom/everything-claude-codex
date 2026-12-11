"""notify_done.py: ECX_QUIET_HOURS window parsing, the quiet-hours check, and the
notification command used on each platform."""

import os
import sys
import unittest
from datetime import datetime
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "hooks"))

import notify_done  # noqa: E402
from notify_done import in_quiet_hours, parse_quiet_hours  # noqa: E402


def at(hour):
    return datetime(2026, 1, 1, hour, 30)


class ParseQuietHours(unittest.TestCase):
    def test_valid_window(self):
        self.assertEqual(parse_quiet_hours("23-7"), (23, 7))

    def test_unset_or_bad_values_are_ignored(self):
        for value in [None, "", "abc", "23", "23-", "-7", "24-7", "7-25", "23:00-07:00", "-1-7"]:
            with self.subTest(value=value):
                self.assertIsNone(parse_quiet_hours(value))


class InQuietHours(unittest.TestCase):
    def test_wrap_around_midnight(self):
        self.assertTrue(in_quiet_hours("23-7", at(23)))
        self.assertTrue(in_quiet_hours("23-7", at(0)))
        self.assertTrue(in_quiet_hours("23-7", at(2)))
        self.assertFalse(in_quiet_hours("23-7", at(7)))
        self.assertFalse(in_quiet_hours("23-7", at(12)))

    def test_same_day_window(self):
        self.assertTrue(in_quiet_hours("9-17", at(9)))
        self.assertFalse(in_quiet_hours("9-17", at(17)))
        self.assertFalse(in_quiet_hours("9-17", at(8)))

    def test_bad_or_unset_value_never_silences(self):
        self.assertFalse(in_quiet_hours(None, at(2)))
        self.assertFalse(in_quiet_hours("nonsense", at(2)))


class Notify(unittest.TestCase):
    def send(self, platform, notify_send="/usr/bin/notify-send"):
        """Calls notify() as if on `platform`; returns the argv passed to subprocess.run, or None."""
        with mock.patch.object(notify_done.sys, "platform", platform), \
                mock.patch.object(notify_done.shutil, "which", return_value=notify_send), \
                mock.patch.object(notify_done.subprocess, "run") as run:
            notify_done.notify("Claude done · ecx", "took 1m 5s", 'All "tests" pass')
        return run.call_args[0][0] if run.called else None

    def test_macos_uses_osascript(self):
        self.assertEqual(self.send("darwin"), [
            "osascript", "-e",
            'display notification "All \\"tests\\" pass" with title "Claude done \\u00b7 ecx" subtitle "took 1m 5s"'])

    def test_linux_uses_notify_send(self):
        self.assertEqual(self.send("linux"),
                         ["notify-send", "Claude done · ecx", 'took 1m 5s: All "tests" pass'])

    def test_linux_without_notify_send_does_nothing(self):
        self.assertIsNone(self.send("linux", notify_send=None))

    def test_other_platforms_do_nothing(self):
        self.assertIsNone(self.send("freebsd13"))

    @unittest.skipUnless(sys.platform == "darwin", "needs osascript")
    def test_applescript_reads_the_text_back_unchanged(self):
        import re
        import subprocess
        title, subtitle, body = "Claude done · ecx", "took 1m 5s", 'Done → "next" \\ step'
        with mock.patch.object(notify_done.subprocess, "run") as run:
            notify_done.notify(title, subtitle, body)
        script = run.call_args[0][0][2]
        literals = re.findall(r'"(?:\\.|[^"\\])*"', script)
        got = [subprocess.run(["osascript", "-e", "return " + lit], capture_output=True, text=True).stdout.rstrip("\n")
               for lit in literals]
        self.assertEqual(got, [body, title, subtitle], script)


if __name__ == "__main__":
    unittest.main()
