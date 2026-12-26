#!/bin/bash
# Status line: context bar + unread mail from Codex and other agents.
#   ctx [████░░░░░░] 42%  ·  ✉ 2 from Codex
# On Windows (Git Bash) python3 is often the Microsoft Store placeholder; python is the real one.
# Git Bash can report OSTYPE=cygwin too; real Cygwin (no msys-2.0.dll) keeps python3.
PY=python3
case $OSTYPE in msys*) PY=python ;; cygwin*) [[ -e /usr/bin/msys-2.0.dll ]] && PY=python ;; esac
PY="${ECX_PYTHON:-$PY}"
# One Python start for everything: this runs after every message, and each start costs about 25 ms.
"$PY" -c '
import json, os, sys
try:
    data = json.loads(sys.stdin.buffer.read().decode("utf-8", "replace"))
    percent = max(0, min(100, int(float((data.get("context_window") or {}).get("used_percentage") or 0))))
except (ValueError, TypeError, AttributeError, OverflowError):
    sys.exit(0)
# https://no-color.org: a non-empty NO_COLOR turns every colour off.
colour = (lambda code, text: text) if os.environ.get("NO_COLOR") else (lambda code, text: f"\033[{code}m{text}\033[0m")
filled = percent // 10
out = colour(31 if percent >= 75 else 33 if percent >= 50 else 32, "ctx [" + "█" * filled + "░" * (10 - filled) + f"] {percent}%")

d = os.environ.get("AGENT_SYNC_DIR") or os.path.expanduser("~/.agent-sync")
try:
    with open(os.path.join(d, "mail-read-claude.json"), encoding="utf-8") as marker:
        last = int(json.load(marker).get("last", 0))
except (OSError, ValueError, TypeError, AttributeError):
    last = 0
unread, senders = 0, set()
try:
    with open(os.path.join(d, "mail.jsonl"), encoding="utf-8", errors="replace") as mail:
        for line in mail:
            try:
                message = json.loads(line)
            except ValueError:
                continue
            if isinstance(message, dict) and message.get("to") == "claude":
                message_id = message.get("id")
                if type(message_id) is int and message_id > last:
                    unread += 1
                    senders.add(str(message.get("from") or "codex").capitalize())
except OSError:
    pass
if unread:
    out += "  ·  " + colour(36, f"✉ {unread} from " + (senders.pop() if len(senders) == 1 else "other agents"))
# UTF-8 even where the pipe defaults to cp1252 (Windows), which has no block characters.
sys.stdout.buffer.write(out.encode("utf-8", "replace"))
' 2>/dev/null
exit 0
