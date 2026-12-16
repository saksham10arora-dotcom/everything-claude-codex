"""Configuration for Gemini CLI, Copilot CLI, Cline and Amp bridges."""

import json
import os
from pathlib import Path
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


def specs(root, python, vault):
    bridge = str(Path(root) / "agent-sync/ecx_bridge.py")

    def argv(agent, output):
        return [python, bridge, "--me", agent, "--format", output]

    gemini = {
        "hooks": [{
            "name": "ecx-context", "type": "command",
            "command": shlex.join(argv("gemini", "gemini")) if os.name != "nt"
            else subprocess.list2cmdline(argv("gemini", "gemini")),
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


def gemini_hooks(config):
    if not isinstance(config, dict):
        raise ValueError("Gemini settings must contain a JSON object.")
    hooks = config.setdefault("hooks", {})
    if not isinstance(hooks, dict):
        raise ValueError("Gemini hooks must contain a JSON object.")
    starts = hooks.setdefault("SessionStart", [])
    if not isinstance(starts, list):
        raise ValueError("Gemini SessionStart must contain an array.")
    return starts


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
