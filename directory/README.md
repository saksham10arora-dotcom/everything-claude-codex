# ECX

ECX makes Claude Code and Codex work as one team: both agents read one shared memory and see each other's latest messages, so a task started in one can be finished in the other without explaining it twice.

This plugin adds one command, `/ecx:setup`, which walks you through installing the full ECX setup. It asks for your notes folder and first name, then shows the exact commands to run in your own terminal: the clone, a dry run of every file the installer would write, the install and the `ecx doctor` health check. The plugin itself runs nothing and downloads nothing. The setup includes a danger guard that blocks commands that would wipe a disk or your home folder and asks before risky ones such as force pushes, recursive deletes and cloud or database wipes, plus skills, session memory and notes search.

The plugin makes no network requests. The commands it shows download ECX from GitHub when you run them.

Full documentation, benchmarks and source: https://github.com/saksham10arora-dotcom/everything-claude-codex

Privacy: https://github.com/saksham10arora-dotcom/everything-claude-codex/blob/main/PRIVACY.md
