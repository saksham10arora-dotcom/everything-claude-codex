#!/bin/bash
# PostToolUse (Write|Edit): flag classic AI-writing tells in anything you'll
# publish: the em dash, and the phrases in hooks/ai_tells.txt (or the file in
# ECX_AI_TELLS). Only checks folders listed in ECX_PUBLISH_DIRS
# (default: content, personal). Warns, never blocks.
# The checks are in ai_tell_guard.py: one process instead of several per phrase,
# which matters where starting a process is slow (Git Bash on Windows).
# On Windows (Git Bash) python3 is often the Microsoft Store placeholder; python is the real one.
# Git Bash can report OSTYPE=cygwin too; real Cygwin (no msys-2.0.dll) keeps python3.
PY=python3
case $OSTYPE in msys*) PY=python ;; cygwin*) [[ -e /usr/bin/msys-2.0.dll ]] && PY=python ;; esac
case $0 in */* | *\\*) here=${0%[/\\]*} ;; *) here=. ;; esac   # / or \ (a Windows path)
"$PY" "$here/ai_tell_guard.py" 2>/dev/null
exit 0
