"""wake.py and Codex's own chat files: no second wake while a turn is running, and open chats found without a typed prompt."""
import json
import os
from datetime import timedelta

from tests.test_wake_tick import Tick


class CodexChats(Tick):
    def setUp(self):
        super().setUp()
        saved = os.environ.pop("CODEX_HOME", None)
        if saved is not None:
            self.addCleanup(os.environ.__setitem__, "CODEX_HOME", saved)

    def rollout(self, sid, at, events=("task_started", "task_complete"), cwd=None, source="vscode", age=0):
        """A Codex chat file as Codex writes it: session_meta first, then turn events. Its mtime is `at - age`."""
        day = os.path.join(self.home, ".codex", "sessions", "2026", "12", "19")
        os.makedirs(day, exist_ok=True)
        path = os.path.join(day, f"rollout-2026-12-19T10-00-00-{sid}.jsonl")
        meta = {"id": sid, "session_id": sid, "cwd": cwd or self.home, "source": source, "thread_source": "user",
                "base_instructions": "x" * 5000}
        with open(path, "w", encoding="utf-8") as f:
            f.write(json.dumps({"type": "session_meta", "payload": meta}) + "\n")
            for e in events:
                f.write(json.dumps({"type": "event_msg", "payload": {"type": e}}) + "\n")
                f.write(json.dumps({"type": "response_item", "payload": {"type": "message", "text": "y" * 300}}) + "\n")
        stamp = (at - timedelta(seconds=age)).timestamp()
        os.utime(path, (stamp, stamp))
        return path

    def wired_vault(self):
        vault = os.path.join(self.home, "vault")
        os.makedirs(os.path.join(vault, ".codex"))
        with open(os.path.join(vault, ".codex", "hooks.json"), "w", encoding="utf-8") as f:
            json.dump({"hooks": {"UserPromptSubmit": [{"hooks": [{"type": "command",
                       "command": "python3 /ecx/agent-sync/sync.py inject --me codex"}]}]}}, f)
        return vault

    # 1. a busy chat gets one queued wake, not one per ladder step

    def test_busy_chat_is_not_woken_twice(self):
        m, t = self.mail()
        self.session(at=t)
        self.tick(t + timedelta(seconds=31))
        self.rollout("th1", t + timedelta(seconds=150), events=("task_complete", "task_started"))
        self.tick(t + timedelta(seconds=31 + 121))
        self.assertEqual([s for _, s, _ in self.sent], ["th1"])
        self.assertEqual(self.pages, [])

    def test_idle_chat_is_woken_again(self):
        m, t = self.mail()
        self.session(at=t)
        self.tick(t + timedelta(seconds=31))
        self.rollout("th1", t + timedelta(seconds=150), events=("task_started", "task_complete"))
        self.tick(t + timedelta(seconds=31 + 121))
        self.assertEqual([s for _, s, _ in self.sent], ["th1", "th1"])

    def test_a_turn_silent_for_ten_minutes_counts_as_stopped(self):
        m, t = self.mail()
        self.session(at=t)
        self.tick(t + timedelta(seconds=31))
        self.rollout("th1", t + timedelta(seconds=152), events=("task_started",), age=700)
        self.tick(t + timedelta(seconds=31 + 121))
        self.assertEqual([s for _, s, _ in self.sent], ["th1", "th1"])

    def test_new_mail_still_reaches_a_busy_chat_once(self):
        m1, t = self.mail("first")
        self.session(at=t)
        self.tick(t + timedelta(seconds=31))
        m2, _ = self.mail("second")
        self.rollout("th1", t + timedelta(seconds=150), events=("task_started",))
        self.tick(t + timedelta(seconds=31 + 121))
        self.assertEqual(len(self.sent), 2)
        body = self.sent[1][2]
        self.assertIn(f"#{m2['id']}", body)
        self.assertNotIn(f"#{m1['id']}", body)

    # 2. an open Codex chat the user has not typed in since install

    def test_untyped_chat_in_a_wired_vault_is_woken(self):
        m, t = self.mail()
        self.rollout("desk1", t, cwd=self.wired_vault())
        self.tick(t + timedelta(seconds=31))
        self.assertEqual([s for _, s, _ in self.sent], ["desk1"])
        self.assertEqual(self.pages, [])

    def test_exec_runs_unwired_folders_and_old_chats_are_not_woken(self):
        m, t = self.mail()
        vault = self.wired_vault()
        self.rollout("exec1", t, cwd=vault, source="exec")
        self.rollout("other1", t, cwd=os.path.join(self.home, "elsewhere"))
        self.rollout("old1", t, cwd=vault, age=4 * 86400)
        self.tick(t + timedelta(seconds=31))
        self.assertEqual((self.sent, len(self.pages)), ([], 1))

    def test_global_codex_hook_wires_every_folder(self):
        m, t = self.mail()
        os.makedirs(os.path.join(self.home, ".codex"), exist_ok=True)
        with open(os.path.join(self.home, ".codex", "hooks.json"), "w", encoding="utf-8") as f:
            f.write('{"hooks": {"UserPromptSubmit": [{"hooks": [{"command": "sync.py inject --me codex"}]}]}}')
        self.rollout("any1", t, cwd=os.path.join(self.home, "elsewhere"))
        self.tick(t + timedelta(seconds=31))
        self.assertEqual([s for _, s, _ in self.sent], ["any1"])

    def test_a_typed_chat_is_preferred_over_a_found_one(self):
        m, t = self.mail()
        self.rollout("desk1", t, cwd=self.wired_vault())
        self.session(sid="typed", at=t)
        self.tick(t + timedelta(seconds=31))
        self.assertEqual([s for _, s, _ in self.sent], ["typed"])

    def test_newest_found_chat_first(self):
        m, t = self.mail()
        vault = self.wired_vault()
        self.rollout("older", t, cwd=vault, age=3600)
        self.rollout("newer", t, cwd=vault, age=60)
        self.send_ok["newer"] = False
        self.tick(t + timedelta(seconds=31))
        self.assertEqual([s for _, s, _ in self.sent], ["newer", "older"])
