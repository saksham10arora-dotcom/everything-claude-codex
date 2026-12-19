# Changelog

What changed in ECX, newest first. ECX ships from `main`; tagged releases are listed on the [releases page](https://github.com/saksham10arora-dotcom/everything-claude-codex/releases). The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## Unreleased

ECX is now a clean engine: shared memory for every coding agent, the danger guard, agent mail, the bridges, the memory MCP server, the phone vault and ten core skills. Re-run `./install.sh` after pulling: it cleans up what older versions installed.

### Added
- ECX's ten skills now ship inside the ECX plugin (`plugin/skills/`), so Claude Code loads them as `/ecx:boot`, `/ecx:ship`, `/ecx:catchup` and so on. Claude Code's own `/ship` no longer hides ECX's ("Not loaded: your /ship"). `./install.sh` registers this checkout as a local marketplace and installs `ecx@ecx` with the `claude` command; the plugin is read from the checkout in place, so `git pull` updates it. An ECX plugin you already have is kept, and links ECX made in `~/.claude/skills` are removed. Codex and other agents still get folder links in `~/.agents/skills`. With no `claude` command (or `ECX_CLAUDE_BIN` set empty) the skills are linked into `~/.claude/skills` as before. Uninstall removes the plugin only if the install added it; status and doctor report it.

- The watchdog now wakes the other agent instead of only pinging you. When mail needs a reply, a background service (`agent-sync/wake.py`; launchd on macOS, a systemd user service on Linux) delivers it into the open Claude Code session through its inbox socket, or into Codex with `codex queue`. It waits 30 seconds, nudges again 2, 6 and 18 minutes after each wake, then pings you if 18 minutes after the last nudge there is still no answer; it wakes the chat that started the thread first, tries at most two chats, wakes one agent at most 10 times an hour, sends one ping per agent for a batch, escapes mail text so it cannot pose as you; it skips a chat you typed in during the last 2 minutes, caps a thread at 8 wakes without you, pages instead of waking a Claude session in bypass mode, and never wakes for `--no-reply` mail. It reads Codex's own chat files (`~/.codex/sessions`) for two things: a Codex chat in the middle of a turn gets one queued wake, not another at each nudge, and an open Codex chat in a folder with the agent-sync hook can be woken before you have typed in it since setup (newest first, never `codex exec` runs). `/watchdog` is now just on, off, status and test: the 5-minute alarm, `--max-minutes` and the live Monitor watch are gone, and `watchdog on` removes the old alarm. Setup: `--with-wake` (`ecx_setup.py --wake`), status part `wake`, `remove --part wake`.

- Curated skill packs for the app's Optimize step: `--with-packs default|id,...` (and `ecx_setup.py plan/run --packs`) fetches superpowers, mattpocock, anthropic, openai, wshobson or trailofbits from its own repo at a pinned commit into `~/.ecx/packs`, verifies the commit, and links its skills (and wshobson's subagents) without running anything from it. Names you already have are never replaced. `ecx_setup.py status` lists each pack as `pack:<id>`, `remove --part pack:<id>` and the full uninstall take out only ECX's pack links and checkouts, and doctor warns when a pack is off its pin or has broken links. Pins move only by reviewed pull request.

- Memory levels: `--with-search keyword|smart` sets up [qmd](https://github.com/tobi/qmd) search over the vault (installs qmd with npm or Bun if missing, adds the `ecx-vault` collection, registers qmd's MCP server for Claude Code and Codex; `smart` runs `qmd embed` in the background), and `ecx_setup.py --search` passes it on. A bare `--with-search` means `keyword`. Uninstall removes only what ECX added and leaves qmd installed; doctor checks qmd and the collection when search is on. One-step phone setup: `ecx_setup.py --phone` makes the vault a git repo on `master` with a first commit and a `.gitignore` for local clutter and secrets, creates a private GitHub repo with `gh` when there is no `origin`, and refuses phone sync when `origin` is not private (events `needs_gh`, `needs_login`, `public_remote`).

- For the app's Setup page: `ecx_setup.py status --vault PATH` prints every part (core, each agent, search, phone, mcp, personal_os) and whether it is installed, reading files only. `ecx_setup.py remove --vault PATH --part ID [--dry-run]` takes one optional part out (an agent bridge, search, the phone sync hooks, the memory server or the ecx-personal-os skill links) and streams the same events as `run`; it removes only what ECX added, by the same rules as the full uninstall, which now runs on the same functions. Adding a part is a re-run of `run --mode open` with the extra flag.

- Advanced memory is a full install level: `--with-search advanced` restores the ChromaDB semantic index, the LightRAG knowledge graph (through Ollama) and the smart router MCP server into `memory/advanced/`, with no hardcoded paths. It sets up qmd keyword search too, creates `~/.ecx/venv`, pip installs `memory/advanced/requirements.txt` (about 480 MB on disk, no torch), pulls `nomic-embed-text` when Ollama is installed (and says how to get Ollama when it is not; semantic search works without it), registers `ecx-vault-search` for Claude Code and Codex, runs the first index in the background and re-indexes at session start only when notes changed. `--with-advanced-images` adds CLIP image and PDF search (torch: about 600 MB on macOS, 2 GB or more on Linux). Uninstall removes only what ECX added; doctor checks the venv, its packages, the index and the server, and warns about Ollama. `ecx_setup.py --search` accepts `advanced`, and `--images` passes the image option on.

- The danger guard now keeps a local log of every command it blocks or asks about at `~/.ecx/guard.jsonl` (time, decision, reason, folder, command with tokens and passwords masked; rotates at 1 MB). Set `ECX_GUARD_LOG` to move it.

### Removed
- duo and `ecx duo`. The multi-agent room moves into the ECX desktop app (coming soon); `bench/duo/RESULTS.md` stays as the published record. `ecx duo` now prints where it went.
- The personal OS pack (`packs/personal-os`, `--with-personal-os`) and the skills `daily`, `weekly`, `standup`, `inbox`, `wiki`, `wiki-health`, `summary`, `project`, `tldr` and `video-notes`. The maintainer's personal workflow now lives in [ecx-personal-os](https://github.com/saksham10arora-dotcom/ecx-personal-os).
- Vault search (`vault-search/`, `--with-search`), the nightly jobs (`jobs/`, `--with-cron`) and `watch-notes/`.
- The hooks `ai_tell_guard`, `inbox_nudge.sh`, `archive_now.sh` and `auto_allow_reads.py`.
- `docs/superpowers/` and `AUDIT_REPORT.md`.

### Changed
- The skills now hand work to Claude Code's and Codex's own tools: `/ecx:catchup` resumes or forks the other session (its reader lists session ids and leaves this chat out by id), `/ecx:review-before-push` runs `/code-review` and `codex review`, `/ecx:handoff` messages another Claude session directly and Codex through agent mail, `/ecx:debug-loop` follows the systematic-debugging skill when it is installed, `/ecx:changelog` uses git-cliff or the repo's release tool, and `/ecx:ship` leaves GitHub pull requests to the built-in `/ship`.
- Every install now removes what older versions added and this one no longer ships: hooks that run a retired script (from `~/.claude/settings.json`, the vault's `.claude/settings.json` and both Codex hooks files), the generated vault search servers in the vault's `.mcp.json`, the nightly crontab lines for this vault, and broken skill links into the ECX checkout. Each removal is printed, and `--dry-run` shows them first.
- `--with-cron` and `--with-personal-os` are ignored with a note instead of failing, so old install commands keep working. (`--with-search` is live again, now for qmd search.)
- Uninstall still removes all of the retired pieces from older installs.
- A re-run of install no longer saves a `*.ecx-bak` copy of a settings file ECX created itself, so running the same install twice leaves every file as it was.
- `ecx_setup.py --phone` checks sign-in with `gh auth status --active`, so a stale token on another GitHub account no longer blocks phone setup (gh older than 2.40 falls back to plain `gh auth status`). `ecx_setup.py run` reports install's closing lines as progress of a step named `finish` instead of as steps of their own.
- doctor drops the search, nightly job, inbox nudge, session archive and read auto-allow checks, and warns while retired hooks or links remain ("re-run install to clean up").
- README rewritten around the engine, with a table of what the repo does on its own and what the desktop app adds.

## 1.1.0 (2026-12-12)

Everything merged since 1.0.0.

### Added
- `ecx --version`, `ecx help` and `ecx doctor` (with `--json`); a `VERSION` file holds the version on `main`.
- Docs: [your first handoff](docs/first-handoff.md), [troubleshooting](docs/troubleshooting.md) for every doctor line, a docs index, a "Before you install" section in the README and a release checklist in CONTRIBUTING. Tests keep the README counts and the troubleshooting table in step with the code.
- agent-sync: owed replies, a live mail watch, and `/watchdog`, which tells you when the other agent's reply is late [#53]. Watchdog pings over Telegram [#54]. `/watchdog` starts the live watch together with the alarm [#55], and `/watchdog off` stops both agents' watches [#56].
- `/standup` skill: yesterday, today, blockers [#40] (@Vineetpandey0).
- `/inbox` skill: files inbox notes after you confirm [#65].
- `doctor --json` for machine-readable health output [#42] [#50] (@Suraj-codes1410).
- doctor flags a signed-out GitHub CLI, and skipped pushes when phone sync is on [#79].
- notify_done: quiet hours with `ECX_QUIET_HOURS`, including ranges past midnight [#46] (@jay23606), and Linux notifications with `notify-send` [#63].
- tests_before_done: Bun and Deno projects [#47] (@jay23606), and pnpm or yarn when the repo has their lockfile [#64], or pytest through uv or Poetry when the repo has their lockfile [#116] (@kartikbhai23).
- Opt-in install count, and a team setup section in the README [#44].
- `bench/duo`: duo on a hard subset of SWE-bench Verified.

### Changed
- Each vault gets its own search index under `~/.ecx/indexes`, so a second vault no longer wipes the first one's results. The old `~/.ecx/index` is kept; doctor notes it and the docs explain the rebuild [#128].
- Uninstall removes the cron jobs ECX added (matching lines only) and reports re-timed ones; install skips cron when another vault already uses the shared index [#127].
- agent-sync reads Codex sessions from `$CODEX_HOME` and Claude transcripts from `$CLAUDE_CONFIG_DIR` when they're set [#39].
- The status line prints no colour when `NO_COLOR` is set [#49] (@AyhamJo7).
- install: re-runs update hooks in place, moved-ECX links are fixed, bad JSON stops the install, and cron paths are quoted [#75].
- uninstall takes out only what ECX added and keeps your later changes to settings [#76].
- `ECX_PROTECTED` and `ECX_DUO_CONTEXT` are separated like `PATH`: `:` on macOS and Linux as before, `;` on Windows, where paths have a drive letter [#99].
- ai_tell_guard runs its checks in one Python process instead of several commands per phrase: on Windows a file in a publish folder took about 3.4 s and now takes about 0.24 s [#97].

### Fixed
- `./install.sh --help` prints without a terminal, and vault search servers are registered only after search installs [#127].
- Uninstall keeps settings keys you already had, even empty ones like `"hooks": {}` [#128].
- Duo tests ignore your own `ECX_*` settings: with `ECX_DUO_AUTOAPPROVE=1` set, six of them failed on a clean checkout.
- `sync.py --help` prints usage. It used to fall through to the hook and print the other agent's newest turns.
- agent-sync: mail ids are locked, damaged lines are skipped, file names are made safe, and a missing mail file can be watched [#73].
- `/catchup` reads transcripts with invalid UTF-8 instead of crashing [#78].
- update_hot keeps backslashes in compaction summaries and replaces its block cleanly [#77].
- The status line keeps counting mail when a row is invalid [#84].
- Windows: shell hooks and test commands use `python`, since `python3` opens the Microsoft Store there [#72]; shell scripts keep LF line endings on every checkout [#70]; the status line and agent-sync print and write UTF-8 [#87].
- More Windows fixes for [#69]:
  - agent-sync locks the mailbox on Windows too, so parallel sends no longer get the same id [#89];
  - the duo server reads a denied request's body before answering 403, so the client gets the 403 instead of a reset connection [#112];
  - install links skills with a directory junction when Windows refuses a symlink, so it needs no Developer Mode or admin rights [#90];
  - `install.sh` picks a Python 3.9+ that runs, `python` on Windows [#113] (@Furox-Art);
  - `--with-cron` says the nightly jobs weren't added when there's no `crontab`, instead of stopping the install [#96];
  - install and doctor find the search venv's Python in `Scripts\` [#100];
  - doctor and the agent bridge print UTF-8 [#95];
  - tests_before_done tells you when the test runner is missing under cmd.exe instead of blocking [#94];
  - ai_tell_guard matches publish folders in paths written with `\` [#97];
  - secrets and protected paths written with `\` are checked too [#91];
  - duo splits CLI commands without POSIX escapes, and doctor runs the `gh` it found [#93];
  - doctor and install hints say `python` on Windows [#115] (@kartikbhai23).

### Security
- The guard asks before destructive `git clean` commands [#45] [#48] (@Aaqibhafeezkhan), and before piping a download into a shell (`curl | sh`) [#62].
- Fixes from a security audit [#61], and gaps closed in the guard, the read allow-list and the Stop hooks [#74].
- The duo server validates request data [#82].
- Phone sync checks that the vault's push destination is private before pushing [#83].
- A security policy (SECURITY.md), Dependabot, and workflow actions pinned to commit SHAs [#58] [#80] [#66].

### Docs
- `CODE_OF_CONDUCT.md`, and `AUDIT_REPORT.md`: how ECX compares with everything-claude-code [#127] [#128].
- Codex Cloud: the one-time setup, and how to approve phone captures [#37] [#38].
- Linux and WSL setup guide [#88] (@Aaqibhafeezkhan).
- README: using ECX with Obsidian's official agent plugin [#52].
- CONTRIBUTING: setup on macOS, Linux and Windows, and how to run the tests and linters [#109].
- Issue forms for bugs and feature requests, and a pull request template [#110].
- This changelog [#111].

### Tests and CI
- agent-sync and duo context tests stay inside their temp homes even when `CODEX_HOME` or `CLAUDE_CONFIG_DIR` is set [#127].
- New tests for `jobs/tracker_staleness.py` [#57] (@jay23606), watch-notes `parse_vtt` [#59] (@KiranSinha872) and `hooks/usage_report.py` [#60] (@harshi27-droid).
- Temp homes in tests set `USERPROFILE` next to `HOME`, so tests on Windows don't touch the real home folder [#86].
- CI lints Python with ruff [#68] and the shell scripts with shellcheck [#71].
- On Windows, tests run hooks with Git Bash rather than the WSL `bash.exe` in System32 [#98], and use a directory junction where a symlink is refused [#92].
- Tests for the remaining `statusline.sh` cases [#117] (@kartikbhai23).
- Duo tests close the files they open [#123] (@jay23606).

## 1.0.0 (2026-11-10)

The first tagged release. [Release notes](https://github.com/saksham10arora-dotcom/everything-claude-codex/releases/tag/v1.0.0).

### Added
- **ecx duo**: Claude Code and Codex work on one goal together while you watch, talk to them and approve. A blind first round of plans, your approval before anything is built, objections settled with evidence, each agent checking the other's work before it's done, approval cards for risky steps, and a report built from the raw events. See [`duo/PROTOCOL.md`](duo/PROTOCOL.md).
- The ECX wall in the README: contributors and stargazers.
- `uninstall --dry-run` [#35] (@Suraj-codes1410) and `install --dry-run` [#33] (@Satyanshgaur).
- `/weekly` skill: a Sunday review [#9] (@jay23606).
- The AI-tell guard flags AI-writing phrases, not just the em dash [#10] (@jay23606).
- Tests for the `/catchup` reader [#32] (@jay23606).

### Changed
- uninstall removes files ECX created and finds every `.ecx-bak` [#11] (@jay23606).

### Fixed
- doctor no longer crashes when `crontab` isn't installed [#8].

### Security
- The danger guard blocks `find / -delete` and `find ~ -delete` [#36] (@Suraj-codes1410).

[#8]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/8
[#9]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/9
[#10]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/10
[#11]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/11
[#32]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/32
[#33]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/33
[#35]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/35
[#36]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/36
[#37]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/37
[#38]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/38
[#39]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/39
[#40]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/40
[#42]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/42
[#44]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/44
[#45]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/45
[#46]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/46
[#47]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/47
[#48]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/48
[#49]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/49
[#50]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/50
[#52]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/52
[#53]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/53
[#54]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/54
[#55]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/55
[#56]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/56
[#57]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/57
[#58]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/58
[#59]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/59
[#60]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/60
[#61]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/61
[#62]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/62
[#63]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/63
[#64]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/64
[#65]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/65
[#66]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/66
[#68]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/68
[#69]: https://github.com/saksham10arora-dotcom/everything-claude-codex/issues/69
[#70]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/70
[#71]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/71
[#72]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/72
[#73]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/73
[#74]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/74
[#75]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/75
[#76]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/76
[#77]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/77
[#78]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/78
[#79]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/79
[#80]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/80
[#82]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/82
[#83]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/83
[#84]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/84
[#86]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/86
[#87]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/87
[#88]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/88
[#90]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/90
[#91]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/91
[#92]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/92
[#93]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/93
[#94]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/94
[#95]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/95
[#96]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/96
[#97]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/97
[#98]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/98
[#99]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/99
[#100]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/100
[#109]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/109
[#110]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/110
[#111]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/111
[#113]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/113
[#115]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/115
[#116]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/116
[#117]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/117
[#123]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/123
