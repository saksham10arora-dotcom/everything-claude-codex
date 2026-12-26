"""Nothing said or mailed between agents may be lost or shown twice: half-written lines, crashes, a moved chat file,
damaged lines, long messages and twenty agents writing at once."""
import importlib.util
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from contextlib import redirect_stdout
from datetime import datetime, timedelta, timezone
from unittest import mock

from tests.sync_env import sync_env

SYNC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "agent-sync", "sync.py")


def ts(minutes_ago=0):
    return (datetime.now(timezone.utc) - timedelta(minutes=minutes_ago)).isoformat()


def turn(text, minutes_ago=1):
    return json.dumps({"type": "user", "timestamp": ts(minutes_ago), "cwd": "/tmp/proj",
                       "message": {"role": "user", "content": text}}, ensure_ascii=False).encode("utf-8") + b"\n"


class NoLoss(unittest.TestCase):
    def setUp(self):
        self.home = tempfile.mkdtemp()
        self.env = sync_env(self.home)
        self.env["AGENT_SYNC_SEND_LIMIT"] = "0"
        self.state = self.env["AGENT_SYNC_DIR"]
        self.mailbox = os.path.join(self.state, "mail.jsonl")
        self.claude = os.path.join(self.home, ".claude", "projects", "-tmp-proj", "s1.jsonl")
        os.makedirs(os.path.dirname(self.claude))
        os.makedirs(self.state)

    def cli(self, *args, stdin="", env=None):
        return subprocess.run([sys.executable, SYNC, *args], input=stdin, capture_output=True, text=True,
                              encoding="utf-8", env={**self.env, **(env or {})}, timeout=120)

    def inject(self, me="codex", session="s"):
        r = self.cli("inject", "--me", me, stdin=json.dumps({"session_id": session}))
        self.assertEqual(r.returncode, 0, r.stderr)
        return json.loads(r.stdout)["hookSpecificOutput"]["additionalContext"] if r.stdout.strip() else ""

    def append(self, data):
        with open(self.claude, "ab") as f:
            f.write(data)

    def rows(self):
        with open(self.mailbox, encoding="utf-8") as f:
            return [json.loads(line) for line in f if line.strip()]

    # the other agent's chat

    def test_a_line_still_being_written_is_shown_once_it_is_whole(self):
        line = turn("the plan is नमस्ते")
        self.append(turn("first") + line[:40])
        self.assertIn("first", self.inject())
        self.append(line[40:])
        self.assertIn("the plan is नमस्ते", self.inject())
        self.assertEqual(self.inject(), "")

    def test_a_line_finished_after_another_chat_moved_on_is_still_shown(self):
        line = turn("slow chat", minutes_ago=5)
        self.append(turn("start", minutes_ago=6) + line[:30])
        with open(os.path.join(os.path.dirname(self.claude), "s2.jsonl"), "wb") as f:
            f.write(turn("other chat", minutes_ago=1))
        self.assertIn("other chat", self.inject())
        self.append(line[30:])
        self.assertIn("slow chat", self.inject())

    def test_a_clock_set_back_does_not_hide_new_messages(self):
        self.append(turn("before", minutes_ago=-60))   # said while the clock was an hour ahead
        self.assertIn("before", self.inject())
        self.append(turn("after the clock was fixed", minutes_ago=0))
        self.assertIn("after the clock was fixed", self.inject())
        self.assertEqual(self.inject(), "")

    def test_a_big_old_chat_that_is_opened_again_is_read_from_its_end(self):
        self.append(turn("hello"))
        self.inject()
        old = os.path.join(os.path.dirname(self.claude), "old.jsonl")
        spec = importlib.util.spec_from_file_location("sync_big", SYNC)
        with mock.patch.dict(os.environ, self.env):
            sync = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(sync)
        with open(old, "wb") as f:
            f.write(turn("too far back") + (b'{"type":"x","pad":"' + b"a" * 1000 + b'"}\n') * 4000 + turn("latest"))
        with mock.patch.object(sync, "read_new", side_effect=sync.read_new) as read_new:
            ctx = sync.inject("codex", "s")
        starts = {c.args[0]: c.args[1] for c in read_new.call_args_list}
        self.assertGreater(starts[old], 0)
        self.assertIn("latest", ctx)

    # mail

    def test_mail_after_a_crash_half_way_through_a_line_is_not_lost(self):
        self.cli("send", "--from", "codex", "--to", "claude", "one")
        with open(self.mailbox, "ab") as f:
            f.write(b'{"id": 2, "ts": "2026-12-25T10:00:00+00:00", "from": "codex", "bo')   # killed here
        r = self.cli("send", "--from", "codex", "--to", "claude", "after the crash")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("after the crash", self.inject("claude"))

    def test_agent_names_work_in_any_case(self):
        self.cli("send", "--from", "Codex", "--to", "Claude", "hello there")
        self.assertIn("hello there", self.inject("claude"))
        self.assertIn("hello there", self.cli("pending", "--me", "Claude").stdout)

    def test_a_missing_value_prints_the_usage(self):
        r = self.cli("send", "hello", "--from", "codex", "--to")
        self.assertEqual((r.returncode, r.stderr), (2, ""))
        self.assertIn("usage", r.stdout)

    def test_mail_is_reported_sent_when_only_the_chat_file_is_gone(self):
        # The vault was renamed: the readable log can't be written, but the message itself is saved. An error here
        # makes the agent send it again.
        with open(os.path.join(self.state, "config.json"), "w") as f:
            json.dump({"chat_md": os.path.join(self.home, "old-vault", "AGENT_CHAT.md")}, f)
        r = self.cli("send", "--from", "codex", "--to", "claude", "hello")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("sent #1", r.stdout)
        self.assertNotIn("Traceback", r.stderr)
        self.assertEqual(len(self.rows()), 1)

    def test_mail_sent_after_the_mailbox_was_cleared_is_shown(self):
        for i in range(3):
            self.cli("send", "--from", "codex", "--to", "claude", "--no-reply", f"old {i}")
        self.assertIn("old 2", self.inject("claude"))
        os.remove(self.mailbox)
        self.cli("send", "--from", "codex", "--to", "claude", "--no-reply", "fresh")
        self.assertIn("fresh", self.inject("claude"))

    def test_a_damaged_line_never_stops_the_rest(self):
        good = {"id": 1, "ts": ts(), "from": "codex", "to": "claude", "thread": "t1", "reply_wanted": True, "body": "x"}
        with open(self.mailbox, "w", encoding="utf-8") as f:
            for change in ({"ts": "2026-12-25T10:00:00"}, {"body": None}, {"body": 5}, {"thread": ["a"]},
                           {"thread": {}}, {"from": []}, {"to": None}, {"id": True}):
                f.write(json.dumps({**good, **change}) + "\n")
            f.write("null\n[]\n5\n\x00\x00\n")
        r = self.cli("send", "--from", "codex", "--to", "claude", "still works")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("still works", self.inject("claude"))
        self.assertIn("still works", self.cli("pending", "--me", "claude").stdout)

    def test_half_an_emoji_in_a_message_does_not_block_the_inbox(self):
        with open(self.mailbox, "w", encoding="utf-8") as f:
            f.write(json.dumps({"id": 1, "ts": ts(), "from": "codex", "to": "claude", "thread": "t1",
                                "reply_wanted": True, "body": "cut \ud83d here"}) + "\n")
        r = self.cli("inbox", "--me", "claude")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("here", r.stdout)

    def test_long_mail_says_where_the_rest_is(self):
        body = "नोट " * 2000 + "THE END"
        self.cli("send", "--from", "codex", "--to", "claude", "-", stdin=body)
        self.assertEqual(self.rows()[0]["body"], body)
        shown = self.inject("claude")
        self.assertNotIn("THE END", shown)
        self.assertIn(f"{len(body) - 4000} more characters", shown)
        self.assertIn("mail.jsonl", shown)

    def test_a_pile_of_mail_is_shown_in_parts_and_none_is_skipped(self):
        # Claude Code keeps only a 2,000 character preview of hook output over 10,000 characters, so mail past that
        # was marked read without being seen.
        for i in range(12):
            self.cli("send", "--from", "codex", "--to", "claude", "--no-reply", f"message-{i:02} " + "x" * 2500)
        seen = []
        for _ in range(12):
            ctx = self.inject("claude")
            if "message-" not in ctx:
                break
            self.assertLessEqual(len(ctx), 10_000)
            seen += [i for i in range(12) if f"message-{i:02}" in ctx]
        self.assertEqual(seen, list(range(12)))

    def test_twenty_agents_writing_at_once_lose_and_repeat_nothing(self):
        chat = os.path.join(self.home, "chat.md")
        with open(os.path.join(self.state, "config.json"), "w") as f:
            json.dump({"chat_md": chat}, f)

        def one(i):
            body = f"<{i}> " + "सन्देश " * 3000 + f"</{i}>"
            return self.cli("send", "--from", "codex", "--to", "claude", "-", stdin=body)
        with ThreadPoolExecutor(20) as pool:
            results = list(pool.map(one, range(20)))
        self.assertEqual({r.returncode for r in results}, {0})
        rows = self.rows()
        self.assertEqual(sorted(m["id"] for m in rows), list(range(1, 21)))
        self.assertEqual({m["body"].split(">")[0] for m in rows}, {f"<{i}" for i in range(20)})
        with open(chat, encoding="utf-8") as f:
            blocks = [b for b in f.read().split("\n### ") if b.strip()]
        self.assertEqual(len(blocks), 20)
        for b in blocks:   # no message is mixed into another one
            tag = b.split("> <", 1)[1].split(">", 1)[0]
            self.assertTrue(b.rstrip().endswith(f"</{tag}>"), b[-40:])

    def test_twenty_hooks_of_one_chat_at_once_never_fail(self):
        self.append(b"".join(turn(f"turn {i}") for i in range(5)))
        self.cli("send", "--from", "claude", "--to", "codex", "hello")
        with ThreadPoolExecutor(20) as pool:
            for ctx in pool.map(lambda _: self.inject("codex", "same"), range(20)):
                self.assertTrue(ctx == "" or ctx.startswith("[agent-sync"), ctx[:80])
        leftovers = [n for n in os.listdir(self.state) if n.endswith(".tmp")]
        self.assertEqual(leftovers, [])

    def test_a_state_file_in_use_is_tried_again(self):
        # Windows refuses to replace a file that another chat has open.
        with mock.patch.dict(os.environ, self.env):
            spec = importlib.util.spec_from_file_location("sync_busy", SYNC)
            sync = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(sync)
        path, real, busy = os.path.join(sync.STATE_DIR, "codex-x.json"), os.replace, [3]

        def replace(a, b):
            if busy[0]:
                busy[0] -= 1
                raise PermissionError(13, "in use")
            real(a, b)
        with mock.patch.object(sync.os, "replace", replace), mock.patch.object(sync.time, "sleep"):
            sync.save_state(path, {"offset": 1})
            self.assertEqual(sync.load_state(path), {"offset": 1})
            busy[0] = 99
            self.assertRaises(PermissionError, sync.save_state, path, {"offset": 2})
        self.assertEqual(sync.load_state(path), {"offset": 1})
        self.assertEqual([n for n in os.listdir(sync.STATE_DIR) if n.endswith(".tmp")], [])

    def test_the_read_marker_never_moves_back(self):
        with mock.patch.dict(os.environ, self.env):
            spec = importlib.util.spec_from_file_location("sync_marker", SYNC)
            sync = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(sync)
        with redirect_stdout(io.StringIO()):
            for i in range(3):
                sync.send("codex", "claude", f"m{i}")
        msgs = sync.unread("claude", mark=False)
        real = sync.load_state

        def slow(path):   # another chat marks all three read right after this one looked at the marker
            state = real(path)
            if path.endswith("mail-read-claude.json") and not slow.done:
                slow.done = True
                other.submit(sync.mark_read, "claude", msgs)
                import time
                time.sleep(0.3)
            return state
        slow.done = False
        with ThreadPoolExecutor(1) as other, mock.patch.object(sync, "load_state", slow):
            sync.mark_read("claude", msgs[:1])
        self.assertEqual(sync.unread("claude", mark=False), [])


if __name__ == "__main__":
    unittest.main()
