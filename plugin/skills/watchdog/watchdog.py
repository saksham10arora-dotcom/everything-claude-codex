#!/usr/bin/env python3
"""Runs `sync.py watchdog <what>` for the /watchdog skill, from any folder and any shell.

The installer links this folder into ~/.agents/skills (a junction on Windows), so the real path of this
file leads back to the ECX checkout.

Usage: python3 watchdog.py [on|off|status|test]     # without a word: on
"""
import os
import subprocess
import sys

ECX = os.path.realpath(__file__)
for _ in ("watchdog.py", "watchdog", "skills", "plugin"):
    ECX = os.path.dirname(ECX)
SYNC = os.path.join(ECX, "agent-sync", "sync.py")

if __name__ == "__main__":
    if not os.path.isfile(SYNC):
        sys.exit(f"{SYNC} is missing. This skill needs the whole ECX folder: run ECX's installer again.")
    sys.exit(subprocess.run([sys.executable, SYNC, "watchdog", *(sys.argv[1:] or ["on"])]).returncode)
