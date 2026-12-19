"""Fake qmd, npm, bun, gh, ollama, codex and python for tests, on a PATH of their own. Nothing real is installed or
contacted: each fake logs its argv (one JSON list per line) and keeps its state in a folder.
git is a thin wrapper around the real git, so repos are real but nothing is pushed anywhere.

Behaviour is set with environment variables:
  FAKE_GH_AUTH=1          gh auth status succeeds (otherwise it fails)
  FAKE_GH_STALE_OTHER=1   another account has a stale token: plain gh auth status fails, --active passes
  FAKE_GH_OLD=1           gh older than 2.40: gh auth status --active is an unknown flag
  FAKE_GH_PRIVATE=1       gh repo view --json isPrivate says private (otherwise public)
  FAKE_GH_TAKEN=a,b       repo names gh repo view finds (taken)
  FAKE_INSTALL_FAILS=1    npm / bun install fails
  FAKE_PIP_FAILS=1        python -m pip install fails
  FAKE_PY_VERSION=3.9     what python -c reports as its version (otherwise 3.12)
  FAKE_IMPORT_FAILS=1     any other python -c fails (doctor's import check)
  FAKE_OLLAMA_FAILS=1     ollama pull fails
  FAKE_CODEX_FAILS=1      codex queue fails

A fake named python3.12 (pass it as ECX_VENV_PYTHON) makes a fake venv with `-m venv DIR`: DIR's
python is this same fake, so pip installs and background index runs are only logged. Calls
from any fake python are logged under the name "python".
"""
import json
import os
import shutil
import stat
import sys
import unittest

SKIP_WINDOWS = unittest.skipIf(os.name == "nt", "the fake tools are POSIX scripts; Windows would need .cmd shims")

FAKE = r'''#!__PYTHON__
import json, os, shutil, subprocess, sys
name = os.path.basename(sys.argv[0])
if name.startswith("python"):
    name = "python"
args = sys.argv[1:]
state = os.environ["FAKE_STATE"]
with open(os.path.join(state, "calls.log"), "a") as f:
    f.write(json.dumps([name] + args) + "\n")
if name in ("npm", "bun"):
    if os.environ.get("FAKE_INSTALL_FAILS") == "1":
        sys.stderr.write("install failed\n")
        sys.exit(1)
    if args[:3] == ["install", "-g", "@tobilu/qmd"]:
        dst = os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])), "qmd")
        shutil.copy(os.path.abspath(sys.argv[0]), dst)
        os.chmod(dst, 0o755)
elif name == "qmd":
    path = os.path.join(state, "collections.json")
    cols = json.load(open(path)) if os.path.exists(path) else {}
    if args[:2] == ["collection", "list"]:
        for c, p in cols.items():
            print(f"{c} (qmd://{c}/) {p}")
    elif args[:2] == ["collection", "add"]:
        cols[args[args.index("--name") + 1]] = args[2]
    elif args[:2] == ["collection", "remove"]:
        cols.pop(args[2], None)
    json.dump(cols, open(path, "w"))
elif name == "python":
    if args[:1] == ["-c"]:
        if "version_info" in args[1]:
            print(os.environ.get("FAKE_PY_VERSION", "3.12"))
        else:
            sys.exit(1 if os.environ.get("FAKE_IMPORT_FAILS") == "1" else 0)
    elif args[:2] == ["-m", "venv"]:
        bindir = os.path.join(args[2], "bin")
        os.makedirs(bindir, exist_ok=True)
        shutil.copy(os.path.abspath(sys.argv[0]), os.path.join(bindir, "python"))
        os.chmod(os.path.join(bindir, "python"), 0o755)
    elif args[:3] == ["-m", "pip", "install"]:
        sys.exit(1 if os.environ.get("FAKE_PIP_FAILS") == "1" else 0)
elif name == "ollama":
    if args[:1] == ["pull"]:
        sys.exit(1 if os.environ.get("FAKE_OLLAMA_FAILS") == "1" else 0)
elif name == "gh":
    if args[:2] == ["auth", "status"]:
        active = "--active" in args[2:]
        if active and os.environ.get("FAKE_GH_OLD") == "1":
            sys.stderr.write("unknown flag: --active\n")
            sys.exit(1)
        if os.environ.get("FAKE_GH_STALE_OTHER") == "1":
            sys.exit(0 if active else 1)
        sys.exit(0 if os.environ.get("FAKE_GH_AUTH") == "1" else 1)
    if args[:2] == ["repo", "view"]:
        if args[2].startswith("-"):
            print(json.dumps({"isPrivate": os.environ.get("FAKE_GH_PRIVATE") == "1"}))
            sys.exit(0)
        sys.exit(0 if args[2] in os.environ.get("FAKE_GH_TAKEN", "").split(",") else 1)
    if args[:2] == ["repo", "create"]:
        src = args[args.index("--source") + 1]
        subprocess.run(["git", "-C", src, "remote", "add", "origin", f"https://github.com/someone/{args[2]}.git"],
                       check=True)
elif name == "claude":
    # plugin list/install/uninstall and marketplace list/add/remove, kept in plugins.json
    if os.environ.get("FAKE_CLAUDE_FAILS") == "1":
        sys.stderr.write("Error: claude failed\n")
        sys.exit(1)
    path = os.path.join(state, "plugins.json")
    st = json.load(open(path)) if os.path.exists(path) else {
        "plugins": [p for p in os.environ.get("FAKE_CLAUDE_PLUGINS", "").split(",") if p],
        "markets": json.loads(os.environ.get("FAKE_CLAUDE_MARKETS", "{}"))}
    off = os.environ.get("FAKE_CLAUDE_DISABLED", "").split(",")
    if args[:3] == ["plugin", "list", "--json"]:
        print(json.dumps([{"id": p, "enabled": p not in off, "scope": "user"} for p in st["plugins"]]))
    elif args[:4] == ["plugin", "marketplace", "list", "--json"]:
        print(json.dumps([{"name": n, "source": "directory", "path": d} for n, d in st["markets"].items()]))
    elif args[:3] == ["plugin", "marketplace", "add"]:
        st["markets"]["ecx"] = args[3]
    elif args[:3] == ["plugin", "marketplace", "remove"]:
        st["markets"].pop(args[3], None)
        st["plugins"] = [p for p in st["plugins"] if not p.endswith("@" + args[3])]   # its plugins go too
    elif args[:2] == ["plugin", "install"]:
        st["plugins"].append(args[2])
    elif args[:2] == ["plugin", "uninstall"]:
        st["plugins"].remove(args[2])
    json.dump(st, open(path, "w"))
    if args[:2] in (["plugin", "install"], ["plugin", "uninstall"]) or args[1:3] in (["marketplace", "add"],
                                                                                   ["marketplace", "remove"]):
        # like the real one: user settings, and it leaves the emptied keys behind
        sp = os.path.join(os.environ["HOME"], ".claude", "settings.json")
        cfg = json.load(open(sp)) if os.path.exists(sp) else {}
        if args[1] == "marketplace":
            markets = cfg.setdefault("extraKnownMarketplaces", {})
            markets.pop("ecx", None) if args[2] == "remove" else markets.__setitem__("ecx", {"source": args[3]})
        else:
            on = cfg.setdefault("enabledPlugins", {})
            on.pop(args[2], None) if args[1] == "uninstall" else on.__setitem__(args[2], True)
        os.makedirs(os.path.dirname(sp), exist_ok=True)
        json.dump(cfg, open(sp, "w"), indent=2)
elif name == "codex":
    if args[:1] == ["queue"]:
        if os.environ.get("FAKE_CODEX_FAILS") == "1":
            sys.stderr.write("Error: No active session found\n")
            sys.exit(1)
        print(f"Queued message m1 for thread {args[args.index('--thread') + 1]}.")
        sys.exit(0)
'''


class FakeTools:
    def __init__(self, root, tools=("qmd", "npm", "gh", "git")):
        self.bin = os.path.join(root, "fakebin")
        self.state = os.path.join(root, "fakestate")
        os.makedirs(self.bin)
        os.makedirs(self.state)
        for tool in tools:
            self.add(tool)

    def add(self, tool):
        path = os.path.join(self.bin, tool)
        if tool == "git":
            body = f'#!/bin/sh\nexec "{shutil.which("git")}" "$@"\n'
        else:
            body = FAKE.replace("__PYTHON__", sys.executable)
        with open(path, "w") as f:
            f.write(body)
        os.chmod(path, os.stat(path).st_mode | stat.S_IEXEC)

    def remove(self, tool):
        os.remove(os.path.join(self.bin, tool))

    def env(self, base):
        env = {**base, "PATH": self.bin, "FAKE_STATE": self.state,
               "GIT_AUTHOR_NAME": "Ada", "GIT_AUTHOR_EMAIL": "ada@example.com",
               "GIT_COMMITTER_NAME": "Ada", "GIT_COMMITTER_EMAIL": "ada@example.com"}
        env["ECX_OLLAMA_HOST"] = "http://127.0.0.1:9"   # nothing listens there: a real Ollama is never asked
        for k in ("XDG_CONFIG_HOME", "XDG_CACHE_HOME", "GH_TOKEN", "GITHUB_TOKEN", "FAKE_GH_AUTH", "FAKE_GH_STALE_OTHER", "FAKE_GH_OLD", "FAKE_GH_PRIVATE",
                  "FAKE_GH_TAKEN", "FAKE_INSTALL_FAILS", "ECX_VAULT", "ECX_DATA", "AGENT_SYNC_USER", "AGENT_SYNC_DIR",
                  "CLAUDE_CONFIG_DIR", "CODEX_HOME", "ECX_ALLOW_PUBLIC_VAULT", "ECX_VENV_PYTHON", "ECX_LLM_MODEL",
                  "ECX_EMBED_MODEL", "FAKE_PIP_FAILS", "FAKE_PY_VERSION", "FAKE_IMPORT_FAILS", "FAKE_OLLAMA_FAILS", "FAKE_CODEX_FAILS",
                  "ECX_PACKS_BASE_URL", "ECX_PACKS_PINS"):
            env.pop(k, None)
        return env

    def calls(self, tool=None):
        path = os.path.join(self.state, "calls.log")
        if not os.path.exists(path):
            return []
        with open(path) as f:
            out = [json.loads(line) for line in f if line.strip()]
        return [c for c in out if tool is None or c[0] == tool]

    def collections(self):
        path = os.path.join(self.state, "collections.json")
        if not os.path.exists(path):
            return {}
        with open(path) as f:
            return json.load(f)
