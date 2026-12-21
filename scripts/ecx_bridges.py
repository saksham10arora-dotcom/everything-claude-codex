"""Configuration for the Copilot CLI, Cline and Amp bridges. Gemini CLI is only here so the hook that older
ECX versions wrote for it can be found and removed: Google retired Gemini CLI on 18 June 2026."""

import json
import os
from pathlib import Path
import re
import shlex
import subprocess


def paths(home):
    home = Path(home)
    amp_config = Path(os.environ.get("XDG_CONFIG_HOME") or home / ".config")
    return {
        "gemini": home / ".gemini/settings.json",
        "copilot": home / ".copilot/hooks/ecx-context.json",
        "cline": home / "Documents/Cline/Hooks/UserPromptSubmit",
        "amp": amp_config / "amp/plugins/ecx-context.js",
    }


def powershell(argv):
    """Gemini CLI runs hooks in PowerShell on Windows. A quoted program path is only text there without the &."""
    return "& " + " ".join(a if re.fullmatch(r"[\w-]+", a) else "'" + a.replace("'", "''") + "'" for a in argv)


def specs(root, python, vault):
    bridge = str(Path(root) / "agent-sync/ecx_bridge.py")

    def argv(agent, output):
        return [python, bridge, "--me", agent, "--format", output]

    gemini = {
        "hooks": [{
            "name": "ecx-context", "type": "command",
            "command": shlex.join(argv("gemini", "gemini")) if os.name != "nt"
            else powershell(argv("gemini", "gemini")),
            "timeout": 10000,
        }],
    }
    copilot = {"version": 1, "hooks": {"sessionStart": [{
        "type": "command", "exec": python, "args": argv("copilot", "copilot")[1:],
        "timeoutSec": 10,
    }]}}
    cline = "#!/bin/sh\n# ECX Cline context bridge\nexec " + shlex.join(argv("cline", "cline")) + "\n"
    amp = (Path(root) / "agent-sync/amp/ecx-context.js").read_text(encoding="utf-8")
    amp = amp.replace("__ECX_ARGUMENTS__", json.dumps(argv("amp", "text")))
    amp = amp.replace("__ECX_VAULT__", json.dumps(vault))
    return {"gemini": gemini, "copilot": json.dumps(copilot, indent=2) + "\n",
            "cline": cline, "amp": amp}


def written_with(agent, content):
    """The Python path in a bridge: content is the file's text, or the hook entry for Gemini CLI."""
    if agent == "gemini":
        command = content["hooks"][0]["command"]
        if os.name != "nt":
            return shlex.split(command)[0]
        if command.startswith("& "):
            return re.match(r"& '((?:[^']|'')+)'", command).group(1).replace("''", "'")
        return re.match(r'"([^"]+)"|(\S+)', command).group(0).strip('"')
    if agent == "copilot":
        return json.loads(content)["hooks"]["sessionStart"][0]["exec"]
    if agent == "cline":
        return shlex.split(content.splitlines()[2])[1]
    return json.loads(re.search(r"^const \[python, .*?\] = (\[.*\]);$", content, re.M).group(1))[0]


def is_ours(agent, content, root, vault):
    """Whether install wrote this bridge for this vault. The Python in it may be another one than today's,
    for example after an update from 3.12 to 3.13. Everything else has to match."""
    try:
        python = written_with(agent, content)
        spec = specs(root, python, vault)[agent]
        if agent == "gemini" and os.name == "nt" and not content["hooks"][0]["command"].startswith("& "):
            argv = [python, str(Path(root) / "agent-sync/ecx_bridge.py"), "--me", "gemini", "--format", "gemini"]
            spec["hooks"][0]["command"] = subprocess.list2cmdline(argv)   # what install wrote before the &
        return spec == content
    except (AttributeError, IndexError, KeyError, TypeError, ValueError):
        return False


def strip_gemini(config, root, vault):
    """Take ECX's Gemini CLI hook for this vault out of ~/.gemini/settings.json. Returns whether it changed."""
    hooks = config.get("hooks") if isinstance(config, dict) else None
    starts = hooks.get("SessionStart") if isinstance(hooks, dict) else None
    if not isinstance(starts, list):
        return False
    kept = [e for e in starts if not is_ours("gemini", e, root, vault)]
    if len(kept) == len(starts):
        return False
    starts[:] = kept
    if not starts:
        del hooks["SessionStart"]
    if not hooks:
        del config["hooks"]
    return True


def remove_old_cline(home, spec, dry, say):
    """Take out the bridge that ECX first wrote into Cline/Rules/Hooks, where Cline doesn't look for hooks."""
    path = Path(home) / "Documents/Cline/Rules/Hooks/UserPromptSubmit"
    if path.is_symlink() or not path.is_file() or path.read_text(encoding="utf-8", errors="replace") != spec:
        return
    if dry:
        say("-", f"would remove {path}")
    else:
        path.unlink()
        say("-", f"removed {path}")
