"""Advanced memory (memory/advanced): shared by install, uninstall and doctor, and the re-index
command the vault's SessionStart hook runs.

The stack lives in ~/.ecx/venv: ChromaDB semantic search, the LightRAG knowledge graph through
Ollama, and (optional) CLIP image and PDF search. Each vault's index is in ~/.ecx/indexes/<name>-<hash>.
One MCP server, the smart router, is registered as ecx-vault-search for Claude Code (the vault's
.mcp.json) and Codex (~/.codex/config.toml).

    python3 scripts/ecx_advanced.py reindex --vault ~/vault           (background, only if notes changed)
    python3 scripts/ecx_advanced.py reindex --vault ~/vault --force   (background, always)
"""
import argparse
import datetime
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import time

ECX = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ADV = os.path.join(ECX, "memory", "advanced")
SERVER = "ecx-vault-search"
REQUIREMENTS = os.path.join(ADV, "requirements.txt")
IMAGE_REQUIREMENTS = os.path.join(ADV, "requirements-images.txt")
MIN_PYTHON = (3, 10)   # lightrag-hku needs 3.10+
CODEX_MARK = "# Added by ECX for advanced vault search. ECX's uninstall removes this block."
STALE_LOCK = 6 * 3600  # a lock older than this is from a run that died

# Honest sizes for the plan and the install output (measured on macOS arm64, December 2026).
SIZE_BASE = "about 480 MB on disk (chromadb, lightrag-hku and their dependencies; roughly 150 to 200 MB to download)"
SIZE_IMAGES = ("torch and CLIP: about 600 MB more on disk on macOS, 2 GB or more on Linux (torch brings CUDA "
               "libraries there); the CLIP model downloads about 350 MB more at first index")
SIZE_MODELS = "the first index downloads chromadb's embedding model (about 80 MB)"
SIZE_OLLAMA = "nomic-embed-text, 274 MB"

_spec = importlib.util.spec_from_file_location("ecx_advanced_shared", os.path.join(ADV, "shared.py"))
shared = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(shared)


def venv_dir(home):
    return os.path.join(home, ".ecx", "venv")


def venv_python(home):
    parts = ("Scripts", "python.exe") if os.name == "nt" else ("bin", "python")
    return os.path.join(venv_dir(home), *parts)


def index_log(home):
    return os.path.join(home, ".ecx", "advanced-index.log")


def install_log(home):
    return os.path.join(home, ".ecx", "advanced-install.log")


def index_dir(home, vault):
    return shared.index_dir(home, vault)


def router(ecx=ECX):
    return os.path.join(ecx, "memory", "advanced", "smart_router_mcp_server.py")


def registration(home, vault, ecx=ECX):
    return {"command": venv_python(home), "args": [router(ecx)], "env": {"ECX_VAULT": vault}}


def python_version(python):
    """(major, minor) of a Python, or None if it does not run."""
    try:
        r = subprocess.run([python, "-c", "import sys; print('%d.%d' % sys.version_info[:2])"],
                           capture_output=True, text=True, timeout=30)
        major, minor = r.stdout.strip().split(".")
        return int(major), int(minor)
    except (OSError, ValueError, subprocess.TimeoutExpired):
        return None


# Claude Code: the vault's .mcp.json

def mcp_add(cfg, reg):
    """Returns "added", "present" (ours is there) or "other" (a different server has the name: left alone)."""
    servers = cfg.setdefault("mcpServers", {})
    if SERVER not in servers:
        servers[SERVER] = reg
        return "added"
    return "present" if servers[SERVER] == reg else "other"


def mcp_strip(cfg, reg):
    servers = cfg.get("mcpServers") if isinstance(cfg, dict) else None
    if not isinstance(servers, dict) or servers.get(SERVER) != reg:
        return []
    del servers[SERVER]
    if not servers:
        del cfg["mcpServers"]
    return ["advanced search server"]


# Codex: ~/.codex/config.toml. ECX appends its own block and only ever removes that block.

def _toml_str(s):
    return json.dumps(s, ensure_ascii=False)   # a JSON string is a valid TOML basic string; TOML has no \u surrogate pairs


def codex_block(reg):
    return (f"{CODEX_MARK}\n[mcp_servers.{SERVER}]\ncommand = {_toml_str(reg['command'])}\n"
            f"args = [{', '.join(_toml_str(x) for x in reg['args'])}]\n"
            f"env = {{ ECX_VAULT = {_toml_str(reg['env']['ECX_VAULT'])} }}\n")


def codex_has(text):
    """True if the TOML already defines mcp_servers.ecx-vault-search, False if not, None if unreadable."""
    try:
        import tomllib
    except ImportError:   # Python before 3.11: look for the table
        return re.search(r'^\s*\[\s*mcp_servers\s*\.\s*"?' + SERVER + r'"?\s*\]', text, re.M) is not None
    try:
        data = tomllib.loads(text)
    except tomllib.TOMLDecodeError:
        return None
    servers = data.get("mcp_servers")
    return isinstance(servers, dict) and SERVER in servers


def codex_add(text, reg):
    block = codex_block(reg)
    if not text.strip():
        return block
    return text + ("" if text.endswith("\n") else "\n") + "\n" + block


def codex_remove(text):
    """Take out the block codex_add appended: the marker line, our table header and its key lines.
    Returns the text unchanged when the block is not there."""
    lines = text.splitlines(keepends=True)
    for i, line in enumerate(lines):
        if line.rstrip("\r\n") != CODEX_MARK:
            continue
        if i + 1 >= len(lines) or lines[i + 1].strip() != f"[mcp_servers.{SERVER}]":
            continue
        end = i + 2
        while end < len(lines) and lines[end].strip() and not lines[end].lstrip().startswith("["):
            end += 1
        start = i - 1 if i > 0 and not lines[i - 1].strip() else i   # the blank line codex_add put before it
        return "".join(lines[:start] + lines[end:])
    return text


# Indexing: a stdlib check that decides whether anything changed, then a detached run in the venv.

def stamp_path(home, vault):
    return os.path.join(index_dir(home, vault), "ecx_index_stamp.json")


def lock_path(home, vault):
    return os.path.join(index_dir(home, vault), "index.lock")


def running(home, vault):
    """True while an index run for this vault is in progress."""
    try:
        with open(lock_path(home, vault)) as f:
            pid = int(f.read().split()[0])
        age = time.time() - os.path.getmtime(lock_path(home, vault))
    except (OSError, ValueError, IndexError):
        return False
    if age > STALE_LOCK:
        return False
    if os.name == "nt":
        return True   # os.kill(pid, 0) would send Ctrl+C on Windows; trust the lock's age instead
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


def graph_possible(vault):
    """True when Ollama runs and has the embedding model, so the knowledge graph can be built."""
    if not shutil.which("ollama"):
        return False
    shared.load_settings(vault)
    return shared.has_model(shared.ollama_models(), shared.EMBED_MODEL)


def start_index(home, vault, images, force=False):
    """Start an index run in the background unless nothing changed or one is already running. A graph
    that an earlier run could not build is tried again as soon as Ollama is ready.
    Returns "started", "unchanged", "running" or "no-venv"."""
    py = venv_python(home)
    if not os.path.isfile(py):
        return "no-venv"
    if running(home, vault):
        return "running"
    fp = shared.fingerprint(vault, images)
    stamp = shared.load_json(stamp_path(home, vault))
    if not force and stamp.get("fingerprint") == fp and (stamp.get("graph") or not graph_possible(vault)):
        return "unchanged"
    os.makedirs(index_dir(home, vault), exist_ok=True)
    log = index_log(home)
    os.makedirs(os.path.dirname(log), exist_ok=True)
    cmd = [py, os.path.abspath(__file__), "reindex", "--run", "--vault", vault, "--fingerprint", fp]
    if images:
        cmd.append("--images")
    if force:
        cmd.append("--force")
    kwargs = {"stdin": subprocess.DEVNULL, "env": {**os.environ, "ECX_VAULT": vault}}
    if os.name == "nt":
        kwargs["creationflags"] = subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP
    else:
        kwargs["start_new_session"] = True   # like nohup: the run outlives the hook or installer
    with open(log, "ab") as out:
        proc = subprocess.Popen(cmd, stdout=out, stderr=subprocess.STDOUT, **kwargs)
    if proc.poll() is None:   # a run that already finished has removed its own lock
        with open(lock_path(home, vault), "w") as f:
            f.write(f"{proc.pid}\n")
    return "started"


def run_index(home, vault, images, fingerprint, force=False):
    """The background run itself, inside the venv: semantic index, then the graph (when Ollama
    answers), then images. The stamp is written when the semantic index succeeded, so the next
    session start is a no-op until a note changes. It also says whether the graph was built."""
    shared.load_settings(vault)
    env = {**os.environ, "ECX_VAULT": vault}
    extra = ["--force"] if force else []
    print(f"\n== {datetime.datetime.now().isoformat(timespec='seconds')} index {vault}", flush=True)
    try:
        steps = [("ingest.py", True)]
        if shared.ollama_models() is not None:
            steps.append(("lightrag_ingest.py", False))
        else:
            print(f"Knowledge graph skipped: Ollama is not reachable at {shared.OLLAMA_HOST}", flush=True)
        if images:
            steps.append(("multimodal_ingest.py", False))
        ok, graph = True, False
        for script, required in steps:
            code = subprocess.call([sys.executable, os.path.join(ADV, script)] + extra, env=env)
            if code != 0:
                print(f"{script} exited with {code}", flush=True)
                ok = ok and not required
            elif script == "lightrag_ingest.py":
                graph = True
        if ok:
            shared.save_json(stamp_path(home, vault), {"fingerprint": fingerprint, "graph": graph,
                                                       "at": datetime.datetime.now().isoformat(timespec="seconds")})
        return 0 if ok else 1
    finally:
        try:
            os.remove(lock_path(home, vault))
        except OSError:
            pass


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("reindex", help="index the vault in the background if any note changed")
    r.add_argument("--vault", default=os.environ.get("ECX_VAULT", os.path.join("~", "vault")))
    r.add_argument("--force", action="store_true", help="index even if nothing changed")
    r.add_argument("--images", action="store_true", help=argparse.SUPPRESS)
    r.add_argument("--run", action="store_true", help=argparse.SUPPRESS)
    r.add_argument("--fingerprint", default="", help=argparse.SUPPRESS)
    a = ap.parse_args(argv)
    home = os.path.expanduser("~")
    vault = os.path.realpath(os.path.expanduser(a.vault))
    if a.run:
        return run_index(home, vault, a.images, a.fingerprint, a.force)
    # The hook path: quiet, quick, never fails the session.
    try:
        with open(os.path.join(home, ".ecx", "search.json"), encoding="utf-8") as f:
            entry = json.load(f).get(vault)
    except (OSError, ValueError, AttributeError):
        entry = None
    if not isinstance(entry, dict) or "advanced" not in entry:
        return 0
    try:
        result = start_index(home, vault, bool(entry.get("images")), a.force)
    except OSError:
        return 0
    if a.force:
        print({"started": f"indexing in the background (log: {index_log(home)})",
               "running": "an index run is already in progress",
               "no-venv": "the advanced search venv is missing: re-run install with --with-search advanced"}.get(result, result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
