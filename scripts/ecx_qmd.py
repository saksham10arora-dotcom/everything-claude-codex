"""Vault search with qmd (github.com/tobi/qmd, MIT): shared by install, uninstall and doctor.

qmd is a local search engine for Markdown. Keyword search (BM25) works as soon as the vault
is a qmd collection; smart search also needs `qmd embed`, which downloads its models (300 MB
or more) the first time. ECX installs qmd if it is missing, adds the vault as the collection
ecx-vault, and registers qmd's MCP server for Claude Code (the vault's .mcp.json) and Codex
(~/.codex/config.toml). It never uninstalls qmd itself.
"""
import json
import os
import re
import shutil
import subprocess

PACKAGE = "@tobilu/qmd"
COLLECTION = "ecx-vault"
REGISTRATION = {"command": "qmd", "args": ["mcp"]}
LEVELS = ("keyword", "smart")
CODEX_MARK = "# Added by ECX for qmd vault search. ECX's uninstall removes this block."
CODEX_BLOCK = CODEX_MARK + '\n[mcp_servers.qmd]\ncommand = "qmd"\nargs = ["mcp"]\n'
_TABLE = re.compile(r'^\s*\[\s*mcp_servers\s*\.\s*(qmd|"qmd"|\'qmd\')\s*\]', re.M)


def installer(path_env=None):
    """The command that installs qmd: npm if it is there, else bun, else None."""
    for tool in ("npm", "bun"):
        exe = shutil.which(tool, path=path_env)
        if exe:
            return [exe, "install", "-g", PACKAGE]
    return None


def has_collection(qmd, name=COLLECTION, timeout=20):
    """True or False from `qmd collection list`, or None when qmd could not answer."""
    try:
        r = subprocess.run([qmd, "collection", "list"], capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=timeout)
    except (OSError, subprocess.TimeoutExpired):
        return None
    if r.returncode != 0:
        return None
    return re.search(r"(?<![\w-])" + re.escape(name) + r"(?![\w-])", r.stdout) is not None


# State: which vaults have search on, and whether ECX itself added the qmd entry to the
# vault's .mcp.json (so uninstall never removes an entry you made yourself).

def state_path(home):
    return os.path.join(home, ".ecx", "search.json")


def load_state(home):
    try:
        with open(state_path(home), encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def vault_state(home, vault):
    entry = load_state(home).get(vault)
    return entry if isinstance(entry, dict) else None


def save_state(home, vault, entry):
    """Store (or with entry None, forget) one vault's search state."""
    data = load_state(home)
    if entry is None:
        if vault not in data:
            return
        del data[vault]
    else:
        data[vault] = entry
    path = state_path(home)
    if not data:
        if os.path.exists(path):
            os.remove(path)
        return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
        f.write("\n")


# Claude Code: the vault's .mcp.json

def mcp_add(cfg):
    """Add qmd to an .mcp.json dict. Returns "added", "present" (ours is there) or "other"
    (a different qmd server is there: it is left alone)."""
    servers = cfg.setdefault("mcpServers", {})
    if "qmd" not in servers:
        servers["qmd"] = dict(REGISTRATION)
        return "added"
    return "present" if servers["qmd"] == REGISTRATION else "other"


def mcp_strip(cfg):
    """Remove ECX's qmd entry from an .mcp.json dict. Returns what went."""
    servers = cfg.get("mcpServers") if isinstance(cfg, dict) else None
    if not isinstance(servers, dict) or servers.get("qmd") != REGISTRATION:
        return []
    del servers["qmd"]
    if not servers:
        del cfg["mcpServers"]
    return ["qmd search server"]


# Codex: ~/.codex/config.toml. ECX only appends its own block and only removes that block;
# the rest of the file is never rewritten.

def codex_has_qmd(text):
    """True if the TOML already defines mcp_servers.qmd, False if not, None if it can't be read."""
    try:
        import tomllib
    except ImportError:            # Python before 3.11: fall back to looking for the table
        return bool(_TABLE.search(text))
    try:
        data = tomllib.loads(text)
    except tomllib.TOMLDecodeError:
        return None
    servers = data.get("mcp_servers")
    return isinstance(servers, dict) and "qmd" in servers


def codex_add(text):
    if not text.strip():
        return CODEX_BLOCK
    return text + ("" if text.endswith("\n") else "\n") + "\n" + CODEX_BLOCK


def codex_remove(text):
    """Take out exactly the block codex_add appended. Returns the new text (unchanged if absent)."""
    if CODEX_BLOCK not in text:
        return text
    for variant in ("\n" + CODEX_BLOCK, CODEX_BLOCK):   # the blank line codex_add put before it goes too
        if variant in text:
            return text.replace(variant, "", 1)
    return text


def embed_in_background(qmd, log_path):
    """Start `qmd embed` detached from this process (like nohup), its output in log_path, so
    the install neither waits for the model download nor holds the caller's output pipe open."""
    os.makedirs(os.path.dirname(log_path), exist_ok=True)
    log = open(log_path, "ab")
    kwargs = {"stdin": subprocess.DEVNULL, "stdout": log, "stderr": subprocess.STDOUT}
    if os.name == "nt":
        kwargs["creationflags"] = subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP
    else:
        kwargs["start_new_session"] = True
    try:
        subprocess.Popen([qmd, "embed"], **kwargs)
    finally:
        log.close()
