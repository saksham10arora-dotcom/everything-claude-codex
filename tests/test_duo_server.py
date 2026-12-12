import http.client
import json
import os
import tempfile
import time
import unittest
import urllib.error
import urllib.parse
import urllib.request

from duo.events import EventLog
from duo.server import start_server


class FakeOrch:
    def __init__(self):
        self.calls = []

    def say(self, text):
        self.calls.append(("say", text))

    def resolve_card(self, cid, decision, note=""):
        self.calls.append(("card", cid, decision, note))

    def control(self, action):
        self.calls.append(("control", action))


class Server(unittest.TestCase):
    def setUp(self):
        self.rd = tempfile.mkdtemp()
        self.log = EventLog(os.path.join(self.rd, "events.jsonl"))
        self.orch = FakeOrch()
        self.url, self.stop = start_server(self.log, self.orch, self.rd)
        q = urllib.parse.urlparse(self.url)
        self.base = f"{q.scheme}://{q.netloc}"
        self.token = urllib.parse.parse_qs(q.query)["t"][0]

    def tearDown(self):
        self.stop()

    def get(self, path, token=True):
        sep = "&" if "?" in path else "?"
        return urllib.request.urlopen(self.base + path + (f"{sep}t={self.token}" if token else ""), timeout=5)

    def post(self, path, body, token=True):
        req = urllib.request.Request(self.base + path, data=json.dumps(body).encode(), method="POST",
                                     headers={"Content-Type": "application/json", **({"X-Duo-Token": self.token} if token else {})})
        return urllib.request.urlopen(req, timeout=5)

    def test_requires_token(self):
        with self.assertRaises(urllib.error.HTTPError) as e:
            self.get("/", token=False)
        self.assertEqual(e.exception.code, 403)
        with self.assertRaises(urllib.error.HTTPError) as e:
            self.post("/say", {"text": "hi"}, token=False)
        self.assertEqual(e.exception.code, 403)
        self.assertEqual(self.orch.calls, [])

    def test_denied_post_leaves_the_connection_usable(self):
        # The server must read a denied request's body. Left unread, it's taken as the start of the
        # next request on the same connection, and on Windows closing a socket with unread bytes
        # resets it, so the client could get a connection error instead of the 403.
        conn = http.client.HTTPConnection(urllib.parse.urlparse(self.base).netloc, timeout=5)
        try:
            conn.request("POST", "/say", body=json.dumps({"text": "hi"}), headers={"Content-Type": "application/json"})
            r = conn.getresponse()
            r.read()
            self.assertEqual(r.status, 403)
            conn.request("GET", f"/?t={self.token}")
            r = conn.getresponse()
            r.read()
            self.assertEqual(r.status, 200)
        finally:
            conn.close()
        self.assertEqual(self.orch.calls, [])

    def test_denied_post_answers_when_the_body_arrives_late(self):
        # The flaky case: the server answered before the body arrived, then closed with it unread.
        body = json.dumps({"text": "hi"}).encode()
        conn = http.client.HTTPConnection(urllib.parse.urlparse(self.base).netloc, timeout=5)
        try:
            conn.putrequest("POST", "/say")
            conn.putheader("Content-Length", str(len(body)))
            conn.putheader("Connection", "close")
            conn.endheaders()
            time.sleep(0.05)
            conn.send(body)
            self.assertEqual(conn.getresponse().status, 403)
        finally:
            conn.close()

    def test_index_served(self):
        self.assertIn(b"<html", self.get("/").read())

    def test_say_calls_orchestrator(self):
        self.post("/say", {"text": "@codex go"})
        self.assertEqual(self.orch.calls, [("say", "@codex go")])

    def test_card_post_resolves(self):
        self.post("/card", {"id": "c1", "decision": "deny", "note": "no"})
        self.assertEqual(self.orch.calls, [("card", "c1", "deny", "no")])

    def test_control_validated(self):
        self.post("/control", {"action": "pause"})
        with self.assertRaises(urllib.error.HTTPError):
            self.post("/control", {"action": "explode"})
        self.assertEqual(self.orch.calls, [("control", "pause")])

    def test_events_replay_since(self):
        for i in range(3):
            self.log.add("claude", "message", text=f"m{i}")
        r = self.get("/events?since=1")
        lines = []
        deadline = time.time() + 3
        while len(lines) < 2 and time.time() < deadline:
            line = r.readline().decode()
            if line.startswith("data: "):
                lines.append(json.loads(line[6:]))
        self.assertEqual([e["seq"] for e in lines], [2, 3])
        r.close()

    def test_invalid_events_cursor(self):
        with self.assertRaises(urllib.error.HTTPError) as e:
            self.get("/events?since=invalid")
        self.assertEqual(e.exception.code, 400)

    def test_post_rejects_invalid_json_shape(self):
        for body in (None, [], {"action": ["pause"]}):
            with self.subTest(body=body), self.assertRaises(urllib.error.HTTPError) as e:
                self.post("/control", body)
            self.assertEqual(e.exception.code, 400)
        self.assertEqual(self.orch.calls, [])

    def test_plan_endpoint(self):
        with open(os.path.join(self.rd, "plan.md"), "w") as f:
            f.write("- [ ] a")
        self.assertEqual(self.get("/plan").read().decode(), "- [ ] a")

    def test_binds_localhost_only(self):
        self.assertTrue(self.url.startswith("http://127.0.0.1:"))


if __name__ == "__main__":
    unittest.main()
