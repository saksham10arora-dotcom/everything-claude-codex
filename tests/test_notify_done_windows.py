"""Tests for the Windows toast in hooks/notify_done.py."""
import importlib.util
import os
import unittest
from unittest import mock

HOOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "hooks", "notify_done.py")
spec = importlib.util.spec_from_file_location("notify_done", HOOK)
notify_done = importlib.util.module_from_spec(spec)
spec.loader.exec_module(notify_done)

NASTY = 'He said "hi" `whoami` $env:USERNAME \'quoted\' $(calc)'


class WindowsToast(unittest.TestCase):
    def run_notify(self, title="Claude done", subtitle="took 1m", body=NASTY):
        with mock.patch.object(notify_done.sys, "platform", "win32"), \
                mock.patch.object(notify_done.subprocess, "Popen") as popen, \
                mock.patch.object(notify_done.subprocess, "run") as run:
            notify_done.notify(title, subtitle, body)
        return popen, run

    def test_starts_powershell_without_waiting(self):
        popen, run = self.run_notify()
        popen.assert_called_once()
        run.assert_not_called()  # run() would block until PowerShell exits
        cmd = popen.call_args.args[0]
        self.assertTrue(cmd[0].endswith(r"\WindowsPowerShell\v1.0\powershell.exe"))
        self.assertIn("-NoProfile", cmd)
        self.assertIn("Windows.UI.Notifications", cmd[-1])

    def test_text_reaches_powershell_as_data_not_code(self):
        popen, _ = self.run_notify(title='Claude "done" $x', body=NASTY)
        cmd = popen.call_args.args[0]
        env = popen.call_args.kwargs["env"]
        # Nothing the user's text contained is inside the script itself...
        self.assertNotIn("whoami", " ".join(cmd))
        self.assertNotIn("$(calc)", " ".join(cmd))
        # ...it travels untouched in environment variables.
        self.assertEqual(env["ECX_TOAST_TITLE"], 'Claude "done" $x')
        self.assertEqual(env["ECX_TOAST_BODY"], "took 1m: " + NASTY)

    def test_other_platforms_never_start_powershell(self):
        for platform in ("linux", "darwin"):
            with self.subTest(platform=platform), \
                    mock.patch.object(notify_done.sys, "platform", platform), \
                    mock.patch.object(notify_done.shutil, "which", return_value=None), \
                    mock.patch.object(notify_done.subprocess, "Popen") as popen, \
                    mock.patch.object(notify_done.subprocess, "run"):
                notify_done.notify("t", "s", "b")
                popen.assert_not_called()


if __name__ == "__main__":
    unittest.main()
