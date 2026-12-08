#!/usr/bin/env python3
"""PermissionRequest: don't get asked to approve plain reads of your own project.

Read, Glob, Grep, LS and NotebookRead are approved automatically when what they
read is inside the current project or your vault ($ECX_VAULT) and isn't a secrets
file (.env, keys, SSH/cloud credentials). Anything else, including web search and
web fetch (a URL or query can carry data out), falls through to the normal prompt.
"""
import json
import os
import re
import sys

READ_ONLY = {"Read", "Glob", "Grep", "LS", "NotebookRead"}
SECRET = re.compile(r"(^|/)(\.env[^/]*|keys\.env|\.netrc|\.pgpass|id_[a-z0-9]+|[^/]*\.(pem|key|p12|pfx))$"
                    r"|(^|/)\.(ssh|aws|gnupg|kube|docker|config/gcloud|config/gh)(/|$)", re.I)


def roots(hook):
    out = [hook.get("cwd") or os.getcwd()]
    if os.environ.get("ECX_VAULT"):
        out.append(os.environ["ECX_VAULT"])
    return [os.path.realpath(os.path.expanduser(r)) for r in out]


def target(hook):
    i = hook.get("tool_input") or {}
    return i.get("file_path") or i.get("notebook_path") or i.get("path") or hook.get("cwd") or os.getcwd()


def allowed(hook):
    if hook.get("tool_name") not in READ_ONLY:
        return False
    base = hook.get("cwd") or os.getcwd()
    path = os.path.realpath(os.path.join(base, os.path.expanduser(target(hook))))
    if SECRET.search(path):
        return False
    return any(path == r or path.startswith(r + os.sep) for r in roots(hook))


try:
    if allowed(json.load(sys.stdin)):
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PermissionRequest",
            "decision": {"behavior": "allow"}}}))
except Exception:
    pass
sys.exit(0)
