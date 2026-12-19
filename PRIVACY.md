# Privacy policy

Last updated: 16 December 2026

ECX (everything-claude-codex) is open-source software that runs on your own computer. It has no servers, no accounts and no analytics. The maintainer never receives your notes, your prompts, your code or anything about you.

This policy covers the ECX repository, the ECX plugin for Claude Code and Codex, and the `/ecx:setup` skill.

## What stays on your computer

- **Your notes and memory.** The vault folder, the session memory files (such as `hot.md`) and the messages Claude Code and Codex leave each other are plain files on your disk.
- **Your first name**, which the installer asks for so the agents can use it. It is written only to files on your computer.
- **The danger guard.** It reads each Bash command and, for some git commands, the status of the repository you are in. It decides on your computer and sends nothing anywhere. When it blocks a command or asks before one runs, it writes one line to a log on your computer, `~/.ecx/guard.jsonl`, with the time, the decision, the reason, the folder and the command, with tokens and passwords masked. When the log passes 1 MB it starts over, keeping one older file. Setting `ECX_GUARD_LOG` to another path moves the log there.
- **The health check (`ecx doctor`)**, the hooks and the skills. They read and write local files only.

## When ECX connects to the internet

| What | When | What is sent |
|---|---|---|
| Downloading ECX | `/ecx:setup`, `git clone`, plugin install | A normal download from GitHub. |
| Install count | Only if you answer yes, or pass `--count-install` | One download of a small file from this repository's GitHub releases. No data about you is included. GitHub sees the request as it sees any download. |
| Phone access | Only with `--with-phone` | Your vault is pushed to a GitHub repository that you own and choose. ECX checks that it is private before pushing. |
| Vault search | Only with `--with-search` | If qmd is missing, ECX installs it with npm or Bun, which downloads the qmd package. With `--with-search smart`, `qmd embed` also downloads its models (300 MB or more) the first time it runs. |
| Advanced search | Only with `--with-search advanced` | pip downloads the Python packages from PyPI, and the first index downloads an embedding model. If Ollama is installed, the knowledge graph is built with the model in `ECX_LLM_MODEL`; the default is an Ollama cloud model, so note text is sent to Ollama's cloud under your Ollama account. Set `ECX_LLM_MODEL` to a local model to keep it on your computer. |
| Watchdog alerts | Only if you add your own Telegram bot | A short alert that an agent owes a reply, sent to your bot through Telegram's API. |
| Waking agents | Only with `/ecx:watchdog on` or `--with-wake` | Nothing leaves your computer. The mail is handed to your open Claude Code session over its local socket, and to Codex with `codex queue`, which Codex then sends to OpenAI like any message you type. To find those sessions ECX keeps a list in `~/.agent-sync/sessions/` (session id, folder, permission mode, and Claude Code's local inbox socket and token), readable only by you (mode 600). |

Searching the knowledge graph of advanced search uses the same model as building it. With the default model, your question and the notes found for it go to Ollama's cloud too. ECX remembers the `ECX_LLM_MODEL` that was set when you ran the installer.

Claude Code and Codex themselves send your conversations to Anthropic and OpenAI under your own accounts and their own privacy policies. ECX adds nothing to what they send, beyond the files it asks them to read.

## Third parties

ECX sells, shares or receives no personal data. The services listed above (GitHub and Telegram) handle requests under their own privacy policies.

## Children

ECX is a developer tool and is not intended for anyone under 18.

## Removing ECX

`~/ecx/install.sh --uninstall --vault <your vault>` takes out what ECX added. Your notes are never deleted. Uninstalling the plugin from Claude Code or Codex removes the plugin files.

## Changes and contact

Changes to this policy are made in this file, and its history is public in the repository. Questions: open an issue at https://github.com/saksham10arora-dotcom/everything-claude-codex/issues.
