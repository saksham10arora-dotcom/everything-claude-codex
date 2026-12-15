# ECX

ECX makes Claude Code and Codex work as one team: both agents read one shared memory and see each other's latest messages, so a task started in one can be finished in the other without explaining it twice.

This plugin adds one command, `/ecx:setup`, which installs the full ECX setup with you. It clones the repository to `~/ecx`, shows a dry run of every file it would write, then runs the installer and the `ecx doctor` health check. The setup includes a danger guard that blocks commands that would wipe a disk or your home folder and asks before risky ones such as force pushes, recursive deletes and cloud or database wipes, plus skills, session memory and notes search.

The only network requests are the clone from GitHub and, only if you say yes, one request that adds your install to the public install count. Nothing about you is sent.

Full documentation, benchmarks and source: https://github.com/saksham10arora-dotcom/everything-claude-codex

Privacy: https://github.com/saksham10arora-dotcom/everything-claude-codex/blob/main/PRIVACY.md
