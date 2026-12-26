"""Hooks run on every message: whatever they are handed, they exit 0, say nothing on stderr and stay in their folder."""
import json
import os
import subprocess
import sys
import tempfile
import unittest

from tests.git_bash import BASH

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PY = sys.executable
HOOKS = {
    "guard": [PY, "hooks/guard_dangerous.py"],
    "mcp_health pre": [PY, "hooks/mcp_health.py", "pre"],
    "mcp_health fail": [PY, "hooks/mcp_health.py", "fail"],
    "mcp_health ok": [PY, "hooks/mcp_health.py", "ok"],
    "usage_tracker": [PY, "hooks/usage_tracker.py"],
    "notify_done": [PY, "hooks/notify_done.py"],
    "tests_before_done": [PY, "hooks/tests_before_done.py"],
    "session_context": [BASH, "hooks/session_context.sh"],
    "sync claude": [PY, "agent-sync/sync.py", "inject", "--me", "claude"],
    "sync codex": [PY, "agent-sync/sync.py", "inject", "--me", "codex"],
    "bridge": [PY, "agent-sync/ecx_bridge.py", "--me", "cursor", "--format", "cursor"],
    "update_hot": [PY, "memory/update_hot.py"],
    "remember_on_stop": [BASH, "phone-vault/remember_on_stop.sh"],
    "statusline": [BASH, "statusline/statusline.sh"],
}
KEYS = ("session_id", "transcript_path", "cwd", "tool_name", "tool_input", "prompt", "compact_summary", "error")
INPUTS = [b"", b"{not json", b"null", b"[]", b"5", b"{}", b'{"session_id": "\xff\xfe"}', b"[" * 50000,
          json.dumps(dict.fromkeys(KEYS)).encode(), json.dumps({k: [1] for k in KEYS}).encode(),
          json.dumps({k: 7 for k in KEYS}).encode(), json.dumps({k: "mcp__a__b" for k in KEYS}).encode()]


class OddInput(unittest.TestCase):
    def setUp(self):
        self.home = tempfile.mkdtemp()
        self.env = {k: v for k, v in os.environ.items() if not k.startswith(("ECX_", "AGENT_SYNC_", "CLAUDE", "CODEX"))}
        self.env.update(HOME=self.home, USERPROFILE=self.home, ECX_PYTHON=PY)

    def run_hook(self, name, data, **env):
        cmd = HOOKS[name]
        return subprocess.run([cmd[0], os.path.join(ROOT, cmd[1]), *cmd[2:]], input=data, capture_output=True,
                              env={**self.env, **env}, cwd=self.home, timeout=60)

    def test_every_hook_takes_any_input(self):
        for name in HOOKS:
            for data in INPUTS:
                r = self.run_hook(name, data)
                self.assertEqual((r.returncode, r.stderr), (0, b""), (name, data[:60]))

    def test_a_wrong_number_in_a_setting_never_fails_the_hook(self):
        for name, setting in (("sync claude", "AGENT_SYNC_SEND_LIMIT"), ("tests_before_done", "ECX_TEST_MAX_TRIES"),
                              ("tests_before_done", "ECX_TEST_TIMEOUT")):
            r = self.run_hook(name, b"{}", **{setting: "a lot"})
            self.assertEqual((r.returncode, r.stderr), (0, b""), setting)

    def test_a_session_id_never_leads_out_of_the_folder(self):
        transcript = os.path.join(self.home, "t.jsonl")
        with open(transcript, "w") as f:
            f.write(json.dumps({"type": "assistant", "message": {"id": "a", "model": "m", "usage": {"input_tokens": 1}}}) + "\n")
        data = json.dumps({"session_id": "../../../outside", "transcript_path": transcript}).encode()
        for name in ("usage_tracker", "sync claude"):
            self.run_hook(name, data)
        self.assertEqual([f for f in os.listdir(self.home) if "outside" in f], [])


class McpHealthOtherServers(unittest.TestCase):
    def test_a_server_that_only_shares_a_name_is_not_blocked(self):
        # Many people have an "obsidian" server that needs no app on port 22360. Only a server that has failed is
        # checked for a missing app; vault-graph is ECX's own and always needs Ollama.
        home = tempfile.mkdtemp()
        code = ("import runpy, socket, sys\n"
                "def refuse(*a, **k): raise OSError('nothing is listening')\n"
                "socket.create_connection = refuse\n"
                f"sys.argv = ['mcp_health.py', sys.argv[1]]\nrunpy.run_path({os.path.join(ROOT, 'hooks', 'mcp_health.py')!r}, run_name='__main__')")

        def hook(mode, tool):
            return subprocess.run([PY, "-c", code, mode], input=json.dumps({"tool_name": tool, "error": "timed out"}).encode(),
                                  env={**os.environ, "HOME": home, "USERPROFILE": home}, capture_output=True, timeout=60).stdout
        self.assertEqual(hook("pre", "mcp__obsidian__search"), b"")
        self.assertIn(b"deny", hook("pre", "mcp__vault-graph__search"))
        hook("fail", "mcp__obsidian__search")
        self.assertIn(b"open Obsidian", hook("pre", "mcp__obsidian__search"))


class TestsBeforeDoneNames(unittest.TestCase):
    def test_an_edit_to_a_new_file_with_a_hindi_name_is_noticed(self):
        sys.path.insert(0, os.path.join(ROOT, "hooks"))
        try:
            import tests_before_done
        finally:
            sys.path.pop(0)
        repo = tempfile.mkdtemp()
        for args in (["init", "-q"], ["-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "x"]):
            subprocess.run(["git", "-C", repo, *args], check=True, capture_output=True)
        path = os.path.join(repo, "नया कोड.py")
        with open(path, "w", encoding="utf-8") as f:
            f.write("a = 1\n")
        before = tests_before_done.fingerprint(repo)
        with open(path, "w", encoding="utf-8") as f:
            f.write("a = broken\n")
        self.assertNotEqual(before, tests_before_done.fingerprint(repo))
        self.assertTrue(before[1])


if __name__ == "__main__":
    unittest.main()
