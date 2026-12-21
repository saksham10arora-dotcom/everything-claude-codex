#!/usr/bin/env python3
"""The engine behind the ECX app's setup wizard. Prints JSON only, so the app can draw each step.

  ecx_setup.py detect
      Which coding agents are installed. Checks only that a command, config folder or app exists;
      it reads no files.
  ecx_setup.py plan --vault PATH --mode new|open --agents claude,codex,agy [--phone] [--mcp]
                    [--search none|keyword|smart|advanced] [--images] [--packs ID,...|default|none]
      Checks the choice and does a dry run: every file the install would create, link or merge,
      and (with --phone) the git and GitHub steps it would take. Nothing is run or changed.
  ecx_setup.py run  --vault PATH --mode new|open --agents claude,codex,agy [same options]
      Runs the install and streams one JSON line per event: {"step", "status", "message"}.
      Adding a part later is the same run with --mode open and the extra flag: install only adds
      what is missing, so everything already installed stays as it is.
  ecx_setup.py status --vault PATH
      What is installed for this vault, as one JSON object {"vault", "parts": [{"id", "name",
      "installed", "detail", "removable"}]} (search also has "level"; each skill pack, id
      pack:<id>, also has "repo", "license" and "default"). Read-only: it changes nothing and goes
      over no network.
  ecx_setup.py remove --vault PATH --part ID [--dry-run]
      Removes one optional part and streams the same events as run, ending with step "done".
      Parts: agy, opencode, cursor, gemini, copilot, cline, amp, search, phone, mcp, personal_os,
      and pack:<id> for each skill pack.
      Only what ECX added goes (the same rules as the full uninstall). claude, codex and core go
      only with the full uninstall (./install.sh --uninstall).

--search keyword|smart: vault search with qmd (smart also downloads models, in the background).
--search advanced: qmd keyword search plus ChromaDB semantic search and a LightRAG knowledge graph
(through Ollama) in ~/.ecx/venv: about 480 MB of packages, then models in the background. --images
adds CLIP image and PDF search (torch: about 600 MB on macOS, 2 GB or more on Linux). The plan's
changes list the sizes.
--packs: the Optimize step. Curated third-party skill packs (superpowers, mattpocock, anthropic,
openai, wshobson, trailofbits), each fetched with git at one pinned commit into ~/.ecx/packs and
linked into the skills folders; nothing from a pack is run. default means superpowers, mattpocock,
anthropic and openai (openai because Codex is always set up). none, the default, adds no pack.
--phone: prepares the vault repo first. Not a git repo yet: git init (branch master, where phone
sync runs), a .gitignore for local clutter and secrets, and a first commit. No origin: creates a
PRIVATE GitHub repo with gh and pushes. An origin that is not private stops phone setup. Events
for this step use "step": "phone" and a "substep"; the statuses the app can act on are:
  done           the vault has a private GitHub remote; phone sync is installed
  needs_gh       the GitHub CLI (gh) is not installed: phone sync was skipped
  needs_login    gh is not signed in (run gh auth login): phone sync was skipped
  public_remote  origin is not a private GitHub repo: phone sync was refused
  error          a git or gh step failed (message says which): phone sync was skipped
Everything else is installed either way.

new: PATH must not exist yet, or be an empty folder. open: PATH must be an existing folder; ECX adds
its files next to yours and never moves, renames, deletes or overwrites anything already there.
"""
import argparse
import copy
import json
import os
import re
import shlex
import shutil
import subprocess
import sys

if __package__:
    from . import ecx_inventory, ecx_bridges, ecx_mcp, ecx_packs, ecx_plugin, ecx_qmd, uninstall
else:
    import ecx_bridges
    import ecx_inventory
    import ecx_mcp
    import ecx_packs
    import ecx_plugin
    import ecx_qmd
    import uninstall

ECX = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INSTALL = os.path.join(ECX, "scripts", "install.py")

# id: (name, commands on PATH, config folders under home, macOS app names, install.py flag or None)
AGENTS = {
    "claude": ("Claude Code", ["claude"], [".claude"], ["Claude.app"], None),
    "codex": ("Codex", ["codex"], [".codex"], ["Codex.app"], None),
    "agy": ("Antigravity", ["agy"], [".gemini/antigravity"], ["Antigravity.app"], "--with-agy"),
    "opencode": ("OpenCode", ["opencode"], [".config/opencode"], [], "--with-opencode"),
    "cursor": ("Cursor / Grok Build", ["cursor-agent", "grok"], [".cursor", ".grok"], ["Cursor.app"], "--with-cursor"),
    "gemini": ("Gemini CLI", ["gemini"], [], [], "--with-gemini"),
    "copilot": ("GitHub Copilot CLI", ["copilot"], [".copilot"], [], "--with-copilot"),
    "cline": ("Cline", ["cline"], [], [], "--with-cline"),
    "amp": ("Amp", ["amp"], [".config/amp"], [], "--with-amp"),
}
DEFAULT = ("claude", "codex")   # what plain `ecx_setup.py run` sets up; any agent can be left out


def home():
    return os.path.expanduser("~")


def detect(path_env=None, apps_dir="/Applications"):
    out = []
    for aid, (name, cmds, dirs, apps, _flag) in AGENTS.items():
        found = [f"command {c}" for c in cmds if shutil.which(c, path=path_env)]
        found += [f"folder ~/{d}" for d in dirs if os.path.isdir(os.path.join(home(), d))]
        found += [f"app {a}" for a in apps if os.path.isdir(os.path.join(apps_dir, a))]
        out.append({"id": aid, "name": name, "installed": bool(found), "found": found,
                    "required": False})   # kept for older apps: no agent is required any more
    return out


def check(vault, mode, agents):
    """Return (vault, install.py args) or raise ValueError with a message the app can show."""
    if not vault:
        raise ValueError("Pick a folder.")
    vault = os.path.realpath(os.path.expanduser(vault))
    if mode == "new":
        if os.path.exists(vault) and (not os.path.isdir(vault) or os.listdir(vault)):
            raise ValueError("That folder already has files in it. Choose Open folder to use it, or pick an empty one.")
    elif mode == "open":
        if not os.path.isdir(vault):
            raise ValueError("That folder does not exist. Choose Create new to make it.")
    else:
        raise ValueError("Mode must be new or open.")
    unknown = [a for a in agents if a not in AGENTS]
    if unknown:
        raise ValueError(f"Unknown agent: {', '.join(unknown)}")
    args = ["--vault", vault]
    args += [f"--no-{aid}" for aid in ("claude", "codex") if aid not in agents]
    for aid in agents:
        flag = AGENTS[aid][4]
        if flag:
            args.append(flag)
    return vault, args


def emit(step, status, message, **extra):
    print(json.dumps({"step": step, "status": status, "message": message, **extra}), flush=True)


# Phone: make the vault a git repo with a private GitHub remote before install adds phone sync.

GITIGNORE = [".obsidian/workspace*", ".DS_Store", "*.ecx-bak", "*.ecx-new", ".env", ".env.*", "*.env"]
BRANCH = "master"   # phone-vault/sync.sh only syncs master


def run_tool(args, cwd=None):
    try:
        return subprocess.run(args, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace",
                              env={**os.environ, "GH_PROMPT_DISABLED": "1", "GIT_TERMINAL_PROMPT": "0"})
    except OSError as e:
        return subprocess.CompletedProcess(args, 127, "", str(e))


def last_line(r):
    """The last line a tool printed, with anything that looks like a credential masked."""
    lines = (r.stderr or r.stdout or "").strip().splitlines()
    text = lines[-1] if lines else f"exit code {r.returncode}"
    text = re.sub(r"(https?://)[^/@\s]+@", r"\1", text)
    return re.sub(r"\b(gh[opusr]_|github_pat_)[A-Za-z0-9_]+", "***", text)[:200]


def clean_url(url):
    return re.sub(r"(https?://)[^/@\s]+@", r"\1", url)


def is_repo(vault):
    return os.path.exists(os.path.join(vault, ".git"))


def origin(vault, git):
    if not git or not is_repo(vault):
        return ""
    return run_tool([git, "-C", vault, "remote", "get-url", "origin"]).stdout.strip()


def repo_name(vault):
    base = re.sub(r"[^A-Za-z0-9._-]+", "-", os.path.basename(vault.rstrip("/\\"))).strip("-.") or "notes"
    return f"{base}-vault"


def phone_plan(vault):
    """What prepare_phone would do, from local, read-only checks only. Nothing is run on GitHub."""
    git = ecx_packs.find_git()
    steps = []
    if not is_repo(vault):
        steps.append(f"would run git init -b {BRANCH} in the vault (phone sync runs on {BRANCH})")
        steps.append("would add .gitignore lines for " + ", ".join(GITIGNORE) + " (only the missing ones)")
        steps.append("would commit the vault as the first commit")
    elif git and run_tool([git, "-C", vault, "rev-parse", "--verify", "-q", "HEAD"]).returncode != 0:
        steps.append("would commit the vault as the first commit")
    if origin(vault, git):
        steps.append("would check with gh repo view that origin is a PRIVATE repo, and refuse phone sync if it is not")
    else:
        steps.append("would check gh auth status --active (sign in with gh auth login if it fails)")
        steps.append(f"would create the PRIVATE GitHub repo {repo_name(vault)} (with a number added if the name is taken) "
                     "with gh repo create --private --source <vault> --push")
    return steps


def gh_signed_in(gh):
    """Whether gh's active account is signed in. Plain `gh auth status` fails when ANY account it knows
    has a stale token, even if the active one is fine; --active checks only that one. gh before 2.40
    has no --active, so then the plain check is the fallback."""
    r = run_tool([gh, "auth", "status", "--active"])
    if r.returncode != 0 and "unknown flag" in (r.stderr or "") + (r.stdout or ""):
        r = run_tool([gh, "auth", "status"])
    return r.returncode == 0


def prepare_phone(vault):
    """Run the phone steps, emitting an event for each. Returns True when phone sync can go on."""
    git, gh = ecx_packs.find_git(), shutil.which("gh")
    emit("phone", "started", "Preparing the vault repo for phone sync")
    if not git:
        emit("phone", "error", f"{ecx_packs.GIT_MISSING}, then run setup again.", substep="git")
        return False
    if not is_repo(vault):
        os.makedirs(vault, exist_ok=True)
        r = run_tool([git, "init", "-q", "-b", BRANCH, vault])
        if r.returncode != 0:
            emit("phone", "error", f"git init failed: {last_line(r)}", substep="git_init")
            return False
        emit("phone", "progress", f"Made the vault a git repo (branch {BRANCH})", substep="git_init")
    if run_tool([git, "-C", vault, "rev-parse", "--verify", "-q", "HEAD"]).returncode != 0:
        gi = os.path.join(vault, ".gitignore")
        have = []
        if os.path.exists(gi):
            with open(gi, encoding="utf-8", errors="replace") as f:
                have = [ln.strip() for ln in f]
        missing = [p for p in GITIGNORE if p not in have]
        if missing:
            with open(gi, "a", encoding="utf-8") as f:
                if have and have[-1] != "":
                    f.write("\n")
                f.write("# Added by ECX: local clutter and secrets never go to GitHub\n" + "\n".join(missing) + "\n")
            emit("phone", "progress", "Added to .gitignore: " + ", ".join(missing), substep="gitignore")
        wf = os.path.join(vault, ".github", "workflows", "inbox-automerge.yml")
        if not os.path.exists(wf):   # install adds it too; it has to be in the first push to work on the phone
            os.makedirs(os.path.dirname(wf), exist_ok=True)
            shutil.copy(os.path.join(ECX, "phone-vault", "inbox-automerge.yml"), wf)
        r = run_tool([git, "-C", vault, "add", "-A"])
        if r.returncode == 0:
            r = run_tool([git, "-C", vault, "commit", "-q", "--allow-empty", "-m", "First commit of the vault"])
        if r.returncode != 0:
            emit("phone", "error", f"The first commit failed: {last_line(r)}. If git asks who you are, run "
                 "git config --global user.name \"Your Name\" and git config --global user.email you@example.com",
                 substep="commit")
            return False
        emit("phone", "progress", "Committed the vault (first commit)", substep="commit")

    if not gh:
        emit("phone", "needs_gh", "Install the GitHub CLI (gh), then sign in with gh auth login. Phone sync was skipped.",
             substep="login")
        return False
    url = origin(vault, git)
    if not gh_signed_in(gh):
        emit("phone", "needs_login", "Sign in to GitHub: run gh auth login", substep="login")
        return False
    emit("phone", "progress", "GitHub CLI is signed in", substep="login")

    if url:
        r = run_tool([gh, "repo", "view", "--json", "isPrivate"], cwd=vault)
        try:
            private = json.loads(r.stdout).get("isPrivate") if r.returncode == 0 else None
        except ValueError:
            private = None
        if private is None:
            emit("phone", "error", f"Could not check that {clean_url(url)} is private: {last_line(r)}. "
                 "Phone sync was skipped.", substep="verify_private")
            return False
        if private is not True:
            emit("phone", "public_remote", f"{clean_url(url)} is not a private repo. Make it private on GitHub, "
                 "then run setup again. Phone sync was refused.", substep="verify_private")
            return False
        emit("phone", "done", f"The vault's remote {clean_url(url)} is private", substep="verify_private")
        return True

    base = repo_name(vault)
    name = base
    for n in range(2, 101):
        if run_tool([gh, "repo", "view", name, "--json", "name"]).returncode != 0:
            break
        name = f"{base}-{n}"
    else:
        emit("phone", "error", f"Every name from {base} to {base}-100 is taken on your GitHub account.",
             substep="create_repo")
        return False
    r = run_tool([gh, "repo", "create", name, "--private", "--source", vault, "--push"])
    if r.returncode != 0:
        emit("phone", "error", f"gh repo create failed: {last_line(r)}", substep="create_repo")
        return False
    emit("phone", "done", f"Created the private GitHub repo {name} and pushed the vault", substep="create_repo")
    return True


# install.py's closing lines: progress of the step "finish", not section titles of their own
FINISH = ("Done.", "Check everything", "Dry run finished")


def stream(cmd):
    """Run install.py and turn its output into events: section titles are steps, indented lines are progress."""
    step = "start"
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8")
    for raw in proc.stdout:
        line = raw.rstrip("\n")
        if not line.strip():
            continue
        if line.startswith(FINISH):
            step = "finish"
            emit(step, "progress", line.strip())
        elif not line.startswith(" ") and not line.startswith("ECX:"):
            step = line.strip().lower()
            emit(step, "started", line.strip())
        else:
            emit(step, "progress", line.strip())
    return proc.wait()


# Status and remove: the app's Setup page, after the first setup.

PART_NAMES = {"core": "ECX core", "search": "Vault search (qmd)", "phone": "Phone sync",
              "mcp": "Memory server (ecx-memory)", "wake": "Wake agents on mail",
              "personal_os": "Personal OS skills"}
GLOBAL_HOOKS = ("guard_dangerous.py", "mcp_health.py", "usage_tracker.py", "notify_done.py", "tests_before_done.py")
VAULT_FILES = ("CLAUDE.md", "AGENTS.md", os.path.join(".remember", "hot.md"))
FULL_UNINSTALL = "./install.sh --uninstall --vault"


def load_json(path):
    """A settings file as a dict, or {} when it is missing or not a JSON object."""
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def hook_commands(cfg):
    """Every hook command in a Claude or Codex settings dict, skipping anything not in the usual shape."""
    hooks = cfg.get("hooks")
    if not isinstance(hooks, dict):
        return []
    return [h.get("command", "") for groups in hooks.values() if isinstance(groups, list)
            for g in groups if isinstance(g, dict) and isinstance(g.get("hooks"), list)
            for h in g["hooks"] if isinstance(h, dict) and isinstance(h.get("command"), str)]


def would_strip(path, strip):
    """What uninstall's strip function would take out of a file, worked out on a copy."""
    return strip(copy.deepcopy(load_json(path)))


def command_args(command):
    """Inspect command arguments without running the hook or expanding shell expressions."""
    try:
        return shlex.split(command.lstrip(" ("))
    except ValueError:
        return []


def vault_sync(cfg, vault):
    """Recognize an existing vault's own Stop hook, never an unrelated sync.sh."""
    script = os.path.join(vault, "scripts", "vault-sync", "sync.sh")
    hooks = cfg.get("hooks")
    if not isinstance(hooks, dict) or not os.path.isfile(script):
        return False
    for command in hook_commands({"hooks": {"Stop": hooks.get("Stop")}}):
        args = command_args(command)
        if args and os.path.basename(args[0]) == "nohup":
            args = args[1:]
        if args and os.path.basename(args[0]) in ("bash", "sh"):
            args = args[1:]
        if args and args[0] == script:
            return True
    return False


def vault_bridge_paths(aid):
    """Look for the pre-installer bridge in the actual registration, not just a file on disk."""
    if aid == "agy":
        cfg = load_json(os.path.join(home(), ".gemini", "config", "hooks.json"))
        for group in cfg.values():
            entries = group.get("SessionStart") if isinstance(group, dict) else None
            if not isinstance(entries, list):
                continue
            for entry in entries:
                if not isinstance(entry, dict) or entry.get("type", "command") != "command":
                    continue
                cmd = entry.get("command")
                args = command_args(cmd) if isinstance(cmd, str) else []
                if (len(args) == 6 and args[2:] == ["--me", "agy", "--format", "agy"]
                        and re.fullmatch(r"python[0-9.]*", os.path.basename(args[0]))):
                    yield args[1]
    elif aid == "opencode":
        try:
            with open(uninstall.opencode_plugin(), encoding="utf-8", errors="replace") as f:
                plugin = f.read()
            if "ECX for OpenCode" in plugin:
                match = re.search(r"^\s*const\s+BRIDGE\s*=\s*(.+?)\s*;?\s*$", plugin, re.M)
                if match:
                    path = json.loads(match[1])
                    if isinstance(path, str):
                        yield path
        except (OSError, ValueError):
            return


def local_bridge(aid, vault):
    """Report vault-owned hooks separately so Setup never offers to remove or replace them."""
    suffix = os.path.join("scripts", "agent-sync", "ecx_bridge.py")
    paths = [p for p in vault_bridge_paths(aid) if p.endswith(os.sep + suffix)]
    if not paths:
        return None
    script = os.path.join(vault, suffix)
    if script not in paths:
        return False, "Bridge configured for a different vault"
    if not os.path.isfile(script):
        return False, "Vault bridge script missing"
    return True, "Using this vault’s existing bridge"


def agent_registered(aid, vault):
    """Whether an optional agent's bridge or hook is registered, by the rules uninstall removes it by."""
    h = home()
    if aid == "agy":
        return bool(would_strip(os.path.join(h, ".gemini", "config", "hooks.json"), uninstall.strip_agy))
    if aid == "cursor":
        return bool(would_strip(os.path.join(h, ".cursor", "hooks.json"), uninstall.strip_cursor))
    if aid == "opencode":
        return uninstall.is_ecx_opencode(uninstall.opencode_plugin())
    path = ecx_bridges.paths(h)[aid]
    if not path.is_file() or path.is_symlink():
        return False
    if aid == "gemini":
        hooks = load_json(str(path)).get("hooks")
        starts = hooks.get("SessionStart") if isinstance(hooks, dict) else None
        return isinstance(starts, list) and any(ecx_bridges.is_ours(aid, e, ECX, vault) for e in starts)
    return ecx_bridges.is_ours(aid, path.read_text(encoding="utf-8", errors="replace"), ECX, vault)


def remote_name(url):
    """host/owner/name from a git remote URL, with any credentials left out."""
    url = clean_url(url.strip())
    m = re.match(r"^[\w.+-]+://(?:[^/@]+@)?([^/:]+)(?::\d+)?/(.+?)(?:\.git)?/?$", url) \
        or re.match(r"^(?:[^@/]+@)?([^/:]+):(.+?)(?:\.git)?/?$", url)
    return f"{m.group(1)}/{m.group(2)}" if m else url


def status(vault):
    """Every part and whether it is installed for this vault. Reads files only; the one subprocess is
    git remote get-url, which changes nothing and goes over no network."""
    h = home()
    parts = []

    def part(pid, name, installed, detail, removable, **extra):
        parts.append({"id": pid, "name": name, "installed": bool(installed), "detail": detail,
                      "removable": removable, **extra})

    g = load_json(os.path.join(h, ".claude", "settings.json"))
    gcmds = " ".join(hook_commands(g))
    files = sum(os.path.isfile(os.path.join(vault, f)) for f in VAULT_FILES)
    claude_cfg = load_json(os.path.join(vault, ".claude", "settings.json"))
    global_guard = ecx_inventory.guard(g)
    guard = global_guard or ecx_inventory.guard(claude_cfg)
    scope = " (vault)" if guard and not global_guard else ""
    hooks = int(global_guard) + sum(s in gcmds for s in GLOBAL_HOOKS[1:])
    statusline = ecx_inventory.status_line(g) or ecx_inventory.status_line(claude_cfg)
    skills = ecx_plugin.skills()
    linked = sum(uninstall.points_into_ecx(os.path.join(h, ".claude", "skills", s)) for s in skills)
    available = ecx_inventory.skills_present(h, vault, skills)
    skill_note = ("skills: ECX plugin (/ecx:boot, ...)" if ecx_plugin.enabled(h)
                  else f"core skills {len(available)}/{len(skills)} available" if len(available) > linked
                  else f"core skills {linked}/{len(skills)} linked")
    part("core", PART_NAMES["core"], os.path.isfile(os.path.join(vault, VAULT_FILES[2])) and guard,
         f"vault files {files}/{len(VAULT_FILES)}, danger guard {'on' if guard else 'off'}{scope}, "
         f"global hooks {hooks}/{len(GLOBAL_HOOKS)}, status line {'on' if statusline else 'off'}, " + skill_note,
         False)

    v = " ".join(hook_commands(claude_cfg))
    codex_cfg = load_json(os.path.join(vault, ".codex", "hooks.json"))
    c = " ".join(hook_commands(codex_cfg))
    claude = "inject --me claude" in v
    part("claude", AGENTS["claude"][0], claude,
         "memory and agent mail hooks in the vault's .claude/settings.json" if claude else "not set up for this vault",
         False)
    codex = "--me codex" in c
    part("codex", AGENTS["codex"][0], codex,
         "agent mail hook in the vault's .codex/hooks.json (approve once in Codex: /hooks, press t)" if codex
         else "not set up for this vault", False)
    for aid in uninstall.OPTIONAL_AGENTS:
        local = local_bridge(aid, vault)
        if local is not None:
            part(aid, AGENTS[aid][0], *local, False)
            continue
        on = agent_registered(aid, vault)
        part(aid, AGENTS[aid][0], on, "bridge registered" if on else "not registered", True)

    state = ecx_qmd.vault_state(h, vault)
    level = state.get("level", "keyword") if state else "none"
    if level not in ecx_qmd.LEVELS + ("advanced",):
        level = "keyword"
    qmd = shutil.which("qmd") is not None
    if not state:
        detail = "off"
    elif level == "advanced":
        detail = ("advanced search (ChromaDB, LightRAG" + (", CLIP images" if state.get("images") else "") + ")"
                  + ("" if state.get("qmd") is False else " and qmd keyword search"))
    else:
        detail = f"{level} search with qmd" + ("" if qmd else ", but qmd is not on PATH")
    external = ecx_inventory.existing_search(load_json(os.path.join(vault, ".mcp.json")))
    if external and not state:
        part("search", "Vault search", True, "Configured in this vault: " + ", ".join(external),
             False, level="advanced")
    else:
        part("search", PART_NAMES["search"], state, detail, True, level=level if state else "none")

    phone = "phone-vault/sync.sh" in (v + " " + c).replace("\\", "/")
    url = origin(vault, ecx_packs.find_git())
    remote = remote_name(url) if url else ""
    existing = vault_sync(claude_cfg, vault) or vault_sync(codex_cfg, vault)
    if existing:
        detail = f"Existing vault sync to {remote}" if remote else "Vault sync configured, but no origin remote"
    elif phone:
        detail = f"syncs after every reply to {remote}" if remote else "sync hooks on, but the vault has no origin remote"
    else:
        detail = "off" + (f" (the vault's remote is {remote})" if remote else "")
    part("phone", PART_NAMES["phone"], phone or existing, detail, not existing)

    clients = [client_name(p) for p in ecx_mcp.client_paths(h) if ecx_mcp.is_ours(ecx_mcp.server(load_json(p)), ECX, vault)]
    part("mcp", PART_NAMES["mcp"], clients, "registered in " + ", ".join(clients) if clients else "not registered", True)

    wake = uninstall.wake_module()
    on = wake.installed()
    part("wake", PART_NAMES["wake"], on,
         ("on: the other agent's open chat is woken when mail needs a reply" + ("" if wake.is_running() else
          " (installed, not running right now)")) if on else "off: you are pinged instead", True)

    links = uninstall.personal_os_links()
    part("personal_os", PART_NAMES["personal_os"], links,
         f"{len(links)} skill link{'s' if len(links) != 1 else ''} into an ecx-personal-os checkout" if links
         else "no skill links into an ecx-personal-os checkout", True)

    parts.extend(ecx_packs.status_parts(h))
    return {"vault": vault, "parts": parts}


def client_name(path):
    p = path.replace("\\", "/")
    if "/.cursor/" in p:
        return "Cursor"
    if "windsurf" in p:
        return "Windsurf"
    return "Claude Desktop"


def remove(vault, part, dry):
    """Take one optional part out, streaming an event for every change. Returns the exit code."""
    names = {**{a: v[0] for a, v in AGENTS.items()}, **PART_NAMES,
             **{f"pack:{p['id']}": f"the {p['name']} skill pack" for p in ecx_packs.PACKS}}
    if part not in uninstall.PARTS:
        if part in names:
            emit("check", "error", f"{names[part]} can't be removed on its own: everything else is built on it. "
                 f"To remove ECX completely, run the full uninstall: {FULL_UNINSTALL} {json.dumps(vault)}")
        else:
            emit("check", "error", f"Unknown part: {part}. Parts that can be removed: {', '.join(uninstall.PARTS)}")
        emit("done", "error", "Nothing was removed.")
        return 2
    name = names[part]
    changes = []

    def out(sym, msg):
        if sym in "-~+":
            changes.append(msg)
            emit(part, "progress", msg)
        elif sym in "x!":
            emit(part, "warning", msg)
        else:
            emit(part, "progress", msg)

    emit(part, "started", f"{'Checking what removing' if dry else 'Removing'} {name}{' would change' if dry else ''}")
    uninstall.DRY, uninstall.OUT = dry, out
    try:
        uninstall.remove_part(part, vault)
    except (OSError, ValueError, subprocess.SubprocessError) as e:
        emit("done", "error", f"Removing {name} stopped: {e}")
        return 1
    finally:
        uninstall.DRY, uninstall.OUT = False, None
    if not changes:
        emit(part, "progress", f"Nothing of {name} was found to remove")
    if dry:
        emit("done", "done", "Dry run finished. Nothing was changed.")
    else:
        emit("done", "done", f"Removed {name}." if changes else f"{name} was not installed. Nothing was changed.")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("detect")
    p = sub.add_parser("status")
    p.add_argument("--vault", required=True)
    p = sub.add_parser("remove")
    p.add_argument("--vault", required=True)
    p.add_argument("--part", required=True)
    p.add_argument("--dry-run", action="store_true", help="report every change it would make, and change nothing")
    for name in ("plan", "run"):
        p = sub.add_parser(name)
        p.add_argument("--vault", required=True)
        p.add_argument("--mode", required=True, choices=["new", "open"])
        p.add_argument("--agents", default=",".join(DEFAULT))
        p.add_argument("--name")
        p.add_argument("--core", action="store_true")
        p.add_argument("--phone", action="store_true", help="sync the vault to its GitHub remote after every reply")
        p.add_argument("--mcp", action="store_true", help="register the memory server for Claude Desktop, Cursor and Windsurf")
        p.add_argument("--wake", action="store_true",
                       help="run the background service that wakes Claude or Codex when agent mail needs a reply")
        p.add_argument("--search", choices=["none", "keyword", "smart", "advanced"], default="none",
                       help="search the vault with qmd: keyword, or smart (also downloads models in the background); "
                            "advanced adds ChromaDB and LightRAG")
        p.add_argument("--images", action="store_true", help="with --search advanced: add CLIP image and PDF search")
        p.add_argument("--packs", default="none",
                       help="curated skill packs pinned to commits: ids from " + ", ".join(ecx_packs.BY_ID)
                            + " (comma separated), default, or none")
    a = ap.parse_args(argv)

    if a.cmd == "detect":
        print(json.dumps({"agents": detect()}))
        return 0
    if a.cmd in ("status", "remove"):
        vault = os.path.realpath(os.path.expanduser(a.vault))
        if a.cmd == "status":
            print(json.dumps(status(vault)))
            return 0
        return remove(vault, a.part, a.dry_run)

    agents = [x for x in a.agents.split(",") if x]
    try:
        vault, args = check(a.vault, a.mode, agents)
        packs = ecx_packs.resolve(a.packs, codex="codex" in agents)
    except ValueError as e:
        if a.cmd == "plan":
            print(json.dumps({"ok": False, "error": str(e)}))
        else:
            emit("check", "error", str(e))
        return 2
    if a.name:
        args += ["--name", a.name]
    if a.core:
        args.append("--core")
    if a.mcp:
        args.append("--with-mcp")
    if a.wake:
        args.append("--with-wake")
    if a.search != "none":
        args += ["--with-search", a.search]
    if a.images and a.search == "advanced":
        args.append("--with-advanced-images")
    if packs:
        args += ["--with-packs", ",".join(packs)]

    if a.cmd == "plan":
        cmd = [sys.executable, INSTALL] + args + (["--with-phone"] if a.phone else [])
        r = subprocess.run(cmd + ["--dry-run"], capture_output=True, text=True, encoding="utf-8")
        phone = phone_plan(vault) if a.phone else []
        changes = phone + [ln.strip() for ln in r.stdout.splitlines() if ln.startswith("  ") and ln.strip()]
        print(json.dumps({"ok": r.returncode == 0, "vault": vault, "mode": a.mode, "agents": agents,
                          "search": a.search, "packs": packs, "phone": phone, "wake": a.wake, "changes": changes, "error": r.stderr.strip() or None}))
        return 0 if r.returncode == 0 else 1

    emit("check", "done", f"{'Creating' if a.mode == 'new' else 'Opening'} {vault}")
    if a.phone and prepare_phone(vault):
        args.append("--with-phone")
    cmd = [sys.executable, INSTALL] + args
    code = stream(cmd)
    emit("done", "done" if code == 0 else "error",
         "ECX is set up." if code == 0 else f"Install stopped with exit code {code}.")
    return 0 if code == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
