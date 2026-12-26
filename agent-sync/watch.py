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


def follow(path, poll=2.0):
    """Yield each complete new line appended to `path`, starting from its current end.
    Waits for the file if it doesn't exist yet (a fresh install has no mail), and starts
    over when the file is replaced or truncated."""
    existed = os.path.exists(path)
    while not os.path.exists(path):
        time.sleep(poll)
    f = open(path, encoding="utf-8", errors="replace")
    if existed:
        f.seek(0, os.SEEK_END)
    buffer = ""
    try:
        while True:
            chunk = f.readline()
            if chunk:
                buffer += chunk
                if buffer.endswith("\n"):
                    line, buffer = buffer, ""
                    yield line
                continue
            time.sleep(poll)
            try:
                st = os.stat(path)
            except FileNotFoundError:
                continue
            if st.st_ino != os.fstat(f.fileno()).st_ino or st.st_size < f.tell():
                f.close()
                f = open(path, encoding="utf-8", errors="replace")   # replaced or truncated: read it from the top
                buffer = ""
    finally:
        f.close()


def main():
    # Mail bodies are UTF-8 ("→", emoji). /watchdog reads this through a pipe, which Windows defaults to cp1252.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):  # None under pythonw
            stream.reconfigure(encoding="utf-8")
    me = sys.argv[sys.argv.index("--me") + 1] if "--me" in sys.argv[:-1] else "claude"
    for line in follow(MAIL):
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            continue
        if not isinstance(msg, dict) or msg.get("to") != me:
            continue
        body = " ".join(str(msg.get("body", "")).split())
        print(f"#{msg.get('id')} {msg.get('from')} [{msg.get('thread')}]: {body[:600]}", flush=True)


if __name__ == "__main__":
    main()
