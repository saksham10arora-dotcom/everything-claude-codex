# Changelog

What changed in ECX, newest first. ECX ships from `main`; tagged releases are listed on the [releases page](https://github.com/saksham10arora-dotcom/everything-claude-codex/releases). The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## Unreleased

## 1.2.0 (2026-12-18)

Everything merged since 1.1.0. ECX can now also be installed as a plugin, or in a small version with `--core`, and the danger guard covers many more commands. Most of the fixes are what ECX needed to run on Windows 10 and 11 without WSL [#69].

### Added
- ECX as a plugin for Claude Code and Codex. It brings the danger guard, and its setup skill installs the rest with you. The README has the commands [#173] [#175] [#180].
- `ecx-guard`: the danger guard on its own, as a second plugin [#189] [#180].
- `./install.sh --core`: a small install with the shared memory, agent-sync, the danger guard and `/boot`. Run it again without `--core` to add the rest [#189]. Doctor checks only the parts you have [#182].
- The danger guard asks before commands that delete cloud or Kubernetes resources, wipe a database, remove Docker volumes, or delete folders the Windows way (`rmdir /s`, `Remove-Item -Recurse`). `bench/guard` measures it on a public set of incidents: it stops 50 of 50 destructive commands, up from 24 [#173] [#179].
- `directory/`: a small plugin for Claude's plugin directory. It explains ECX and links to the install page [#174] [#177] [#178] [#186]. It's [listed there](https://claude.ai/plugins/id/2c8401dd-9c00-44a9-a6ad-5a3643bd47d3%40anthropic-plugin-directory?via=directory) now [#185].
- [PRIVACY.md](PRIVACY.md): what stays on your computer, and when ECX uses the network [#176].
- notify_done: a desktop notification on Windows [#124] (@harshi27-droid).
- doctor checks that the vault is on `master` when phone sync is set up, and `install --with-phone` warns when it isn't. Phone sync only runs on `master` [#153].

### Changed
- The danger guard asks before `git reset --hard` and `git clean -fd` only when there are uncommitted changes, or when it can't tell. With uncommitted changes it now asks before `git checkout .` and `git restore .` too [#173].
- The career and content skills (`/opps`, `/outreach`, `/email`, `/content`, `/brand`, `/resume` and `/money`) are an optional pack now, and the installer adds it with `--with-personal-os` [#192]. If you already have these skills, run the installer once after updating and they stay [#182].

### Fixed
- notify_done: the notification shows on macOS. Its title was escaped in a way AppleScript doesn't accept [#152].
- agent-sync: a message that arrives while others are being shown stays unread. It used to be marked read without being shown [#148].
- agent-sync: watchdog pings find the Telegram token on `export` lines, on indented lines and in single quotes [#141] (@zza369111).
- duo finds the vault's `MEMORY.md` when the vault's path has a space, a dot, `~` or `_` in it [#146].
- `/catchup` and the image note search close the files they open [#184] (@Mugunth007).
- Windows: the Python hooks that the installer sets up start now, among them the danger guard, tests before done and agent-sync. Their commands had Python's path without quotes, and Git Bash dropped its backslashes. Doctor now notices a hook that can't start. If you already have ECX on Windows, run the installer once more after updating [#182].
- Windows: `ecx duo`, `ecx trust` and `ecx doctor` start `python`, since `python3` opens the Microsoft Store there [#132]. Agents are told to run the right Python for agent-sync, `/catchup` and `/watchdog` [#155] (@jay23606).
- Windows: after each reply, the remember plugin is asked to save a session summary. The hook that asks ran `python3` too, so it never got that far [#161].
- Windows: `ecx duo` no longer crashes right after it starts, and Ctrl-C stops it [#133].
- Windows: the vault-graph and vault-router search servers answer. They used to start and then fail on their first read [#163].
- Windows: these are read and written as UTF-8 now, not in the system's code page:
  - duo's report, brief, context files and protected-folders list [#134], the plan on its live screen and Codex's `config.toml` [#162];
  - the file names and commit messages duo gets from git [#172] (@jay23606);
  - the notes loaded when a session starts [#143];
  - the input of update_hot, usage_tracker and tests_before_done [#144];
  - settings files, and the files install creates [#145];
  - the `package.json` and `pyproject.toml` that tests_before_done reads [#149];
  - the video details and transcripts for `/video-notes` [#157] (@ayushdwivedi-stack);
  - the tracker staleness alert [#164] (@hunkyukang);
  - the searches vault-rag gets [#163];
  - what the vault search indexers print, so a Japanese note name doesn't stop them [#168] (@hasitpbhatt);
  - what `/catchup` and the live mail watch print, so an arrow or an emoji in a message doesn't stop them [#147].

### Docs
- README: how to install and use ECX on Windows [#120], and who maintains it [#101].
- README: which advice from the makers of both tools ECX builds in, and how to try a single hook [#171]. A Chinese version, a short demo, and the measured results with the scripts behind them [#173]. The agents ECX works with, and the demo at the top [#187] [#188].
- Two guides: what six hard issues showed about using both agents on one task, and how to have one agent review the other's work [#192].
- [Write your first skill](docs/first-skill.md), a walkthrough with `/standup` as the example [#150] (@952800710).
- Two pages say to use `python` on Windows, and the docs index lists the first-skill guide [#169] (@ShashankS1011).
- The 1.1.0 section below lists six PRs it had left out [#140] (@Divyanshgupta2580).

### Tests and CI
- CI runs the tests on Windows too, with Python 3.12 [#119].
- Three more test files close the files they open [#126] (@lb1192176991-lab).
- Text files are checked out with LF line endings on every system [#174].
- `test_index_dir` uses a directory junction when Windows refuses a symlink ([97a70fb](https://github.com/saksham10arora-dotcom/everything-claude-codex/commit/97a70fb), Yash Gupta).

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
[#89]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/89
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
[#101]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/101
[#109]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/109
[#110]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/110
[#111]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/111
[#112]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/112
[#113]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/113
[#115]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/115
[#116]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/116
[#117]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/117
[#119]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/119
[#120]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/120
[#123]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/123
[#124]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/124
[#126]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/126
[#127]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/127
[#128]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/128
[#132]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/132
[#133]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/133
[#134]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/134
[#140]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/140
[#141]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/141
[#143]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/143
[#144]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/144
[#145]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/145
[#146]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/146
[#147]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/147
[#148]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/148
[#149]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/149
[#150]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/150
[#152]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/152
[#153]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/153
[#155]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/155
[#157]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/157
[#161]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/161
[#162]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/162
[#163]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/163
[#164]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/164
[#168]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/168
[#169]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/169
[#171]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/171
[#172]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/172
[#173]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/173
[#174]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/174
[#175]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/175
[#176]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/176
[#177]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/177
[#178]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/178
[#179]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/179
[#180]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/180
[#182]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/182
[#184]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/184
[#185]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/185
[#186]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/186
[#187]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/187
[#188]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/188
[#189]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/189
[#192]: https://github.com/saksham10arora-dotcom/everything-claude-codex/pull/192
