#!/bin/bash
# Status line: context bar + unread mail from Codex.
#   ctx [████░░░░░░] 42%  ·  ✉ 2 from Codex
# On Windows (Git Bash) python3 is often the Microsoft Store placeholder; python is the real one.
# Git Bash can report OSTYPE=cygwin too; real Cygwin (no msys-2.0.dll) keeps python3.
PY=python3
case $OSTYPE in msys*) PY=python ;; cygwin*) [[ -e /usr/bin/msys-2.0.dll ]] && PY=python ;; esac
read -r DATA
PERCENT=$(echo "$DATA" | "$PY" -c 'import json,sys; print(int(float(json.load(sys.stdin).get("context_window",{}).get("used_percentage") or 0)))' 2>/dev/null)
[ -n "$PERCENT" ] || exit 0
BAR=$("$PY" -c "p=$PERCENT//10; print('█'*p + '░'*(10-p))")
# https://no-color.org: a non-empty NO_COLOR turns every colour off.
if [ -n "${NO_COLOR:-}" ]; then C=""; M=""; R=""
else
  if [ "$PERCENT" -ge 75 ]; then C="\033[31m"; elif [ "$PERCENT" -ge 50 ]; then C="\033[33m"; else C="\033[32m"; fi
  M="\033[36m"; R="\033[0m"
fi
printf "${C}ctx [%s] %d%%${R}" "$BAR" "$PERCENT"
UNREAD=$("$PY" - <<'PY' 2>/dev/null
import json, os
d = os.path.expanduser("~/.agent-sync")
try:
    last = json.load(open(os.path.join(d, "mail-read-claude.json"))).get("last", 0)
except Exception:
    last = 0
try:
    print(sum(1 for l in open(os.path.join(d, "mail.jsonl")) if l.strip() and (m := json.loads(l))["to"] == "claude" and m["id"] > last))
except Exception:
    print(0)
PY
)
[ "${UNREAD:-0}" -gt 0 ] && printf "  ·  ${M}✉ %s from Codex${R}" "$UNREAD"
exit 0
