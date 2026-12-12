#!/bin/bash
# ECX one-line install:  ./install.sh            (asks three questions)
#                        ./install.sh --vault ~/notes --name Ada --with-search --with-cron --with-phone
#                        ./install.sh --uninstall --vault ~/notes   (takes out what ECX added, removes skill links)
set -e
cd "$(dirname "$0")"
# On Windows (Git Bash) python3 is usually the Microsoft Store placeholder: it is on PATH,
# so `command -v` passes, and it only opens the Store. Same pick as hooks/session_context.sh.
WANT=python3
case $OSTYPE in
  msys*) WANT=python ;;
  cygwin*) [[ -e /usr/bin/msys-2.0.dll ]] && WANT=python ;;
esac
PY=""
for cand in "$WANT" python3 python; do
  command -v "$cand" >/dev/null 2>&1 || continue
  # The probe has to check the version, not just that the interpreter starts: on Git Bash
  # `python` is often Python 2, and `import sys` succeeds there. Written so 2.7 can parse it.
  "$cand" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)' >/dev/null 2>&1 </dev/null || continue
  PY=$(command -v "$cand")
  break
done
[[ $PY ]] || { echo "ECX needs $WANT (3.9+)"; exit 1; }
if [[ "$1" == "--uninstall" ]]; then shift; exec "$PY" scripts/uninstall.py "$@"; fi
has_vault=false
for arg in "$@"; do
  case "$arg" in
    -h|--help) exec "$PY" scripts/install.py --help ;;
    --vault|--vault=*) has_vault=true ;;
  esac
done
if [[ "$has_vault" == false ]]; then
  if [[ ! -t 0 ]]; then
    echo 'Non-interactive install needs --vault PATH. Run ./install.sh --help for options.' >&2
    exit 2
  fi
  read -r -p "Where should your vault (notes folder) live? [~/vault] " V; V=${V:-~/vault}
  read -r -p "Your first name (agents use it): " N; N=${N:-me}
  read -r -p "Add this install to the public count? One request to GitHub, nothing about you is sent. [y/N] " C
  set -- --vault "${V/#\~/$HOME}" --name "$N" "$@"
  if [[ "$C" =~ ^[Yy] ]]; then set -- "$@" --count-install; fi
fi
exec "$PY" scripts/install.py "$@"
