#!/usr/bin/env python3
"""Follow agent mail live and print each new message for one agent, the moment it lands.

    watch.py --me claude        one line per new message to claude (thread, id, body)

Meant to run under a Claude Code Monitor (or any terminal) during a live Claude <-> Codex
conversation. Reads ~/.agent-sync/mail.jsonl from its current end, so old mail is skipped.
Stdlib only.
"""

import json
import os
import sys
import time

MAIL = os.path.join(os.environ.get("AGENT_SYNC_DIR") or os.path.expanduser("~/.agent-sync"), "mail.jsonl")


def main():
    me = sys.argv[sys.argv.index("--me") + 1] if "--me" in sys.argv else "claude"
    with open(MAIL, encoding="utf-8") as f:
        f.seek(0, os.SEEK_END)
        buffer = ""
        while True:
            chunk = f.readline()
            if not chunk:
                time.sleep(2)
                continue
            buffer += chunk
            if not buffer.endswith("\n"):
                continue
            line, buffer = buffer, ""
            try:
                msg = json.loads(line)
            except json.JSONDecodeError:
                continue
            if msg.get("to") != me:
                continue
            body = " ".join(str(msg.get("body", "")).split())
            print(f"#{msg.get('id')} {msg.get('from')} [{msg.get('thread')}]: {body[:600]}", flush=True)


if __name__ == "__main__":
    main()
