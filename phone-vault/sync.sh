#!/bin/bash
# vault-sync: keep the GitHub copy of the vault fresh so phone agents can use it.
# Mirrors "who you are" (hot.md, session summaries, Claude's memory files) into
# context/, commits changed/new .md notes, pulls phone captures, pushes.
# Triggered after every agent reply by the Stop hook. Never force-pushes.
set -u
export PATH="/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:$PATH"

VAULT="${ECX_VAULT:-$HOME/vault}"
# Claude's auto-memory for this project lives under ~/.claude/projects/<path with / -> ->/memory
MEM="$HOME/.claude/projects/$(cd "$VAULT" 2>/dev/null && pwd -P | sed 's/[^A-Za-z0-9]/-/g')/memory"
STATE="$HOME/.vault-sync"
LOCK="$STATE/lock"; PENDING="$STATE/pending"; LOG="$STATE/sync.log"
mkdir -p "$STATE"
log() { echo "$(date '+%F %T') $*" >> "$LOG"; }

# One runner at a time. A second trigger just asks the runner for one more pass.
if ! mkdir "$LOCK" 2>/dev/null; then
  if [ -n "$(find "$LOCK" -maxdepth 0 -mmin +10 2>/dev/null)" ]; then
    rm -rf "$LOCK"; mkdir "$LOCK" 2>/dev/null || exit 0      # stale lock from a crash
  else
    touch "$PENDING"; exit 0
  fi
fi
trap 'rm -rf "$LOCK"' EXIT
cd "$VAULT" || { log "vault missing"; exit 0; }

# Refuse to push if the GitHub repo is public (memory and notes would be published).
# An unauthenticated API call sees a private repo as 404. Checked at most once a day.
# ECX_ALLOW_PUBLIC_VAULT=1 skips the check if you really want a public vault.
remote_is_public() {
  [ "${ECX_ALLOW_PUBLIC_VAULT:-0}" = "1" ] && return 1
  local url slug code cache="$STATE/visibility"
  url=$(git remote get-url origin 2>/dev/null) || return 1
  slug=$(printf '%s' "$url" | sed -nE 's#^(https://github\.com/|git@github\.com:)([^/]+/[^/]+)$#\2#p' | sed 's/\.git$//')
  [ -n "$slug" ] || return 1                                   # not GitHub: can't check
  if [ -n "$(find "$cache" -mmin -1440 2>/dev/null)" ]; then
    [ "$(cat "$cache")" = "public:$slug" ]; return
  fi
  code=$("${ECX_CURL:-curl}" -s -o /dev/null -w '%{http_code}' --max-time 10 "https://api.github.com/repos/$slug") || return 1
  case "$code" in
    200) echo "public:$slug" > "$cache"; return 0 ;;
    404) echo "private:$slug" > "$cache"; return 1 ;;
    *)   return 1 ;;                                           # offline or rate-limited: try again next run
  esac
}

run_once() {
  if [ "$(git rev-parse --abbrev-ref HEAD 2>/dev/null)" != "master" ]; then log "skip: not on master"; return; fi
  if [ -d .git/rebase-merge ] || [ -d .git/rebase-apply ] || [ -f .git/MERGE_HEAD ]; then log "skip: git busy"; return; fi
  # another git command (a commit from a chat) holds the index: wait up to 10 s instead of failing
  for _ in 1 2 3 4 5 6 7 8 9 10; do [ -f .git/index.lock ] || break; sleep 1; done
  if [ -f .git/index.lock ]; then touch "$PENDING"; log "skip: index locked, retrying next run"; return; fi

  # 1. mirror context (one-way, Mac -> repo)
  mkdir -p context/memory
  [ -f .remember/hot.md ] && cp .remember/hot.md context/hot.md
  [ -f .remember/recent.md ] && cp .remember/recent.md context/recent.md
  # today's Mac sessions (recent.md only gets them after the daily rotation)
  # Names are fixed (today-YYYY-MM-DD[.done].md) and ls -t is what sorts by time.
  # shellcheck disable=SC2010
  t=$(ls -t .remember/today-*.md 2>/dev/null | grep -v '\.done\.md$' | head -1)
  { [ -n "$t" ] && { printf '# Mac sessions, %s\n\n' "$(basename "$t" .md | sed 's/^today-//')"; cat "$t"; }
    [ -s .remember/now.md ] && cat .remember/now.md; } > context/today.md   # now.md = newest entries, not yet folded into today
  # daily session summaries since April + archive (summaries only, never raw chats)
  rsync -a --delete --include='*.md' --exclude='*' .remember/ context/remember/
  [ -d "$MEM" ] && rsync -a --delete --include='*/' --include='*.md' --exclude='*' "$MEM/" context/memory/

  # 2. commit notes only: every new/changed/deleted .md, plus context/
  git add -A -- context ':(glob)**/*.md' ':(exclude,glob)**/.margin-history/**' 2>>"$LOG"
  if ! git diff --cached --quiet; then
    n=$(git diff --cached --name-only | wc -l | tr -d ' ')
    git commit -q -m "sync: $n note(s) $(date '+%F %H:%M')" >>"$LOG" 2>&1 || { log "commit failed"; return; }
  fi

  # 3. take phone captures first, then push. Never force.
  if ! git pull -q --rebase --autostash origin master >>"$LOG" 2>&1; then
    git rebase --abort >/dev/null 2>&1
    log "CONFLICT: pull failed, nothing pushed"
    osascript -e 'display notification "Vault sync hit a conflict. Ask Claude to look." with title "vault-sync"' >/dev/null 2>&1
    return
  fi
  if [ "$(git rev-list --count origin/master..master 2>/dev/null)" != "0" ]; then
    if remote_is_public; then
      log "REFUSED: the vault's GitHub repo is public, so nothing was pushed. Make it private (or set ECX_ALLOW_PUBLIC_VAULT=1)."
      osascript -e 'display notification "Your vault repo is PUBLIC, so sync stopped. Make it private." with title "vault-sync"' >/dev/null 2>&1
      return
    fi
    if git push -q origin master >>"$LOG" 2>&1; then log "pushed"; else log "push failed (offline?)"; fi
  fi
}

for _ in 1 2 3; do
  rm -f "$PENDING"
  run_once
  [ -f "$PENDING" ] || break
done
