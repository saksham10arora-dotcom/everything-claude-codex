---
name: setup
description: Walk the user through installing the full ECX setup (one memory shared by Claude Code and Codex, a danger guard, skills, hooks, notes search). Use when the user runs /ecx:setup or asks how to set up or install ECX.
---

# Set up ECX

Guide the user through installing ECX themselves. Do not run any of these commands yourself, do not download anything and do not fetch any web page: show the commands for the user to copy into their own terminal, and answer questions about them.

1. Ask the user two things in one message:
   - Where their notes folder should live (default `~/vault`; an existing folder is fine, nothing in it is overwritten).
   - Their first name, which the agents use.
2. Show the commands with their answers filled in, each in its own code block, and explain each in one line:
   - Get the code: `git clone --depth 1 https://github.com/saksham10arora-dotcom/everything-claude-codex ~/ecx`
   - See what would change, without changing anything: `~/ecx/install.sh --vault <folder> --name <name> --dry-run`
   - Install: `~/ecx/install.sh --vault <folder> --name <name>`
   - Check the result: `~/ecx/bin/ecx doctor`
3. Mention, only if they ask what else there is: `--with-search` (notes search by meaning, graph and image), `--with-cron` (nightly re-index), `--with-phone` (phone access through a private GitHub repo) and `--count-install` (adds the install to the public install count; nothing about them is sent).
4. If they paste output back, explain it. If `ecx doctor` reports a failure, give the exact fix it names.
5. When they are done, tell them to restart Claude Code and Codex so the new hooks and skills load, then to try `/boot`.

The install includes a danger guard that blocks commands that would wipe a disk or the home folder and asks before risky ones such as force pushes, recursive deletes and cloud or database wipes.
