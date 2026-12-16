# Privacy policy

Last updated: 16 December 2026

ECX (everything-claude-codex) is open-source software that runs on your own computer. It has no servers, no accounts and no analytics. The maintainer never receives your notes, your prompts, your code or anything about you.

This policy covers the ECX repository, the ECX plugin for Claude Code and Codex, and the `/ecx:setup` skill.

## What stays on your computer

- **Your notes and memory.** The vault folder, the session memory files (such as `hot.md`) and the messages Claude Code and Codex leave each other are plain files on your disk.
- **Your first name**, which the installer asks for so the agents can use it. It is written only to files on your computer.
- **The danger guard.** It reads each Bash command and, for some git commands, the status of the repository you are in. It decides on your computer and sends nothing anywhere.
- **The health check (`ecx doctor`)**, the hooks and the skills. They read and write local files only.

## When ECX connects to the internet

| What | When | What is sent |
|---|---|---|
| Downloading ECX | `/ecx:setup`, `git clone`, plugin install | A normal download from GitHub. |
| Install count | Only if you answer yes, or pass `--count-install` | One download of a small file from this repository's GitHub releases. No data about you is included. GitHub sees the request as it sees any download. |
| Phone access | Only with `--with-phone` | Your vault is pushed to a GitHub repository that you own and choose. ECX checks that it is private before pushing. |
| Watchdog alerts | Only if you add your own Telegram bot | A short alert that an agent owes a reply, sent to your bot through Telegram's API. |
| Notes search graph | Only with `--with-search` | The relationship graph sends note text to the model named in `ECX_LLM_MODEL` through Ollama. The default, `gemma4:31b-cloud`, runs on Ollama's cloud under your own Ollama account. Set a local model to keep this on your computer. The meaning and image search run locally; their model files are downloaded from Hugging Face the first time. |
| Video notes | Only when you run `/video-notes` on a link | The video and its captions are downloaded from the site you give it. |

Claude Code and Codex themselves send your conversations to Anthropic and OpenAI under your own accounts and their own privacy policies. ECX adds nothing to what they send, beyond the files it asks them to read.

## Third parties

ECX sells, shares or receives no personal data. The services listed above (GitHub, Telegram, Ollama, and the sites you download videos from) handle requests under their own privacy policies.

## Children

ECX is a developer tool and is not intended for anyone under 18.

## Removing ECX

`~/ecx/install.sh --uninstall --vault <your vault>` takes out what ECX added. Your notes are never deleted. Uninstalling the plugin from Claude Code or Codex removes the plugin files.

## Changes and contact

Changes to this policy are made in this file, and its history is public in the repository. Questions: open an issue at https://github.com/saksham10arora-dotcom/everything-claude-codex/issues.
