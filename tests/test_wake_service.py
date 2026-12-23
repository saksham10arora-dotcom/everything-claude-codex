"""wake.py as a background service, and /watchdog as its switch."""
import io
import os
import plistlib
import sys
import unittest
from contextlib import redirect_stdout
from unittest import mock

from tests.test_wake import WakeCase

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class Service(WakeCase):
    def quiet(self, fn, *a, **k):
        out = io.StringIO()
        with redirect_stdout(out):
            code = fn(*a, **k)
        return code, out.getvalue()

    @unittest.skipUnless(sys.platform == "darwin", "launchd is macOS only")
    def test_on_dry_run_writes_plist(self):
        code, out = self.quiet(self.wake.service_on, dry_run=True)
        self.assertEqual(code, 0)
        plist = os.path.join(self.home, "Library", "LaunchAgents", "dev.ecx.wake.plist")
        self.assertIn(plist, out)
        with open(plist, "rb") as f:
            job = plistlib.load(f)
        self.assertEqual(job["Label"], "dev.ecx.wake")
        self.assertTrue(job["KeepAlive"] and job["RunAtLoad"])
        self.assertEqual(job["ProgramArguments"][-2:], [os.path.join(self.state, "bin", "wake.py"), "run"])
        self.assertEqual(job["EnvironmentVariables"]["AGENT_SYNC_DIR"], self.state)
        self.assertIn("PATH", job["EnvironmentVariables"])
        for name in ("wake.py", "sync.py"):
            self.assertTrue(os.path.exists(os.path.join(self.state, "bin", name)))

    @unittest.skipUnless(sys.platform.startswith("linux"), "systemd is Linux only")
    def test_on_dry_run_writes_systemd_unit(self):
        code, out = self.quiet(self.wake.service_on, dry_run=True)
        self.assertEqual(code, 0)
        unit = os.path.join(self.home, ".config", "systemd", "user", "ecx-wake.service")
        with open(unit, encoding="utf-8") as f:
            text = f.read()
        self.assertIn("wake.py\" run", text)
        self.assertIn("Restart=always", text)
        self.assertIn(f"AGENT_SYNC_DIR={self.state}", text)

    def test_windows_service_lifecycle(self):
        with mock.patch.object(self.wake.sys, "platform", "win32"), \
                mock.patch.object(self.wake.sync, "windows_command", return_value=mock.Mock(returncode=0)) as run:
            self.assertEqual(self.quiet(self.wake.service_on, dry_run=True)[0], 0)
            run.assert_not_called()
            self.assertFalse(self.wake.installed())
            self.assertEqual(self.quiet(self.wake.service_on)[0], 0)
            self.assertTrue(self.wake.is_running())
            args = run.call_args_list[0].args
            self.assertIn("Interactive -RunLevel Limited", args[0])
            self.assertLess(args[0].index("Stop-ScheduledTask"), args[0].index("Register-ScheduledTask"))
            self.assertNotIn(self.state, args[0])
            self.assertTrue(args[1]["ECX_SCRIPT"].endswith("wake.py"))
            self.assertIn("Start-ScheduledTask", run.call_args_list[1].args[0])
            self.assertEqual(self.quiet(self.wake.service_off)[0], 0)
            self.assertIn("Unregister-ScheduledTask", run.call_args.args[0])
            self.assertFalse(self.wake.installed())

    def test_windows_register_failure_has_no_marker(self):
        with mock.patch.object(self.wake.sys, "platform", "win32"), \
                mock.patch.object(self.wake.sync, "windows_command", side_effect=OSError("unavailable")):
            self.assertEqual(self.quiet(self.wake.service_on)[0], 1)
            self.assertFalse(self.wake.installed())

    def test_off_leaves_a_service_from_another_home_alone(self):
        calls = []
        with mock.patch.object(self.wake, "_launchctl", lambda *a: calls.append(a)), \
                mock.patch.object(self.wake.subprocess, "run", lambda *a, **k: calls.append(a)):
            code, out = self.quiet(self.wake.service_off)
        self.assertEqual(code, 0)
        self.assertEqual(calls, [])   # no service file in this HOME: the user's real service is not touched

    @unittest.skipUnless(sys.platform == "darwin", "launchd is macOS only")
    def test_off_stops_the_old_alarm_even_when_the_new_service_is_off(self):
        old = os.path.join(self.state, "launchd", "dev.ecx.agent-sync-watchdog.plist")
        os.makedirs(os.path.dirname(old))
        open(old, "w").close()
        calls = []
        with mock.patch.object(self.wake, "_launchctl", lambda *a: calls.append(a)):
            code, out = self.quiet(self.wake.service_off)
        self.assertEqual(code, 0)
        self.assertTrue(any(c[0] == "bootout" and c[1].endswith("/dev.ecx.agent-sync-watchdog") for c in calls), calls)
        self.assertFalse(os.path.exists(old))
        self.assertTrue(self.wake.old_alarm_installed() is False)

    def test_systemd_values_are_escaped(self):
        self.assertEqual(self.wake._systemd_quote('/a%b"c'), '"/a%%b\\"c"')

    @unittest.skipUnless(sys.platform.startswith("linux"), "systemd is Linux only")
    def test_on_without_systemctl_reports_instead_of_crashing(self):
        with mock.patch.object(self.wake.subprocess, "run", side_effect=FileNotFoundError("systemctl")):
            code, out = self.quiet(self.wake.service_on)
        self.assertEqual(code, 1)
        self.assertIn("systemctl not found", out)

    def test_on_restarts_a_running_systemd_service(self):
        # "enable --now" does nothing for a service that already runs, so it would keep the code from before an update
        for failing, code, want in ((None, 0, ["enable", "restart"]), ("enable", 1, ["enable"]), ("restart", 1, ["enable", "restart"])):
            calls = []

            def run(cmd, **kwargs):
                calls.append(cmd[2])
                return mock.Mock(returncode=int(cmd[2] == failing), stderr="no")
            with mock.patch.object(self.wake.sys, "platform", "linux"), mock.patch.object(self.wake.subprocess, "run", run):
                self.assertEqual(self.quiet(self.wake.service_on)[0], code)
            self.assertEqual(calls, want)

    @unittest.skipUnless(os.name == "nt", "Task Scheduler is Windows only")
    def test_stopping_a_task_that_does_not_exist_is_no_error(self):
        command = None

        def keep(text, *args, **kwargs):
            nonlocal command
            command = command or text
            return mock.Mock(returncode=0)
        with mock.patch.object(self.wake.sync, "windows_command", keep):
            self.quiet(self.wake.service_on)
        before_register = command[:command.index("$a = New-ScheduledTaskAction")]
        r = self.wake.sync.windows_command(before_register + "'reached'", {"ECX_TASK": "ECX-wake-test-no-such-task"}, timeout=60)
        self.assertEqual((r.returncode, r.stdout.strip()), (0, b"reached"), r.stderr)

    def test_run_survives_tick_error(self):
        calls = []

        def tick():
            calls.append(1)
            if len(calls) == 1:
                raise RuntimeError("boom")
            raise KeyboardInterrupt
        with mock.patch.object(self.wake, "tick", tick), mock.patch.object(self.wake.time, "sleep"):
            with self.assertRaises(KeyboardInterrupt):
                self.wake.run(poll=0)
        with open(os.path.join(self.state, "wake.log"), encoding="utf-8") as f:
            self.assertIn("boom", f.read())
        self.assertEqual(len(calls), 2)


class Skill(unittest.TestCase):
    def test_skill_has_no_live_watch(self):
        with open(os.path.join(ROOT, "plugin", "skills", "watchdog", "SKILL.md"), encoding="utf-8") as f:
            text = f.read()
        self.assertNotIn("Monitor", text)
        self.assertNotIn("watch.py", text)
        self.assertIn("wake", text)


if __name__ == "__main__":
    unittest.main()
