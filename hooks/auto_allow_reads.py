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
SECRET = re.compile(r"(^|/)(\.env[^/]*|keys\.env|\.netrc|\.pgpass|\.npmrc|\.pypirc|\.git-credentials|"
                    r"credentials(\.json)?|secrets?\.(json|ya?ml|toml)|id_[a-z0-9]+|[^/]*\.(pem|key|p12|pfx))$"
                    r"|(^|/)\.(ssh|aws|gnupg|kube|docker|config/gcloud|config/gh)(/|$)", re.I)


def slashes(path):
    """SECRET matches / separators; Windows paths use \\."""
    return path.replace("\\", "/") if os.sep == "\\" else path


def roots(hook):
    out = [hook.get("cwd") or os.getcwd()]
    if os.environ.get("ECX_VAULT"):
        out.append(os.environ["ECX_VAULT"])
    return [os.path.realpath(os.path.expanduser(r)) for r in out]


def target(hook):
    i = hook.get("tool_input") or {}
    return i.get("file_path") or i.get("notebook_path") or i.get("path") or hook.get("cwd") or os.getcwd()


def paths(hook):
    """Every path the call reads. A Glob pattern can point outside `path` on its own
    (an absolute pattern, ~, or ..), so its fixed leading part is checked too."""
    base = hook.get("cwd") or os.getcwd()
    first = os.path.realpath(os.path.join(base, os.path.expanduser(target(hook))))
    out = [first]
    pattern = (hook.get("tool_input") or {}).get("pattern") or ""
    if hook.get("tool_name") == "Glob" and pattern:
        fixed = re.split(r"[*?\[{]", os.path.expanduser(pattern), maxsplit=1)[0]
        out.append(os.path.realpath(os.path.join(first, fixed)))
        if SECRET.search(slashes(pattern)):
            out.append(pattern)                    # e.g. **/.env: asks for secret files by name
    return out


def allowed(hook):
    if hook.get("tool_name") not in READ_ONLY:
        return False
    rs = [os.path.normcase(r) for r in roots(hook)]   # normcase: Windows paths are case-insensitive
    for path in paths(hook):
        p = os.path.normcase(path)
        if SECRET.search(slashes(path)) or not any(p == r or p.startswith(r + os.sep) for r in rs):
            return False
    return True


try:
    if allowed(json.load(sys.stdin)):
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PermissionRequest",
            "decision": {"behavior": "allow"}}}))
except Exception:
    pass
sys.exit(0)
