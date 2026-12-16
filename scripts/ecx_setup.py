#!/usr/bin/env python3
"""The engine behind the ECX app's setup wizard. Prints JSON only, so the app can draw each step.

  ecx_setup.py detect
      Which coding agents are installed. Checks only that a command, config folder or app exists;
      it reads no files.
  ecx_setup.py plan --vault PATH --mode new|open --agents claude,codex,agy [--phone] [--mcp]
      Checks the choice and does a dry run: every file the install would create, link or merge.
  ecx_setup.py run  --vault PATH --mode new|open --agents claude,codex,agy
      Runs the install and streams one JSON line per event: {"step", "status", "message"}.

new: PATH must not exist yet, or be an empty folder. open: PATH must be an existing folder; ECX adds
its files next to yours and never moves, renames, deletes or overwrites anything already there.
"""
import argparse
import json
import os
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


def emit(step, status, message):
    print(json.dumps({"step": step, "status": status, "message": message}), flush=True)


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
    if a.phone:
        args.append("--with-phone")
    if a.mcp:
        args.append("--with-mcp")
    cmd = [sys.executable, INSTALL] + args

    if a.cmd == "plan":
        r = subprocess.run(cmd + ["--dry-run"], capture_output=True, text=True, encoding="utf-8")
        changes = [ln.strip() for ln in r.stdout.splitlines() if ln.startswith("  ") and ln.strip()]
        print(json.dumps({"ok": r.returncode == 0, "vault": vault, "mode": a.mode, "agents": agents,
                          "changes": changes, "error": r.stderr.strip() or None}))
        return 0 if r.returncode == 0 else 1

    emit("check", "done", f"{'Creating' if a.mode == 'new' else 'Opening'} {vault}")
    code = stream(cmd)
    emit("done", "done" if code == 0 else "error",
         "ECX is set up." if code == 0 else f"Install stopped with exit code {code}.")
    return 0 if code == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
