#!/usr/bin/env python3
"""Wake the other agent when agent mail needs a reply, instead of waking the user.

    wake.py run             follow the mailbox and wake agents (what the background service runs)
    wake.py on | off        start or stop the background service (macOS launchd, Linux systemd)
    wake.py status          is it running, what did it do last, who owes a reply

Claude Code: each open session has a local inbox socket (CLAUDE_CODE_MESSAGING_SOCKET); a message
posted there starts a new turn in an idle session. Codex: `codex queue --thread <id> --message ...`
adds a turn to a conversation. Sessions register themselves through the agent-sync UserPromptSubmit
hook, so nothing new has to be trusted. Stdlib only.
"""

import importlib.util
import json
import os
import socket
import subprocess
import uuid
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))


def _load_sync():
    """sync.py from this folder, loaded fresh so it reads the current AGENT_SYNC_DIR."""
    spec = importlib.util.spec_from_file_location("agent_sync_for_wake", os.path.join(HERE, "sync.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


sync = _load_sync()
STATE_DIR = sync.STATE_DIR
SESSIONS_DIR = os.path.join(STATE_DIR, "sessions")
MARK = "[ecx-wake]"          # every wake message carries it, so a woken turn never counts as the user typing
SENDER = "ecx-wake"


def _now():
    return datetime.now(timezone.utc)


def _write_private(path, data):
    """Write JSON readable only by this user: registry files hold the session's inbox token."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(data, f)
    os.replace(tmp, path)
    try:
        os.chmod(path, 0o600)
    except OSError:
        pass


def _read(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def record(me, hook, env, now=None):
    """Remember where this session can be reached. Called on every prompt by the agent-sync hook."""
    session_id = (hook or {}).get("session_id")
    if not session_id:
        return
    now = now or _now()
    path = os.path.join(SESSIONS_DIR, f"{sync.safe_name(me)}-{sync.safe_name(session_id)}.json")
    rec = _read(path) or {"agent": me, "session_id": session_id, "last_human": None}
    rec.update(seen=now.isoformat(), cwd=hook.get("cwd") or rec.get("cwd") or "",
               permission_mode=hook.get("permission_mode") or rec.get("permission_mode") or "",
               socket=env.get("CLAUDE_CODE_MESSAGING_SOCKET", "") if me == "claude" else "",
               token=env.get("CLAUDE_CODE_MESSAGING_TOKEN", "") if me == "claude" else "")
    if MARK not in str(hook.get("prompt") or ""):
        rec["last_human"] = now.isoformat()
    _write_private(path, rec)


def sessions(me):
    """Registered sessions of one agent, the one the user typed in most recently first."""
    out = []
    try:
        names = os.listdir(SESSIONS_DIR)
    except OSError:
        return out
    prefix = sync.safe_name(me) + "-"
    for name in names:
        if name.startswith(prefix) and name.endswith(".json"):
            rec = _read(os.path.join(SESSIONS_DIR, name))
            if rec and rec.get("agent") == me:
                out.append(rec)
    out.sort(key=lambda r: (r.get("last_human") or "", r.get("seen") or ""), reverse=True)
    return out


def send_claude(socket_path, token, body, timeout=5.0):
    """Post one message into a Claude Code session's inbox. Idle sessions start a turn with it."""
    payload = {"msgV": 1, "msg_id": str(uuid.uuid4()), "type": "user",
               "message": {"role": "user",
                           "content": f'<cross-session-message from="{SENDER}">\n{body}\n</cross-session-message>'},
               "priority": "next", "from": SENDER}
    data = (json.dumps({"type": "auth", "token": token}) + "\n" if token else "") + json.dumps(payload) + "\n"
    if not hasattr(socket, "AF_UNIX"):
        return False
    try:
        s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        s.settimeout(timeout)
        try:
            s.connect(socket_path)
            s.sendall(data.encode("utf-8"))
            s.shutdown(socket.SHUT_WR)
        finally:
            s.close()
        return True
    except OSError:
        return False


def send_codex(thread_id, body, codex="codex"):
    """Queue one message into a Codex conversation; --resume wakes it through the local daemon."""
    try:
        r = subprocess.run([codex, "queue", "--thread", thread_id, "--message", body, "--resume"],
                           capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.SubprocessError):
        return False
    return r.returncode == 0
