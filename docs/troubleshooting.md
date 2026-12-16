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
| `small install (--core), without the other skills and hooks` | You installed with `--core`: the shared memory, agent-sync, the danger guard and `/boot` | Nothing is required. Run `./install.sh` without `--core` to add the rest |
| `skills that moved to packs/personal-os (names)` | You installed them before they moved out of `skills/`, so their links lead nowhere | Re-run `./install.sh`. It links them to the new place |

## Hooks

| Doctor line | Meaning | Fix |
|---|---|---|
| `global: guard_dangerous.py`, `mcp_health.py`, `usage_tracker.py`, `notify_done.py`, `auto_allow_reads.py`, `tests_before_done.py` | That global hook is missing from `~/.claude/settings.json`, or the Python it starts isn't there. On Windows, installs up to 1.1.0 wrote a Python path that Git Bash can't read | Re-run `./install.sh`. A settings file that is not valid JSON stops the install and names the file: fix the JSON first |
| `vault: session context`, `inbox nudge`, `agent-sync`, `session archive`, `hot.md refresh after /compact`, `session-start doctor` | That hook is missing from the vault's `.claude/settings.json`, or the Python it starts isn't there | Re-run `./install.sh` with the same `--vault`. Open Claude Code in the vault folder, not a subfolder |
| `Codex: agent-sync` | The Codex hook is missing from the vault's `.codex/hooks.json` | Re-run `./install.sh`, then in Codex type `/hooks` and press `t`. Codex does not run new hooks until you trust them |
| `Codex: tests before done` | Missing from `~/.codex/hooks.json` | Same as above |

## Vault search (optional)

| Doctor line | Meaning | Fix |
|---|---|---|
| `search stack not installed for this vault` | You have not installed search. Everything else works | `./install.sh --vault <vault> --with-search` when you want it |
| `MCP servers registered` | Search servers are missing or point at a Python without the search packages | Re-run with `--with-search`: it installs into `~/.ecx/venv` and points ECX's servers there. Servers you edited by hand are left alone |
| `meaning index (ChromaDB), never built` or `updated n days ago` | The index has not run, or not in the last 2 days | Run `vault-search/ingest.py` with the venv Python; read `ingest.log` in the index folder the fix line names (`~/.ecx/indexes/<vault>-<id>/`) |
| `relationship graph (LightRAG)` | Same, for the graph | Run `vault-search/lightrag_ingest.py`; read `lightrag.log` in the same folder |
| `old shared index kept at ~/.ecx/index` | Before 1.1 every vault shared one index. Each vault now has its own under `~/.ecx/indexes/`, and the old one is kept, never deleted | Nothing is required: the next ingest rebuilds this vault's index (the graph re-runs the Ollama model, which can take hours). If the old index only ever held this vault, you can move it instead, once, before the first ingest: `mv -n ~/.ecx/index ~/.ecx/indexes/<vault>-<id>` (the folder named in the index fix line; it must not exist yet). Delete `~/.ecx/index` yourself once you no longer need it |
| `Ollama running (needed by the graph)` | Nothing listens on port 11434 | Open the Ollama app, or `ollama serve` |
| `embedding model pulled` | Ollama lacks `nomic-embed-text` | `ollama pull nomic-embed-text` |
| `could not list Ollama models` | Ollama answered but the model list could not be read | `ollama list` |

## Nightly jobs (optional)

| Doctor line | Meaning | Fix |
|---|---|---|
| `crontab not installed, so no nightly jobs` | No `crontab` command | Install cron (`apt install cron`), or skip nightly indexing |
| `nightly re-index scheduled` / `nightly re-index not scheduled` | Whether the evening re-index is in your crontab | `./install.sh --vault <vault> --with-cron` |
| `ingest.log: last run clean`, `lightrag.log: last run clean` | The last nightly run logged an error (permission, traceback, failed docs, unauthorized) | Read the log named in the fix. On macOS, `Operation not permitted` means cron needs Full Disk Access |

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
