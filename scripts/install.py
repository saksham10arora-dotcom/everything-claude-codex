#!/usr/bin/env python3
"""ECX installer. Safe to re-run: it adds what's missing, never overwrites your
files, and backs up every settings file it changes (*.ecx-bak).

    python3 scripts/install.py --vault ~/vault --name "Ada"
    python3 scripts/install.py --vault ~/vault --name "Ada" --with-phone --with-mcp
    python3 scripts/install.py --vault ~/vault --name "Ada" --with-search smart   (or keyword)
    python3 scripts/install.py --vault ~/vault --name "Ada" --with-search advanced [--with-advanced-images]
    python3 scripts/install.py --vault ~/vault --name "Ada" --with-agy --with-cursor --with-opencode
    python3 scripts/install.py --vault ~/vault --name "Ada" --with-packs default   (or superpowers,anthropic,...)
    python3 scripts/install.py --vault ~/vault --name "Ada" --dry-run     (print the plan, change nothing)
"""
import argparse
import datetime
import importlib.util
import json
import os
import re
import shlex
import shutil
import stat
import subprocess
import sys
import urllib.request

if __package__:
    from . import ecx_advanced, ecx_inventory, ecx_legacy, ecx_mcp, ecx_packs, ecx_plugin, ecx_qmd
else:
    import ecx_advanced
    import ecx_inventory
    import ecx_legacy
    import ecx_mcp
    import ecx_packs
    import ecx_plugin
    import ecx_qmd

ECX = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Opt-in install count: one download of a tiny file from a GitHub release. GitHub's own
# download counter is the number; nothing about the user is sent.
COUNT_URL = "https://github.com/saksham10arora-dotcom/ecx/releases/download/install-count/ping.txt"
HOME = os.path.expanduser("~")
PY = sys.executable
PYTHON = "python" if os.name == "nt" else "python3"
DRY = False   # set by --dry-run: report every change, make none
CODEX = True  # cleared by --no-codex: nothing is written to Codex's settings
VAULT_DIRS = ["inbox", "daily", "projects", "personal", "research", "wiki", "content", "archive", ".remember", "agents"]

if __package__:
    from . import ecx_bridges
else:
    import ecx_bridges


# Flags older versions had. They are ignored with a note, so old install commands keep working.
# (--with-search is back: it now sets up qmd search, and a bare --with-search means keyword.)
RETIRED_FLAGS = {
    "--with-cron": "the nightly jobs were retired with vault search",
    "--with-personal-os": "the personal OS pack moved to github.com/saksham10arora-dotcom/ecx-personal-os",
    "--with-gemini": "Google retired Gemini CLI on 18 June 2026; use --with-agy for Antigravity, which replaced it",
}

# --core: the three things to try first (shared memory, the guard, /ecx:boot)
CORE_SKILLS = {"boot"}


def say(sym, msg):
    print(f"  {sym} {msg}")


def mkdir(path):
    if not DRY:
        os.makedirs(path, exist_ok=True)
    elif not os.path.isdir(path):
        say("+", f"would create folder {path.replace(HOME, '~')}")


def is_link(path):
    """A symlink, or a directory junction (what install.py makes on Windows when symlinks aren't allowed)."""
    if os.path.islink(path):
        return True
    try:
        return os.lstat(path).st_reparse_tag == stat.IO_REPARSE_TAG_MOUNT_POINT
    except (OSError, AttributeError):   # missing, or not Windows
        return False


def link_dir(src, dst):
    """Link a folder. Windows only allows symlinks with admin rights or Developer Mode
    (error 1314). A directory junction needs neither and works the same for a folder."""
    try:
        os.symlink(src, dst, target_is_directory=True)
    except OSError as e:
        if os.name != "nt" or getattr(e, "winerror", None) != 1314:
            raise
        import _winapi
        _winapi.CreateJunction(src, dst)


def ecx_skill_link(path):
    """A link to one of this checkout's skill folders (made by this or an older install)."""
    if not is_link(path):
        return False
    raw = os.readlink(path)
    if raw.startswith("\\\\?\\"):   # Windows reports links with a \\?\ prefix
        raw = raw[4:]
    target = os.path.normcase(os.path.abspath(os.path.join(os.path.dirname(path), raw)))
    homes = {os.path.normcase(os.path.abspath(os.path.join(ECX, *parts))) for parts in ecx_legacy.SKILL_HOMES}
    return os.path.dirname(target) in homes


def unlink_dir(link):
    if os.name == "nt" and os.path.isdir(link):
        os.rmdir(link)   # directory symlinks and junctions on Windows are removed with rmdir
    else:
        os.unlink(link)


def memory_dir(vault):
    return os.path.join(HOME, ".claude", "projects", re.sub(r"[^A-Za-z0-9]", "-", os.path.realpath(vault)), "memory")


def render(path, out, values):
    if os.path.exists(out):
        say("=", f"{os.path.relpath(out, values['{{VAULT}}'])} exists, left as is")
        return
    rel = os.path.relpath(out, values['{{VAULT}}'])
    if DRY:
        say("+", f"would create {rel}")
        return
    with open(path, encoding="utf-8") as f:
        s = f.read()
    for k, v in values.items():
        s = s.replace(k, v)
    with open(out, "w", encoding="utf-8") as f:   # agents read these as UTF-8; Windows defaults to cp1252
        f.write(s)
    say("+", f"created {rel}")


def load_json(path):
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8") as f:   # settings files are UTF-8, whatever the system's default is
        return json.load(f)


def odd_shape(cfg):
    """What in a settings file's hooks or env has a type ECX can't add to, or None."""
    if not isinstance(cfg, dict):
        return "it should be a JSON object: { ... }"
    for key in ("hooks", "env", "ecx-session-start"):
        if not isinstance(cfg.get(key, {}), dict):
            return f'"{key}" should be an object: {{ ... }}'
    for event, groups in {**cfg.get("hooks", {}), **cfg.get("ecx-session-start", {})}.items():
        if not (isinstance(groups, list) and all(isinstance(g, dict) and isinstance(g.get("hooks", []), list) for g in groups)
                and all(isinstance(h, dict) and isinstance(h.get("command", ""), str)
                        for g in groups for h in [g] + g.get("hooks", []))):
            return f'"{event}" should be a list of hooks: [ ... ]'
    return None


def check_json_files(paths):
    """Stop before changing anything if ECX can't merge into a settings file."""
    bad = []
    for path in paths:
        try:
            why = odd_shape(load_json(path))
        except ValueError as e:
            why = e
        except OSError as e:
            why = e.strerror
        if not why and os.path.exists(path) and not os.access(path, os.W_OK):
            why = "you can't write to it"
        if why:
            bad.append(f"{path.replace(HOME, '~')} ({why})")
    if bad:
        print("\nECX didn't change anything: these settings files aren't valid JSON it can safely add to:")
        for b in bad:
            print(f"  x {b}")
        print("Fix them (or move them aside), then run the installer again.\n")
        sys.exit(1)


def backup_once(path):
    """Before ECX (or claude, for ECX) first changes a settings file: keep a copy, or mark it as ECX's."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if os.path.exists(path) and not os.path.exists(path + ".ecx-bak") and not os.path.exists(path + ".ecx-new"):
        shutil.copy(path, path + ".ecx-bak")   # your settings from before ECX (a file ECX created has none)
    elif not os.path.exists(path) and not os.path.exists(path + ".ecx-new"):
        open(path + ".ecx-new", "w").close()   # marks a file ECX created, so uninstall removes it


def save_json(path, data):
    if DRY:
        say("~" if os.path.exists(path) else "+", f"would {'merge into' if os.path.exists(path) else 'write'} {path.replace(HOME, '~')}")
        return
    backup_once(path)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
        f.write("\n")


ECX_SCRIPT = re.compile(r"[\\/](hooks|scripts|agent-sync|memory|phone-vault|statusline)[\\/]([^\\/\"]+)\"(.*)$")


def script_key(command):
    """What an ECX hook runs, without the Python or ECX path in front of it: a re-run after a
    Python upgrade, or with ECX or the vault in a new folder, then finds the hook it added before. The
    same goes for a hook written for the other shell: Bash and PowerShell quote a path and hide output
    differently."""
    m = ECX_SCRIPT.search(command or "")
    if not m or not ecx_legacy.in_ecx(command, m.start()):   # your own script can have the same name
        return None
    args = re.sub(r'--vault ("(\\.|`.|[^"\\`])*"|\S+)', "--vault", m.group(3))   # the vault may have moved
    args = args.strip().rstrip(")").replace(" &", "").replace(">/dev/null 2>&1", "").strip()
    return m.group(1), m.group(2), re.sub(r"[\\`]+", "/", args)


def add_hooks(cfg, event, command, matcher=None, timeout=10):
    """Add one command hook unless it is already there. An older copy of the same ECX hook
    (another Python or ECX path, or another shell) is updated in place instead of added twice,
    and a second copy that an earlier update left behind is removed."""
    groups = cfg.setdefault("hooks", {}).setdefault(event, [])
    key = script_key(command)
    copies = [(g, h) for g in groups for h in g.get("hooks", [])
              if h.get("command") == command or (key and script_key(h.get("command")) == key)]
    if copies:
        keep = next((h for _, h in copies if h.get("command") == command), copies[0][1])
        if keep.get("command") != command:
            keep["command"] = command
            old = keep.get("timeout")
            keep["timeout"] = max(old, timeout) if isinstance(old, int) else timeout   # a longer one you set stays
        for g, h in copies:
            if h is not keep:
                g["hooks"] = [x for x in g["hooks"] if x is not h]
                if not g["hooks"]:
                    groups[:] = [x for x in groups if x is not g]
        return False
    group = {"hooks": [{"type": "command", "command": command, "timeout": timeout}]}
    if matcher:
        group["matcher"] = matcher
    groups.append(group)
    return True


def q(path):
    """Double-quote a path for a hook command. Characters a shell treats specially inside
    double quotes are escaped, so an unusual folder name can't change the command."""
    return '"' + re.sub(r'(["\\$`])', r"\\\1", path) + '"'


def hook_python():
    """Python's path for a hook that Bash runs, quoted if Bash would change it: without quotes it drops
    the backslashes of a Windows path and stops at a space."""
    return PY if re.fullmatch(r"[\w@%+=:,./-]+", PY, re.ASCII) else q(PY)


def ps_quote(value):
    """A literal argument inside a PowerShell hook, including paths with spaces."""
    return '"' + value.replace(chr(96), chr(96)*2).replace('$', chr(96)+'$').replace('"', chr(96)+'"') + '"'


def git_bash():
    """Git Bash's full path on Windows, for hooks that Codex starts from PowerShell. Git for Windows only puts
    its cmd folder on PATH, so "bash" is not found there, or is WSL's."""
    for folder in os.environ.get("PATH", "").split(os.pathsep):
        folder = folder.strip('"')
        if os.path.isabs(folder) and os.path.isfile(os.path.join(folder, "git.exe")):
            for _ in range(2):   # git.exe is in Git\\cmd, Git\\bin or Git\\mingw64\\bin
                folder = os.path.dirname(folder)
                bash = os.path.join(folder, "bin", "bash.exe")
                if os.path.isfile(bash):
                    return bash
    return "bash"


def command_line(*args):
    """A command line for tools that may run it without a shell: POSIX quoting, or the
    Windows rules on Windows (single quotes are not quotes there)."""
    if os.name == "nt":
        return subprocess.list2cmdline(args)
    return " ".join(shlex.quote(arg) for arg in args)


def count_install(marker, opener=None):
    """Only runs with --count-install. Counts once per machine (marker file) and never fails the install."""
    if os.path.exists(marker):
        say("i", "this machine was already counted")
        return False
    if DRY:
        say("+", "would count this install (one request to GitHub, nothing about you is sent)")
        return False
    try:
        (opener or urllib.request.urlopen)(COUNT_URL, timeout=3).read(64)
    except Exception:
        say("i", "could not reach GitHub, install not counted (it will try again next run)")
        return False
    mkdir(os.path.dirname(marker))
    with open(marker, "w") as f:
        f.write(datetime.date.today().isoformat() + "\n")
    say("+", "install counted, thank you")
    return True


def read_crontab():
    result = subprocess.run(["crontab", "-l"], capture_output=True, env={**os.environ, "LC_ALL": "C"})
    if result.returncode == 0:
        return os.fsdecode(result.stdout)  # round-trip even non-UTF-8 user comments
    if result.returncode == 1 and not result.stdout and b"no crontab for " in result.stderr:
        return ""
    say("!", "crontab -l failed. Leaving scheduled jobs unchanged. Check your cron permissions.")
    return None


def write_crontab(original, updated):
    # crontab replaces the whole table. Don't clobber another edit made since our read.
    if read_crontab() != original:
        sys.exit("Could not confirm the original crontab. Check crontab -l and retry.")
    subprocess.run(["crontab", "-"], input=os.fsencode(updated), check=True)


def remove_links(paths):
    for path in paths:
        if not DRY:
            if os.name == "nt" and os.path.isdir(path):
                os.rmdir(path)   # directory symlinks and junctions on Windows are removed with rmdir
            else:
                os.unlink(path)
        say("-", f"{'would remove' if DRY else 'removed'} broken skill link {path.replace(HOME, '~')}")


def migrate(vault, settings_paths, mcp_path):
    """Take out what older ECX versions installed and this one no longer ships: hooks that run
    a retired script, the vault search MCP servers, the nightly jobs, and skill links left
    pointing at skills that were removed. Runs on every install; anything else is left alone."""
    print("Cleanup of retired parts")
    n = 0
    for path in settings_paths:
        try:
            cfg = load_json(path)
        except ValueError:
            continue                    # check_json_files has already stopped on these
        if not isinstance(cfg, dict):
            continue
        before = ecx_legacy.retired_hooks(cfg)
        if ecx_legacy.strip_hooks(cfg):
            for command in before:
                say("-", f"{'would remove' if DRY else 'removed'} retired hook from {path.replace(HOME, '~')}: {command}")
            save_json(path, cfg)
            n += len(before)
    try:
        m = load_json(mcp_path)
    except ValueError:
        m = None
        say("i", f"{mcp_path.replace(HOME, '~')} isn't valid JSON, so retired search servers in it were not checked")
    if isinstance(m, dict):
        gone = ecx_legacy.strip_search(m, HOME, vault)
        if gone:
            say("-", f"{'would remove' if DRY else 'removed'} retired {gone[0]} from {mcp_path.replace(HOME, '~')}")
            save_json(mcp_path, m)
            n += 1
    gemini = ecx_bridges.paths(HOME)["gemini"]      # Google retired Gemini CLI; its ECX hook goes
    if gemini.is_file() and not gemini.is_symlink():
        try:
            cfg = load_json(str(gemini))
        except ValueError:
            cfg = None
        if ecx_bridges.strip_gemini(cfg, ECX, vault):
            say("-", f"{'would remove' if DRY else 'removed'} the Gemini CLI hook (Google retired Gemini CLI) from {str(gemini).replace(HOME, '~')}")
            save_json(str(gemini), cfg)
            n += 1
    links = ecx_legacy.dangling_links([os.path.join(HOME, ".claude", "skills"), os.path.join(HOME, ".agents", "skills")], ECX)
    remove_links(links)
    n += len(links)
    if shutil.which("crontab"):
        cur = read_crontab()
        if cur:
            kept = []
            for raw in cur.splitlines(keepends=True):
                if ecx_legacy.is_retired_cron(raw.rstrip("\r\n"), ECX, vault):
                    say("-", f"{'would remove' if DRY else 'removed'} retired crontab line: {raw.rstrip()}")
                    n += 1
                else:
                    kept.append(raw)
            updated = "".join(kept)
            if updated != cur and not DRY:
                write_crontab(cur, updated)
    if not n:
        say("=", "nothing retired to clean up")


def setup_search(level, vault, mcp_path):
    """--with-search keyword|smart: qmd, the ecx-vault collection, and qmd's MCP server for
    Claude Code and Codex (advanced sets up keyword search here too). Anything that can't be done
    is said and skipped; it never stops the install. Returns whether ECX added qmd to the vault's
    .mcp.json, or None when qmd could not be set up."""
    print("Search")
    if level == "advanced":
        level = "keyword"
        say("i", "qmd keyword search, part of advanced search")
    else:
        say("i", f"qmd, {level} search" + (" (keyword search plus vector search and reranking)" if level == "smart" else ""))
    qmd = shutil.which("qmd")
    if not qmd:
        cmd = ecx_qmd.installer()
        if not cmd:
            say("!", "qmd is not installed, and installing it needs Node.js (npm) or Bun. Install one of them, "
                     f"then re-run with --with-search {level}. Search was skipped; everything else is installed.")
            return None
        shown = " ".join([os.path.basename(cmd[0]).split(".")[0]] + cmd[1:])
        if DRY:
            say("+", f"would install qmd: {shown}")
        else:
            say("+", f"installing qmd: {shown}")
            r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
            qmd = shutil.which("qmd")
            if r.returncode != 0 or not qmd:
                why = (r.stderr or r.stdout).strip().splitlines()[-1:] or ["qmd is not on PATH after the install"]
                say("!", f"could not install qmd ({why[0][:160]}). Search was skipped; install it with "
                         f"`{shown}`, then re-run with --with-search {level}.")
                return None

    if DRY:
        say("+", f"would add the vault to qmd as the collection {ecx_qmd.COLLECTION} (unless it is there)")
    else:
        present = ecx_qmd.has_collection(qmd)
        if present:
            say("=", f"qmd collection {ecx_qmd.COLLECTION} exists, left as is")
        else:
            r = subprocess.run([qmd, "collection", "add", vault, "--name", ecx_qmd.COLLECTION],
                               capture_output=True, text=True, encoding="utf-8", errors="replace")
            if r.returncode == 0:
                say("+", f"vault added to qmd as the collection {ecx_qmd.COLLECTION}")
            else:
                say("!", f"qmd could not add the vault ({(r.stderr or r.stdout).strip()[:160]}). "
                         f"Try: qmd collection add {q(vault)} --name {ecx_qmd.COLLECTION}")

    # Claude Code: the vault's .mcp.json, merged (other servers stay)
    state = ecx_qmd.vault_state(HOME, vault) or {}
    added_mcp = bool(state.get("mcp_json"))
    try:
        m = load_json(mcp_path)
    except ValueError:
        m = None
    if not isinstance(m, dict) or not isinstance(m.get("mcpServers", {}), dict):
        say("!", f"{mcp_path.replace(HOME, '~')} isn't a JSON object ECX can merge into, so qmd was not registered for Claude Code")
    else:
        result = ecx_qmd.mcp_add(m)
        if result == "added":
            save_json(mcp_path, m)
            added_mcp = True
            say("+", f"qmd MCP server {'would be ' if DRY else ''}registered for Claude Code in {mcp_path.replace(HOME, '~')}")
        elif result == "present":
            say("=", "qmd MCP server already registered for Claude Code")
        else:
            say("i", f"{mcp_path.replace(HOME, '~')} already has a different qmd server, left as is")

    # Codex: append [mcp_servers.qmd] to ~/.codex/config.toml only if it isn't defined there
    if CODEX:
        tpath = os.path.join(HOME, ".codex", "config.toml")
        text = ""
        if os.path.exists(tpath):
            with open(tpath, encoding="utf-8") as f:
                text = f.read()
        has = ecx_qmd.codex_has_qmd(text)
        if has is None:
            say("!", "~/.codex/config.toml isn't valid TOML, so qmd was not registered for Codex. "
                     "Fix the file, then re-run with --with-search")
        elif has:
            say("=", "qmd MCP server already in ~/.codex/config.toml, left as is")
        elif DRY:
            say("~" if text else "+", "would add [mcp_servers.qmd] to ~/.codex/config.toml (nothing else in it changes)")
        else:
            write_codex_toml(tpath, ecx_qmd.codex_add(text))
            say("+", "qmd MCP server registered for Codex in ~/.codex/config.toml")

    if level == "smart":
        log = os.path.join(HOME, ".ecx", "qmd-embed.log")
        if DRY:
            say("+", "would start `qmd embed` in the background (the first run downloads 300 MB or more of models)")
        else:
            ecx_qmd.embed_in_background(qmd, log)
            say("+", "started `qmd embed` in the background: the first run downloads 300 MB or more of models. "
                     f"Keyword search works now, smart search once it finishes (log: {log.replace(HOME, '~')})")
    return added_mcp


def write_codex_toml(tpath, text):
    os.makedirs(os.path.dirname(tpath), exist_ok=True)
    if (os.path.exists(tpath) and not os.path.exists(tpath + ".ecx-bak")
            and not os.path.exists(tpath + ".ecx-new")):
        shutil.copy(tpath, tpath + ".ecx-bak")
    elif not os.path.exists(tpath) and not os.path.exists(tpath + ".ecx-new"):
        open(tpath + ".ecx-new", "w").close()   # marks a file ECX created, so uninstall removes it
    with open(tpath, "w", encoding="utf-8") as f:
        f.write(text)


def setup_advanced(vault, mcp_path, vpath, images, env_prefix):
    """--with-search advanced: ~/.ecx/venv with ChromaDB and LightRAG (and CLIP with images),
    Ollama's embedding model, the smart router MCP server for Claude Code and Codex, a re-index
    on session start, and the first index in the background. Returns the state to record, or
    None when nothing was set up. Never stops the install."""
    print("Advanced search")
    say("i", "semantic search (ChromaDB) and a knowledge graph (LightRAG through Ollama)"
             + (", plus image and PDF search (CLIP)" if images else ""))
    prev = (ecx_qmd.vault_state(HOME, vault) or {}).get("advanced") or {}
    vdir, vpy = ecx_advanced.venv_dir(HOME), ecx_advanced.venv_python(HOME)
    created = bool(prev.get("venv_created"))
    if os.path.isfile(vpy):
        say("=", f"{vdir.replace(HOME, '~')} exists, reused")
    else:
        creator = os.environ.get("ECX_VENV_PYTHON") or PY
        if DRY:
            say("+", f"would create the Python environment {vdir.replace(HOME, '~')} (needs Python 3.10+)")
        else:
            version = ecx_advanced.python_version(creator)
            if version is None or version < ecx_advanced.MIN_PYTHON:
                say("!", f"advanced search needs Python 3.10 or newer to create {vdir.replace(HOME, '~')} "
                         f"({creator} is {'.'.join(map(str, version)) if version else 'not runnable'}). Point "
                         "ECX_VENV_PYTHON at a newer Python (for example python3.12), then re-run with "
                         "--with-search advanced. Advanced search was skipped.")
                return None
            r = subprocess.run([creator, "-m", "venv", vdir], capture_output=True, text=True,
                               encoding="utf-8", errors="replace")
            if r.returncode != 0 or not os.path.isfile(vpy):
                why = (r.stderr or r.stdout).strip().splitlines()[-1:] or ["no python in it afterwards"]
                say("!", f"could not create {vdir.replace(HOME, '~')} ({why[0][:160]}). Advanced search was skipped.")
                return None
            created = True
            say("+", f"created the Python environment {vdir.replace(HOME, '~')}")

    state = {"venv_created": created, "mcp_json": bool(prev.get("mcp_json"))}
    # Claude Code, Codex and the session-start hook may not see this shell's variables, so keep them
    settings = {**(prev.get("settings") or {}), **{k: os.environ[k] for k in ecx_advanced.shared.DEFAULTS if os.environ.get(k)}}
    if settings:
        state["settings"] = settings
    llm = settings.get("ECX_LLM_MODEL") or ecx_advanced.shared.DEFAULTS["ECX_LLM_MODEL"]
    reqs = [ecx_advanced.REQUIREMENTS] + ([ecx_advanced.IMAGE_REQUIREMENTS] if images else [])
    cmd = [vpy, "-m", "pip", "install"] + [x for r in reqs for x in ("-r", r)]
    sizes = ecx_advanced.SIZE_BASE + ("; " + ecx_advanced.SIZE_IMAGES if images else "")
    log = ecx_advanced.install_log(HOME)
    if DRY:
        say("+", f"would install the packages into {vdir.replace(HOME, '~')}: {sizes}")
    else:
        say("+", f"installing the packages into {vdir.replace(HOME, '~')}, which takes a few minutes: {sizes} "
                 f"(log: {log.replace(HOME, '~')})")
        os.makedirs(os.path.dirname(log), exist_ok=True)
        with open(log, "ab") as out:
            code = subprocess.call(cmd, stdout=out, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL)
        if code != 0:
            say("!", f"pip could not install the packages (exit {code}; see {log.replace(HOME, '~')}). Fix that, "
                     "then re-run with --with-search advanced. The search server was not registered.")
            return state

    # Ollama: the knowledge graph needs it; semantic search does not
    ollama = shutil.which("ollama")
    if not ollama:
        say("!", "Ollama is not installed, so the knowledge graph (LightRAG) is off. Semantic search works "
                 "without it. Get Ollama at https://ollama.com/download, then re-run with --with-search advanced.")
    elif DRY:
        say("+", f"would run `ollama pull nomic-embed-text` ({ecx_advanced.SIZE_OLLAMA})")
    else:
        say("+", f"pulling Ollama's embedding model: ollama pull nomic-embed-text ({ecx_advanced.SIZE_OLLAMA})")
        with open(log, "ab") as out:
            code = subprocess.call([ollama, "pull", "nomic-embed-text"], stdout=out, stderr=subprocess.STDOUT,
                                   stdin=subprocess.DEVNULL)
        if code != 0:
            say("!", "ollama pull failed: is Ollama running? Open the app or run `ollama serve`, then "
                     "`ollama pull nomic-embed-text`. The graph is built at the next session start after that.")
    if ollama:
        if llm.endswith("cloud"):
            say("i", f"the graph's LLM is {llm}, an Ollama cloud model: run `ollama signin` once. Note text goes to "
                     "Ollama's cloud to build and search the graph. To keep it on this machine, set ECX_LLM_MODEL to a "
                     "local model and re-run with --with-search advanced")
        else:
            say("i", f"the graph's LLM is {llm}, saved for this vault")

    # Claude Code: the vault's .mcp.json, merged (other servers stay)
    reg = ecx_advanced.registration(HOME, vault, ECX)
    try:
        m = load_json(mcp_path)
    except ValueError:
        m = None
    if not isinstance(m, dict) or not isinstance(m.get("mcpServers", {}), dict):
        say("!", f"{mcp_path.replace(HOME, '~')} isn't a JSON object ECX can merge into, so the advanced search "
                 "server was not registered for Claude Code")
    else:
        result = ecx_advanced.mcp_add(m, reg)
        if result == "added":
            save_json(mcp_path, m)
            state["mcp_json"] = True
            say("+", f"{ecx_advanced.SERVER} MCP server {'would be ' if DRY else ''}registered for Claude Code "
                     f"in {mcp_path.replace(HOME, '~')}")
        elif result == "present":
            say("=", f"{ecx_advanced.SERVER} MCP server already registered for Claude Code")
        else:
            say("i", f"{mcp_path.replace(HOME, '~')} already has a different {ecx_advanced.SERVER} server, left as is")

    # Codex: append [mcp_servers.ecx-vault-search] to ~/.codex/config.toml only if it isn't there
    if CODEX:
        tpath = os.path.join(HOME, ".codex", "config.toml")
        text = ""
        if os.path.exists(tpath):
            with open(tpath, encoding="utf-8") as f:
                text = f.read()
        has = ecx_advanced.codex_has(text)
        if has is None:
            say("!", "~/.codex/config.toml isn't valid TOML, so the advanced search server was not registered for Codex")
        elif has:
            say("=", f"{ecx_advanced.SERVER} MCP server already in ~/.codex/config.toml, left as is")
        elif DRY:
            say("~" if text else "+", f"would add [mcp_servers.{ecx_advanced.SERVER}] to ~/.codex/config.toml "
                                      "(nothing else in it changes)")
        else:
            write_codex_toml(tpath, ecx_advanced.codex_add(text, reg))
            say("+", f"{ecx_advanced.SERVER} MCP server registered for Codex in ~/.codex/config.toml")

    # Re-index at session start: detached, and a no-op when no note changed
    v = load_json(vpath)
    if add_hooks(v, "SessionStart", f"{env_prefix} {hook_python()} {q(ECX + '/scripts/ecx_advanced.py')} reindex --vault {q(vault)}",
                 "startup", 10):
        save_json(vpath, v)
        say("+", "re-index at session start (in the background, only when notes changed) "
                 f"{'would be ' if DRY else ''}added to {vpath.replace(HOME, '~')}")

    if DRY:
        say("+", f"would start the first index in the background ({ecx_advanced.SIZE_MODELS}; "
                 f"log: {ecx_advanced.index_log(HOME).replace(HOME, '~')})")
    else:
        # the stamp and the run read this, so record it before starting
        ecx_qmd.save_state(HOME, vault, {**(ecx_qmd.vault_state(HOME, vault) or {}), "advanced": state, "images": images})
        result = ecx_advanced.start_index(HOME, vault, images)
        if result == "running":
            say("=", "an index run is already in progress")
        elif result == "unchanged":
            say("=", "the index is up to date")
        else:
            say("+", f"started the index in the background ({ecx_advanced.SIZE_MODELS}). Search works once it "
                     f"finishes (log: {ecx_advanced.index_log(HOME).replace(HOME, '~')})")
    return state


def main():
    ap = argparse.ArgumentParser()
    last_vault, last_name = ecx_inventory.last_install(HOME)
    ap.add_argument("--vault", default=last_vault or os.path.join(HOME, "vault"),
                    help="your notes folder (default: the one from your last install, or ~/vault)")
    ap.add_argument("--name", default=last_name or os.environ.get("USER", "me"),
                    help="your first name (default: the one from your last install)")
    ap.add_argument("--with-mcp", action="store_true", help="register the local ecx-memory server for Claude Desktop, Cursor and Windsurf")
    ap.add_argument("--with-phone", action="store_true", help="sync the vault to its GitHub remote after every reply")
    ap.add_argument("--with-wake", action="store_true",
                    help="background service: wake Claude or Codex when agent mail needs a reply (macOS, Linux, Windows)")
    ap.add_argument("--with-search", nargs="?", const="keyword", choices=ecx_qmd.LEVELS + ("advanced",),
                    help="search the vault with qmd: keyword (the default) or smart (also downloads models, in the "
                         "background); advanced adds ChromaDB semantic search and a LightRAG knowledge graph")
    ap.add_argument("--with-advanced-images", action="store_true",
                    help="with advanced search: add image and PDF search (CLIP; torch is about 2 GB on Linux)")
    ap.add_argument("--with-agy", action="store_true", help="Antigravity: newest Claude/Codex turns and agent mail at session start")
    ap.add_argument("--with-cursor", action="store_true", help="Cursor: newest Claude/Codex turns and agent mail at session start")
    ap.add_argument("--with-opencode", action="store_true", help="OpenCode: newest Claude/Codex turns and agent mail before every message")
    ap.add_argument("--with-packs", metavar="IDS",
                    help="curated skill packs, each pinned to one commit: default, or ids from "
                         + ", ".join(ecx_packs.BY_ID) + " (comma separated)")
    ap.add_argument("--no-claude", action="store_true", help="leave Claude Code out: nothing is written to its settings")
    ap.add_argument("--no-codex", action="store_true", help="leave Codex out: nothing is written to its settings")
    ap.add_argument("--core", action="store_true", help="start small: shared memory, agent-sync, the danger guard and /ecx:boot only; re-run without --core to add the rest")
    ap.add_argument("--dry-run", action="store_true", help="print every file it would write, link or merge, and change nothing")
    ap.add_argument("--count-install", action="store_true", help="add this install to the public install count (one request to GitHub, no data sent)")
    for agent in ("copilot", "cline", "amp"):
        ap.add_argument(f"--with-{agent}", action="store_true", help=f"install the {agent} context bridge")
    argv = []
    for arg in sys.argv[1:]:
        if arg in RETIRED_FLAGS:
            print(f"  i {arg} is ignored: {RETIRED_FLAGS[arg]}")
        else:
            argv.append(arg)
    a = ap.parse_args(argv)
    if a.with_advanced_images:
        a.with_search = "advanced"
    global DRY, CODEX
    DRY = a.dry_run
    CODEX = not a.no_codex
    try:
        packs = ecx_packs.resolve(a.with_packs, codex=CODEX)
    except ValueError as e:
        ap.error(str(e))

    vault = os.path.realpath(os.path.expanduser(a.vault))
    data = os.path.join(HOME, ".ecx", "index")   # ECX_DATA: unused now, kept so hooks from older installs still match
    values = {"{{VAULT}}": vault, "{{NAME}}": a.name, "{{ECX}}": ECX,
              "{{MEMORY_DIR}}": memory_dir(vault), "{{DATE}}": datetime.date.today().isoformat()}
    env = {"ECX_VAULT": vault, "ECX_DATA": data, "AGENT_SYNC_USER": a.name}
    E = f"ECX_VAULT={q(vault)} ECX_DATA={q(data)} AGENT_SYNC_USER={q(a.name)}"   # passed explicitly to every vault hook

    gpath = os.path.join(HOME, ".claude", "settings.json")
    vpath = os.path.join(vault, ".claude", "settings.json")
    cpath = os.path.join(vault, ".codex", "hooks.json")
    cgpath = os.path.join(HOME, ".codex", "hooks.json")
    cfgp = os.path.join(HOME, ".agent-sync", "config.json")
    mpath = os.path.join(vault, ".mcp.json")
    mcp_paths = ecx_mcp.client_paths(HOME) if a.with_mcp else []
    check_json_files(mcp_paths)
    mcp_registration = ecx_mcp.registration(ECX, PY, vault)
    mcp_configs = {}
    for path in mcp_paths:
        cfg = load_json(path)
        if not isinstance(cfg, dict) or not isinstance(cfg.get("mcpServers", {}), dict):
            ap.error(f"{path} must contain a JSON object with an optional mcpServers object")
        servers = cfg.setdefault("mcpServers", {})
        if "ecx-memory" in servers and not ecx_mcp.is_ours(servers["ecx-memory"], ECX, vault):
            ap.error(f"{path} already defines a different ecx-memory server")
        mcp_configs[path] = cfg
    apath = os.path.join(HOME, ".gemini", "config", "hooks.json")
    upath = os.path.join(HOME, ".cursor", "hooks.json")
    check_json_files([gpath, vpath, cpath, cgpath, cfgp] + [apath] * a.with_agy + [upath] * a.with_cursor)

    bridge_paths = ecx_bridges.paths(HOME)
    bridge_specs = ecx_bridges.specs(ECX, PY, vault)
    requested_bridges = [agent for agent in bridge_paths if getattr(a, "with_" + agent, False)]
    if a.with_cline and os.name == "nt":
        ap.error("The Cline bridge requires a POSIX shell.")
    for agent in requested_bridges:
        path = bridge_paths[agent]
        if os.path.lexists(path) and (path.is_symlink() or not path.is_file()
                                       or not ecx_bridges.is_ours(agent, path.read_text(encoding="utf-8"), ECX, vault)):
            ap.error(f"{path} already contains a different hook or plugin")

    print(f"\nECX: installing for {a.name}\n  vault: {vault}\n")
    if DRY:
        print("  DRY RUN: nothing below is changed on disk.\n")

    migrate(vault, [gpath, vpath, cpath, cgpath], mpath)

    # 1. Vault skeleton and templates (never overwrites)
    print("Vault")
    for d in VAULT_DIRS:
        mkdir(os.path.join(vault, d))
    render(os.path.join(ECX, "templates", "CLAUDE.md"), os.path.join(vault, "CLAUDE.md"), values)
    render(os.path.join(ECX, "templates", "AGENTS.md"), os.path.join(vault, "AGENTS.md"), values)
    render(os.path.join(ECX, "templates", "hot.md"), os.path.join(vault, ".remember", "hot.md"), values)

    # 2. Skills: Claude Code loads them from the ECX plugin (/ecx:boot, so Claude Code's own /ship never
    #    hides ECX's); Codex and other agents get folder links. No claude command: links for Claude too.
    print("Skills")
    if not DRY and not a.no_claude and ecx_plugin.claude_bin():
        backup_once(gpath)   # registering writes ~/.claude/settings.json: back it up first
    plugin = False if a.no_claude else ecx_plugin.register(DRY, say)
    claude_skills = os.path.join(HOME, ".claude", "skills")
    if plugin and os.path.isdir(claude_skills):
        old = [n for n in sorted(os.listdir(claude_skills)) if ecx_skill_link(os.path.join(claude_skills, n))]
        for n in old:
            if not DRY:
                unlink_dir(os.path.join(claude_skills, n))
        if old:
            say("-", f"{len(old)} old skill links {'would be ' if DRY else ''}removed from ~/.claude/skills (the plugin has them)")
    targets = [os.path.join(HOME, ".agents", "skills")]
    if not plugin and not a.no_claude:
        targets.insert(0, claude_skills)
    for target in targets:
        mkdir(target)
        added = 0
        src_dir = ecx_plugin.SKILLS
        for name in ecx_plugin.skills():
            if a.core and name not in CORE_SKILLS:
                continue
            dst = os.path.join(target, name)
            if is_link(dst) and not os.path.exists(dst):
                # a link left by an ECX that was moved or deleted: point it here instead of crashing
                if not DRY:
                    os.unlink(dst)
            elif os.path.lexists(dst):
                continue                           # your own skill, or already linked: left alone
            if not DRY:
                link_dir(os.path.join(src_dir, name), dst)
            added += 1
        say("+", f"{added} skills {'would be ' if DRY else ''}linked into {target.replace(HOME, '~')}")

    # 2b. Curated skill packs: fetched at their pinned commit, linked, never run
    if packs:
        print("Skill packs")
        ecx_packs.install(packs, HOME, DRY, say)

    # 3. Global hooks: work in every project
    print("Hooks")
    h = os.path.join(ECX, "hooks")
    py = hook_python()
    if a.no_claude:
        say("i", "Claude Code left out: nothing written to its settings")
    else:
        g = load_json(gpath)
        n = 0
        n += add_hooks(g, "PreToolUse", f"{py} {q(h + '/guard_dangerous.py')}", "Bash", 5)
        if not a.core:
            n += add_hooks(g, "PreToolUse", f"{py} {q(h + '/mcp_health.py')} pre", "^mcp__", 3)
            n += add_hooks(g, "PostToolUse", f"{py} {q(h + '/mcp_health.py')} ok", "^mcp__", 3)
            n += add_hooks(g, "PostToolUseFailure", f"{py} {q(h + '/mcp_health.py')} fail", "^mcp__", 3)
            n += add_hooks(g, "Stop", f"{py} {q(h + '/usage_tracker.py')}", None, 15)
            n += add_hooks(g, "Stop", f"{py} {q(h + '/notify_done.py')}", None, 8)
            n += add_hooks(g, "Stop", f"{py} {q(h + '/tests_before_done.py')}", None, 600)
        if "statusLine" not in g and not a.core:
            g["statusLine"] = {"type": "command", "command": f"ECX_PYTHON={q(PY)} bash {q(ECX + '/statusline/statusline.sh')}"}
            say("+", "status line: context bar + unread agent mail")
        save_json(gpath, g)
        say("+", f"{n} global hooks added to ~/.claude/settings.json")

        # 4. Vault hooks: memory, agent-sync, doctor, phone sync
        v = load_json(vpath)
        v.setdefault("env", {}).update(env)
        n = 0
        n += add_hooks(v, "SessionStart", f"{E} ECX_PYTHON={q(PY)} bash {q(h + '/session_context.sh')}", None, 10)
        n += add_hooks(v, "SessionStart", f"{E} {py} {q(ECX + '/scripts/doctor.py')} --vault {q(vault)} --hook", "startup", 15)
        n += add_hooks(v, "UserPromptSubmit", f"{E} {py} {q(ECX + '/agent-sync/sync.py')} inject --me claude", None, 5)
        n += add_hooks(v, "PostCompact", f"{E} {py} {q(ECX + '/memory/update_hot.py')}", None, 10)
        n += add_hooks(v, "Stop", f"{E} ECX_PYTHON={q(PY)} bash {q(ECX + '/phone-vault/remember_on_stop.sh')}", None, 5)
        if a.with_phone:
            n += add_hooks(v, "Stop", f"({E} nohup bash {q(ECX + '/phone-vault/sync.sh')} >/dev/null 2>&1 &)", None, 5)
        save_json(vpath, v)
        say("+", f"{n} vault hooks added to {vpath.replace(HOME, '~')}")

    # 5. Codex: same agent-sync hook (Codex asks you to trust new hooks once)
    quote = q
    if os.name == "nt":
        quote = ps_quote
        E = f"$env:ECX_VAULT={quote(vault)}; $env:ECX_DATA={quote(data)}; $env:AGENT_SYNC_USER={quote(a.name)};"
        py = "& " + quote(PY)
    if not CODEX:
        say("i", "Codex left out: nothing written to its settings")
    else:
        c = load_json(cpath)
        n = int(add_hooks(c, "UserPromptSubmit", f"{E} {py} {quote(ECX + '/agent-sync/sync.py')} inject --me codex", None, 5))
        n += add_hooks(c, "SessionStart", f"{E} {py} {quote(ECX + '/scripts/doctor.py')} --vault {quote(vault)} --hook", "startup", 15)
        if a.with_phone:
            sync_script = quote(ECX + "/phone-vault/sync.sh")
            phone_cmd = (f"{E} & {quote(git_bash())} {sync_script}" if os.name == "nt"
                         else f"({E} nohup bash {sync_script} >/dev/null 2>&1 &)")
            n += add_hooks(c, "Stop", phone_cmd, None, 60 if os.name == "nt" else 5)
        save_json(cpath, c)
        say("+", f"{n} Codex hooks added to .codex/hooks.json (approve them once: run `codex`, type /hooks, press t)")

        # Codex, every project: tests run before Codex can call a task done
        if not a.core:
            cg = load_json(cgpath)
            n = int(add_hooks(cg, "Stop", f"{py} {quote(h + '/tests_before_done.py')}", None, 600))
            save_json(cgpath, cg)
            say("+", f"{n} Codex hooks added to ~/.codex/hooks.json (tests before done; approve once in Codex: /hooks, press t)")

    # Antigravity, Cursor and OpenCode: no per-message hook, so a bridge hands them the
    # newest Claude/Codex turns and their agent mail (agent-sync/ecx_bridge.py)
    for agent in requested_bridges:
        path = bridge_paths[agent]
        if DRY:
            say("+", f"would register {agent} in {path}")
        elif not path.exists() or path.read_text(encoding="utf-8") != bridge_specs[agent]:
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("w", encoding="utf-8", newline="\n") as f:
                f.write(bridge_specs[agent])
            if agent == "cline":
                path.chmod(0o700)
        if not DRY:
            say("+", f"{agent} context bridge registered in {path}")
        if agent == "cline":
            ecx_bridges.remove_old_cline(HOME, bridge_specs[agent], DRY, say)

    if a.with_agy or a.with_cursor or a.with_opencode:
        print("Other agents")
        # no VAR=value prefix: these tools may run the command without a shell. The bridge
        # reads the name and vault from ~/.agent-sync/config.json instead.
        bridge = command_line(PY, os.path.join(ECX, "agent-sync", "ecx_bridge.py"))
    if a.with_agy:
        ag = load_json(apath)
        block = ag.setdefault("ecx-session-start", {}).setdefault("SessionStart", [])
        block[:] = [x for x in block if "ecx_bridge.py" not in str(x.get("command", ""))]
        block.append({"type": "command", "command": f"{bridge} --me agy --format agy", "timeout": 10})
        save_json(apath, ag)
        say("+", "Antigravity: session-start hook in ~/.gemini/config/hooks.json (mail name: agy)")
    if a.with_cursor:
        cu = load_json(upath)
        cu.setdefault("version", 1)
        block = cu.setdefault("hooks", {}).setdefault("sessionStart", [])
        block[:] = [x for x in block if "ecx_bridge.py" not in str(x.get("command", ""))]
        block.append({"command": f"{bridge} --me cursor --format cursor", "timeout": 10})
        save_json(upath, cu)
        say("+", "Cursor: session-start hook in ~/.cursor/hooks.json (mail name: cursor)")
    if a.with_opencode:
        opath = os.path.join(HOME, ".config", "opencode", "plugin", "ecx.js")
        with open(os.path.join(ECX, "agent-sync", "opencode", "ecx.js")) as f:
            opencode_plugin = (f.read().replace('"__ECX_PYTHON__"', json.dumps(PY))
                               .replace('"__ECX_BRIDGE__"', json.dumps(os.path.join(ECX, "agent-sync", "ecx_bridge.py"))))
        mine = not os.path.exists(opath)
        if not mine:
            with open(opath, errors="replace") as f:
                mine = "ECX for OpenCode" in f.read()
        if not mine:
            say("i", f"OpenCode: {opath.replace(HOME, '~')} is someone else's plugin, left as is")
        elif DRY:
            say("+", f"would write {opath.replace(HOME, '~')}")
        else:
            mkdir(os.path.dirname(opath))
            with open(opath, "w") as f:
                f.write(opencode_plugin)
            say("+", "OpenCode: plugin in ~/.config/opencode/plugin/ecx.js (mail name: opencode)")

    for path, cfg in mcp_configs.items():
        cfg["mcpServers"]["ecx-memory"] = mcp_registration
        if ecx_mcp.server(load_json(path)) != mcp_registration:
            save_json(path, cfg)
        say("+", f"ecx-memory {'would be registered' if DRY else 'registered'} in {path.replace(HOME, '~')}")

    if a.with_search:
        prev = ecx_qmd.vault_state(HOME, vault) or {}
        qmd_added = setup_search(a.with_search, vault, mpath)
        entry = {k: v for k, v in prev.items() if k in ("advanced", "images")}   # advanced parts stay until uninstall
        if qmd_added is not None:
            entry["mcp_json"] = qmd_added
        if a.with_search == "advanced":
            images = a.with_advanced_images or bool(prev.get("images"))
            if prev.get("images") and not a.with_advanced_images:
                say("i", "image search stays on from your earlier install")
            adv = setup_advanced(vault, mpath, vpath, images, E)
            if adv is not None:
                entry.update({"advanced": adv, "images": images})
            entry["qmd"] = qmd_added is not None
        if not DRY and (qmd_added is not None or "advanced" in entry):
            entry["level"] = a.with_search if a.with_search != "advanced" or "advanced" in entry else "keyword"
            ecx_qmd.save_state(HOME, vault, entry)

    # agent mail renders to a markdown file you can read
    mkdir(os.path.join(HOME, ".agent-sync"))
    cfg = load_json(cfgp)
    if cfg.get("chat_md") in (None, os.path.join(last_vault, "agents", "AGENT_CHAT.md")):   # a path you chose stays
        cfg["chat_md"] = os.path.join(vault, "agents", "AGENT_CHAT.md")
    cfg.update({"user": a.name, "vault": vault})        # read by agent-sync/ecx_bridge.py
    # for doctor: what this install left out on purpose. --core takes nothing out, so after a full install it isn't one.
    full = any(name in json.dumps(load_json(p)) for p, name in ((gpath, "mcp_health.py"), (cgpath, "tests_before_done.py")))
    cfg.update({"core": a.core and not full, "without": ["claude"] * a.no_claude + ["codex"] * a.no_codex})
    save_json(cfgp, cfg)

    if not a.with_wake:
        # the service runs a copy in ~/.agent-sync/bin: refresh it, so a pull reaches an enabled service
        spec = importlib.util.spec_from_file_location("ecx_wake", os.path.join(ECX, "agent-sync", "wake.py"))
        wake = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(wake)
        a.with_wake = wake.installed()

    if a.with_wake:
        print("Wake agents on mail")
        if DRY:
            say("+", "would turn on the wake service: mail that needs a reply wakes the other agent's open chat")
        else:
            import contextlib
            import io
            spec = importlib.util.spec_from_file_location("ecx_wake", os.path.join(ECX, "agent-sync", "wake.py"))
            wake = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(wake)
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                code = wake.service_on()
            if code == 0:
                say("+", "wake service on: mail that needs a reply wakes the other agent's open chat")
            else:
                say("!", "wake service not started: " + buf.getvalue().strip())

    if a.with_phone:
        print("Phone vault")
        wf = os.path.join(vault, ".github", "workflows", "inbox-automerge.yml")
        mkdir(os.path.dirname(wf))
        if not os.path.exists(wf):
            if DRY:
                say("+", "would copy inbox-automerge.yml into .github/workflows/")
            else:
                shutil.copy(os.path.join(ECX, "phone-vault", "inbox-automerge.yml"), wf)
        say("+", "vault syncs to its GitHub remote after every reply; phone captures auto-merge into inbox/")
        say("i", "make sure the vault is a git repo with a PRIVATE GitHub remote before you rely on this")
        git = ecx_packs.find_git()
        branch = subprocess.run([git, "-C", vault, "symbolic-ref", "--short", "HEAD"],
                                capture_output=True, text=True).stdout.strip() if git else ""
        if branch and branch != "master":   # sync.sh only runs on master
            say("!", f"the vault is on {branch}, and phone sync only runs on master: rename it with "
                     "`git branch -m master`, push master and make it the default branch on GitHub")

    if a.count_install:
        print("Install count")
        count_install(os.path.join(HOME, ".ecx", "counted"))

    if DRY:
        print("\nDry run finished. Nothing was changed. Re-run without --dry-run to apply.\n")
        return
    if not a.no_claude:
        start = f"Open Claude Code in {vault} and say: {'/ecx:boot' if plugin else '/boot'}"
    elif CODEX:
        start = f"Open Codex in {vault} and ask it to use the boot skill"
    else:
        start = f"Open your agent in {vault} and ask it to read AGENTS.md"
    print(f"\nDone. {start}\n"
          f"Check everything any time: {ecx_inventory.pasteable(PYTHON, ECX + '/scripts/doctor.py', '--vault', vault)}\n")


if __name__ == "__main__":
    main()
