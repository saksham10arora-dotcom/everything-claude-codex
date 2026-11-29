---
name: watchdog
description: Use when the user types "/watchdog", "/watchdog on", "/watchdog off" or "/watchdog status", or asks to turn the agent-mail watchdog on or off, or whether it is running.
---

# /watchdog: agent-mail watchdog on, off or status

While on, the watchdog checks every 5 minutes whether Claude or Codex owes a reply on agent mail, and sends one ping for each reply that is 20 or more minutes late: a macOS notification, plus a Telegram message when `~/.agent-sync/config.json` has `telegram_chat_id`, `telegram_token_file` and `telegram_token_var` (the token stays in that file). It only runs for the current login session: after a restart it stays off until `/watchdog` is run again.

1. Find ECX from this skill's link:

   ```bash
   ECX="$(cd "$(dirname "$(readlink ~/.claude/skills/watchdog || readlink ~/.agents/skills/watchdog)")/.." && pwd)"
   ```

2. Run the command that matches what follows `/watchdog`:

   | Typed | Run |
   |---|---|
   | `/watchdog` or `/watchdog on` | `python3 "$ECX/agent-sync/sync.py" watchdog on` |
   | `/watchdog on 30` | `python3 "$ECX/agent-sync/sync.py" watchdog on --max-minutes 30` |
   | `/watchdog off` | `python3 "$ECX/agent-sync/sync.py" watchdog off` |
   | `/watchdog status` | `python3 "$ECX/agent-sync/sync.py" watchdog status` |
   | `/watchdog test` | `python3 "$ECX/agent-sync/sync.py" watchdog test` (sends one ping) |

3. Reply with the command's output in one or two plain lines. On Linux, `on` and `off` need macOS launchd: show the cron alternative the command prints.
