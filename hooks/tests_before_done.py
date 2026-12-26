#!/usr/bin/env python3
"""Tests before done: a Stop hook for Claude Code and Codex.

When the agent tries to finish, run the project's tests. If they fail, it
can't say "done": the hook sends it back to work with the failing output.
Both agents send the same Stop payload ({cwd, session_id, stop_hook_active})
and both read {"decision": "block", "reason": ...} as "keep going", so one
script covers both.

Runs only in a git repo, only when something changed since the last green run
(HEAD, tracked changes, untracked files), and only when it finds a test command:
    .ecx/test-command   one line in the repo ("off" turns the hook off there)
    $ECX_TEST_CMD
    package.json "test" script (pnpm or yarn when their lockfile is there, else npm),
    bun.lockb/bun.lock (bun test), deno.json(c)
    (deno test), pytest config (uv or poetry when their lockfile is there, else python), tests/ with test_*.py,
    Cargo.toml, go.mod, a Makefile with a "test:" target
A command that comes from the repo (.ecx/test-command or one found on its own) runs
only after you trust that repo: `ecx trust` (or `python3 tests_before_done.py --trust`)
in the repo. Trust is stored outside the repo, in ~/.ecx/trusted.json, and is tied to
the exact command, so a changed command must be trusted again. Until then the hook
tells you once and does nothing, so a cloned repo can't run its own code through it.
$ECX_TEST_CMD is yours, so it needs no trust.
If the test runner itself is missing (exit 127) it tells you instead of blocking.
After 3 failed tries in a row it lets the agent stop and tells you, instead of
looping. Turn it off everywhere with ECX_TEST_ON_STOP=0.
Never breaks a session: any error exits 0 silently.
"""
import hashlib
import json
import os
import re
import signal
import subprocess
import sys

def _number(name, default):
    """A number from the environment; a typo there must not stop the hook."""
    try:
        return int(os.environ.get(name) or default)
    except ValueError:
        return default


STATE = os.path.expanduser("~/.ecx/state/tests-before-done.json")
TRUST = os.path.expanduser("~/.ecx/trusted.json")
MAX_TRIES = _number("ECX_TEST_MAX_TRIES", 3)
TIMEOUT = _number("ECX_TEST_TIMEOUT", 300)
TAIL = 40                                      # lines of test output handed back to the agent
PYTHON = "python" if os.name == "nt" else "python3"  # python3 is the Microsoft Store placeholder on Windows
CACHE_DIRS = {"__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache", "node_modules",
              ".venv", "venv", "target", "dist", "build", ".next", "coverage"}


def git_program():
    """Where to start git from. Windows looks for a bare "git" in the current folder before PATH, and this hook runs
    in the project, so a git.exe there would start, trusted repo or not. Use PATH only, as macOS and Linux do."""
    if os.name != "nt":
        return "git"
    for folder in os.environ.get("PATH", "").split(os.pathsep):
        path = os.path.join(folder.strip('"'), "git.exe")
        if os.path.isabs(path) and os.path.isfile(path):
            return path
    raise FileNotFoundError("git.exe is not on your PATH")


def git(root, *args):
    return subprocess.run([git_program(), "-C", root, *args], capture_output=True, timeout=20).stdout


def toplevel(cwd):
    out = subprocess.run([git_program(), "-C", cwd, "rev-parse", "--show-toplevel"], capture_output=True, timeout=10)
    return out.stdout.decode("utf-8", "replace").strip() if out.returncode == 0 else None   # git prints UTF-8


def fingerprint(root):
    """Hash of what the agent could have changed. Returns (hash, anything_uncommitted)."""
    h = hashlib.sha256(git(root, "rev-parse", "HEAD") + git(root, "diff", "HEAD"))
    # -z: without it git writes a non-English name as "\\340\\244...", which is no file, so edits to it went unseen
    untracked = [os.fsdecode(p) for p in git(root, "ls-files", "-z", "--others", "--exclude-standard").split(b"\0") if p]
    untracked = [p for p in untracked if not CACHE_DIRS & set(p.split("/")[:-1])][:5000]
    for p in untracked:                        # name, size and mtime catch edits to new files
        try:
            st = os.stat(os.path.join(root, p))
            h.update(f"{p}:{st.st_size}:{st.st_mtime_ns}\n".encode("utf-8", "surrogateescape"))
        except OSError:
            pass
    dirty = bool(untracked) or bool(git(root, "status", "--porcelain", "--untracked-files=no").strip())
    return h.hexdigest(), dirty


def read(root, name):
    try:
        # package.json and pyproject.toml are UTF-8. Windows defaults to cp1252, which can't decode some of it
        # (the "Ł" in an author's name), and the error quietly turned this hook off for that repo.
        with open(os.path.join(root, name), encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return ""


def test_command(root):
    own = read(root, os.path.join(".ecx", "test-command")).strip()
    if own:
        return own
    if os.environ.get("ECX_TEST_CMD"):
        return os.environ["ECX_TEST_CMD"]
    has = lambda name: os.path.exists(os.path.join(root, name))
    if has("package.json"):
        try:
            script = json.loads(read(root, "package.json")).get("scripts", {}).get("test", "")
        except ValueError:
            script = ""
        if script and "no test specified" not in script:
            if has("pnpm-lock.yaml"):
                return "pnpm test"
            if has("yarn.lock"):
                return "yarn test"
            return "npm test --silent"
    if has("pytest.ini") or has("conftest.py") or "[tool.pytest" in read(root, "pyproject.toml"):
        if has("uv.lock"):
            return "uv run pytest -q"
        if has("poetry.lock"):
            return "poetry run pytest -q"
        return f"{PYTHON} -m pytest -q"
    for d in ("tests", "test"):
        if os.path.isdir(os.path.join(root, d)) and any(
                n.startswith("test") and n.endswith(".py") for n in os.listdir(os.path.join(root, d))):
            return f"{PYTHON} -m unittest discover -s {d}"
    if has("Cargo.toml"):
        return "cargo test -q"
    if has("go.mod"):
        return "go test ./..."
    if re.search(r"^test:", read(root, "Makefile"), re.M):
        return "make test"
    if has("bun.lockb") or has("bun.lock"):
        return "bun test"
    if has("deno.json") or has("deno.jsonc"):
        return "deno test"
    return None


def load():
    try:
        with open(STATE) as f:
            state = json.load(f)
    except (OSError, ValueError):
        state = {}
    state.setdefault("repos", {})
    state.setdefault("tries", {})
    return state


def save(state):
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    state["tries"] = dict(list(state["tries"].items())[-50:])
    with open(STATE, "w") as f:
        json.dump(state, f)


def say(**out):
    print(json.dumps(out))


def digest(cmd):
    return hashlib.sha256(cmd.encode()).hexdigest()


def is_python_test_runner(cmd):
    """Whether a standalone pytest or unittest command owns the exit status."""
    import shlex

    # In a compound command, the shell's status can come from a later program.
    if os.name == "nt":
        outside = re.sub(r'\^.|"[^"]*"', "x", cmd)
    else:
        outside = re.sub(r'''\\.|'[^']*'|"(?:\\.|[^"\\])*"''', "x", cmd)
    if re.search(r"(?<![<>])&|[|\r\n]", outside) or (os.name != "nt" and ";" in outside):
        return False

    try:
        parts = shlex.split(cmd)
    except ValueError:
        return False
    while parts:
        program = os.path.basename(parts[0]).lower()
        if program == "env":
            parts = parts[1:]
            while parts and (parts[0].startswith("-") or re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", parts[0])):
                parts = parts[1:]
        elif program in ("uv", "poetry") and len(parts) > 2 and parts[1] == "run":
            parts = parts[2:]
        elif program in ("pytest", "pytest3"):
            return True
        elif re.fullmatch(r"python(?:\d+(?:\.\d+)*)?(?:\.exe)?", program):
            return len(parts) > 2 and parts[1] == "-m" and parts[2] in ("pytest", "unittest")
        else:
            return False
    return False


def load_trust():
    try:
        with open(TRUST) as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def is_trusted(root, cmd):
    if os.environ.get("ECX_TEST_CMD") and cmd == os.environ["ECX_TEST_CMD"] \
            and not read(root, os.path.join(".ecx", "test-command")).strip():
        return True                             # set by the user, not by the repo
    return load_trust().get(os.path.realpath(root)) == digest(cmd)


def trust(path):
    root = toplevel(path)
    cmd = test_command(root) if root else None
    if not cmd or cmd == "off":
        print("No test command found here, so there is nothing to trust.")
        return 1
    data = load_trust()
    data[os.path.realpath(root)] = digest(cmd)
    os.makedirs(os.path.dirname(TRUST), exist_ok=True)
    with open(TRUST, "w") as f:
        json.dump(data, f, indent=1)
    os.chmod(TRUST, 0o600)
    print(f"Trusted {root}: tests before done will run `{cmd}` here.")
    return 0


def run_tests(cmd, root):
    """Run the test command in its own process group, so a timeout stops every process it
    started (a test server, a watcher) instead of hanging on their open output pipes."""
    posix = os.name == "posix"
    p = subprocess.Popen(cmd, shell=True, cwd=root, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                         text=True, errors="replace", env={**os.environ, "CI": "1"},
                         start_new_session=posix)
    try:
        out, err = p.communicate(timeout=TIMEOUT)
    except subprocess.TimeoutExpired:
        try:
            os.killpg(p.pid, signal.SIGKILL) if posix else p.kill()
        except OSError:
            pass
        try:
            p.communicate(timeout=5)
        except subprocess.TimeoutExpired:
            pass
        raise
    return subprocess.CompletedProcess(cmd, p.returncode, out, err)


def command_missing(p):
    """The test runner isn't installed. A shell exits 127 for that. cmd.exe (Windows) exits 1, like a failing
    test, with a message in the system language that always quotes the name, so check that and PATH."""
    if p.returncode == 127:
        return True
    if os.name != "nt" or p.returncode == 0:
        return False
    import shlex   # here, not at the top: only needed after a failed run on Windows (keeps every Stop fast)
    import shutil
    try:
        first = shlex.split(p.args, posix=False)[0].strip('"')
    except (ValueError, IndexError):
        return False
    return shutil.which(first) is None and f"'{first}'" in (p.stderr or "")


def main():
    if os.environ.get("ECX_TEST_ON_STOP") == "0":
        return
    try:
        payload = json.loads(sys.stdin.buffer.read().decode("utf-8", "replace"))   # Windows reads a pipe as cp1252
    except ValueError:
        payload = {}
    root = toplevel(payload.get("cwd") or os.getcwd())
    cmd = test_command(root) if root else None
    if not cmd or cmd == "off":
        return

    state = load()
    if not is_trusted(root, cmd):
        nagged = state.setdefault("nagged", {})
        key = os.path.realpath(root) + ":" + digest(cmd)
        if key not in nagged:
            nagged[key] = 1
            save(state)
            say(systemMessage=f"ECX: tests before done is off in {root}. Its test command (`{cmd}`) comes from "
                              "the repo, and ECX doesn't run a repo's own commands until you trust it. "
                              "To turn it on here, run `ecx trust` in this repo.")
        return
    session = payload.get("session_id") or "?"
    if not payload.get("stop_hook_active"):    # a new turn, not a retry we caused: reset the count
        state["tries"].pop(session, None)
    fp, dirty = fingerprint(root)
    known = state["repos"].get(root)
    if fp == known or (known is None and not dirty):
        state["repos"][root] = fp               # nothing changed since the last green run (or first visit)
        save(state)
        return

    try:
        p = run_tests(cmd, root)
    except subprocess.TimeoutExpired:
        save(state)
        say(systemMessage=f"ECX: tests timed out after {TIMEOUT}s (`{cmd}`), so they didn't block the stop.")
        return

    if command_missing(p):                      # the test runner isn't installed: nothing the agent broke
        save(state)
        say(systemMessage=f"ECX: couldn't run the tests (`{cmd}`: command not found). "
                          "Install the project's dependencies to turn the check on.")
        return

    if p.returncode == 0 or (p.returncode == 5 and is_python_test_runner(cmd)):
        if p.returncode == 5:
            say(systemMessage=f"ECX: no tests were found (`{cmd}`), so the stop isn't blocked.")
        state["repos"][root] = fingerprint(root)[0]   # after the run, so files the tests write don't count
        state["tries"].pop(session, None)
        save(state)
        return

    tries = state["tries"].get(session, 0) + 1
    if tries > MAX_TRIES:
        state["tries"].pop(session, None)
        save(state)
        say(systemMessage=f"ECX: tests still failing after {MAX_TRIES} tries (`{cmd}`). Stopped so you can take a look.")
        return
    state["tries"][session] = tries
    save(state)
    tail = "\n".join((p.stdout + p.stderr).strip().splitlines()[-TAIL:])[-4000:]
    say(decision="block",
        reason=f"Tests failed (`{cmd}`, exit {p.returncode}), so this isn't done yet. Fix what's failing below, "
               f"then finish again. Attempt {tries} of {MAX_TRIES}.\n\n{tail}")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--trust":
        sys.exit(trust(sys.argv[2] if len(sys.argv) > 2 else os.getcwd()))
    try:
        main()
    except Exception:
        pass
