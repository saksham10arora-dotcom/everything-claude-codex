"""Mail that arrives while unread mail is being shown stays unread: the read marker only covers what was shown."""
import importlib.util
import io
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest import mock

AGENT_SYNC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "agent-sync")


def load(name, module_name):
    spec = importlib.util.spec_from_file_location(module_name, os.path.join(AGENT_SYNC, name))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class ReadMarker(unittest.TestCase):
    def setUp(self):
        self.home = tempfile.mkdtemp()
        env = {"HOME": self.home, "USERPROFILE": self.home, "AGENT_SYNC_DIR": os.path.join(self.home, ".agent-sync")}
        patcher = mock.patch.dict(os.environ, env)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.sync = load("sync.py", "sync_read_marker")   # reads AGENT_SYNC_DIR when it's loaded
        with redirect_stdout(io.StringIO()):
            self.sync.send("codex", "claude", "first")

    def arrives_while_shown(self, mod):
        """A fmt_mail that also sends a message, as if it landed while the first one was being shown."""
        real = mod.fmt_mail

        def fmt_mail(me, msgs):
            with redirect_stdout(io.StringIO()):
                mod.send("codex", "claude", "arrived meanwhile")
            return real(me, msgs)
        return mock.patch.object(mod, "fmt_mail", fmt_mail)

    def still_unread(self):
        return [m["body"] for m in self.sync.unread("claude", mark=False)]

    def test_inbox(self):
        out = io.StringIO()
        with self.arrives_while_shown(self.sync), redirect_stdout(out):
            self.sync.mail_cli(["inbox", "--me", "claude"])
        self.assertIn("first", out.getvalue())
        self.assertEqual(self.still_unread(), ["arrived meanwhile"])

    def test_inject_hook(self):
        with self.arrives_while_shown(self.sync):
            ctx = self.sync.inject("claude", "session-1")
        self.assertIn("first", ctx)
        self.assertEqual(self.still_unread(), ["arrived meanwhile"])

    def test_bridge(self):
        with mock.patch.dict(sys.modules):   # ecx_bridge does `import sync`: give it a fresh one for this home
            sys.modules.pop("sync", None)
            sys.path.insert(0, AGENT_SYNC)
            try:
                bridge = load("ecx_bridge.py", "ecx_bridge_read_marker")
            finally:
                sys.path.remove(AGENT_SYNC)
        with self.arrives_while_shown(bridge.sync):
            ctx = bridge.build("claude")
        self.assertIn("first", ctx)
        self.assertEqual(self.still_unread(), ["arrived meanwhile"])

    def test_peek_marks_nothing(self):
        with redirect_stdout(io.StringIO()):
            self.sync.mail_cli(["inbox", "--me", "claude", "--peek"])
        self.assertEqual(self.still_unread(), ["first"])


if __name__ == "__main__":
    unittest.main()
