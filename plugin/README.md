# ECX plugin

ECX makes Claude Code and Codex work as one team: both agents read one shared memory and see each other's latest messages, so a task started in one can be finished in the other without explaining it twice.

This plugin gives you two things:

- **A danger guard on every Bash command.** It blocks commands that would wipe a disk or your home folder, and asks first before risky ones such as force pushes, recursive deletes, cloud and database wipes, and git commands that throw away unsaved work. It reads only the command text and the repository status in your current folder, and it sends nothing anywhere.
- **`/ecx:setup`**, which installs the full ECX setup with you: it clones the repository to `~/ecx`, shows a dry run of every file it would write, then runs the installer and the `ecx doctor` health check. The only network requests are the clone from GitHub and, only if you say yes, one request that adds your install to the public install count. Nothing about you is sent.

Full documentation, benchmarks and source: https://github.com/saksham10arora-dotcom/everything-claude-codex

Privacy: https://github.com/saksham10arora-dotcom/everything-claude-codex/blob/main/PRIVACY.md
