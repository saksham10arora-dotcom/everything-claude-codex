"""The bash the tests run hooks with.

On Windows, "bash" given to subprocess finds C:\\Windows\\System32\\bash.exe (the WSL launcher)
before anything on PATH, because Windows searches System32 first. Claude Code runs hooks with
Git Bash, so the tests use that one: bin\\bash.exe in the Git for Windows folder.
"""
import os
import shutil


def find():
    if os.name != "nt":
        return "bash"
    git = shutil.which("git")
    d = os.path.dirname(git) if git else ""
    for _ in range(3):   # git.exe is in Git\cmd, Git\bin or Git\mingw64\bin
        d = os.path.dirname(d)
        if os.path.isfile(os.path.join(d, "bin", "bash.exe")):
            return os.path.join(d, "bin", "bash.exe")
    return shutil.which("bash") or "bash"


BASH = find()
