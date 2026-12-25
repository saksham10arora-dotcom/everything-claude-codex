"""Pieces older ECX versions installed that this version no longer ships.

install.py cleans them up on every run, uninstall.py still removes them, and doctor.py
warns while any are left. Nothing here installs anything.

Retired after 1.1.0: duo (now in the ECX desktop app), vault search and its nightly jobs, the
tracker staleness job, the AI-tell guard, the inbox nudge, the session archive, the read
auto-allow hook, and the personal OS pack (now its own repo, ecx-personal-os).
"""
import hashlib
import os
import re
import shlex
import sys

# A hook command that runs one of these from an ECX checkout runs a script ECX no longer has.
RETIRED_HOOK_MARKERS = ("ai_tell_guard", "inbox_nudge.sh", "archive_now.sh", "auto_allow_reads.py",
                        "tracker_staleness", "ecx_search", "vault-search")

# dir/name of retired scripts that were installed as hooks (uninstall.py matches on these).
RETIRED_SCRIPTS = {"hooks/ai_tell_guard.py", "hooks/ai_tell_guard.sh", "hooks/inbox_nudge.sh",
                   "hooks/archive_now.sh", "hooks/auto_allow_reads.py"}

# Skill folders installs link from: the core skills (in the plugin since 2026-12; at the top level before)
# and the personal OS pack.
SKILL_HOMES = (("plugin", "skills"), ("skills",), ("packs", "personal-os", "skills"))

# The vault search MCP servers --with-search registered in the vault's .mcp.json.
SEARCH_SERVERS = {
    "vault-rag": "mcp_server.py",
    "vault-graph": "lightrag_mcp_server.py",
    "vault-router": "smart_router_mcp_server.py",
}

# The scripts --with-cron scheduled, relative to the ECX checkout.
CRON_SCRIPTS = ("vault-search/ingest.py", "vault-search/lightrag_ingest.py",
                "vault-search/multimodal_ingest.py", "jobs/tracker_staleness.py")


def in_ecx(command, start):
    """Whether the script path in a hook command is in an ECX checkout. start is where the slash before hooks/,
    statusline/, ... is. Your own ~/.claude/hooks/notify_done.py has the name of an ECX script and is still yours.
    ECX writes full paths, so a relative one or one with a variable is yours too. A checkout that was moved or
    deleted can't be looked at: a path into a folder that is gone counts as ECX's."""
    word, quote = "", ""
    for escaped, c in re.findall(r'[\\`](["\\$`])|(.)', command[:start], re.S):   # the shell word the path is in
        if escaped or (quote and c != quote):
            word += escaped or c
        elif quote or c in "\"'":
            quote = "" if quote else c
        else:
            word = "" if c.isspace() else word + c
    bare = re.sub(r"^~(?=[\\/]|$)", lambda m: os.path.expanduser("~"), (word.split() or [""])[-1])
    roots = [r for r in (word, bare) if re.match(r"[\\/]|[A-Za-z]:[\\/]", r)]   # bare: bash -c 'python3 /x/hooks/...'
    if any(os.path.isdir(r) for r in roots):
        return any(os.path.isfile(os.path.join(r, "agent-sync", "sync.py")) for r in roots)
    return bool(roots)


def is_retired_command(command):
    return isinstance(command, str) and any(
        in_ecx(command, m.start()) for m in re.finditer(r"[\\/](?:(?:hooks|scripts|jobs)[\\/][^\\/\"' ]+|vault-search[\\/])", command)
        if any(marker in m.group() for marker in RETIRED_HOOK_MARKERS))


def _drop(entries):
    """Remove retired commands from a list of hook entries in place. Returns how many went."""
    kept = [e for e in entries if not (isinstance(e, dict) and is_retired_command(e.get("command")))]
    gone = len(entries) - len(kept)
    entries[:] = kept
    return gone


def strip_hooks(cfg):
    """Remove retired hook entries from a Claude or Codex settings dict, and the groups
    and events they leave empty. Everything else stays as it is. Returns how many went."""
    hooks = cfg.get("hooks") if isinstance(cfg, dict) else None
    if not isinstance(hooks, dict):
        return 0
    removed = 0
    for event in list(hooks):
        groups = hooks[event]
        if not isinstance(groups, list):
            continue
        before = removed
        kept = []
        for g in groups:
            entries = g.get("hooks") if isinstance(g, dict) else None
            if not isinstance(entries, list) or not entries:
                kept.append(g)
                continue
            removed += _drop(entries)
            if entries:
                kept.append(g)
        if removed > before:
            if kept:
                hooks[event] = kept
            else:
                del hooks[event]
    if removed and not hooks:
        del cfg["hooks"]
    return removed


def retired_hooks(cfg):
    """The retired hook commands still in a settings dict (for doctor)."""
    hooks = cfg.get("hooks") if isinstance(cfg, dict) else None
    if not isinstance(hooks, dict):
        return []
    return [h.get("command") for groups in hooks.values() if isinstance(groups, list)
            for g in groups if isinstance(g, dict) and isinstance(g.get("hooks"), list)
            for h in g["hooks"] if isinstance(h, dict) and is_retired_command(h.get("command"))]


def _is_link(path):
    if os.path.islink(path):
        return True
    try:
        import stat
        return os.lstat(path).st_reparse_tag == stat.IO_REPARSE_TAG_MOUNT_POINT
    except (OSError, AttributeError):
        return False


def _target(link):
    raw = os.readlink(link)
    if raw.startswith("\\\\?\\"):   # Windows reports links with a \\?\ prefix
        raw = raw[4:]
    return os.path.normcase(os.path.abspath(os.path.join(os.path.dirname(link), raw)))


def dangling_links(skill_dirs, ecx):
    """Skill links that point into this ECX checkout at a folder that no longer exists."""
    root = os.path.normcase(os.path.abspath(ecx)) + os.sep
    out = []
    for d in skill_dirs:
        if not os.path.isdir(d):
            continue
        for name in sorted(os.listdir(d)):
            path = os.path.join(d, name)
            if not _is_link(path) or os.path.exists(path):
                continue
            try:
                target = _target(path)
            except OSError:
                continue
            if target.startswith(root):
                out.append(path)
    return out


# Vault search: enough to recognise what --with-search wrote, so it can be removed.

def legacy_index(home):
    return os.path.join(home, ".ecx", "index")


def index_dir(home, vault):
    real = os.path.normcase(os.path.realpath(os.path.expanduser(vault)))
    slug = re.sub(r"[^A-Za-z0-9_-]", "-", os.path.basename(real.rstrip("/\\")) or "vault")[:32]
    digest = hashlib.sha256(real.encode("utf-8", "surrogateescape")).hexdigest()[:16]
    return os.path.join(home, ".ecx", "indexes", f"{slug}-{digest}")


def same_path(a, b):
    return os.path.normcase(os.path.normpath(a)) == os.path.normcase(os.path.normpath(b))


def search_interpreter(home):
    parts = ("Scripts", "python.exe") if os.name == "nt" else ("bin", "python")
    return os.path.join(home, ".ecx", "venv", *parts)


def _is_python(command, home):
    if not isinstance(command, str):
        return False
    if command in (sys.executable, search_interpreter(home)):
        return True
    return re.match(r"python(\d+(\.\d+)?)?(\.exe)?$", os.path.basename(command), re.I) is not None


def search_server_generated(entry, script, home, vault):
    """True only for an MCP entry in exactly the layout --with-search wrote."""
    if not isinstance(entry, dict) or set(entry) != {"command", "args", "env"}:
        return False
    args, env = entry["args"], entry["env"]
    return (
        _is_python(entry["command"], home)
        and isinstance(args, list) and len(args) == 1 and isinstance(args[0], str)
        and args[0].replace("\\", "/").endswith("/vault-search/" + script)
        and isinstance(env, dict) and set(env) == {"ECX_VAULT", "ECX_DATA", "AGENT_SYNC_USER"}
        and env["ECX_VAULT"] == vault and isinstance(env["ECX_DATA"], str)
        and any(same_path(env["ECX_DATA"], d) for d in (legacy_index(home), index_dir(home, vault)))
    )


def strip_search(cfg, home, vault):
    """Remove the generated vault search servers from a .mcp.json dict. Returns what went."""
    servers = cfg.get("mcpServers") if isinstance(cfg, dict) else None
    if not isinstance(servers, dict):
        return []
    names = [n for n, script in SEARCH_SERVERS.items()
             if search_server_generated(servers.get(n), script, home, vault)]
    for name in names:
        del servers[name]
    if names and not servers:
        del cfg["mcpServers"]
    return ["MCP servers " + ", ".join(names)] if names else []


def is_retired_cron(line, ecx, vault):
    """A crontab line --with-cron added for this vault: the old installer marked its lines
    with ECX_VAULT=<vault> and ran a script from this checkout, and matched on both."""
    if line.lstrip().startswith("#") or f"ECX_VAULT={shlex.quote(vault)} " not in line:
        return False
    return any(shlex.quote(os.path.join(ecx, key)) + " " in line for key in CRON_SCRIPTS)
