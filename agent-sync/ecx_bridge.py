#!/usr/bin/env python3
"""agent-sync for agents without a per-message hook: Antigravity (agy), Cursor, OpenCode.

Prints the newest Claude Code and Codex turns plus any unread agent mail for this agent,
in the shape the host tool expects:

    ecx_bridge.py --me agy      --format agy      (Antigravity: ~/.gemini/config/hooks.json, SessionStart)
    ecx_bridge.py --me cursor   --format cursor   (Cursor: ~/.cursor/hooks.json, sessionStart)
    ecx_bridge.py --me opencode --format json     (OpenCode plugin, before every message)
    ecx_bridge.py --me agy                        (plain text, for a manual "catch up")

install.py --with-agy / --with-cursor / --with-opencode wires these in. Mail works through
sync.py as usual: `sync.py send --from agy --to claude "..."`, `sync.py inbox --me agy`.
Stdlib only. Never blocks the session: any error exits 0 with no output.
"""
import glob
import json
import os
import re
import sys
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sync  # noqa: E402

TURNS_PER_AGENT = 8
SYNC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sync.py")
FORMATS = ("text", "agy", "cursor", "json", "gemini", "copilot", "cline")   # gemini: older installs' hook, until install removes it


def latest_turns(other):
    """The newest turns of `other` (claude or codex) from the last few hours, oldest first."""
    pattern = sync.CODEX_GLOB if other == "codex" else sync.CLAUDE_GLOB
    since = datetime.now(timezone.utc) - sync.CATCHUP
    turns = []
    for path in glob.glob(pattern):
        try:
            if os.path.getmtime(path) < since.timestamp():
                continue
            start = max(0, os.path.getsize(path) - sync.TAIL_BYTES)
            new, _ = sync.read_new(path, start, since, other == "codex")
            turns.extend(new)
        except Exception:
            continue
    turns.sort(key=lambda t: t["dt"])
    return turns[-TURNS_PER_AGENT:]


def settings():
    """Name and vault: from the environment, else from ~/.agent-sync/config.json (install.py writes them)."""
    cfg = sync.load_state(sync.CONFIG) or {}
    sync.USER_NAME = os.environ.get("AGENT_SYNC_USER") or cfg.get("user") or sync.USER_NAME
    return os.environ.get("ECX_VAULT") or cfg.get("vault")


def build(me, split=False):
    vault = settings()
    header = (f"[ecx] You work alongside Claude Code and Codex for {sync.USER_NAME}"
              + (f" (notes vault: {vault})" if vault else "") + ". "
              f"Message them with: \"{sys.executable}\" \"{SYNC}\" send --from {me} --to claude \"...\" (or --to codex); "
              f"read your mail with: \"{sys.executable}\" \"{SYNC}\" inbox --me {me}.")
    mail = ""
    try:
        msgs = sync.unread(me, mark=False)
        if msgs:
            mail = sync.fmt_mail(me, msgs)
            sync.mark_read(me, msgs)
    except Exception:
        pass
    turns = []
    for other in ("claude", "codex"):
        t = latest_turns(other)
        if t:
            turns.append(sync.fmt(t, other).replace("Since your last message, ", "Recently, "))
    if split:
        return {"header": header, "mail": mail, "turns": "\n\n".join(turns)}
    return "\n\n".join(x for x in [header, mail] + turns if x)


def main():
    # Print UTF-8 (✓, ·, →). Windows defaults pipes to cp1252, which has none of them.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):  # None under pythonw
            stream.reconfigure(encoding="utf-8")
    try:
        args = sys.argv[1:]
        me = re.sub(r"[^A-Za-z0-9._-]", "-", args[args.index("--me") + 1])[:32] if "--me" in args else "agy"
        form = args[args.index("--format") + 1] if "--format" in args else "text"
        if form not in FORMATS:
            form = "text"
        if form != "text" and not sys.stdin.isatty():
            sys.stdin.read()                 # the host sends its event JSON; it isn't needed
        if form == "json":
            print(json.dumps(build(me, split=True)))
            return
        ctx = build(me)
        if form == "agy":
            print(json.dumps({"injectSteps": [{"systemMessage": {"systemMessage": ctx}}]}))
        elif form == "cursor":
            print(json.dumps({"additional_context": ctx}))
        elif form == "gemini":
            print(json.dumps({"hookSpecificOutput": {"additionalContext": ctx}}))
        elif form == "copilot":
            print(json.dumps({"additionalContext": ctx}))
        elif form == "cline":
            print(json.dumps({"cancel": False, "contextModification": ctx}))
        else:
            print(ctx)
    except Exception:
        pass


if __name__ == "__main__":
    main()
    sys.exit(0)
