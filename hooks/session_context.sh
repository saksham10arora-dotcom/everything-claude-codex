#!/bin/bash
# SessionStart: load who you are and what's going on before the first message.
# Injects .remember/hot.md (current state), recent.md (last sessions) and the
# top of archive.md (older weeks) from your vault.
# On Windows (Git Bash) python3 is often the Microsoft Store placeholder; python is the real one.
# Git Bash can report OSTYPE=cygwin too; real Cygwin (no msys-2.0.dll) keeps python3.
PY=python3
case $OSTYPE in msys*) PY=python ;; cygwin*) [[ -e /usr/bin/msys-2.0.dll ]] && PY=python ;; esac
PY="${ECX_PYTHON:-$PY}"
R="${ECX_VAULT:-$HOME/vault}/.remember"
ctx=""
[ -f "$R/hot.md" ]     && ctx="=== HOT CONTEXT (current state) ===
$(cat "$R/hot.md")

"
[ -f "$R/recent.md" ]  && ctx="${ctx}=== RECENT SESSIONS ===
$(cat "$R/recent.md")

"
[ -f "$R/archive.md" ] && ctx="${ctx}=== ARCHIVE (older weeks) ===
$(head -60 "$R/archive.md")
"
[ -n "$ctx" ] || exit 0
# The notes are UTF-8. Read them as bytes: Python decodes a pipe as cp1252 on Windows, which garbles "—" and "ō".
"$PY" -c 'import json,sys; t=sys.stdin.buffer.read().decode("utf-8","replace"); print(json.dumps({"hookSpecificOutput":{"hookEventName":"SessionStart","additionalContext":t[:10000]}}))' <<<"$ctx"
