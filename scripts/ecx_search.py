"""Vault search settings shared by the installer, doctor and uninstaller."""
import os
import re
import sys

SERVERS = {
    "vault-rag": "mcp_server.py",
    "vault-graph": "lightrag_mcp_server.py",
    "vault-router": "smart_router_mcp_server.py",
}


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
        and env["ECX_VAULT"] == vault and env["ECX_DATA"] == os.path.join(home, ".ecx", "index")
    )
