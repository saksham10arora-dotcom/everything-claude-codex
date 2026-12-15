---
name: setup
description: Install the full ECX setup (one memory shared by Claude Code and Codex, skills, hooks, notes search). Use when the user runs /ecx:setup or asks to set up or install ECX.
---

# Set up ECX

The plugin already guards Bash commands. This installs the rest from a clone in `~/ecx`.

1. Get the code. If `~/ecx/install.sh` exists, run `git -C ~/ecx pull --ff-only`. Otherwise run
   `git clone --depth 1 https://github.com/saksham10arora-dotcom/everything-claude-codex ~/ecx`.
2. Ask the user three things in one message:
   - Where their notes folder should live (default `~/vault`; an existing folder is fine, nothing in it is overwritten).
   - Their first name, which the agents use.
   - Whether to add this install to the public install count (one request to GitHub, nothing about them is sent). Default no.
3. Show the plan: run `~/ecx/install.sh --vault <folder> --name <name> --dry-run` and summarize what it would write, link or merge.
   Ask whether to go ahead.
4. On yes, run `~/ecx/install.sh --vault <folder> --name <name>`, adding `--count-install` only if they said yes to the count.
   Offer the extras by name only if they ask what else there is: `--with-search` (notes search by meaning, graph and image),
   `--with-cron` (nightly re-index) and `--with-phone` (phone access through a private GitHub repo).
5. Run `~/ecx/bin/ecx doctor` and report what passed and the exact fix for anything that failed.
6. Tell them to restart Claude Code and Codex so the new hooks and skills load, then to try `/boot`.

The full install adds its own copy of the danger guard. Both copies make the same decision, so keeping the plugin installed is harmless.
