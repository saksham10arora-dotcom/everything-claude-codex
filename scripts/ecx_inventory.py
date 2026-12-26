"""Recognize local integrations without running, registering or adopting them."""
import json
import os
import re
import shlex
import shutil
import sys
from pathlib import Path


def last_install(home):
    """The vault and name of the newest install (install.py keeps them in ~/.agent-sync/config.json)."""
    try:
        with open(os.path.join(home, ".agent-sync", "config.json"), encoding="utf-8") as f:
            cfg = json.load(f)
    except (OSError, ValueError):
        cfg = None
    cfg = cfg if isinstance(cfg, dict) else {}
    return tuple(v if isinstance(v, str) else "" for v in (cfg.get("vault"), cfg.get("user")))


def pasteable(*args):
    """A command line to paste into a terminal. On Windows it works in Git Bash, PowerShell and cmd."""
    if os.name == "nt":
        return " ".join(a if re.fullmatch(r"[\w./:=-]+", a) else f'"{a}"' for a in args)
    return " ".join(shlex.quote(a) for a in args)


def executable(command):
    return isinstance(command, str) and bool(shutil.which(command))


def configured(entry, name, interpreter):
    if not isinstance(entry, dict) or entry.get("type", "command") != "command":
        return False
    command = entry.get("command")
    if not isinstance(command, str):
        return False
    try:
        args = shlex.split(command, posix=os.name != "nt")
    except ValueError:
        return False
    args = [arg.strip('"') for arg in args]
    # Leading NAME=value settings (ECX_PYTHON=...) belong to the shell, not the command.
    while args and re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*=.*", args[0]):
        args = args[1:]
    if len(args) > 1 and re.fullmatch(interpreter, os.path.basename(args[0]), re.I):
        if os.path.isabs(args[0]) and not executable(args[0]):
            return False
        args = args[1:]
    if not args:
        return False
    path = Path(os.path.expanduser(args[0]))
    return path.is_absolute() and path.name == name and path.is_file()


def guard(cfg):
    hooks = cfg.get("hooks") if isinstance(cfg, dict) else None
    groups = hooks.get("PreToolUse") if isinstance(hooks, dict) else None
    return (isinstance(groups, list) and not cfg.get("disableAllHooks") and
            any(configured(item, "guard_dangerous.py", r"python[.0-9]*(?:\.exe)?")
                for group in groups if isinstance(group, dict) and isinstance(group.get("hooks"), list)
                for item in group["hooks"]))


def status_line(cfg):
    return configured(cfg.get("statusLine"), "statusline.sh", r"(?:ba|z)?sh(?:\.exe)?")


def skills_present(home, vault, skills):
    return {s for s in skills if any((Path(root) / ".claude" / "skills" / s / name).is_file()
                                   for root in (home, vault) for name in ("SKILL.md", "skill.md"))}


def existing_search(cfg):
    servers = cfg.get("mcpServers") if isinstance(cfg, dict) else None
    if not isinstance(servers, dict):
        return []
    found = []
    for key, script in (("vault-router", "smart_router_mcp_server.py"), ("vault-rag", "mcp_server.py"),
                        ("vault-graph", "lightrag_mcp_server.py")):
        server = servers.get(key)
        if not isinstance(server, dict) or server.get("disabled") or not executable(server.get("command")):
            continue
        args = server.get("args")
        if not isinstance(args, list) or not args or not isinstance(args[0], str):
            continue
        path = Path(args[0])
        if path.is_absolute() and path.name == script and path.is_file():
            found.append(key)
    return found


if __name__ == "__main__":   # install.sh: ecx_inventory.py vault|name, for the answers it offers on a re-run
    print(last_install(os.path.expanduser("~"))[sys.argv[1] == "name"])
