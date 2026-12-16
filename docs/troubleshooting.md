# Troubleshooting

Start with doctor. It checks every part and prints the exact fix for anything that fails:

```bash
~/ecx/bin/ecx doctor               # or: python3 ~/ecx/scripts/doctor.py --vault ~/vault  (`python` on Windows)
~/ecx/bin/ecx doctor --json        # the same checks as JSON, for scripts
```

`✓` passed, `✗` failed (the `fix:` line under it says what to do), `!` optional and not set up. The tables below list every line doctor can print, what it means and what to do. A test (`tests/test_docs.py`) fails if doctor gains a check that is not listed here.

## Core

| Doctor line | Meaning | Fix |
|---|---|---|
| `python 3.x` | ECX needs Python 3.9 or newer | Install Python 3.9+. On Git Bash, make sure `python3` is not the Microsoft Store placeholder |
| `git` | git is not on `PATH` | Install git |
| `hot.md (who you are, right now)` | `.remember/hot.md` is missing from the vault | Re-run `./install.sh --vault <same vault>`; it writes only missing files |
| `skills linked for Claude (n/m)` | Some skills are not linked into `~/.claude/skills` | Re-run `./install.sh`. If you moved the ECX folder, the re-run repoints the links |

## Hooks

| Doctor line | Meaning | Fix |
|---|---|---|
| `small install (--core), without the other skills and hooks` | You installed with `--core`: the shared memory, agent-sync, the danger guard and `/boot` | Nothing is required. Run `./install.sh` without `--core` to add the rest |
| `global: guard_dangerous.py`, `mcp_health.py`, `usage_tracker.py`, `notify_done.py`, `tests_before_done.py` | That global hook is missing from `~/.claude/settings.json`, or the Python it starts isn't there. On Windows, installs up to 1.1.0 wrote a Python path that Git Bash can't read | Re-run `./install.sh`. A settings file that is not valid JSON stops the install and names the file: fix the JSON first |
| `vault: session context`, `agent-sync`, `hot.md refresh after /compact`, `session-start doctor` | That hook is missing from the vault's `.claude/settings.json`, or the Python it starts isn't there | Re-run `./install.sh` with the same `--vault`. Open Claude Code in the vault folder, not a subfolder |
| `Codex: agent-sync` | The Codex hook is missing from the vault's `.codex/hooks.json` | Re-run `./install.sh`, then in Codex type `/hooks` and press `t`. Codex does not run new hooks until you trust them |
| `Codex: tests before done` | Missing from `~/.codex/hooks.json` | Same as above |

## Search (only when installed with `--with-search`)

| Doctor line | Meaning | Fix |
|---|---|---|
| `qmd on PATH (vault search)` | Search is on for this vault, but the `qmd` command is missing | Install it with `npm install -g @tobilu/qmd` (or `bun install -g @tobilu/qmd`), then re-run `./install.sh --vault <same vault> --with-search` |
| `qmd collection ecx-vault` | qmd has no `ecx-vault` collection, so agents have nothing to search | Re-run `./install.sh --vault <same vault> --with-search keyword` (or `smart`) |
| `qmd did not list its collections` | `qmd collection list` failed or took too long | Run `qmd collection list` yourself and read the error |

## Retired parts

| Doctor line | Meaning | Fix |
|---|---|---|
| `no retired hooks or links left from older versions` | Nothing from an older ECX is left behind | Nothing to do |
| `retired hooks or links from an older ECX remain` | An older install added hooks, vault search servers or skill links for parts ECX no longer ships (vault search, nightly jobs, the AI-tell guard, inbox nudge, session archive, read auto-allow, the personal OS pack), and they still point at files that are gone | Re-run `./install.sh --vault <same vault>`. Every install takes them out and prints each removal; nothing else is changed |

## Phone vault (optional)

| Doctor line | Meaning | Fix |
|---|---|---|
| `no GitHub remote` | The vault has no `origin` | Push the vault to a **private** repo, then install with `--with-phone` |
| `remote: <url>` | The vault's remote | Nothing to do |
| `vault repo is private` | The remote is public: your notes are visible | Make the repo private on GitHub |
| `GitHub CLI signed in` | Phone sync checks the repo is private before each push, and skips the push when it can't | Install the GitHub CLI and run `gh auth login` |
| `vault is on master (phone sync only runs there)` | Phone sync only runs on `master`. On any other branch it logs "skip: not on master" and never syncs | Rename the branch with `git branch -m master` in the vault, push `master`, and make it the default branch on GitHub |
| `last sync: ...` | The last sync logged a conflict, failure, skip or refusal | Read `~/.vault-sync/sync.log` |

## Problems doctor can't see

| Symptom | Fix |
|---|---|
| `./install.sh` exits with "Non-interactive install needs --vault PATH" | You ran it without a terminal (CI, a script). Pass `--vault` and `--name` |
| Claude doesn't know what you told Codex | Open both agents in the vault folder and follow [your first handoff](first-handoff.md) |
| "Tests before done" never runs | It waits until you run `ecx trust` in that repo once, and again when the test command changes |
| A tool call is blocked with an MCP health message | The server's dependency is down, or it failed twice in 10 minutes; the message names the fix. A failure block lifts after 10 minutes, or as soon as a call to that server succeeds |
| You want ECX gone | `./install.sh --uninstall --vault <vault>` (add `--dry-run` to see the plan) |

Still stuck? Open an [issue](https://github.com/saksham10arora-dotcom/everything-claude-codex/issues/new/choose) with the output of `ecx doctor --json`.

## Shared memory over MCP

| Doctor line | Meaning | Fix |
|---|---|---|
| `ecx-memory registered in <path>` | The configured interpreter and local memory server must be present | Run `./install.sh --with-mcp --vault <same vault>` |
