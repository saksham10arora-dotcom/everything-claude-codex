#!/bin/bash
# Status line: context bar + unread mail from Codex.
#   ctx [████░░░░░░] 42%  ·  ✉ 2 from Codex
# On Windows (Git Bash) python3 is often the Microsoft Store placeholder; python is the real one.
# Git Bash can report OSTYPE=cygwin too; real Cygwin (no msys-2.0.dll) keeps python3.
PY=python3
case $OSTYPE in msys*) PY=python ;; cygwin*) [[ -e /usr/bin/msys-2.0.dll ]] && PY=python ;; esac
read -r DATA
PERCENT=$(printf '%s\n' "$DATA" | "$PY" -c 'import json,sys; print(max(0, min(100, int(float((json.load(sys.stdin).get("context_window") or {}).get("used_percentage") or 0)))))' 2>/dev/null)
[ -n "$PERCENT" ] || exit 0
# Built in bash: Python on Windows writes cp1252 to a pipe, which can't encode these.
BAR=""
for i in 1 2 3 4 5 6 7 8 9 10; do
  if [ "$i" -le $((PERCENT / 10)) ]; then BAR="$BAR█"; else BAR="$BAR░"; fi
done
# https://no-color.org: a non-empty NO_COLOR turns every colour off.
if [ -n "${NO_COLOR:-}" ]; then C=""; M=""; R=""
else
  if [ "$PERCENT" -ge 75 ]; then C="\033[31m"; elif [ "$PERCENT" -ge 50 ]; then C="\033[33m"; else C="\033[32m"; fi
  M="\033[36m"; R="\033[0m"
fi
printf "${C}ctx [%s] %d%%${R}" "$BAR" "$PERCENT"
UNREAD=$("$PY" - <<'PY' 2>/dev/null
import json, os
d = os.environ.get("AGENT_SYNC_DIR") or os.path.expanduser("~/.agent-sync")
try:
    with open(os.path.join(d, "mail-read-claude.json"), encoding="utf-8") as marker:
        last = int(json.load(marker).get("last", 0))
except (OSError, ValueError, TypeError, AttributeError):
    last = 0
unread = 0
try:
    with open(os.path.join(d, "mail.jsonl"), encoding="utf-8", errors="replace") as mail:
        for line in mail:
            try:
                message = json.loads(line)
            except ValueError:
                continue
            if isinstance(message, dict) and message.get("to") == "claude":
                message_id = message.get("id")
                unread += type(message_id) is int and message_id > last
except OSError:
    pass
print(unread)
PY
)
[ "${UNREAD:-0}" -gt 0 ] && printf "  ·  ${M}✉ %s from Codex${R}" "$UNREAD"
exit 0
