import asyncio
import contextlib
import io
import os
import signal
import subprocess
import tempfile
import unittest
from unittest import mock

from duo import duo as cli


def repo():
    d = os.path.realpath(tempfile.mkdtemp())
    subprocess.run(["git", "init", "-q", d], check=True)
    with open(os.path.join(d, "a.py"), "w") as f:
        f.write("x = 1\n")
    subprocess.run(["git", "-C", d, "add", "."], check=True)
    subprocess.run(["git", "-C", d, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "init"], check=True)
    return d


class Cli(unittest.TestCase):
    def setUp(self):
        self.which = mock.patch("shutil.which", return_value="/usr/bin/x")
        self.which.start()

    def tearDown(self):
        self.which.stop()

    def test_preflight_clean_repo_ok(self):
        with mock.patch.dict(os.environ, {"ECX_VAULT": ""}):
            self.assertEqual(cli.preflight(repo()), [])

    def test_preflight_dirty_tree(self):
        d = repo()
        with open(os.path.join(d, "a.py"), "w") as f:
            f.write("x = 2\n")
        with mock.patch.dict(os.environ, {"ECX_VAULT": ""}):
            self.assertTrue(any("Commit or stash" in p for p in cli.preflight(d)))

    def test_preflight_untracked_files_ok(self):
        d = repo()
        os.makedirs(os.path.join(d, "__pycache__"))
        with open(os.path.join(d, "__pycache__", "a.pyc"), "w") as f:
            f.write("x")
        with mock.patch.dict(os.environ, {"ECX_VAULT": ""}):
            self.assertEqual(cli.preflight(d), [])

    def test_preflight_ignores_run_folder(self):
        d = repo()
        os.makedirs(os.path.join(d, ".duo", "r1"))
        with open(os.path.join(d, ".duo", "r1", "events.jsonl"), "w") as f:
            f.write("{}")
        cli.add_exclude(d)
        with mock.patch.dict(os.environ, {"ECX_VAULT": ""}):
            self.assertEqual(cli.preflight(d), [])

    def test_preflight_refuses_vault(self):
        d = repo()
        with mock.patch.dict(os.environ, {"ECX_VAULT": d}):
            self.assertTrue(any("vault" in p for p in cli.preflight(d)))

    def test_preflight_not_a_repo(self):
        with mock.patch.dict(os.environ, {"ECX_VAULT": ""}):
            self.assertIn(cli.NOT_GIT, cli.preflight(tempfile.mkdtemp()))

    def test_slug(self):
        self.assertEqual(cli.slug("Fix the failing login test now please"), "fix-the-failing-login-test")
        self.assertEqual(cli.slug("!!!"), "run")

    def test_exclude_added_once(self):
        d = repo()
        cli.add_exclude(d); cli.add_exclude(d)
        with open(os.path.join(d, ".git", "info", "exclude")) as f:
            lines = f.read().splitlines()
        self.assertEqual(lines.count(".duo/"), 1)

    def test_allow_rules_warning(self):
        d = repo()
        os.makedirs(os.path.join(d, ".claude"))
        with open(os.path.join(d, ".claude", "settings.json"), "w") as f:
            f.write('{"permissions": {"allow": ["Bash(git push:*)"]}}')
        self.assertTrue(any("git push" in w for w in cli.allow_rule_warnings(d)))

    def test_snapshot_has_tracked_files(self):
        d = repo()
        with open(os.path.join(d, "untracked.txt"), "w") as f:
            f.write("u")
        snap = cli.snapshot(d)
        self.assertIn(os.path.join(d, "a.py"), snap)
        self.assertIn(os.path.join(d, "untracked.txt"), snap)

    def test_protected_from_config_file(self):
        home = tempfile.mkdtemp()
        os.makedirs(os.path.join(home, ".config", "ecx"))
        with open(os.path.join(home, ".config", "ecx", "protected"), "w") as f:
            f.write("# mine\n~/secret\n\n/abs/x\n")
        with mock.patch.dict(os.environ, {"HOME": home, "USERPROFILE": home, "ECX_PROTECTED": ""}):
            self.assertEqual(cli.protected_paths(), [os.path.expanduser("~/secret"), "/abs/x"])

    def test_protected_from_env(self):
        home = tempfile.mkdtemp()
        with mock.patch.dict(os.environ, {"ECX_PROTECTED": "~/a" + os.pathsep + "/b", "HOME": home, "USERPROFILE": home}):
            self.assertEqual(cli.protected_paths(), [os.path.expanduser("~/a"), "/b"])
        home = tempfile.mkdtemp()
        with mock.patch.dict(os.environ, {"ECX_PROTECTED": "", "HOME": home, "USERPROFILE": home}):
            self.assertEqual(cli.protected_paths(), [])

    def test_protected_paths_with_a_drive_letter(self):
        a, b = os.path.join(tempfile.mkdtemp(), "a"), os.path.join(tempfile.mkdtemp(), "b")   # C:\... on Windows
        home = tempfile.mkdtemp()
        with mock.patch.dict(os.environ, {"ECX_PROTECTED": a + os.pathsep + b, "HOME": home, "USERPROFILE": home}):
            self.assertEqual(cli.protected_paths(), [a, b])


class CtrlC(unittest.TestCase):
    def test_ctrl_c_stops_duo_where_asyncio_has_no_signal_handlers(self):
        class NoSignalLoop(asyncio.SelectorEventLoop):   # like asyncio's loops on Windows
            def add_signal_handler(self, *args):
                raise NotImplementedError

        def run(coro):
            loop = NoSignalLoop()
            try:
                return loop.run_until_complete(coro)
            finally:
                loop.close()

        asked = []

        class Orchestrator:
            def __init__(self, *args, **kwargs):
                pass

            def control(self, what):
                asked.append(what)

            async def run(self, goal):
                signal.getsignal(signal.SIGINT)(signal.SIGINT, None)   # Ctrl-C
                for _ in range(100):
                    if asked:
                        return "stopped"
                    await asyncio.sleep(0.01)
                return "still running"

        class Agent:
            def __init__(self, *args):
                pass

        d, home, cwd, before = repo(), tempfile.mkdtemp(), os.getcwd(), signal.getsignal(signal.SIGINT)
        os.chdir(d)
        try:
            with mock.patch.object(cli.asyncio, "run", run), mock.patch.object(cli, "Orchestrator", Orchestrator), \
                    mock.patch.object(cli, "ClaudeAgent", Agent), mock.patch.object(cli, "CodexAgent", Agent), \
                    mock.patch.object(cli, "start_server", return_value=("http://127.0.0.1:9", lambda: None)), \
                    mock.patch.object(cli, "preflight", return_value=[]), \
                    mock.patch.dict(os.environ, {"HOME": home, "USERPROFILE": home, "ECX_PROTECTED": "", "ECX_VAULT": ""}), \
                    contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(cli.main(["fix the login test", "--no-open"]), 0)
            self.assertEqual(asked, ["stop"])
            self.assertIs(signal.getsignal(signal.SIGINT), before)   # put back when the run ends
        finally:
            os.chdir(cwd)
            signal.signal(signal.SIGINT, before)

    def test_ctrl_c_uses_the_loop_where_it_can(self):
        calls = []

        class Loop:
            def add_signal_handler(self, sig, fn):
                calls.append(("add", sig, fn))

            def remove_signal_handler(self, sig):
                calls.append(("remove", sig))

        def stop():
            pass

        cli.stop_on_ctrl_c(Loop(), stop)()
        self.assertEqual(calls, [("add", signal.SIGINT, stop), ("remove", signal.SIGINT)])


if __name__ == "__main__":
    unittest.main()
