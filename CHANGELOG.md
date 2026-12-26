# Changelog

What changed in ECX, newest first. ECX ships from `main`; tagged releases are listed on the [releases page](https://github.com/saksham10arora-dotcom/ecx/releases). The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## Unreleased

### Security
- macOS: the guard blocks `diskutil` commands that erase or repartition a disk (`eraseDisk`, `eraseVolume`, `partitionDisk`, `zeroDisk`, `secureErase`, `reformat`, `apfs deleteContainer`), and `dd` onto a raw `/dev/rdisk` device. They used to pass [#250] (@jodave911).
- macOS: the guard also blocks `diskutil randomDisk`, `apfs deleteVolume`, `apfs eraseVolume` and `apfs deleteVolumeGroup`, and any of these commands after `diskutil quiet` [#272] (@5UM-4N) [#277] (@Anshieee).
- Windows: the watchdog starts Codex only from `PATH`. `watchdog check` run in a project folder could start a `codex.exe` from that folder [#241].

### Added
- The watchdog notices when Claude or Codex is out of usage. It stops waking that agent, tells the other agent once by mail and pings you once, then tries again after 30 minutes [#220].

### Removed
- ECX no longer installs a Gemini CLI bridge, because Google retired Gemini CLI on 18 June 2026. `--with-gemini` is ignored with a note pointing to `--with-agy`, and installing removes the Gemini CLI hook an older ECX added.

### Fixed
- Windows: agent mail wakes an open Claude Code chat. Its inbox address was not recognized, and the reply command in the mail did not run in Git Bash [#233].
- On a Mac without Apple's command line developer tools, setup, doctor, packs and phone sync no longer run the `/usr/bin/git` stub, which opened Apple's "install developer tools" dialog. That git counts as missing, with a message saying how to install it [#221].
- Linux and Windows: re-running the installer restarts the watchdog, so an update takes effect without signing in again [#234].
- Codex on Windows: an update replaces the vault's old doctor and phone sync hooks. It added the new ones next to them, and the old ones kept failing [#252](https://github.com/saksham10arora-dotcom/ecx/pull/252).
- Packs no longer link Superpowers into an agent that already has it as a plugin, so its skills don't show up twice. A re-run says when nothing changed, and a dry run counts the skills it would add, the ones already linked and the names it would skip [#222].
- Codex on Windows: the hook that `sync.py install` adds to a project starts in PowerShell, and so does phone sync's. Run either one again to update an existing hook [#235].
- Codex on Windows: `/watchdog` works in PowerShell. Its first step was a bash command [#247](https://github.com/saksham10arora-dotcom/ecx/pull/247).
- On Windows without symlink rights, a pack re-run keeps its own subagent copies instead of deleting and copying them again each time [#223].
- Uninstall no longer leaves empty `enabledPlugins` and `extraKnownMarketplaces` keys in a `settings.json` you already had [#236].
- Windows: the notification when an agent is done shows a project folder's name correctly when it has accents or non-Latin letters [#240] (@RealAkhlys).
- The MCP health hook closes the files it opens [#243] (@fazal-bhinder).
- Windows: the installer recognizes the vault sync hook you already have when its path uses forward slashes [#249] (@techkayacodes).
- When a skill pack gets smaller, a re-run says which skills it removed and also deletes the old subagent copies [#256] (@TuanChill).
- `--with-opencode` no longer changes the last line of the installer: it says `/boot` when the Claude Code plugin isn't installed [#257] (@Yuki638).
- The summary Claude Code writes on `/compact` now reaches `hot.md` [#263] (@Devesh-Yadav10).
- Live agent mail shows the very first message, when the mail file did not exist yet [#264] (@Devesh-Yadav10).
- "Tests before done" lets the agent finish when pytest or unittest finds no tests, and says so [#265] (@Devesh-Yadav10).
- The notification when an agent is done counts messages with a picture, and skips the lines Claude Code writes when you interrupt it [#266] (@Devesh-Yadav10).
- Image search is much faster when many notes use the same picture [#267].
- Agent mail suggests a reply to the agent that wrote, not always Codex [#268] (@Devesh-Yadav10).
- Install and uninstall keep your own hooks and status line when they share a file name with an ECX script. Doctor and uninstall use the vault you installed with, doctor stops reporting failures on small installs, and every settings file is checked before the first change [#276].
- The optional knowledge graph drops old versions of changed notes and notes you deleted. They stayed searchable [#274] (@ashwaniYadav1037).
- "Tests before done" no longer treats a failure after `&&` as "no tests found" [#273] (@aksbhaskar).
- Windows: agent-sync tries again when another chat has its state file open, and leaves no temporary files behind [#275].
- API keys, tokens and passwords in a `/compact` summary are hidden before it is saved to `hot.md`, which phone sync pushes to your private repo [#275].
- Phone sync pushes only notes, never other files you staged yourself, and no longer calls being offline a conflict [#275].
- Agent mail is not lost after a crash or marked read before it was shown, and a full disk can't empty `hot.md` [#275].
- The danger guard reads a command the way a shell does: it catches more hidden wipes and no longer asks about text in a commit message [#275].

### Changed
- Claude Code and Codex are no longer required. `--no-claude` and `--no-codex` leave either one out, setup only sets up the agents you pick, and doctor checks only the agents the vault is set up for.
- The default skill packs are trimmed from 64 skills to 40 for Claude Code (about 103 to 61 for Codex): skills that repeat ECX, Superpowers or the agent's own commands, and ones built for one platform or someone else's repo, are left out [#224].
- Setup and doctor recognize what a vault already has (a vault-level danger guard and skills, existing sync, agent bridges and search servers) and leave it alone [#219].

## 2.0.0 (2026-12-20)

Everything merged since 1.1.0. ECX is now the engine only: shared memory for every coding agent, the danger guard, agent mail, bridges to other agents, the memory server, phone sync and ten skills. duo and the personal skills moved out, which is why this is 2.0.0 and not 1.2.0. Run `./install.sh` once after updating: it removes what older versions installed and this one no longer has.

### Security
- The danger guard reads its input as UTF-8. On Windows set to Japanese or Chinese it could miss a dangerous command [#212].
- Windows: the Stop hook, the danger guard and doctor start programs only from `PATH`. A `git.exe` in the project folder could run instead of git [#212].
- The danger guard's log hides more kinds of passwords and keys: logins in URLs, `curl -u`, `mysql -p`, basic auth and keys on their own. Lines written before this release stay as they were [#212].

### Removed
- duo and `ecx duo`. It moves into the ECX desktop app, which isn't out yet. `ecx duo` prints where it went, and the benchmark results stay in `bench/duo/RESULTS.md` [#197].
- The skills `/daily`, `/weekly`, `/standup`, `/inbox`, `/wiki`, `/wiki-health`, `/summary`, `/project`, `/tldr` and `/video-notes`, and the career and content skills (`/opps`, `/outreach`, `/email`, `/content`, `/brand`, `/resume` and `/money`). They live in [ecx-personal-os](https://github.com/saksham10arora-dotcom/ecx-personal-os) now [#192] [#197].
- The nightly jobs and `watch-notes/`. `--with-cron` is ignored with a note [#197]. The `vault-search/` folder is gone too: its search is now `--with-search advanced` (see Added).
- The hooks `ai_tell_guard`, `inbox_nudge.sh`, `archive_now.sh` and `auto_allow_reads.py` [#197].
- `/watchdog`'s 5-minute alarm, `--max-minutes` and the live mail watch. The watchdog wakes the other agent now (see Added) [#215].

### Added
- ECX as a plugin for Claude Code and Codex. It brings the danger guard, and its setup skill installs the rest with you. The README has the commands [#173] [#175] [#180].
- `ecx-guard`: the danger guard on its own, as a second plugin [#189] [#180].
- `./install.sh --core`: a small install with the shared memory, agent-sync, the danger guard and `/boot`. Run it again without `--core` to add the rest [#189]. Doctor checks only the parts you have [#182].
- Six skills for everyday coding work: `/review-before-push`, `/ship`, `/pr-description`, `/explain-diff`, `/debug-loop` and `/changelog` [#191].
- Bridges for Gemini CLI, Copilot CLI, Cline and Amp: they see recent turns and mail [#193].
- `--with-mcp`: a memory server for Cursor, Windsurf and Claude Desktop [#194].
- `--with-search keyword|smart`: vault search with [qmd](https://github.com/tobi/qmd). It installs qmd if it's missing, and `smart` also downloads its models [#198].
- `--with-search advanced`: search by meaning and a graph of how your notes relate, with ChromaDB, LightRAG and Ollama. `--with-advanced-images` adds images and PDFs. It needs Python 3.10 and about 480 MB, and uses an Ollama cloud model for the graph unless you set `ECX_LLM_MODEL` to a local one [#208].
- Skill packs for the desktop app's Optimize step: `--with-packs default` or a list of names links the skills of superpowers, mattpocock, anthropic, openai, wshobson or trailofbits, each fetched from its own repo at a fixed commit. Nothing from a pack runs, and skills you already have are never replaced [#213].
- `scripts/ecx_setup.py`: setup in steps another program can read, for the desktop app. It can prepare phone sync with a private GitHub repo [#196] [#198], show which parts are installed, and remove one part at a time [#200].
- The danger guard asks before commands that delete cloud or Kubernetes resources, wipe a database, remove Docker volumes, or delete folders the Windows way (`rmdir /s`, `Remove-Item -Recurse`). `bench/guard` measures it on a public set of incidents: it stops 50 of 50 destructive commands, up from 24 [#173] [#179].
- The danger guard keeps a log of the commands it blocks or asks about in `~/.ecx/guard.jsonl`, on your computer only. `ECX_GUARD_LOG` moves it [#199].
- `directory/`: a small plugin for Claude's plugin directory. It explains ECX and links to the install page [#174] [#177] [#178] [#186]. It's [listed there](https://claude.ai/plugins/id/2c8401dd-9c00-44a9-a6ad-5a3643bd47d3%40anthropic-plugin-directory?via=directory) now [#185].
- [PRIVACY.md](PRIVACY.md): what stays on your computer, and when ECX uses the network [#176].
- notify_done: a desktop notification on Windows [#124] (@harshi27-droid).
- doctor checks that the vault is on `master` when phone sync is set up, and `install --with-phone` warns when it isn't. Phone sync only runs on `master` [#153].
- ECX's ten skills ship inside the ECX plugin, so Claude Code loads them as `/ecx:boot`, `/ecx:ship`, `/ecx:catchup` and so on, and Claude Code's own `/ship` no longer hides ECX's. `./install.sh` installs the plugin from your checkout, so `git pull` updates it. Codex and other agents still get links in `~/.agents/skills` [#216].
- The watchdog wakes the other agent when mail needs a reply, instead of only pinging you. A background service delivers the mail into the open Claude Code session, or into Codex with `codex queue`, nudges again after 2, 6 and 18 minutes, and pings you if there is still no answer. A Codex chat that is busy gets one queued wake, and an open Codex chat you haven't typed in yet can be woken too. `/watchdog` is now on, off, status and test. Setup: `--with-wake` [#215] [#218].

### Changed
- Every install removes what older versions added and this one no longer has: hooks that run a removed script, the old search servers, the nightly crontab lines for this vault, and broken skill links into the ECX folder. It prints each one, and `--dry-run` shows them first. Doctor warns while any are left [#197].
- The danger guard asks before `git reset --hard` and `git clean -fd` only when there are uncommitted changes, or when it can't tell. With uncommitted changes it now asks before `git checkout .` and `git restore .` too [#173].
- The skills hand work to Claude Code's and Codex's own tools: `/ecx:catchup` resumes or forks the other session, `/ecx:review-before-push` runs `/code-review` and `codex review`, `/ecx:handoff` messages the other agent, and `/ecx:ship` leaves GitHub pull requests to the built-in `/ship` [#217].

### Fixed
- notify_done: the notification shows on macOS. Its title was escaped in a way AppleScript doesn't accept [#152].
- agent-sync: a message that arrives while others are being shown stays unread. It used to be marked read without being shown [#148].
- agent-sync: watchdog pings find the Telegram token on `export` lines, on indented lines and in single quotes [#141] (@zza369111).
- `/catchup` closes the files it opens [#184] (@Mugunth007), and so do install and uninstall with the OpenCode plugin [#195] (@Moaz-Khur).
- Windows: the Python hooks that the installer sets up start now, among them the danger guard, tests before done and agent-sync. Their commands had Python's path without quotes, and Git Bash dropped its backslashes. Doctor now notices a hook that can't start. If you already have ECX on Windows, run the installer once more after updating [#182].
- Windows: `ecx trust` and `ecx doctor` start `python`, since `python3` opens the Microsoft Store there [#132]. Agents are told to run the right Python for agent-sync, `/catchup` and `/watchdog` [#155] (@jay23606).
- Windows: after each reply, the remember plugin is asked to save a session summary. The hook that asks ran `python3` too, so it never got that far [#161].
- Windows: these are read and written as UTF-8 now, not in the system's code page:
  - the notes loaded when a session starts [#143];
  - the input of update_hot, usage_tracker and tests_before_done [#144];
  - settings files, and the files install creates [#145];
  - the `package.json` and `pyproject.toml` that tests_before_done reads [#149];
  - what `/catchup` and the live mail watch print, so an arrow or an emoji in a message doesn't stop them [#147].
- The Cline bridge writes its hook into the folder Cline reads [#203].
- The bridges and the memory server keep working after a Python update, and Gemini's hook starts on Windows [#207].
- Advanced search keeps the local model you chose, builds the graph once Ollama is ready, doesn't embed every note again when you re-run the installer, and works with an emoji in the vault's path [#209].
- doctor and the usage hook close the files they open [#211] (@mohamednabel91).

### Docs
- README: rewritten around the engine [#197], with how to install and use ECX on Windows [#120], who maintains it [#101], how to try a single hook [#171], a Chinese version, a short demo, and the measured results with the scripts behind them [#173] [#187] [#188].
- Two guides: what six hard issues showed about using both agents on one task, and how to have one agent review the other's work [#192].
- [Write your first skill](docs/first-skill.md), a walkthrough [#150] (@952800710).
- Two pages say to use `python` on Windows, and the docs index lists the first-skill guide [#169] (@ShashankS1011).
- The 1.1.0 section below lists six PRs it had left out [#140] (@Divyanshgupta2580).
- PRIVACY.md describes the guard log and what vault search downloads [#206].

### Tests and CI
- CI runs the tests on Windows too, with Python 3.12 [#119].
- Three more test files close the files they open [#126] (@lb1192176991-lab).
- Text files are checked out with LF line endings on every system [#174].
- `test_index_dir` uses a directory junction when Windows refuses a symlink ([97a70fb](https://github.com/saksham10arora-dotcom/ecx/commit/97a70fb), Yash Gupta).

### Fixes in the parts that moved out
These were merged after 1.1.0, before duo, the old search and the personal skills left this repo. Thank you to everyone who worked on them.
- duo: [#133] [#134] [#146] [#162].
- `/video-notes`: [#157] (@ayushdwivedi-stack).
- The tracker staleness alert: [#164] (@hunkyukang).
- Vault search: [#163] [#168] (@hasitpbhatt).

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

The first tagged release. [Release notes](https://github.com/saksham10arora-dotcom/ecx/releases/tag/v1.0.0).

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

[#8]: https://github.com/saksham10arora-dotcom/ecx/pull/8
[#9]: https://github.com/saksham10arora-dotcom/ecx/pull/9
[#10]: https://github.com/saksham10arora-dotcom/ecx/pull/10
[#11]: https://github.com/saksham10arora-dotcom/ecx/pull/11
[#32]: https://github.com/saksham10arora-dotcom/ecx/pull/32
[#33]: https://github.com/saksham10arora-dotcom/ecx/pull/33
[#35]: https://github.com/saksham10arora-dotcom/ecx/pull/35
[#36]: https://github.com/saksham10arora-dotcom/ecx/pull/36
[#37]: https://github.com/saksham10arora-dotcom/ecx/pull/37
[#38]: https://github.com/saksham10arora-dotcom/ecx/pull/38
[#39]: https://github.com/saksham10arora-dotcom/ecx/pull/39
[#40]: https://github.com/saksham10arora-dotcom/ecx/pull/40
[#42]: https://github.com/saksham10arora-dotcom/ecx/pull/42
[#44]: https://github.com/saksham10arora-dotcom/ecx/pull/44
[#45]: https://github.com/saksham10arora-dotcom/ecx/pull/45
[#46]: https://github.com/saksham10arora-dotcom/ecx/pull/46
[#47]: https://github.com/saksham10arora-dotcom/ecx/pull/47
[#48]: https://github.com/saksham10arora-dotcom/ecx/pull/48
[#49]: https://github.com/saksham10arora-dotcom/ecx/pull/49
[#50]: https://github.com/saksham10arora-dotcom/ecx/pull/50
[#52]: https://github.com/saksham10arora-dotcom/ecx/pull/52
[#53]: https://github.com/saksham10arora-dotcom/ecx/pull/53
[#54]: https://github.com/saksham10arora-dotcom/ecx/pull/54
[#55]: https://github.com/saksham10arora-dotcom/ecx/pull/55
[#56]: https://github.com/saksham10arora-dotcom/ecx/pull/56
[#57]: https://github.com/saksham10arora-dotcom/ecx/pull/57
[#58]: https://github.com/saksham10arora-dotcom/ecx/pull/58
[#59]: https://github.com/saksham10arora-dotcom/ecx/pull/59
[#60]: https://github.com/saksham10arora-dotcom/ecx/pull/60
[#61]: https://github.com/saksham10arora-dotcom/ecx/pull/61
[#62]: https://github.com/saksham10arora-dotcom/ecx/pull/62
[#63]: https://github.com/saksham10arora-dotcom/ecx/pull/63
[#64]: https://github.com/saksham10arora-dotcom/ecx/pull/64
[#65]: https://github.com/saksham10arora-dotcom/ecx/pull/65
[#66]: https://github.com/saksham10arora-dotcom/ecx/pull/66
[#68]: https://github.com/saksham10arora-dotcom/ecx/pull/68
[#69]: https://github.com/saksham10arora-dotcom/ecx/issues/69
[#70]: https://github.com/saksham10arora-dotcom/ecx/pull/70
[#71]: https://github.com/saksham10arora-dotcom/ecx/pull/71
[#72]: https://github.com/saksham10arora-dotcom/ecx/pull/72
[#73]: https://github.com/saksham10arora-dotcom/ecx/pull/73
[#74]: https://github.com/saksham10arora-dotcom/ecx/pull/74
[#75]: https://github.com/saksham10arora-dotcom/ecx/pull/75
[#76]: https://github.com/saksham10arora-dotcom/ecx/pull/76
[#77]: https://github.com/saksham10arora-dotcom/ecx/pull/77
[#78]: https://github.com/saksham10arora-dotcom/ecx/pull/78
[#79]: https://github.com/saksham10arora-dotcom/ecx/pull/79
[#80]: https://github.com/saksham10arora-dotcom/ecx/pull/80
[#82]: https://github.com/saksham10arora-dotcom/ecx/pull/82
[#83]: https://github.com/saksham10arora-dotcom/ecx/pull/83
[#84]: https://github.com/saksham10arora-dotcom/ecx/pull/84
[#86]: https://github.com/saksham10arora-dotcom/ecx/pull/86
[#87]: https://github.com/saksham10arora-dotcom/ecx/pull/87
[#88]: https://github.com/saksham10arora-dotcom/ecx/pull/88
[#89]: https://github.com/saksham10arora-dotcom/ecx/pull/89
[#90]: https://github.com/saksham10arora-dotcom/ecx/pull/90
[#91]: https://github.com/saksham10arora-dotcom/ecx/pull/91
[#92]: https://github.com/saksham10arora-dotcom/ecx/pull/92
[#93]: https://github.com/saksham10arora-dotcom/ecx/pull/93
[#94]: https://github.com/saksham10arora-dotcom/ecx/pull/94
[#95]: https://github.com/saksham10arora-dotcom/ecx/pull/95
[#96]: https://github.com/saksham10arora-dotcom/ecx/pull/96
[#97]: https://github.com/saksham10arora-dotcom/ecx/pull/97
[#98]: https://github.com/saksham10arora-dotcom/ecx/pull/98
[#99]: https://github.com/saksham10arora-dotcom/ecx/pull/99
[#100]: https://github.com/saksham10arora-dotcom/ecx/pull/100
[#101]: https://github.com/saksham10arora-dotcom/ecx/pull/101
[#109]: https://github.com/saksham10arora-dotcom/ecx/pull/109
[#110]: https://github.com/saksham10arora-dotcom/ecx/pull/110
[#111]: https://github.com/saksham10arora-dotcom/ecx/pull/111
[#112]: https://github.com/saksham10arora-dotcom/ecx/pull/112
[#113]: https://github.com/saksham10arora-dotcom/ecx/pull/113
[#115]: https://github.com/saksham10arora-dotcom/ecx/pull/115
[#116]: https://github.com/saksham10arora-dotcom/ecx/pull/116
[#117]: https://github.com/saksham10arora-dotcom/ecx/pull/117
[#119]: https://github.com/saksham10arora-dotcom/ecx/pull/119
[#120]: https://github.com/saksham10arora-dotcom/ecx/pull/120
[#123]: https://github.com/saksham10arora-dotcom/ecx/pull/123
[#124]: https://github.com/saksham10arora-dotcom/ecx/pull/124
[#126]: https://github.com/saksham10arora-dotcom/ecx/pull/126
[#127]: https://github.com/saksham10arora-dotcom/ecx/pull/127
[#128]: https://github.com/saksham10arora-dotcom/ecx/pull/128
[#132]: https://github.com/saksham10arora-dotcom/ecx/pull/132
[#133]: https://github.com/saksham10arora-dotcom/ecx/pull/133
[#134]: https://github.com/saksham10arora-dotcom/ecx/pull/134
[#140]: https://github.com/saksham10arora-dotcom/ecx/pull/140
[#141]: https://github.com/saksham10arora-dotcom/ecx/pull/141
[#143]: https://github.com/saksham10arora-dotcom/ecx/pull/143
[#144]: https://github.com/saksham10arora-dotcom/ecx/pull/144
[#145]: https://github.com/saksham10arora-dotcom/ecx/pull/145
[#146]: https://github.com/saksham10arora-dotcom/ecx/pull/146
[#147]: https://github.com/saksham10arora-dotcom/ecx/pull/147
[#148]: https://github.com/saksham10arora-dotcom/ecx/pull/148
[#149]: https://github.com/saksham10arora-dotcom/ecx/pull/149
[#150]: https://github.com/saksham10arora-dotcom/ecx/pull/150
[#152]: https://github.com/saksham10arora-dotcom/ecx/pull/152
[#153]: https://github.com/saksham10arora-dotcom/ecx/pull/153
[#155]: https://github.com/saksham10arora-dotcom/ecx/pull/155
[#157]: https://github.com/saksham10arora-dotcom/ecx/pull/157
[#161]: https://github.com/saksham10arora-dotcom/ecx/pull/161
[#162]: https://github.com/saksham10arora-dotcom/ecx/pull/162
[#163]: https://github.com/saksham10arora-dotcom/ecx/pull/163
[#164]: https://github.com/saksham10arora-dotcom/ecx/pull/164
[#168]: https://github.com/saksham10arora-dotcom/ecx/pull/168
[#169]: https://github.com/saksham10arora-dotcom/ecx/pull/169
[#171]: https://github.com/saksham10arora-dotcom/ecx/pull/171
[#173]: https://github.com/saksham10arora-dotcom/ecx/pull/173
[#174]: https://github.com/saksham10arora-dotcom/ecx/pull/174
[#175]: https://github.com/saksham10arora-dotcom/ecx/pull/175
[#176]: https://github.com/saksham10arora-dotcom/ecx/pull/176
[#177]: https://github.com/saksham10arora-dotcom/ecx/pull/177
[#178]: https://github.com/saksham10arora-dotcom/ecx/pull/178
[#179]: https://github.com/saksham10arora-dotcom/ecx/pull/179
[#180]: https://github.com/saksham10arora-dotcom/ecx/pull/180
[#182]: https://github.com/saksham10arora-dotcom/ecx/pull/182
[#184]: https://github.com/saksham10arora-dotcom/ecx/pull/184
[#185]: https://github.com/saksham10arora-dotcom/ecx/pull/185
[#186]: https://github.com/saksham10arora-dotcom/ecx/pull/186
[#187]: https://github.com/saksham10arora-dotcom/ecx/pull/187
[#188]: https://github.com/saksham10arora-dotcom/ecx/pull/188
[#189]: https://github.com/saksham10arora-dotcom/ecx/pull/189
[#191]: https://github.com/saksham10arora-dotcom/ecx/pull/191
[#192]: https://github.com/saksham10arora-dotcom/ecx/pull/192
[#193]: https://github.com/saksham10arora-dotcom/ecx/pull/193
[#194]: https://github.com/saksham10arora-dotcom/ecx/pull/194
[#195]: https://github.com/saksham10arora-dotcom/ecx/pull/195
[#196]: https://github.com/saksham10arora-dotcom/ecx/pull/196
[#197]: https://github.com/saksham10arora-dotcom/ecx/pull/197
[#198]: https://github.com/saksham10arora-dotcom/ecx/pull/198
[#199]: https://github.com/saksham10arora-dotcom/ecx/pull/199
[#200]: https://github.com/saksham10arora-dotcom/ecx/pull/200
[#208]: https://github.com/saksham10arora-dotcom/ecx/pull/208
[#212]: https://github.com/saksham10arora-dotcom/ecx/pull/212
[#213]: https://github.com/saksham10arora-dotcom/ecx/pull/213
[#203]: https://github.com/saksham10arora-dotcom/ecx/pull/203
[#206]: https://github.com/saksham10arora-dotcom/ecx/pull/206
[#207]: https://github.com/saksham10arora-dotcom/ecx/pull/207
[#209]: https://github.com/saksham10arora-dotcom/ecx/pull/209
[#211]: https://github.com/saksham10arora-dotcom/ecx/pull/211
[#215]: https://github.com/saksham10arora-dotcom/ecx/pull/215
[#216]: https://github.com/saksham10arora-dotcom/ecx/pull/216
[#217]: https://github.com/saksham10arora-dotcom/ecx/pull/217
[#218]: https://github.com/saksham10arora-dotcom/ecx/pull/218
[#219]: https://github.com/saksham10arora-dotcom/ecx/pull/219
[#220]: https://github.com/saksham10arora-dotcom/ecx/pull/220
[#221]: https://github.com/saksham10arora-dotcom/ecx/pull/221
[#222]: https://github.com/saksham10arora-dotcom/ecx/pull/222
[#223]: https://github.com/saksham10arora-dotcom/ecx/pull/223
[#224]: https://github.com/saksham10arora-dotcom/ecx/pull/224
[#233]: https://github.com/saksham10arora-dotcom/ecx/pull/233
[#234]: https://github.com/saksham10arora-dotcom/ecx/pull/234
[#235]: https://github.com/saksham10arora-dotcom/ecx/pull/235
[#236]: https://github.com/saksham10arora-dotcom/ecx/pull/236
[#240]: https://github.com/saksham10arora-dotcom/ecx/pull/240
[#241]: https://github.com/saksham10arora-dotcom/ecx/pull/241
[#243]: https://github.com/saksham10arora-dotcom/ecx/pull/243
[#249]: https://github.com/saksham10arora-dotcom/ecx/pull/249
[#250]: https://github.com/saksham10arora-dotcom/ecx/pull/250
[#256]: https://github.com/saksham10arora-dotcom/ecx/pull/256
[#257]: https://github.com/saksham10arora-dotcom/ecx/pull/257
[#263]: https://github.com/saksham10arora-dotcom/ecx/pull/263
[#264]: https://github.com/saksham10arora-dotcom/ecx/pull/264
[#265]: https://github.com/saksham10arora-dotcom/ecx/pull/265
[#266]: https://github.com/saksham10arora-dotcom/ecx/pull/266
[#267]: https://github.com/saksham10arora-dotcom/ecx/pull/267
[#268]: https://github.com/saksham10arora-dotcom/ecx/pull/268
[#272]: https://github.com/saksham10arora-dotcom/ecx/pull/272
[#273]: https://github.com/saksham10arora-dotcom/ecx/pull/273
[#274]: https://github.com/saksham10arora-dotcom/ecx/pull/274
[#275]: https://github.com/saksham10arora-dotcom/ecx/pull/275
[#276]: https://github.com/saksham10arora-dotcom/ecx/pull/276
[#277]: https://github.com/saksham10arora-dotcom/ecx/pull/277
