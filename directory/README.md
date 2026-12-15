# ECX

ECX makes Claude Code and Codex work as one team: both agents read one shared memory and see each other's latest messages, so a task started in one can be finished in the other without explaining it twice.

This plugin adds one command, `/ecx:setup`, which explains what ECX adds and sends you to the install page: https://github.com/saksham10arora-dotcom/everything-claude-codex#install-in-30-seconds

ECX itself is installed from that page, starting with a dry run that changes nothing. It includes a danger guard that blocks commands that would wipe a disk or your home folder and asks before risky ones such as force pushes, recursive deletes and cloud or database wipes, plus skills, session memory and notes search.

The plugin runs nothing, downloads nothing and makes no network requests.

Full documentation, benchmarks and source: https://github.com/saksham10arora-dotcom/everything-claude-codex

Privacy: https://github.com/saksham10arora-dotcom/everything-claude-codex/blob/main/PRIVACY.md
