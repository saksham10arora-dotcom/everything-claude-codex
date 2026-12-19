"""wake.py: the session registry and the two senders that wake an idle Claude or Codex chat."""
import importlib.util
import json
import os
import socket
import stat
import subprocess
import sys
import tempfile
import threading
import unittest
from datetime import datetime, timedelta, timezone
from unittest import mock

from tests.fake_tools import SKIP_WINDOWS, FakeTools

AGENT_SYNC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "agent-sync")
T0 = datetime(2026, 12, 19, 10, 0, tzinfo=timezone.utc)


def load_wake(name="wake_under_test"):
    spec = importlib.util.spec_from_file_location(name, os.path.join(AGENT_SYNC, "wake.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class WakeCase(unittest.TestCase):
    def setUp(self):
        self.home = tempfile.mkdtemp()
        self.state = os.path.join(self.home, ".agent-sync")
        env = {"HOME": self.home, "USERPROFILE": self.home, "AGENT_SYNC_DIR": self.state}
        patcher = mock.patch.dict(os.environ, env)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.wake = load_wake()


class Registry(WakeCase):
    def test_record_claude_saves_socket_token_mode_600(self):
        self.wake.record("claude", {"session_id": "s1", "prompt": "hi", "permission_mode": "default", "cwd": "/v"},
                         {"CLAUDE_CODE_MESSAGING_SOCKET": "/tmp/x.sock", "CLAUDE_CODE_MESSAGING_TOKEN": "t"}, now=T0)
        path = os.path.join(self.state, "sessions", "claude-s1.json")
        with open(path, encoding="utf-8") as f:
            rec = json.load(f)
        self.assertEqual(rec["socket"], "/tmp/x.sock")
        self.assertEqual(rec["token"], "t")
        self.assertEqual(rec["permission_mode"], "default")
        self.assertEqual(rec["last_human"], T0.isoformat())
        if os.name != "nt":
            self.assertEqual(stat.S_IMODE(os.stat(path).st_mode), 0o600)

    def test_wake_prompt_does_not_count_as_human(self):
        self.wake.record("codex", {"session_id": "th1", "prompt": "hi"}, {}, now=T0)
        later = T0 + timedelta(seconds=60)
        self.wake.record("codex", {"session_id": "th1", "prompt": "[ecx-wake] mail for you"}, {}, now=later)
        rec = self.wake.sessions("codex")[0]
        self.assertEqual(rec["last_human"], T0.isoformat())
        self.assertEqual(rec["seen"], later.isoformat())

    def test_sessions_most_recent_human_first(self):
        self.wake.record("codex", {"session_id": "old", "prompt": "a"}, {}, now=T0)
        self.wake.record("codex", {"session_id": "new", "prompt": "b"}, {}, now=T0 + timedelta(minutes=5))
        self.assertEqual([s["session_id"] for s in self.wake.sessions("codex")], ["new", "old"])

    def test_inject_hook_registers_session(self):
        script = os.path.join(AGENT_SYNC, "sync.py")
        r = subprocess.run([sys.executable, script, "inject", "--me", "codex"],
                           input=json.dumps({"session_id": "th1", "prompt": "hi"}),
                           capture_output=True, text=True, env=dict(os.environ))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue(os.path.exists(os.path.join(self.state, "sessions", "codex-th1.json")))
        r = subprocess.run([sys.executable, script, "inject", "--me", "codex"],
                           input="not json", capture_output=True, text=True, env=dict(os.environ))
        self.assertEqual(r.returncode, 0, r.stderr)


@unittest.skipUnless(hasattr(socket, "AF_UNIX") and os.name != "nt", "the Claude inbox is a Unix socket")
class ClaudeSender(WakeCase):
    def serve_once(self):
        path = os.path.join(tempfile.mkdtemp(dir="/tmp"), "s.sock")   # AF_UNIX paths must stay short
        server = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        server.bind(path)
        server.listen(1)
        got = []

        def run():
            conn, _ = server.accept()
            data = b""
            while True:
                chunk = conn.recv(4096)
                if not chunk:
                    break
                data += chunk
            got.append(data.decode())
            conn.close()
            server.close()
        t = threading.Thread(target=run, daemon=True)
        t.start()
        return path, got, t

    def test_send_claude_wire_format(self):
        path, got, t = self.serve_once()
        self.assertTrue(self.wake.send_claude(path, "tok", "hello"))
        t.join(5)
        lines = [json.loads(x) for x in got[0].splitlines() if x.strip()]
        self.assertEqual(lines[0], {"type": "auth", "token": "tok"})
        msg = lines[1]
        self.assertEqual((msg["type"], msg["priority"], msg["from"], msg["msgV"]), ("user", "next", "ecx-wake", 1))
        self.assertTrue(msg["message"]["content"].startswith('<cross-session-message from="ecx-wake">'))
        self.assertIn("hello", msg["message"]["content"])

    def test_send_claude_no_token_sends_one_line(self):
        path, got, t = self.serve_once()
        self.assertTrue(self.wake.send_claude(path, "", "hello"))
        t.join(5)
        self.assertEqual(len([x for x in got[0].splitlines() if x.strip()]), 1)

    def test_send_claude_dead_socket_is_false(self):
        self.assertFalse(self.wake.send_claude(os.path.join(self.home, "gone.sock"), "t", "hello"))


@SKIP_WINDOWS
class CodexSender(WakeCase):
    def setUp(self):
        super().setUp()
        self.fakes = FakeTools(self.home, tools=("codex",))
        self.bin, self.fake_state = self.fakes.bin, self.fakes.state

    def calls(self):
        with open(os.path.join(self.fake_state, "calls.log"), encoding="utf-8") as f:
            return [json.loads(line) for line in f if line.strip()]

    def test_send_codex_calls_queue_with_resume(self):
        codex = os.path.join(self.bin, "codex")
        with mock.patch.dict(os.environ, {"FAKE_STATE": self.fake_state}):
            self.assertTrue(self.wake.send_codex("th1", "hi", codex=codex))
        self.assertEqual(self.calls()[-1], ["codex", "queue", "--thread", "th1", "--message", "hi", "--resume"])

    def test_send_codex_failure_is_false(self):
        codex = os.path.join(self.bin, "codex")
        with mock.patch.dict(os.environ, {"FAKE_STATE": self.fake_state, "FAKE_CODEX_FAILS": "1"}):
            self.assertFalse(self.wake.send_codex("th1", "hi", codex=codex))


class DefaultSend(WakeCase):
    def test_codex_daemon_check_is_a_no_op_off_macos(self):
        with mock.patch.object(self.wake.sys, "platform", "linux"):
            self.assertIsNone(self.wake._ensure_codex_daemon("codex"))


if __name__ == "__main__":
    unittest.main()
