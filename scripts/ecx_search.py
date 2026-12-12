"""Vault search settings shared by the installer, doctor and uninstaller."""
import hashlib
import os
import re
import sys

SERVERS = {
    "vault-rag": "mcp_server.py",
    "vault-graph": "lightrag_mcp_server.py",
    "vault-router": "smart_router_mcp_server.py",
}


def legacy_index(home):
    """The one index every vault shared before 1.1. Kept on disk, never written by new installs."""
    return os.path.join(home, ".ecx", "index")


def index_dir(home, vault):
    """This vault's own index: ~/.ecx/indexes/<name>-<hash of the real path>."""
    real = os.path.normcase(os.path.realpath(os.path.expanduser(vault)))
    slug = re.sub(r"[^A-Za-z0-9_-]", "-", os.path.basename(real.rstrip("/\\")) or "vault")[:32]
    digest = hashlib.sha256(real.encode("utf-8", "surrogateescape")).hexdigest()[:16]
    return os.path.join(home, ".ecx", "indexes", f"{slug}-{digest}")


def same_path(a, b):
    return os.path.normcase(os.path.normpath(a)) == os.path.normcase(os.path.normpath(b))


def data_dir(home, vault, environ=None):
    """Where this vault's index lives. A custom ECX_DATA wins, except the old shared
    default, which maps to the vault's own dir so old jobs can't mix vaults again."""
    custom = (os.environ if environ is None else environ).get("ECX_DATA")
    if custom:
        custom = os.path.expanduser(custom)
        if not same_path(custom, legacy_index(home)):
            return custom
    return index_dir(home, vault)


def interpreter(home):
    parts = ("Scripts", "python.exe") if os.name == "nt" else ("bin", "python")
    return os.path.join(home, ".ecx", "venv", *parts)


def is_python(command, home):
    """Any Python: old installs wrote whichever python3 ran the installer, which may since have moved."""
    if not isinstance(command, str):
        return False
    if command in (sys.executable, interpreter(home)):
        return True
    return re.match(r"python(\d+(\.\d+)?)?(\.exe)?$", os.path.basename(command), re.I) is not None


def generated(entry, script, home, vault):
    """Only manage ECX's exact layout, including legacy installs using the installer Python."""
    if not isinstance(entry, dict) or set(entry) != {"command", "args", "env"}:
        return False
    args, env = entry["args"], entry["env"]
    return (
        is_python(entry["command"], home)
        and isinstance(args, list) and len(args) == 1 and isinstance(args[0], str)
        and args[0].endswith(os.sep + os.path.join("vault-search", script))
        and isinstance(env, dict) and set(env) == {"ECX_VAULT", "ECX_DATA", "AGENT_SYNC_USER"}
        and env["ECX_VAULT"] == vault and isinstance(env["ECX_DATA"], str)
        and any(same_path(env["ECX_DATA"], d) for d in (legacy_index(home), index_dir(home, vault)))
    )
