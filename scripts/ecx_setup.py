#!/usr/bin/env python3
"""The engine behind the ECX app's setup wizard. Prints JSON only, so the app can draw each step.

  ecx_setup.py detect
      Which coding agents are installed. Checks only that a command, config folder or app exists;
      it reads no files.
  ecx_setup.py plan --vault PATH --mode new|open --agents claude,codex,agy [--phone] [--mcp]
                    [--search none|keyword|smart]
      Checks the choice and does a dry run: every file the install would create, link or merge,
      and (with --phone) the git and GitHub steps it would take. Nothing is run or changed.
  ecx_setup.py run  --vault PATH --mode new|open --agents claude,codex,agy [same options]
      Runs the install and streams one JSON line per event: {"step", "status", "message"}.

--search keyword|smart: vault search with qmd (smart also downloads models, in the background).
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
import json
import os
import re
import shutil
import subprocess
import sys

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
REQUIRED = ("claude", "codex")   # shared memory and agent mail are built on these two today


def home():
    return os.path.expanduser("~")


def detect(path_env=None, apps_dir="/Applications"):
    out = []
    for aid, (name, cmds, dirs, apps, _flag) in AGENTS.items():
        found = [f"command {c}" for c in cmds if shutil.which(c, path=path_env)]
        found += [f"folder ~/{d}" for d in dirs if os.path.isdir(os.path.join(home(), d))]
        found += [f"app {a}" for a in apps if os.path.isdir(os.path.join(apps_dir, a))]
        out.append({"id": aid, "name": name, "installed": bool(found), "found": found,
                    "required": aid in REQUIRED})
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
    git = shutil.which("git")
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
        steps.append("would check gh auth status (sign in with gh auth login if it fails)")
        steps.append(f"would create the PRIVATE GitHub repo {repo_name(vault)} (with a number added if the name is taken) "
                     "with gh repo create --private --source <vault> --push")
    return steps


def prepare_phone(vault):
    """Run the phone steps, emitting an event for each. Returns True when phone sync can go on."""
    git, gh = shutil.which("git"), shutil.which("gh")
    emit("phone", "started", "Preparing the vault repo for phone sync")
    if not git:
        emit("phone", "error", "git is not installed. Install git, then run setup again.", substep="git")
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
    if run_tool([gh, "auth", "status"]).returncode != 0:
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


def stream(cmd):
    """Run install.py and turn its output into events: section titles are steps, indented lines are progress."""
    step = "start"
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8")
    for raw in proc.stdout:
        line = raw.rstrip("\n")
        if not line.strip():
            continue
        if not line.startswith(" ") and not line.startswith("ECX:"):
            step = line.strip().lower()
            emit(step, "started", line.strip())
        else:
            emit(step, "progress", line.strip())
    return proc.wait()


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("detect")
    for name in ("plan", "run"):
        p = sub.add_parser(name)
        p.add_argument("--vault", required=True)
        p.add_argument("--mode", required=True, choices=["new", "open"])
        p.add_argument("--agents", default=",".join(REQUIRED))
        p.add_argument("--name")
        p.add_argument("--core", action="store_true")
        p.add_argument("--phone", action="store_true", help="sync the vault to its GitHub remote after every reply")
        p.add_argument("--mcp", action="store_true", help="register the memory server for Claude Desktop, Cursor and Windsurf")
        p.add_argument("--search", choices=["none", "keyword", "smart"], default="none",
                       help="search the vault with qmd: keyword, or smart (also downloads models in the background)")
    a = ap.parse_args(argv)

    if a.cmd == "detect":
        print(json.dumps({"agents": detect()}))
        return 0

    agents = [x for x in a.agents.split(",") if x]
    for r in REQUIRED:
        if r not in agents:
            agents.insert(0, r)
    try:
        vault, args = check(a.vault, a.mode, agents)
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
    if a.search != "none":
        args += ["--with-search", a.search]

    if a.cmd == "plan":
        cmd = [sys.executable, INSTALL] + args + (["--with-phone"] if a.phone else [])
        r = subprocess.run(cmd + ["--dry-run"], capture_output=True, text=True, encoding="utf-8")
        phone = phone_plan(vault) if a.phone else []
        changes = phone + [ln.strip() for ln in r.stdout.splitlines() if ln.startswith("  ") and ln.strip()]
        print(json.dumps({"ok": r.returncode == 0, "vault": vault, "mode": a.mode, "agents": agents,
                          "search": a.search, "phone": phone, "changes": changes, "error": r.stderr.strip() or None}))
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
