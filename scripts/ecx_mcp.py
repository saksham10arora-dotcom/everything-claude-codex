"""Settings shared by install, uninstall and doctor for the local memory MCP."""

from pathlib import Path
import os
import sys


def client_paths(home):
    home = Path(home)
    paths = [home / ".cursor/mcp.json", home / ".codeium/windsurf/mcp_config.json"]
    if sys.platform == "darwin":
        paths.append(home / "Library/Application Support/Claude/claude_desktop_config.json")
    elif os.name == "nt":
        appdata = Path(os.environ.get("APPDATA") or home / "AppData/Roaming")
        paths.append(appdata / "Claude/claude_desktop_config.json")
    return [str(path) for path in paths]


def registration(root, python, vault):
    return {"command": python, "args": [str(Path(root) / "agent-sync/ecx_memory.py")],
            "env": {"ECX_VAULT": vault}}


def server(cfg):
    if isinstance(cfg, dict) and isinstance(cfg.get("mcpServers"), dict):
        return cfg["mcpServers"].get("ecx-memory")
    return None


def is_ours(entry, root, vault):
    """Whether install wrote this entry for this vault, with today's Python or an older one."""
    return (isinstance(entry, dict) and isinstance(entry.get("command"), str)
            and entry == registration(root, entry["command"], vault))


def strip(cfg, root, vault):
    if not is_ours(server(cfg), root, vault):
        return []
    del cfg["mcpServers"]["ecx-memory"]
    if not cfg["mcpServers"]:
        del cfg["mcpServers"]
    return ["ecx-memory"]
