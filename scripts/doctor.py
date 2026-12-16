#!/usr/bin/env python3
"""ECX doctor: check every moving part and say exactly how to fix what's broken.

    python3 scripts/doctor.py --vault ~/vault
    python3 scripts/doctor.py --vault ~/vault --hook    (SessionStart: silent when healthy)

Exists because silent failure is the real enemy: a nightly index job once
failed 120 nights in a row without anyone noticing. Run this, or let /daily do it.
Installed as a SessionStart hook for Claude Code and Codex, it runs quietly at the
start of every session and only speaks up when something is broken.
"""
import argparse
import contextlib
import io
import json
import os
import re
import shlex
import shutil
import socket
import subprocess
import sys
import time

if __package__:
    from . import ecx_search
else:
    import ecx_search

ECX = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOME = os.path.expanduser("~")
PYTHON = "python" if os.name == "nt" else "python3"
results = []
failures = []
_checks_log: list = []   # populated when --json is active


def check(ok, name, fix=""):
    results.append(ok)
    if not ok:
        failures.append((name, fix))
    _checks_log.append({"name": name, "ok": ok, "fix": fix if not ok else ""})
    print(f"  {'✓' if ok else '✗'} {name}" + ("" if ok or not fix else f"\n      fix: {fix}"))


def warn(name, note):
    _checks_log.append({"name": name, "ok": None, "note": note})
    print(f"  ! {name}\n      {note}")


def load(path):
    try:
        with open(path, encoding="utf-8") as f:   # settings files are UTF-8, whatever the system's default is
            return json.load(f)
    except Exception:
        return {}


def commands(cfg):
    return [h.get("command", "") for groups in cfg.get("hooks", {}).values() for g in groups for h in g.get("hooks", [])]


def hook_runs(cmds, script):
    """Whether this script has a hook, and the Python in front of it can start. Bash reads the command, so a
    Python path it would change (a space or backslashes without quotes) is as good as no hook."""
    for command in cmds:
        if script not in command:
            continue
        if ".py" not in command:
            return True
        try:
            words = shlex.split(command)
        except ValueError:   # a quote is never closed
            continue
        if shutil.which(next((w for w in words if not re.match(r"\w+=", w)), "")):   # NAME=value comes first
            return True
    return False


def port_open(port):
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=0.5):
            return True
    except OSError:
        return False


def last_update(path):
    """(days since the newest file changed, a readable timestamp), or (None, None) if empty."""
    newest = 0
    for d, _, files in os.walk(path):
        for f in files:
            newest = max(newest, os.path.getmtime(os.path.join(d, f)))
    if not newest:
        return None, None
    return (time.time() - newest) / 86400, time.strftime("%d %b %H:%M", time.localtime(newest))


def session_start(vault):
    """SessionStart hook: say nothing when healthy; otherwise warn the user and tell the agent."""
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            run(vault, quick=True)
    except Exception:
        return
    if not failures:
        return
    n = len(failures)
    head = f"ECX doctor: {n} thing{'s' if n > 1 else ''} to fix"
    lines = "\n".join(f"- {name}" + (f"\n  fix: {fix}" if fix else "") for name, fix in failures)
    print(json.dumps({
        "systemMessage": f"{head}\n{lines}",
        "hookSpecificOutput": {
            "hookEventName": "SessionStart",
            "additionalContext": f"{head} (checked at session start):\n{lines}\nMention this to the user in one or two "
                                 "lines at the start of your first reply, with the fix, then do what they asked.",
        },
    }))


def main():
    # Print UTF-8 (✓, ·, →). Windows defaults pipes to cp1252, which has none of them.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):  # None under pythonw
            stream.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--vault", default=os.environ.get("ECX_VAULT", os.path.join(HOME, "vault")))
    ap.add_argument("--hook", action="store_true", help="SessionStart mode: silent when healthy, a short warning when not")
    ap.add_argument("--json", action="store_true", help="Emit a JSON summary to stdout instead of human-readable text")
    a = ap.parse_args()
    vault = os.path.realpath(os.path.expanduser(a.vault))
    if a.hook:
        session_start(vault)
        return
    if a.json:
        # Suppress human-readable output; collect only structured data
        with contextlib.redirect_stdout(io.StringIO()):
            run(vault)
        passed = results.count(True)
        total = len(results)
        print(json.dumps({
            "checks": _checks_log,
            "passed": passed,
            "total": total,
            "ok": passed == total,
        }, indent=2))
        sys.exit(0 if passed == total else 1)
    print(f"\nECX doctor · vault: {vault}\n")
    run(vault)
    bad = results.count(False)
    print(f"\n{len(results) - bad}/{len(results)} checks passed" + ("" if not bad else f", {bad} to fix (see above)") + "\n")
    sys.exit(1 if bad else 0)


def run(vault, quick=False):
    """Every check. quick skips the ones that go over the network (for the session-start hook)."""
    data = ecx_search.data_dir(HOME, vault)
    print("Core")
    check(sys.version_info >= (3, 9), f"python {sys.version.split()[0]}", "install Python 3.9+")
    check(shutil.which("git") is not None, "git", "install git")
    check(os.path.isfile(os.path.join(vault, ".remember", "hot.md")), "hot.md (who you are, right now)", "run scripts/install.py")
    skills = os.listdir(os.path.join(ECX, "skills"))
    linked = [s for s in skills if os.path.exists(os.path.join(HOME, ".claude", "skills", s))]
    left_out = ()
    if linked == ["boot"]:   # install.sh --core links only /boot, and leaves these hooks out
        left_out = ("mcp_health.py", "usage_tracker.py", "notify_done.py", "auto_allow_reads.py", "tests_before_done.py",
                    "inbox_nudge.sh", "archive_now.sh")
        warn("small install (--core), without the other skills and hooks", "optional: run scripts/install.py to add them")
    else:
        check(len(linked) == len(skills), f"skills linked for Claude ({len(linked)}/{len(skills)})", "run scripts/install.py")
    pack = {s: os.path.join(HOME, ".claude", "skills", s) for s in sorted(os.listdir(os.path.join(ECX, "packs", "personal-os", "skills")))}
    moved = [s for s, link in pack.items() if os.path.lexists(link) and not os.path.exists(link)]   # linked while they were in skills/
    if moved:
        check(False, f"skills that moved to packs/personal-os ({', '.join(moved)})", "run scripts/install.py")

    print("Hooks")
    g = commands(load(os.path.join(HOME, ".claude", "settings.json")))
    for script in ("guard_dangerous.py", "mcp_health.py", "usage_tracker.py", "notify_done.py", "auto_allow_reads.py",
                   "tests_before_done.py"):
        if script not in left_out:
            check(hook_runs(g, script), f"global: {script}", "run scripts/install.py")
    v = commands(load(os.path.join(vault, ".claude", "settings.json")))
    for script, label in (("session_context.sh", "session context"), ("inbox_nudge.sh", "inbox nudge"), ("inject --me claude", "agent-sync"),
                          ("archive_now.sh", "session archive"), ("update_hot.py", "hot.md refresh after /compact"),
                          ("doctor.py", "session-start doctor")):
        if script not in left_out:
            check(hook_runs(v, script), f"vault: {label}", "run scripts/install.py")
    c = " ".join(commands(load(os.path.join(vault, ".codex", "hooks.json"))))
    check("--me codex" in c, "Codex: agent-sync", "run scripts/install.py, then in Codex: /hooks, press t")
    cg = " ".join(commands(load(os.path.join(HOME, ".codex", "hooks.json"))))
    if "tests_before_done.py" not in left_out:
        check("tests_before_done.py" in cg, "Codex: tests before done", "run scripts/install.py, then in Codex: /hooks, press t")

    print("Vault search")
    mcp = load(os.path.join(vault, ".mcp.json"))
    servers = mcp.get("mcpServers") if isinstance(mcp, dict) else None
    servers = servers if isinstance(servers, dict) else {}
    venv = ecx_search.interpreter(HOME)
    managed = [name for name, script in ecx_search.SERVERS.items()
               if ecx_search.generated(servers.get(name), script, HOME, vault)]
    fix = f"{PYTHON} scripts/install.py --with-search --vault {json.dumps(vault)}"
    if not managed:
        warn("search stack not installed for this vault", f"optional: {fix}")
    else:
        ready = os.path.isfile(venv) and all(servers[name]["command"] == venv for name in managed)
        check(ready and ecx_search.SERVERS.keys() <= servers.keys(), "MCP servers registered", fix)
    if managed and os.path.isfile(venv):
        for name, sub in (("meaning index (ChromaDB)", "chroma_db"), ("relationship graph (LightRAG)", "lightrag_db")):
            age, when = last_update(os.path.join(data, sub))
            check(age is not None and age < 2, f"{name}" + (f", updated {age:.1f} days ago ({when})" if age is not None else ", never built"),
                  f"run the matching vault-search/*ingest.py, and check its log in {data}")
        ollama = port_open(11434)
        check(ollama, "Ollama running (needed by the graph)", "open the Ollama app, or `ollama serve`")
        if ollama:
            try:
                tags = json.loads(subprocess.run(["curl", "-s", "-m", "3", "localhost:11434/api/tags"], capture_output=True, text=True).stdout)
                names = {m["name"].split(":")[0] for m in tags.get("models", [])}
                check("nomic-embed-text" in names, "embedding model pulled", "ollama pull nomic-embed-text")
            except Exception:
                warn("could not list Ollama models", "run: ollama list")

    print("Nightly jobs")
    cron = subprocess.run(["crontab", "-l"], capture_output=True, text=True).stdout if shutil.which("crontab") else ""
    if not shutil.which("crontab"):
        warn("crontab not installed, so no nightly jobs", "optional: install cron (e.g. apt install cron)")
    elif "vault-search/ingest.py" in cron:
        check(True, "nightly re-index scheduled")
    else:
        warn("nightly re-index not scheduled", f"optional: {PYTHON} scripts/install.py --with-cron")
    for log in ("ingest.log", "lightrag.log"):
        p = os.path.join(data, log)
        if os.path.exists(p):
            tail = open(p, errors="ignore").read()[-4000:]
            bad = re.findall(r"(Operation not permitted|Traceback|WARNING: \d+ docs FAILED|Unauthorized)", tail)
            check(not bad, f"{log}: last run clean", f"last run hit '{bad[-1] if bad else ''}'; read {p}")

    legacy = ecx_search.legacy_index(HOME)
    if not quick and os.path.isdir(legacy) and not ecx_search.same_path(data, legacy):
        warn("old shared index kept at ~/.ecx/index",
             "each vault now has its own index and rebuilds it on the next ingest; see docs/troubleshooting.md")

    print("Phone vault")
    remote = subprocess.run(["git", "-C", vault, "remote", "get-url", "origin"], capture_output=True, text=True).stdout.strip()
    if not remote:
        warn("no GitHub remote", "optional: push the vault to a PRIVATE repo, then install with --with-phone")
    else:
        check(True, f"remote: {remote}")
        gh = shutil.which("gh")   # run the gh found here: on Windows a bare "gh" can start a different one
        if gh and not quick:
            out = subprocess.run([gh, "repo", "view", remote, "--json", "isPrivate", "-q", ".isPrivate"], capture_output=True, text=True).stdout.strip()
            check(out == "true", "vault repo is private", "make the vault repo private: it holds your notes")
        phone_sync = "phone-vault/sync.sh" in " ".join(v + [c])
        if phone_sync and os.environ.get("ECX_ALLOW_PUBLIC_VAULT") != "1":
            # sync.sh confirms the repo is private through gh before every push, and skips the push if it can't
            signed_in = bool(gh) and subprocess.run([gh, "auth", "token"], capture_output=True).returncode == 0
            check(signed_in, "GitHub CLI signed in (sync checks the repo is private before each push)",
                  "install the GitHub CLI and run: gh auth login")
        log = os.path.join(HOME, ".vault-sync", "sync.log")
        if os.path.exists(log):
            last = open(log, errors="replace").read().strip().splitlines()[-1:] or [""]
            bad = ("CONFLICT", "failed", "skipped", "REFUSED")
            check(not any(w in last[0] for w in bad), f"last sync: {last[0][:60]}", f"read {log}")
        if phone_sync:
            # sync.sh only runs on master. On any other branch it logs "skip: not on master" and never syncs.
            branch = subprocess.run(["git", "-C", vault, "symbolic-ref", "--short", "HEAD"],
                                    capture_output=True, text=True).stdout.strip()
            check(branch == "master", "vault is on master (phone sync only runs there)",
                  f"the vault is on {branch or 'no branch'}: rename it with `git branch -m master` in the vault, push "
                  "master, and make it the default branch on GitHub")


if __name__ == "__main__":
    main()
