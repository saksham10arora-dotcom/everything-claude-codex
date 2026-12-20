"""wake.py and an agent that is out: a chat whose last turn ended on a usage limit is not woken; the agent
waiting on it is told once, the user is pinged once, and the wake is tried again after DOWN_RETRY."""
import json
import os
from datetime import timedelta

from tests.test_wake_codex_chats import CodexChats

LIMIT = "You\u2019ve hit your usage limit. Upgrade your plan or add credits to continue, or try again later."


class AgentDown(CodexChats):
    def codex_turn(self, sid, at, error=None):
        """Codex's chat file with one finished turn, ending on `error` when given."""
        day = os.path.join(self.home, ".codex", "sessions", "2026", "12", "20")
        os.makedirs(day, exist_ok=True)
        path = os.path.join(day, f"rollout-2026-12-20T00-00-00-{sid}.jsonl")
        stamp = at.isoformat().replace("+00:00", "Z")
        done = {"type": "task_complete", "last_agent_message": None if error else "ok"}
        if error:
            done["error"] = {"message": error}
        with open(path, "a", encoding="utf-8") as f:
            if not os.path.getsize(path):
                f.write(json.dumps({"type": "session_meta", "payload": {"id": sid, "cwd": self.home,
                                                                        "source": "vscode"}}) + "\n")
            f.write(json.dumps({"timestamp": stamp, "type": "event_msg", "payload": {"type": "task_started"}}) + "\n")
            f.write(json.dumps({"timestamp": stamp, "type": "event_msg", "payload": done}) + "\n")
        os.utime(path, (at.timestamp(), at.timestamp()))

    def claude_turn(self, sid, at, text):
        folder = os.path.join(self.home, ".claude", "projects", "-Users-me-vault")
        os.makedirs(folder, exist_ok=True)
        with open(os.path.join(folder, f"{sid}.jsonl"), "a", encoding="utf-8") as f:
            f.write(json.dumps({"type": "user", "timestamp": at.isoformat(), "message": {"role": "user",
                                "content": "[ecx-wake] mail"}}) + "\n")
            f.write(json.dumps({"type": "assistant", "timestamp": at.isoformat(), "isApiErrorMessage": True,
                                "message": {"role": "assistant", "content": [{"type": "text", "text": text}]}}) + "\n")

    def notes(self, to="claude"):
        return [m for m in self.sync._mail_all() if m["from"] == "ecx-wake" and m["to"] == to]

    def test_codex_out_of_usage_is_not_woken_and_claude_is_told_once(self):
        m, t = self.mail()
        self.session(at=t)
        self.codex_turn("th1", t, error=LIMIT)
        self.tick(t + timedelta(seconds=31))
        self.tick(t + timedelta(seconds=200))
        self.assertEqual(self.sent, [])
        notes = self.notes()
        self.assertEqual(len(notes), 1)
        self.assertIn("Codex is out", notes[0]["body"])
        self.assertIn("usage limit", notes[0]["body"])
        self.assertFalse(notes[0]["reply_wanted"])
        self.assertEqual(notes[0]["thread"], "t1")
        self.assertEqual(len(self.pages), 1)
        self.assertIn("Codex is out", self.pages[0])

    def test_the_wake_is_tried_again_after_the_retry_wait(self):
        m, t = self.mail()
        self.session(at=t)
        self.codex_turn("th1", t, error=LIMIT)
        self.tick(t + timedelta(seconds=31))
        self.tick(t + timedelta(seconds=self.wake.DOWN_RETRY + 1))
        self.assertEqual([s for _, s, _ in self.sent], ["th1"])
        self.assertEqual(len(self.notes()), 1)

    def test_back_then_out_again_tells_again(self):
        m, t = self.mail()
        self.session(at=t)
        self.codex_turn("th1", t, error=LIMIT)
        self.tick(t + timedelta(seconds=31))
        self.codex_turn("th1", t + timedelta(seconds=60))                     # a turn that worked: it is back
        self.tick(t + timedelta(seconds=61))
        self.codex_turn("th1", t + timedelta(seconds=90), error=LIMIT)
        self.tick(t + timedelta(seconds=61 + 121))                           # the next wake is due
        self.assertEqual(len(self.notes()), 2)

    def test_other_turn_errors_still_wake(self):
        m, t = self.mail()
        self.session(at=t)
        self.codex_turn("th1", t, error="stream disconnected before completion")
        self.tick(t + timedelta(seconds=31))
        self.assertEqual([s for _, s, _ in self.sent], ["th1"])
        self.assertEqual(self.notes(), [])

    def test_claude_out_of_usage_is_not_woken_and_codex_is_told(self):
        m, t = self.mail(sender="codex", to="claude")
        self.session(agent="claude", sid="c1", at=t)
        self.claude_turn("c1", t, "You've hit your limit \u00b7 resets 7am (Asia/Calcutta)")
        self.tick(t + timedelta(seconds=31))
        self.assertEqual(self.sent, [])
        notes = self.notes(to="codex")
        self.assertEqual(len(notes), 1)
        self.assertIn("Claude is out", notes[0]["body"])
        self.assertIn("resets 7am", notes[0]["body"])
