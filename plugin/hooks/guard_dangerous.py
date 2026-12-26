#!/usr/bin/env python3
"""PreToolUse (Bash): block catastrophic shell commands, ask before risky ones.

Reads the command from stdin JSON (tool_input.command). Many guards online read
an environment variable that Claude Code never sets, so they silently allow
everything; this one is tested against the real hook payload.
"""
import json
import os
import re
import subprocess
import sys
import time

# Matches the short (-rf) and long (--recursive, --force) spellings of rm's options.
RM_OPTS = r"\brm\s+(-\S+\s+)*(-[a-zA-Z]*[rRf][a-zA-Z]*|--recursive|--force)\s+(-\S+\s+)*"
BLOCK = [
    (RM_OPTS + r"['\"]?(/|~/?|\$\{?HOME\}?/?|/\*|~/\*|\$\{?HOME\}?/\*)['\"]?(\s|$)",
     "deletes your whole disk or home folder"),
    (r"\bfind\s+(-\S+\s+)*(/|~|~/|\$HOME|\$HOME/|/\*|~/\*)(\s+.*)?\s+['\"]?-delete\b", "deletes your whole disk or home folder"),
    (r"\bmkfs(\.\w+)?\b", "formats a disk"),
    (r"\bdd\b.*\bof=/dev/(r?disk|sd|nvme)", "overwrites a raw disk"),
    (r"\bdiskutil\s+(quiet\s+)?(eraseDisk|eraseVolume|partitionDisk|zeroDisk|randomDisk|secureErase|reformat|apfs\s+(deleteContainer|deleteVolume|eraseVolume|deleteVolumeGroup))\b",
     "erases a disk"),
    (r":\(\)\s*\{\s*:\|:&\s*\};:", "is a fork bomb"),
    (r"\bchmod\s+(-R\s+)?777\s+(/|~|\$HOME)(\s|$)", "opens your whole system to everyone"),
]
ASK = [
    (r"\brm\s+-[a-zA-Z]*[rR][a-zA-Z]*f|\brm\s+-[a-zA-Z]*f[a-zA-Z]*[rR]"
     r"|\brm\s+(\S+\s+)*--recursive\b(\s+\S+)*\s+(-[a-zA-Z]*f|--force)\b"
     r"|\brm\s+(\S+\s+)*(-[a-zA-Z]*f|--force)\b(\s+\S+)*\s+(--recursive|-[a-zA-Z]*[rR])\b", "deletes files recursively"),
    (r"\b(curl|wget)\b[^|;&\n]*\|\s*(sudo\s+(-\S+\s+)*)?(\S*/)?(sh|bash|zsh)\b",
     "pipes a download straight into a shell"),
    (r"\bsudo\b", "runs as root"),
    (r"\bDROP\s+(TABLE|DATABASE)\b|\bTRUNCATE\s+TABLE\b", "deletes database data"),
    (r"\bchmod\s+(-R\s+)?777\b", "makes files writable by everyone"),
    (r"\brm[ \t]+(-[^\s;&|]+[ \t]+)*-[a-zA-Z]*f[a-zA-Z]*[ \t]+([^\s;&|]+[ \t]+)*['\"]?(~|\$\{?HOME\}?)/",
     "deletes files in your home folder"),
    (r"\b(rmdir|rd)\s+/s\b|\bRemove-Item\b[^;\n]*-Recurse\b", "deletes a folder and everything in it"),
    (r"\brsync\b[^;&|\n]*\s--delete", "deletes files at the destination that are not in the source"),
    (r"\bgit\s+stash\s+(drop|clear)\b", "deletes stashed work"),
    (r"\bgit\s+worktree\s+remove\b[^;&|\n]*\s(-f|--force)\b", "removes a worktree even with unsaved changes"),
]

# Commands that wipe data outside the repo: cloud resources, databases, volumes.
# Checked one statement at a time, so a dry run of one does not hide another.
# OPTS: options can come before the verb, as in "kubectl -n prod delete" or "terraform -chdir=infra destroy".
OPTS = r"(\s+-\S+(\s+[^-\s]\S*)?)*\s+"
INFRA = [
    (rf"\bterraform{OPTS}(destroy\b|apply\b.*\s-destroy\b)|\bpulumi{OPTS}destroy\b", "destroys cloud infrastructure"),
    (rf"\bkubectl{OPTS}delete\b|\bhelm{OPTS}(uninstall|delete)\b", "deletes Kubernetes resources"),
    (r"\baws\b.*\bs3\s+rm\b.*--recursive|\baws\b.*\bs3\s+rb\b|\baws\b.*\bs3\s+sync\b.*\s--delete\b"
     r"|\baws\b.*\b(terminate-instances|delete-[a-z-]+)\b|\b(gcloud|az)\b.*\bdelete\b", "deletes cloud resources"),
    (rf"\bprisma\s+migrate\s+reset\b|--force-reset\b|\balembic{OPTS}downgrade\s+base\b|\bsupabase\s+db\s+reset\b"
     r"|\b(rails|rake)\s+db:(drop|reset)\b|\bdropdb\b|\bredis-cli\b.*\bflush(all|db)\b", "wipes a database"),
    (r"\bDELETE\s+FROM\s+[\w.\"`]+\s*(;|'|\"|$)", "deletes every row of a table"),
    (rf"\bdocker{OPTS}(volume\s+(rm|prune)|system\s+prune)\b", "deletes Docker volumes and their data"),
]
DRY_RUN = r"\s--dry-?run\b"
# -n is a dry run for git push only. For kubectl and helm it is the namespace, for az a name, for redis-cli a database.
PUSH_DRY_RUN = r"\s(--dry-run|-n)\b"

# Commands that throw away uncommitted work. They only lose something when the
# tree has changes, so these ask only then (or when the tree can't be checked).
DISCARD = [
    r"\bgit\s+reset\s+--hard\b",
    r"\bgit\s+checkout\s+(-f\b|--force\b|(\S+\s+)?--\s|\.(\s|$)|(?!-)\S*\.[A-Za-z]{1,5}(\s|$))",
    r"\bgit\s+switch\b.*\s(-f|--force|--discard-changes)\b",
]


def _statements(cmd):
    return [s for s in re.split(r"\r?\n|&&|\|\||[;|&]", cmd) if s.strip()]


def _force_push(stmt):
    if not re.search(r"\bgit\b.*\bpush\b", stmt) or re.search(PUSH_DRY_RUN, stmt):
        return False
    return bool(re.search(r"\s(--force\b|--force-with-lease\b|-[a-zA-Z]*f\b|\+\S)", stmt.split("push", 1)[1]))


def _discards(stmt):
    if any(re.search(rx, stmt) for rx in DISCARD):
        return True
    m = re.search(r"\bgit\s+restore\b(.*)", stmt)
    return bool(m) and ("--staged" not in m.group(1) or re.search(r"--worktree\b|\s-W\b", m.group(1)) is not None)


def git_program():
    """Where to start git from. Windows looks for a bare "git" in the current folder before PATH, and that is the project."""
    if os.name != "nt":
        return "git"
    for folder in os.environ.get("PATH", "").split(os.pathsep):
        path = os.path.join(folder.strip('"'), "git.exe")
        if os.path.isabs(path) and os.path.isfile(path):
            return path
    raise FileNotFoundError("git.exe is not on your PATH")


def _tree_dirty(cmd, cwd):
    # Unknown means dirty: no folder, a cd or -C that moves elsewhere, or git failing.
    if not cwd or re.search(r"\bcd\b|\bgit\s+-C\b|\bpushd\b", cmd):
        return True
    try:
        # Bytes, not text: a changed file's name may not fit the system's code page, and the output would be lost.
        r = subprocess.run([git_program(), "-C", cwd, "status", "--porcelain"], capture_output=True, timeout=3)
    except Exception:
        return True
    return r.returncode != 0 or bool(r.stdout.strip())


def _asks_for_git_clean(cmd):
    # Evaluate each shell command independently so a dry-run flag cannot mask
    # a destructive git clean in a later command.
    for command in re.split(r"\r?\n|[;&|]+", cmd):
        match = re.search(r"\bgit\s+clean\b(?P<args>.*)", command, re.I)
        if not match:
            continue

        # Parse only options before --; anything after it is a pathspec.
        tokens = re.findall(r"""(?:'[^']*'|"[^"]*"|\S+)""", match.group("args"))
        options = []
        for token in tokens:
            if token == "--":
                break
            options.append(token)

        # -e/--exclude consumes a pattern, which may itself start with a dash.
        # A pattern containing "n" must not turn a destructive clean into a dry run.
        short_flags = ""
        long_flags = []
        skip_pattern = False
        for token in options:
            if skip_pattern:
                skip_pattern = False
                continue
            if token == "--exclude":
                skip_pattern = True
                continue
            if token.startswith("--exclude="):
                continue
            if token.startswith("--"):
                long_flags.append(token)
            elif token.startswith("-"):
                flags, sep, pattern = token[1:].partition("e")
                short_flags += flags
                if sep and not pattern:
                    skip_pattern = True
        if "n" in short_flags or "--dry-run" in long_flags:
            continue

        has_force = "f" in short_flags or "--force" in long_flags
        has_directories = "d" in short_flags
        if has_force and has_directories:
            return True
    return False


def decide(cmd, cwd=None, dirty=None):
    """dirty: optional callable returning whether the work tree has changes (for tests and replays)."""
    for rx, why in BLOCK:
        if re.search(rx, cmd, re.I):
            return "deny", f"Blocked: this command {why}. Ask the user to run it themselves if they really mean it."
    stmts = _statements(cmd)
    is_dirty = dirty or (lambda: _tree_dirty(cmd, cwd))
    if _asks_for_git_clean(cmd):
        # -x/-X also deletes ignored files (.env, local config), which git status never shows.
        if re.search(r"\bgit\s+clean\b.*\s-[a-zA-Z]*[xX]", cmd) or is_dirty():
            return "ask", "This command removes untracked files and directories."
    for rx, why in ASK:
        if re.search(rx, cmd, re.I):
            return "ask", f"This command {why}."
    if any(_force_push(s) for s in stmts):
        return "ask", "This command force-pushes and can overwrite history."
    for s in stmts:
        if re.search(DRY_RUN, s):
            continue
        for rx, why in INFRA:
            if re.search(rx, s, re.I):
                return "ask", f"This command {why}."
    if any(_discards(s) for s in stmts) and is_dirty():
        return "ask", "This command throws away uncommitted work."
    return None, None


# What the log never keeps, in this order: a login in a URL, GitHub, OpenAI, AWS and Slack keys, "Bearer x",
# curl's -u name:password, mysql's -ppassword, and the value after a name such as DB_PASSWORD.
SECRETS = [(re.compile(p), r) for p, r in (
    (r"(://)[^/\s'\"@]+@", r"\1***@"),
    (r"\b(?:gh[opusr]_|github_pat_|sk-|xox[abprs]-|AKIA)[\w-]{8,}", "***"),
    (r"(?i)\b(bearer|basic)\s+[^\s'\"]+", r"\1 ***"),
    (r"(\s(?:-u|--user)[ =]?['\"]?[^\s:'\"]+):[^\s'\"]+", r"\1:***"),
    (r"(\b(?:mysql|mysqldump|mysqladmin|mariadb)\b[^|;&]*?\s-p)[^\s'\"]+", r"\1***"),
    (r"(?i)\b(\w*(?:token|secret|password|passwd|api[_-]?key|auth)\w*)(['\"]?\s*[=:]\s*|\s+)"
     r"(?:\"[^\"]*\"|'[^']*'|['\"]?[^\s'\"]+)", r"\1\2***"),
)]
LOG_MAX = 1_000_000


def log(decision, reason, cmd, cwd):
    """Append one JSON line per block or ask, for `ecx` and the app's Guard card. Secrets are masked."""
    path = os.environ.get("ECX_GUARD_LOG") or os.path.join(os.path.expanduser("~"), ".ecx", "guard.jsonl")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if os.path.exists(path) and os.path.getsize(path) > LOG_MAX:
        os.replace(path, path + ".1")
    masked = cmd
    for pattern, replacement in SECRETS:
        masked = pattern.sub(replacement, masked)
    entry = {"ts": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "decision": decision, "reason": reason,
             "command": masked[:300], "cwd": cwd or ""}
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")


def installed_guard_on():
    """install.py put this guard in ~/.claude/settings.json, so the plugin's copy would only check twice."""
    try:
        with open(os.path.join(os.path.expanduser("~"), ".claude", "settings.json"), encoding="utf-8") as f:
            entries = json.load(f).get("hooks", {}).get("PreToolUse", [])
        return any("guard_dangerous.py" in str(h.get("command", ""))
                   for e in entries for h in e.get("hooks", []))
    except (OSError, ValueError, AttributeError, TypeError):
        return False


def main():
    if "--plugin" in sys.argv[1:] and installed_guard_on():
        return
    # Claude Code sends UTF-8. The system's code page can garble it: on Japanese and Chinese Windows a letter's
    # last byte can swallow the "|" or quote after it, and the guard then misses the command.
    hook = json.loads(sys.stdin.buffer.read().decode("utf-8", "replace"))
    if hook.get("tool_name") != "Bash":
        return
    cmd = (hook.get("tool_input") or {}).get("command", "")
    decision, reason = decide(cmd, hook.get("cwd"))
    if decision:
        try:
            log(decision, reason, cmd, hook.get("cwd"))
        except OSError:
            pass
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": decision,
            "permissionDecisionReason": reason}}))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
    sys.exit(0)

