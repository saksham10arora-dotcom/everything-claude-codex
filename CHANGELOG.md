# Changelog

What changed in ECX, newest first. ECX ships from `main`; tagged releases are listed on the [releases page](https://github.com/saksham10arora-dotcom/everything-claude-codex/releases). The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## Unreleased

Everything merged since 1.0.0.

### Added
- agent-sync: owed replies, a live mail watch, and `/watchdog`, which tells you when the other agent's reply is late [#53]. Watchdog pings over Telegram [#54]. `/watchdog` starts the live watch together with the alarm [#55], and `/watchdog off` stops both agents' watches [#56].
- `/standup` skill: yesterday, today, blockers [#40] (@Vineetpandey0).
- `/inbox` skill: files inbox notes after you confirm [#65].
- `doctor --json` for machine-readable health output [#42] [#50] (@Suraj-codes1410).
- doctor flags a signed-out GitHub CLI, and skipped pushes when phone sync is on [#79].
- notify_done: quiet hours with `ECX_QUIET_HOURS`, including ranges past midnight [#46] (@jay23606), and Linux notifications with `notify-send` [#63].
- tests_before_done: Bun and Deno projects [#47] (@jay23606), and pnpm or yarn when the repo has their lockfile [#64].
- Opt-in install count, and a team setup section in the README [#44].
- `bench/duo`: duo on a hard subset of SWE-bench Verified.

### Changed
- agent-sync reads Codex sessions from `$CODEX_HOME` and Claude transcripts from `$CLAUDE_CONFIG_DIR` when they're set [#39].
- The status line prints no colour when `NO_COLOR` is set [#49] (@AyhamJo7).
- install: re-runs update hooks in place, moved-ECX links are fixed, bad JSON stops the install, and cron paths are quoted [#75].
- uninstall takes out only what ECX added and keeps your later changes to settings [#76].

### Fixed
- agent-sync: mail ids are locked, damaged lines are skipped, file names are made safe, and a missing mail file can be watched [#73].
- `/catchup` reads transcripts with invalid UTF-8 instead of crashing [#78].
- update_hot keeps backslashes in compaction summaries and replaces its block cleanly [#77].
- The status line keeps counting mail when a row is invalid [#84].
- Windows: shell hooks and test commands use `python`, since `python3` opens the Microsoft Store there [#72]; shell scripts keep LF line endings on every checkout [#70]; the status line and agent-sync print and write UTF-8 [#87].

### Security
- The guard asks before destructive `git clean` commands [#45] [#48] (@Aaqibhafeezkhan), and before piping a download into a shell (`curl | sh`) [#62].
- Fixes from a security audit [#61], and gaps closed in the guard, the read allow-list and the Stop hooks [#74].
- The duo server validates request data [#82].
- Phone sync checks that the vault's push destination is private before pushing [#83].
- A security policy (SECURITY.md), Dependabot, and workflow actions pinned to commit SHAs [#58] [#80] [#66].

### Docs
- Codex Cloud: the one-time setup, and how to approve phone captures [#37] [#38].
- Linux and WSL setup guide [#88] (@Aaqibhafeezkhan).
- README: using ECX with Obsidian's official agent plugin [#52].

### Tests and CI
- New tests for `jobs/tracker_staleness.py` [#57] (@jay23606), watch-notes `parse_vtt` [#59] (@KiranSinha872) and `hooks/usage_report.py` [#60] (@harshi27-droid).
- Temp homes in tests set `USERPROFILE` next to `HOME`, so tests on Windows don't touch the real home folder [#86].
- CI lints Python with ruff [#68] and the shell scripts with shellcheck [#71].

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
