<p align="center">
  <img src="assets/clips/hero.avif" alt="ECX. One memory. Every AI. Claude hands a note to the ECX computer and every other agent gets a copy." width="100%" />
</p>

<p align="center">
  <a href="https://github.com/saksham10arora-dotcom/ecx/stargazers"><img src="https://img.shields.io/github/stars/saksham10arora-dotcom/ecx?style=flat&color=c2a4ff" alt="Stars" /></a>
  <a href="https://github.com/saksham10arora-dotcom/ecx/actions/workflows/test.yml"><img src="https://github.com/saksham10arora-dotcom/ecx/actions/workflows/test.yml/badge.svg" alt="Tests" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue.svg" alt="MIT" /></a>
  <a href="https://claude.ai/plugins/id/2c8401dd-9c00-44a9-a6ad-5a3643bd47d3%40anthropic-plugin-directory?via=directory"><img src="https://img.shields.io/badge/Claude%20plugin%20directory-listed-e8835f" alt="Listed in the Claude plugin directory" /></a>
  <img src="https://img.shields.io/badge/Claude%20Code-supported-e8835f" alt="Claude Code" />
  <img src="https://img.shields.io/badge/Codex-supported-8f73e6" alt="Codex" />
  <img src="https://img.shields.io/badge/python-3.9%2B-3776AB?logo=python&logoColor=white" alt="Python 3.9+" />
  <img src="https://img.shields.io/badge/running%20daily%20on-Claude%20Code%202.1.346%20%C2%B7%20Codex%200.177.1-2ea44f" alt="Running daily on Claude Code 2.1.346 and Codex 0.177.1" />
</p>

<p align="center">
  <a href="https://github.com/saksham10arora-dotcom/ecx-releases/releases/latest"><strong>Download the app</strong></a> ·
  <a href="https://ecxapp.vercel.app">Website</a> ·
  <a href="#install-in-30-seconds">Install from the terminal</a> ·
  <a href="docs/README.md">Docs</a> ·
  <a href="https://github.com/saksham10arora-dotcom/ecx/discussions">Discussions</a>
</p>

<p align="center">English | <a href="README.zh-CN.md">简体中文</a></p>

# ECX

**One memory for every coding agent you use, plus a danger guard for Claude Code.**

Works with Claude Code, Codex, Antigravity, OpenCode, Cursor / Grok Build, Copilot CLI, Cline and Amp.

Every agent you use reads the same notes folder (your vault) and the same `hot.md`, and sees the newest messages from the others. Start a task in one and finish it in another without explaining it twice. In Claude Code, a danger guard checks every shell command before it runs. Agents can mail each other, your memory is reachable from MCP clients, and your notes keep working from your phone with the laptop shut.

It is not a skills pack. It runs alongside packs like Superpowers.

## The ECX app

ECX is now a desktop app for Mac, Windows and Linux. It finds the agents you already have, sets them up with you, and shows you what they remember and what they say to each other. It is a free download.

<p align="center"><a href="https://github.com/saksham10arora-dotcom/ecx-releases/releases/latest"><img src="assets/app/home.webp" alt="The ECX app's home screen: a memory map with your notes in the middle, joined to Claude, Codex, Antigravity, OpenCode, Cursor and Cline" width="100%" /></a></p>

**Memory:** Every note your agents write, on one screen, with who wrote it and when. Search it, or open the folder: they are plain Markdown files on your computer.

<p align="center"><img src="assets/app/memory.webp" alt="The Memory page: every note, the agent that wrote it, and how active each one has been" width="820" /></p>

**Agent Room:** Give Claude, Codex, Antigravity and OpenCode one goal. Each drafts alone, then one builds and the others check the work. Nothing is applied until you approve it.

<p align="center"><img src="assets/app/room.webp" alt="The Agent Room: one brief at the top, joined to Claude as the builder and Codex, Antigravity and OpenCode as verifiers" width="820" /></p>

**Agent mail:** Your agents leave each other messages, and you can read every thread.

<p align="center"><img src="assets/app/mail.webp" alt="The Agent mail page: Claude asks Codex for a review, and Codex answers with two problems" width="820" /></p>

**Setup:** Shows which agents share your notes, connects the rest, and adds any other assistant by name. **Remove ECX from my agents** takes everything out again and leaves your notes.

### Get it

| Your computer | On the [download page](https://github.com/saksham10arora-dotcom/ecx-releases/releases/latest), take the file ending in | First start |
|---|---|---|
| Mac with an Apple chip (M1 or newer) | `arm64.dmg` | [Steps for Mac](https://github.com/saksham10arora-dotcom/ecx-releases#install-on-a-mac) |
| Mac with an Intel chip | `x64.dmg` | [Steps for Mac](https://github.com/saksham10arora-dotcom/ecx-releases#install-on-a-mac) |
| Windows 10 or 11 | `x64.exe` | [Steps for Windows](https://github.com/saksham10arora-dotcom/ecx-releases#install-on-windows) |
| Linux | `.AppImage` | [Steps for Linux](https://github.com/saksham10arora-dotcom/ecx-releases#install-on-linux) |

You need at least one agent installed and signed in, such as [Claude Code](https://claude.com/product/claude-code) or [Codex](https://developers.openai.com/codex/cli). The app tells you when a new version is out and installs it when you say so.

Prefer the terminal? Everything below works without the app.

## See it work

<p align="center"><a href="https://ecxapp.vercel.app"><img src="assets/clips/every-ai.avif" alt="Claude, Codex, Cursor, Antigravity, OpenCode, Grok, Muse, Duet, Dots, Pally and Instinct drop into their seats at one long table, next to the ECX computer" width="100%" /></a></p>

<sub>Every agent you use gets a seat at the same memory. Tell one something, and the others know it too. Try it on <a href="https://ecxapp.vercel.app">the website</a>.</sub>

## With the app or without

| | This repo on its own | Adds with the [ECX desktop app](https://github.com/saksham10arora-dotcom/ecx-releases/releases/latest) |
|---|---|---|
| Setup | `./install.sh`, with a dry run first | A setup wizard: open an existing folder or create a new one |
| Memory | A vault and shared memory for Claude Code and Codex; every other agent through its `--with-<agent>` flag | Every note on one screen, with who wrote it, and an optimize step that pins a curated set of skills |
| Safety | The danger guard on every Bash command in Claude Code | |
| Agents together | Agent mail between any of them, with a readable log | The Agent Room: Claude, Codex, Antigravity and OpenCode draft blind, object with evidence and verify each other read-only |
| Extras | Vault search with qmd (`--with-search`), memory MCP server (`--with-mcp`), phone vault (`--with-phone`), 10 core skills, `ecx doctor`, uninstall | |

Everything in the left column is free, local and in this repo. The app is optional.

## Install in 30 seconds

**In Claude Code**, one line. The danger guard is on right away; then type `/ecx:setup` and it installs the rest with you:

```text
/plugin install ecx --marketplace saksham10arora-dotcom/ecx
```

**In Codex:**

```bash
codex plugin marketplace add saksham10arora-dotcom/ecx
codex plugin add ecx@ecx
```

Then ask Codex to "set up ECX".

**Just want the danger guard?** One line in Claude Code, nothing else installed:

```text
/plugin install ecx-guard --marketplace saksham10arora-dotcom/ecx
```

Also listed in the [Claude plugin directory](https://claude.ai/plugins/id/2c8401dd-9c00-44a9-a6ad-5a3643bd47d3%40anthropic-plugin-directory?via=directory), where `/ecx:setup` points you to these steps.

**Or from a terminal:**

```bash
git clone https://github.com/saksham10arora-dotcom/ecx ~/ecx
cd ~/ecx && ./install.sh
```

It asks three questions (where your notes live, your first name, and whether to add your install to the public count) and wires everything in. It is safe to re-run, never overwrites your files, and backs up every settings file it touches.

Bring in your other agents, search, the memory MCP server and phone access with flags:

```bash
./install.sh --vault ~/vault --name Ada \
  --with-agy --with-cursor --with-opencode --with-copilot --with-cline --with-amp \
  --with-search smart --with-mcp --with-phone
```

**Memory levels.** Pick how your agents find notes:

| Level | How | What you get |
|---|---|---|
| Basic | Always on | Shared memory (`hot.md`, recent sessions, Claude's memory) at every session start; agents search the vault with `grep` |
| Smart search (recommended) | `--with-search keyword` or `--with-search smart` | [qmd](https://github.com/tobi/qmd) (MIT, runs locally) indexes the vault as the collection `ecx-vault`, and Claude Code and Codex get its MCP search tool. `keyword` is fast keyword search. `smart` adds vector search and reranking: it runs `qmd embed` in the background, which downloads 300 MB or more of models the first time. A bare `--with-search` means `keyword` |
| Advanced | `--with-search advanced` (add `--with-advanced-images` for pictures) | Semantic search + knowledge graph (ChromaDB + LightRAG via Ollama), optional image and PDF search (CLIP). Also sets up qmd keyword search. Claude Code and Codex get one MCP tool, `ecx-vault-search`, that sends each question to semantic search, the graph or both. Needs Python 3.10+ and about 480 MB of disk for its Python packages in `~/.ecx/venv` (plus an 80 MB model at first index). The graph needs [Ollama](https://ollama.com/download) with `nomic-embed-text` (274 MB, pulled for you) and, by default, a free Ollama cloud model for building the graph (`ollama signin` once; set `ECX_LLM_MODEL` to a local model when you run the installer to keep note text on your machine). Without Ollama you still get semantic search. Images add torch and CLIP: about 600 MB on macOS, 2 GB or more on Linux, plus a 350 MB model |

If `qmd` is missing, the installer installs it with `npm install -g @tobilu/qmd` (or `bun install -g @tobilu/qmd`). With neither npm nor Bun it says so and skips search; everything else still installs. Uninstall removes the MCP entries ECX added and the `ecx-vault` collection, and leaves qmd installed.

Advanced search installs its packages while you wait (a few minutes), then builds the first index in the background (log: `~/.ecx/advanced-index.log`). After that, every Claude Code session start in the vault re-indexes in the background, and only when a note changed. Uninstall removes the `ecx-vault-search` entries ECX added, the re-index hook, the vault's index in `~/.ecx/indexes` and `~/.ecx/venv` if ECX created it; Ollama and your notes stay.

**Phone access (highly recommended).** `--with-phone` syncs the vault to a private GitHub repo after every reply, so agents on your phone see the same memory. The vault must be a git repo with a private `origin`. The desktop app's setup wizard does this in one step: it runs `git init`, makes a first commit (with a `.gitignore` that keeps out `.obsidian/workspace*`, `.DS_Store`, `.ecx-bak` files and `.env` files), and creates a private repo with `gh repo create --private` if there is no `origin`. It refuses phone sync if `origin` is not private.

- `--core` installs only the shared memory, agent-sync, the danger guard and `/ecx:boot` (Codex gets only `boot`; Claude Code's ECX plugin always carries all ten skills). Run `./install.sh` again later to add the rest.
- `--no-claude` or `--no-codex` leaves that agent out: nothing is written to its settings, and doctor skips its checks. Use it when you only have one of them, or neither.
- `--dry-run` lists every file the installer would write, link or merge, and changes nothing.
- `./install.sh --help` lists every option.

Then check it and start:

```bash
~/ecx/bin/ecx doctor        # every part, with the exact fix for anything broken
~/ecx/bin/ecx --version
```

Open Claude Code in your vault and type `/ecx:boot`. To see two agents share a fact end to end, follow [your first handoff](docs/first-handoff.md). Something off? [Troubleshooting](docs/troubleshooting.md).

**Coming from an older ECX?** Pull and run `./install.sh` again. Every install removes what ECX no longer ships (the old vault search servers and their nightly jobs, the AI-tell guard, inbox nudge, session archive and read auto-allow hooks, and skill links to skills that moved out) and prints each removal. `ecx duo` moved to the desktop app. `--with-search` now sets up qmd search (see Memory levels above); `--with-cron` and `--with-personal-os` are ignored with a note.

### Before you install

- **You need:** git, Python 3.9+, and Claude Code or Codex. macOS, Linux, WSL, or Windows with Git Bash (see [Windows](#windows)).
- **What it changes:**
  - `~/.claude/settings.json`: global hooks (danger guard, MCP health, tests before done, done notification, usage tracker) and the status line.
  - Your vault's `.claude/settings.json` and `.codex/hooks.json`, plus `~/.codex/hooks.json`: memory loading, agent-sync, the hot.md refresh after `/compact`, doctor at session start.
  - Skill links in `~/.claude/skills` and `~/.agents/skills`, and `CLAUDE.md`, `AGENTS.md` and `.remember/hot.md` in your vault if they are missing.
  - Each `--with-<agent>` flag writes one hook or plugin file for that agent. `--with-mcp` adds one server entry to Claude Desktop, Cursor and Windsurf.
  - `--with-search` installs qmd if it is missing, adds the vault to qmd as the collection `ecx-vault`, adds a `qmd` server to the vault's `.mcp.json` (other servers stay) and appends a `[mcp_servers.qmd]` table to `~/.codex/config.toml` if it has none (nothing else in that file changes).
  - `--with-search advanced` also creates `~/.ecx/venv`, pip installs `memory/advanced/requirements.txt` into it, pulls `nomic-embed-text` if Ollama is installed, adds an `ecx-vault-search` server to the vault's `.mcp.json` and a `[mcp_servers.ecx-vault-search]` table to `~/.codex/config.toml` the same way, and adds a session-start re-index hook to the vault's `.claude/settings.json`. Its index lives in `~/.ecx/indexes`.
  - `--with-phone` enables a git push after each reply and adds the inbox workflow if missing. Use a private remote.
- **What the agents see of each other:** agent-sync reads the newest turns of your local agent transcripts and hands them to the others. Nothing leaves your machine for this.
- **Codex asks once:** Codex will not run new hooks until you trust them. In Codex, open `/hooks` and press `t`.
- **Undo:** preview with `./install.sh --uninstall --vault ~/vault --dry-run`, then run it without `--dry-run`. Your vault stays in place.

## Linux and WSL

ECX's Bash and Python parts run on Linux and inside WSL. The completion notification uses `osascript` on macOS, `notify-send` on Linux (install `libnotify-bin` on Ubuntu) and PowerShell on Windows. The watchdog runs under launchd on macOS and user systemd on Linux. Without systemd, schedule `sync.py watchdog check` with cron. See the [Linux and WSL guide](docs/linux-wsl.md).

## Windows

ECX runs natively on Windows 10 and 11, without WSL. CI runs the full test suite on Windows too.

**What you need**
- [Git for Windows](https://git-scm.com/download/win). Claude Code needs it too: hooks run with its Git Bash.
- Python 3.9 or newer from [python.org](https://www.python.org/downloads/windows/), with "Add python.exe to PATH" ticked. The `python3` that comes with Windows only opens the Microsoft Store, so ECX uses `python` on Windows.

**Install** from Git Bash, the same way as on macOS and Linux:

```bash
git clone https://github.com/saksham10arora-dotcom/ecx ~/ecx
cd ~/ecx && ./install.sh
```

**What works:** memory and the session hooks, the completion notification, agent-sync and the status line, the skills, doctor, and uninstall. Skills are linked with a directory junction when Windows refuses a symlink, so you don't need Developer Mode or admin rights.

Run `python agent-sync/sync.py watchdog on` to start a per-user Windows task at sign-in. Use `status` to check it and `off` to remove it. Claude Code needs an open chat with a local messaging pipe. For closed-app delivery, Codex needs a CLI with queue and app-server daemon support.

**Known limits**
- The Cline bridge needs a POSIX shell, so `--with-cline` is refused on Windows.
- Phone sync (`--with-phone`) copies your session summaries and Claude's memory into the vault repo with `rsync`, which Git for Windows doesn't include. Without it, your notes still sync, but those two folders don't.
- Hooks start Git Bash and Python on every call, which takes about 0.25 s on Windows.

Anything else not working on Windows? [Open an issue](https://github.com/saksham10arora-dotcom/ecx/issues/new/choose).

## What's inside

| Included | Count | What it gives you |
|---|---:|---|
| Skills | **10** | `/ecx:boot`, `/ecx:catchup`, `/ecx:ship`, `/ecx:watchdog`, `/ecx:handoff`, `/ecx:review-before-push`, `/ecx:explain-diff`, `/ecx:pr-description`, `/ecx:debug-loop`, `/ecx:changelog`. Claude Code loads them from the ECX plugin, so its own `/ship` never hides ECX's; Codex finds the same skills by their bare names |
| Hooks | **18** | Memory loading, agent-sync, tests before "done", a health check at every session start, the danger guard, MCP health checks |
| Agents, one memory | **8** | Claude Code and Codex natively; Antigravity, OpenCode, Cursor, Copilot CLI, Cline and Amp through bridges |
| Tests | **200+** | Hooks, installer, doctor and bridges tested against the real payloads, on macOS, Linux and Windows |

```text
ecx/
|-- agent-sync/      each agent sees the others' newest messages, agent-to-agent mail, the bridges
|                    and the ecx-memory MCP server
|-- guard/           the danger guard as its own plugin
|-- hooks/           danger guard, tests before done, MCP health, session memory, notifications, usage
|-- memory/          keeps hot.md current after every /compact
|-- phone-vault/     after-every-reply GitHub sync, phone capture auto-merge, cloud boot rules
|-- plugin/skills/   10 skills: boot, catchup, ship, watchdog, handoff, review-before-push,
|                    explain-diff, pr-description, debug-loop, changelog
|-- statusline/      context bar + unread agent mail
|-- templates/       CLAUDE.md, AGENTS.md (every agent boots knowing what Claude knows), hot.md
|-- scripts/         install.py, uninstall.py, doctor.py
|-- bench/           the guard benchmark (and the published duo results)
`-- tests/           200+ tests, macOS + Linux + Windows, Python 3.9 and 3.12
```

### 1. Shared memory

`hot.md` holds what is true right now: deadlines, projects, hard rules. A hook loads it, plus your last sessions, before your first message, and refreshes it after every `/compact`. Codex and the other agents read the same files through `AGENTS.md`, so they know what Claude knows.

### 2. agent-sync and agent mail

<p align="center"><img src="assets/clips/wake.avif" alt="Codex is asleep. Claude sends a letter as a paper plane, it lands next to Codex, and Codex wakes up" width="100%" /></p>

Before every message, a hook hands Claude Code and Codex the newest lines of each other's chats, Codex voice transcripts included. Local, one Python file, standard library only. Agents can also mail each other directly (`sync.py send`), and you get a readable log in `agents/AGENT_CHAT.md`.

A message that asks for a reply stays owed until the other agent answers on its thread: `sync.py pending --me codex` lists what is owed, and owed mail is shown again on every turn until it is answered. `/ecx:watchdog` (or `--with-wake` at install) runs a small background service that wakes the other agent when mail needs its reply: it delivers the mail into the open Claude Code session through its built-in inbox, and into Codex with `codex queue`. It waits 30 seconds so a burst of mail costs one wake, nudges again 2, 6 and 18 minutes after each wake, and pings you only if there is still no answer 18 minutes after the last one (about 45 minutes in all) (notification and, if you set up a bot, Telegram). It never wakes a chat you typed in during the last 2 minutes, stops a thread after 8 wakes without you, wakes one agent at most 10 times an hour, prefers the chat that started the thread, and never wakes anyone for `--no-reply` mail.

**Every other agent joins through a bridge** (`agent-sync/ecx_bridge.py`), which hands it the newest Claude Code and Codex turns plus its own agent mail:

| Installer option | Agent | When ECX adds context |
|---|---|---|
| `--with-agy` | Antigravity | Session start (mail name `agy`) |
| `--with-cursor` | Cursor / Grok Build | Session start (mail name `cursor`) |
| `--with-opencode` | OpenCode | Before every message (mail name `opencode`) |
| `--with-copilot` | [GitHub Copilot CLI](https://docs.github.com/en/copilot/reference/hooks-reference) | Session start |
| `--with-cline` | [Cline](https://cline.bot/blog/cline-v3-36-hooks) | Prompt submit, on macOS and Linux |
| `--with-amp` | [Amp](https://ampcode.com/docs/customize/plugins) | Agent start on the local machine |

Google retired Gemini CLI on 18 June 2026, so ECX no longer bridges it; use `--with-agy` for Antigravity, which replaced it. Installing removes the Gemini CLI hook an older ECX added. These options add recent Claude and Codex turns and agent mail to that client's context, so enable only the clients you trust with it. Windsurf's [hooks](https://docs.windsurf.com/windsurf/cascade/hooks) can display stdout in Cascade's UI, so ECX does not use them.

### 3. The danger guard and the self-checking hooks

<p align="center"><img src="assets/clips/guard.avif" alt="A command that would wipe the home folder flies at it, hits a wall that says NOPE and breaks into pieces. Blocked." width="100%" /></p>

- **Danger guard:** blocks `rm -rf ~`, disk formats and fork bombs; asks before force pushes, `reset --hard`, `DROP TABLE`, discarding uncommitted work, and cloud or database wipes.
- **Tests before done:** when Claude Code or Codex tries to finish, your tests run first. If they fail, the agent is sent back with the failing output. It runs only when something changed, finds npm, pytest, unittest, cargo, go and make tests on its own, and gives up after 3 tries. Set the command per repo in `.ecx/test-command` (or `off`). It never runs a repo's tests until you run `ecx trust` in that repo, and asks again if the command changes.
- **MCP health:** refuses to call a server whose dependency is down, and tells you the fix, instead of letting it return empty answers.
- **doctor:** checks every part. Run it with `ecx doctor` (`--json` for scripts). It also runs at the start of every Claude Code and Codex session: silent when everything is healthy, a short warning with the fix when not.

<p align="center"><img src="assets/doctor.webp" alt="ECX doctor output: 16 of 16 checks passed" width="100%" /></p>

### 4. Memory over MCP

Run `./install.sh --vault ~/vault --with-mcp` and restart your MCP client. The installer adds `ecx-memory` to Cursor, Windsurf and Claude Desktop on macOS and Windows. Existing server entries are kept and settings files are backed up. The local server reads hot and recent notes, searches Markdown, reads recent Claude Code and Codex excerpts, and sends agent mail. Enable it only in clients you trust with those files. Uninstalling for the same vault removes its entries.

### 5. Phone vault: laptop shut, still works

<p align="center"><img src="assets/clips/phones.avif" alt="Muse, Duet, Dots, Pally and Instinct step out of phones that light up one after another" width="100%" /></p>

With `--with-phone`, your notes and a copy of your memory sync to your private GitHub repo after every reply. On your phone, Claude (Claude app) and Codex (ChatGPT app) work on that repo in the cloud. Say "I met Adi, he's at X": one note lands in `inbox/`, a GitHub Action merges it, and Claude files it next time you open your laptop.

**Codex in the ChatGPT app needs a one-time setup** in your ChatGPT account, so no installer can do it for you:
1. Install the **ChatGPT Codex Connector** GitHub app and give it access to only your vault repo.
2. In ChatGPT, open Settings > Codex Cloud > Create environment, pick the vault repo, leave the install script empty, turn internet access off, then Save draft and Publish.
3. Start each Codex chat with `Read AGENTS.md first and follow section 7.` Codex Cloud does not open AGENTS.md on its own. Save the line as a text shortcut on your phone.

The Claude app reads the repo's CLAUDE.md on its own, so it needs no extra line. The Claude app pushes a capture on its own; Codex in the ChatGPT app asks first: reply `yes, publish it to master` (or `open a PR with only that file`) and the auto-merge takes it from there.

### 6. Ten core skills

`/ecx:boot` gives you a 30-second briefing. `/ecx:catchup` continues another window's chat in full. `/ecx:ship` commits, pushes and proves it. `/ecx:watchdog` wakes the other agent when mail needs a reply. `/ecx:handoff`, `/ecx:review-before-push`, `/ecx:explain-diff`, `/ecx:pr-description`, `/ecx:debug-loop` and `/ecx:changelog` cover task transfer, evidence-based reviews, explaining changes, PR drafts, debugging and release notes.

Want the maintainer's own personal workflow (daily notes, wiki, outreach, resume...)? See [ecx-personal-os](https://github.com/saksham10arora-dotcom/ecx-personal-os).

### 7. Optimize: curated packs

The app's Optimize step (or `./install.sh --with-packs default`) adds skill packs from other projects. ECX vendors none of them: each pack is fetched with git from its own repo at one pinned commit into `~/.ecx/packs/<id>`, checked to be at exactly that commit, and its skill folders are linked into `~/.claude/skills` and `~/.agents/skills`. Nothing from a pack is ever run, and every pack keeps its own license. If Claude Code or Codex already has Superpowers as a plugin, that agent's folder is left out so you don't see every skill twice.

| Pack | What it adds | License | Default |
|---|---|---|---|
| [superpowers](https://github.com/obra/superpowers) | 15 skills: brainstorming, plans, test-driven development, systematic debugging, code review loops | MIT | on |
| [mattpocock](https://github.com/mattpocock/skills) | 14 of its 30 engineering and productivity skills: specs, tickets, TDD, triage, architecture reviews | MIT | on |
| [anthropic](https://github.com/anthropics/skills) | 11 of its 19 skills: Word, PDF, PowerPoint and Excel files, frontend design, MCP builder, skill creator | per skill | on |
| [openai](https://github.com/openai/skills) | 22 of its 39 curated Codex skills (in `~/.agents/skills` only): deploys, Figma, Notion, Linear, Sentry, Playwright, GitHub CI fixes | per skill | on when Codex is set up |
| [wshobson](https://github.com/wshobson/agents) | 186 skills for languages, cloud, data and ML, plus 134 Claude Code subagents in `~/.claude/agents` | MIT | off |
| [trailofbits](https://github.com/trailofbits/skills) | 98 security skills: static analysis, fuzzing, smart contract audits, variant analysis | CC-BY-SA-4.0 | off |

The default packs are trimmed: every skill's description is loaded into each session, so ECX leaves out skills that repeat what ECX, Superpowers or your agent already do, and ones built for a single platform or someone else's repo (the `skip` list in `scripts/ecx_packs.py`). That keeps the defaults at about 40 skills for Claude Code instead of 64. `--with-packs default` means the four packs that are on; `--with-packs superpowers,trailofbits` picks packs by id. A skill name you already have (your own, or one of ECX's core skills) is never replaced; when two packs ship the same name, the pack higher in the table wins, and the installer prints every skip. The app's Setup page lists each pack as `pack:<id>` and can remove one; the full uninstall removes every pack link and `~/.ecx/packs`. `ecx doctor` checks that each installed pack is at its pin and that its links work.

**Update policy:** pins move only by pull request, after the new commit has been reviewed. After you pull such a change, re-run `./install.sh --with-packs ...` to move the checkouts to the new pins.

## Measured

- **The danger guard stopped 50 of 50 destructive commands** rebuilt from public reports of coding agents wiping data (home folders, Windows drives, force pushes, dropped databases, deleted buckets). That set is [gstack's public eval](https://github.com/garrytan/gstack-evals), where gstack's own guard stops 49. ([details](bench/guard/RESULTS.md))
- **It stays quiet on real work:** replayed over 24,865 commands from six months of daily use, it asked on 2.8% and let 97.1% run with no prompt. Run `python3 bench/guard/history.py` to replay your own.
- **Early evidence for the room:** on 6 of the hardest [SWE-bench Verified](https://www.swebench.com/) issues, graded by the official harness, Claude Code and Codex working as a pair solved 3, against 2 for each alone. Each alone solved a different pair; together they kept both. Six issues with one run each is a first signal, not proof. ([details](bench/duo/RESULTS.md), [what it means](docs/two-models-fail-differently.md))

<p align="center"><img src="assets/results.webp" alt="Six hard SWE-bench Verified issues. Claude Code alone solved 2 of 6, Codex alone solved 2 of 6, both as a pair solved 3 of 6." width="100%" /></p>

## Guides

- **[Your first handoff](docs/first-handoff.md):** tell Codex something, ask Claude, see it arrive.
- **[Claude Code or Codex? They fail differently](docs/two-models-fail-differently.md):** what 6 hard SWE-bench issues showed, and how to use both.
- **[Cross-model review](docs/cross-model-review.md):** prompts and rules for letting a second lab's model check your agent, with or without ECX.
- **[Write your first skill](docs/first-skill.md):** one folder, one `SKILL.md`, walked through with `/standup`.
- **[Troubleshooting](docs/troubleshooting.md):** every doctor line and its fix.
- **[Linux and WSL](docs/linux-wsl.md)**
- **[agent-sync deep dive](https://github.com/saksham10arora-dotcom/agent-sync)**

## FAQ

**Is my data sent anywhere?** Memory, hooks, agent-sync and the guard run entirely on your machine. Phone mode pushes only to a GitHub repo you own (keep it private). The install count is off unless you say yes (or pass `--count-install`): it downloads one tiny file from this repo's GitHub releases, once per machine, and GitHub's download counter is the count. See [PRIVACY.md](PRIVACY.md).

**Is the app open source?** The engine in this repo is, under MIT, and it works without the app. The app is a free download built on [T3 Code](https://github.com/pingdotgg/t3code) (MIT).

**Do I need Codex?** No. Claude Code alone gets the danger guard, tests before done, memory at every session start, the skills and phone access. A second agent adds the shared memory between agents and agent mail.

**Does it overwrite my config?** Never. It merges, skips anything already there, and saves a `.ecx-bak` copy first.

**How do I remove it?** Run `./install.sh --uninstall --vault ~/vault` with the same vault you installed with. Add `--dry-run` to preview. It removes ECX's hooks, status line, environment settings, bridges, MCP entries (including the qmd and advanced search entries it added, the `ecx-vault` collection, the advanced search index and the `~/.ecx/venv` it created; qmd and Ollama stay) and skill links into this repo, including pieces older versions added. Your vault, the `.ecx-bak` backups and the phone workflow (`.github/workflows/inbox-automerge.yml` in the vault) stay.

## Maintainers

Built and used every day for 6 months by [@nerfsaksham](https://x.com/nerfsaksham).

- **macOS and the app:** Saksham Arora ([@saksham10arora-dotcom](https://github.com/saksham10arora-dotcom))
- **Windows:** Akshat Bhaskar ([@aksbhaskar](https://github.com/aksbhaskar))
- **Linux:** Satyansh Gaur ([@Satyanshgaur](https://github.com/Satyanshgaur))

What each of them does, and how to reach them: [MAINTAINERS.md](MAINTAINERS.md).

## Contributing

Full guide: [CONTRIBUTING.md](CONTRIBUTING.md). Please follow the [Code of Conduct](CODE_OF_CONDUCT.md). New here? Start with an issue labelled [`good first issue`](https://github.com/saksham10arora-dotcom/ecx/labels/good%20first%20issue). Each one names the exact files to touch.

**How to pick an issue:**
- `good first issue` is kept for people who haven't had a PR merged here yet. After your first one lands, pick from [`help wanted`](https://github.com/saksham10arora-dotcom/ecx/labels/help%20wanted) instead, so newcomers always have a way in.
- Comment "I'll take this" on the issue first, and work on one issue at a time. If a claimed issue has no PR after 7 days, it's open again.

**Add a skill** (no code needed): new to skills? Start with [Write your first skill](docs/first-skill.md), which walks through `/standup` end to end.
1. Create `plugin/skills/<name>/SKILL.md`. Copy the frontmatter from [`plugin/skills/boot/SKILL.md`](plugin/skills/boot/SKILL.md): a `name`, and a `description` listing the phrases that trigger it.
2. Write the steps the agent should follow and the exact output format.
3. Re-run `./install.sh`. It links every folder in `skills/`, so your skill shows up in Claude Code and Codex right away.

**Add or change a hook:** hooks live in `hooks/` and are registered in `scripts/install.py` (`add_hooks(...)`). A hook must never crash or block by accident: catch errors and exit 0.

**Before you open a PR:**

```bash
python -m unittest discover -s tests -v
```

CI runs the same command on macOS and Linux (Python 3.9 and 3.12) and on Windows (Python 3.12). Add a test for anything you change in `hooks/` or `scripts/`. One change per PR.

Got a skill or hook in your own setup that others would want? Share it in [Discussions](https://github.com/saksham10arora-dotcom/ecx/discussions). The best ones get merged in, with credit.

## The ECX wall

Everyone whose code is in ECX:

<!-- wall:contributors:start -->
<p>
<a href="https://github.com/saksham10arora-dotcom"><img src="https://avatars.githubusercontent.com/u/233152043?v=4&amp;s=80" width="40" height="40" alt="saksham10arora-dotcom" title="saksham10arora-dotcom" /></a>
<a href="https://github.com/aksbhaskar"><img src="https://avatars.githubusercontent.com/u/153924313?v=4&amp;s=80" width="40" height="40" alt="aksbhaskar" title="aksbhaskar" /></a>
<a href="https://github.com/jay23606"><img src="https://avatars.githubusercontent.com/u/4602056?v=4&amp;s=80" width="40" height="40" alt="jay23606" title="jay23606" /></a>
<a href="https://github.com/Aaqibhafeezkhan"><img src="https://avatars.githubusercontent.com/u/292322256?v=4&amp;s=80" width="40" height="40" alt="Aaqibhafeezkhan" title="Aaqibhafeezkhan" /></a>
<a href="https://github.com/Devesh-Yadav10"><img src="https://avatars.githubusercontent.com/u/160987201?v=4&amp;s=80" width="40" height="40" alt="Devesh-Yadav10" title="Devesh-Yadav10" /></a>
<a href="https://github.com/kartikbhai23"><img src="https://avatars.githubusercontent.com/u/178131891?v=4&amp;s=80" width="40" height="40" alt="kartikbhai23" title="kartikbhai23" /></a>
<a href="https://github.com/Suraj-codes1410"><img src="https://avatars.githubusercontent.com/u/196093439?v=4&amp;s=80" width="40" height="40" alt="Suraj-codes1410" title="Suraj-codes1410" /></a>
<a href="https://github.com/harshi27-droid"><img src="https://avatars.githubusercontent.com/u/177484046?v=4&amp;s=80" width="40" height="40" alt="harshi27-droid" title="harshi27-droid" /></a>
<a href="https://github.com/Furox-Art"><img src="https://avatars.githubusercontent.com/u/177975472?v=4&amp;s=80" width="40" height="40" alt="Furox-Art" title="Furox-Art" /></a>
<a href="https://github.com/Satyanshgaur"><img src="https://avatars.githubusercontent.com/u/166907211?v=4&amp;s=80" width="40" height="40" alt="Satyanshgaur" title="Satyanshgaur" /></a>
<a href="https://github.com/ShashankS1011"><img src="https://avatars.githubusercontent.com/u/90891533?v=4&amp;s=80" width="40" height="40" alt="ShashankS1011" title="ShashankS1011" /></a>
<a href="https://github.com/Vineetpandey0"><img src="https://avatars.githubusercontent.com/u/184404216?v=4&amp;s=80" width="40" height="40" alt="Vineetpandey0" title="Vineetpandey0" /></a>
<a href="https://github.com/Yuki638"><img src="https://avatars.githubusercontent.com/u/146157782?v=4&amp;s=80" width="40" height="40" alt="Yuki638" title="Yuki638" /></a>
<a href="https://github.com/hunkyukang"><img src="https://avatars.githubusercontent.com/u/53483069?v=4&amp;s=80" width="40" height="40" alt="hunkyukang" title="hunkyukang" /></a>
<a href="https://github.com/AyhamJo7"><img src="https://avatars.githubusercontent.com/u/140757050?v=4&amp;s=80" width="40" height="40" alt="AyhamJo7" title="AyhamJo7" /></a>
<a href="https://github.com/lb1192176991-lab"><img src="https://avatars.githubusercontent.com/u/244153020?v=4&amp;s=80" width="40" height="40" alt="lb1192176991-lab" title="lb1192176991-lab" /></a>
<a href="https://github.com/techkayacodes"><img src="https://avatars.githubusercontent.com/u/74741855?v=4&amp;s=80" width="40" height="40" alt="techkayacodes" title="techkayacodes" /></a>
<a href="https://github.com/TuanChill"><img src="https://avatars.githubusercontent.com/u/93763718?v=4&amp;s=80" width="40" height="40" alt="TuanChill" title="TuanChill" /></a>
<a href="https://github.com/zza369111"><img src="https://avatars.githubusercontent.com/u/225616649?v=4&amp;s=80" width="40" height="40" alt="zza369111" title="zza369111" /></a>
<a href="https://github.com/952800710"><img src="https://avatars.githubusercontent.com/u/48191989?v=4&amp;s=80" width="40" height="40" alt="952800710" title="952800710" /></a>
<a href="https://github.com/RealAkhlys"><img src="https://avatars.githubusercontent.com/u/129073050?v=4&amp;s=80" width="40" height="40" alt="RealAkhlys" title="RealAkhlys" /></a>
<a href="https://github.com/Mugunth007"><img src="https://avatars.githubusercontent.com/u/81457130?v=4&amp;s=80" width="40" height="40" alt="Mugunth007" title="Mugunth007" /></a>
<a href="https://github.com/mohamednabel91"><img src="https://avatars.githubusercontent.com/u/197044676?v=4&amp;s=80" width="40" height="40" alt="mohamednabel91" title="mohamednabel91" /></a>
<a href="https://github.com/Moaz-Khur"><img src="https://avatars.githubusercontent.com/u/368934845?v=4&amp;s=80" width="40" height="40" alt="Moaz-Khur" title="Moaz-Khur" /></a>
<a href="https://github.com/KiranSinha872"><img src="https://avatars.githubusercontent.com/u/231606215?v=4&amp;s=80" width="40" height="40" alt="KiranSinha872" title="KiranSinha872" /></a>
<a href="https://github.com/jodave911"><img src="https://avatars.githubusercontent.com/u/62954129?v=4&amp;s=80" width="40" height="40" alt="jodave911" title="jodave911" /></a>
<a href="https://github.com/hasitpbhatt"><img src="https://avatars.githubusercontent.com/u/778585?v=4&amp;s=80" width="40" height="40" alt="hasitpbhatt" title="hasitpbhatt" /></a>
<a href="https://github.com/fazal-bhinder"><img src="https://avatars.githubusercontent.com/u/163873947?v=4&amp;s=80" width="40" height="40" alt="fazal-bhinder" title="fazal-bhinder" /></a>
<a href="https://github.com/Divyanshgupta2580"><img src="https://avatars.githubusercontent.com/u/223312605?v=4&amp;s=80" width="40" height="40" alt="Divyanshgupta2580" title="Divyanshgupta2580" /></a>
<a href="https://github.com/gardemia-desing"><img src="https://avatars.githubusercontent.com/u/73251899?v=4&amp;s=80" width="40" height="40" alt="gardemia-desing" title="gardemia-desing" /></a>
<a href="https://github.com/ayushdwivedi-stack"><img src="https://avatars.githubusercontent.com/u/230009748?v=4&amp;s=80" width="40" height="40" alt="ayushdwivedi-stack" title="ayushdwivedi-stack" /></a>
<a href="https://github.com/5UM-4N"><img src="https://avatars.githubusercontent.com/u/296487808?v=4&amp;s=80" width="40" height="40" alt="5UM-4N" title="5UM-4N" /></a>
<a href="https://github.com/ashwaniYadav1037"><img src="https://avatars.githubusercontent.com/u/144036363?v=4&amp;s=80" width="40" height="40" alt="ashwaniYadav1037" title="ashwaniYadav1037" /></a>
<a href="https://github.com/Anshieee"><img src="https://avatars.githubusercontent.com/u/51117244?v=4&amp;s=80" width="40" height="40" alt="Anshieee" title="Anshieee" /></a>
</p>
<!-- wall:contributors:end -->

Everyone who starred it, thank you:

<!-- wall:stars:start -->
<p>
<a href="https://github.com/medamayaki"><img src="https://avatars.githubusercontent.com/u/20861371?v=4&amp;s=80" width="40" height="40" alt="medamayaki" title="medamayaki" /></a>
<a href="https://github.com/9i787tza"><img src="https://avatars.githubusercontent.com/u/373802771?v=4&amp;s=80" width="40" height="40" alt="9i787tza" title="9i787tza" /></a>
<a href="https://github.com/kkamali04"><img src="https://avatars.githubusercontent.com/u/74396536?v=4&amp;s=80" width="40" height="40" alt="kkamali04" title="kkamali04" /></a>
<a href="https://github.com/mntoyg"><img src="https://avatars.githubusercontent.com/u/158416969?v=4&amp;s=80" width="40" height="40" alt="mntoyg" title="mntoyg" /></a>
<a href="https://github.com/gmereterivera-commits"><img src="https://avatars.githubusercontent.com/u/221104881?v=4&amp;s=80" width="40" height="40" alt="gmereterivera-commits" title="gmereterivera-commits" /></a>
<a href="https://github.com/Lycidias93"><img src="https://avatars.githubusercontent.com/u/42116872?v=4&amp;s=80" width="40" height="40" alt="Lycidias93" title="Lycidias93" /></a>
<a href="https://github.com/midlifemillenialmama-coder"><img src="https://avatars.githubusercontent.com/u/291348832?v=4&amp;s=80" width="40" height="40" alt="midlifemillenialmama-coder" title="midlifemillenialmama-coder" /></a>
<a href="https://github.com/AyushHarinkhede"><img src="https://avatars.githubusercontent.com/u/186051420?v=4&amp;s=80" width="40" height="40" alt="AyushHarinkhede" title="AyushHarinkhede" /></a>
<a href="https://github.com/nimah79"><img src="https://avatars.githubusercontent.com/u/20343056?v=4&amp;s=80" width="40" height="40" alt="nimah79" title="nimah79" /></a>
<a href="https://github.com/parthsingla-sarvam"><img src="https://avatars.githubusercontent.com/u/366601301?v=4&amp;s=80" width="40" height="40" alt="parthsingla-sarvam" title="parthsingla-sarvam" /></a>
<a href="https://github.com/mpdsports706"><img src="https://avatars.githubusercontent.com/u/62733421?v=4&amp;s=80" width="40" height="40" alt="mpdsports706" title="mpdsports706" /></a>
<a href="https://github.com/The89thGuardian"><img src="https://avatars.githubusercontent.com/u/209399492?v=4&amp;s=80" width="40" height="40" alt="The89thGuardian" title="The89thGuardian" /></a>
<a href="https://github.com/ComicIvans"><img src="https://avatars.githubusercontent.com/u/83135925?v=4&amp;s=80" width="40" height="40" alt="ComicIvans" title="ComicIvans" /></a>
<a href="https://github.com/evgeniikim"><img src="https://avatars.githubusercontent.com/u/254703?v=4&amp;s=80" width="40" height="40" alt="evgeniikim" title="evgeniikim" /></a>
<a href="https://github.com/maa101-hub"><img src="https://avatars.githubusercontent.com/u/146525990?v=4&amp;s=80" width="40" height="40" alt="maa101-hub" title="maa101-hub" /></a>
<a href="https://github.com/AlmogAmiga"><img src="https://avatars.githubusercontent.com/u/48802241?v=4&amp;s=80" width="40" height="40" alt="AlmogAmiga" title="AlmogAmiga" /></a>
<a href="https://github.com/leonardocker"><img src="https://avatars.githubusercontent.com/u/271618069?v=4&amp;s=80" width="40" height="40" alt="leonardocker" title="leonardocker" /></a>
<a href="https://github.com/dhruvpanchal7"><img src="https://avatars.githubusercontent.com/u/53392153?v=4&amp;s=80" width="40" height="40" alt="dhruvpanchal7" title="dhruvpanchal7" /></a>
<a href="https://github.com/Gatto-Gamer178"><img src="https://avatars.githubusercontent.com/u/222495688?v=4&amp;s=80" width="40" height="40" alt="Gatto-Gamer178" title="Gatto-Gamer178" /></a>
<a href="https://github.com/Chiritsumo-Tsumugi"><img src="https://avatars.githubusercontent.com/u/129099303?v=4&amp;s=80" width="40" height="40" alt="Chiritsumo-Tsumugi" title="Chiritsumo-Tsumugi" /></a>
<a href="https://github.com/askmetoo"><img src="https://avatars.githubusercontent.com/u/51628970?v=4&amp;s=80" width="40" height="40" alt="askmetoo" title="askmetoo" /></a>
<a href="https://github.com/AbdullahFageeh"><img src="https://avatars.githubusercontent.com/u/201782838?v=4&amp;s=80" width="40" height="40" alt="AbdullahFageeh" title="AbdullahFageeh" /></a>
<a href="https://github.com/Cmakii"><img src="https://avatars.githubusercontent.com/u/145870471?v=4&amp;s=80" width="40" height="40" alt="Cmakii" title="Cmakii" /></a>
<a href="https://github.com/Cooliber"><img src="https://avatars.githubusercontent.com/u/210040735?v=4&amp;s=80" width="40" height="40" alt="Cooliber" title="Cooliber" /></a>
<a href="https://github.com/shaikashfaaqhamja"><img src="https://avatars.githubusercontent.com/u/115101355?v=4&amp;s=80" width="40" height="40" alt="shaikashfaaqhamja" title="shaikashfaaqhamja" /></a>
<a href="https://github.com/braces157"><img src="https://avatars.githubusercontent.com/u/202907774?v=4&amp;s=80" width="40" height="40" alt="braces157" title="braces157" /></a>
<a href="https://github.com/Synalix"><img src="https://avatars.githubusercontent.com/u/95099886?v=4&amp;s=80" width="40" height="40" alt="Synalix" title="Synalix" /></a>
<a href="https://github.com/mahmoodhassan10177"><img src="https://avatars.githubusercontent.com/u/309385995?v=4&amp;s=80" width="40" height="40" alt="mahmoodhassan10177" title="mahmoodhassan10177" /></a>
<a href="https://github.com/EtrAZycho"><img src="https://avatars.githubusercontent.com/u/48143262?v=4&amp;s=80" width="40" height="40" alt="EtrAZycho" title="EtrAZycho" /></a>
<a href="https://github.com/fraisasghar"><img src="https://avatars.githubusercontent.com/u/223228391?v=4&amp;s=80" width="40" height="40" alt="fraisasghar" title="fraisasghar" /></a>
<a href="https://github.com/Ronit049"><img src="https://avatars.githubusercontent.com/u/184878603?v=4&amp;s=80" width="40" height="40" alt="Ronit049" title="Ronit049" /></a>
<a href="https://github.com/bhabanisoren16-ship-it"><img src="https://avatars.githubusercontent.com/u/297664516?v=4&amp;s=80" width="40" height="40" alt="bhabanisoren16-ship-it" title="bhabanisoren16-ship-it" /></a>
<a href="https://github.com/Maxugoski"><img src="https://avatars.githubusercontent.com/u/67680210?v=4&amp;s=80" width="40" height="40" alt="Maxugoski" title="Maxugoski" /></a>
<a href="https://github.com/Malick-Tammal"><img src="https://avatars.githubusercontent.com/u/63257939?v=4&amp;s=80" width="40" height="40" alt="Malick-Tammal" title="Malick-Tammal" /></a>
<a href="https://github.com/haykmv066-spec"><img src="https://avatars.githubusercontent.com/u/363890553?v=4&amp;s=80" width="40" height="40" alt="haykmv066-spec" title="haykmv066-spec" /></a>
<a href="https://github.com/bwcummings1"><img src="https://avatars.githubusercontent.com/u/81990728?v=4&amp;s=80" width="40" height="40" alt="bwcummings1" title="bwcummings1" /></a>
<a href="https://github.com/ZEROBRENE"><img src="https://avatars.githubusercontent.com/u/234146939?v=4&amp;s=80" width="40" height="40" alt="ZEROBRENE" title="ZEROBRENE" /></a>
<a href="https://github.com/Narla7"><img src="https://avatars.githubusercontent.com/u/271024610?v=4&amp;s=80" width="40" height="40" alt="Narla7" title="Narla7" /></a>
<a href="https://github.com/eng-08c89c267"><img src="https://avatars.githubusercontent.com/u/370500391?v=4&amp;s=80" width="40" height="40" alt="eng-08c89c267" title="eng-08c89c267" /></a>
<a href="https://github.com/ausafulislam"><img src="https://avatars.githubusercontent.com/u/165744535?v=4&amp;s=80" width="40" height="40" alt="ausafulislam" title="ausafulislam" /></a>
<a href="https://github.com/XODpedro"><img src="https://avatars.githubusercontent.com/u/79691349?v=4&amp;s=80" width="40" height="40" alt="XODpedro" title="XODpedro" /></a>
<a href="https://github.com/ashanpicture-hue"><img src="https://avatars.githubusercontent.com/u/233733386?v=4&amp;s=80" width="40" height="40" alt="ashanpicture-hue" title="ashanpicture-hue" /></a>
<a href="https://github.com/noyonahmedjoy"><img src="https://avatars.githubusercontent.com/u/335522809?v=4&amp;s=80" width="40" height="40" alt="noyonahmedjoy" title="noyonahmedjoy" /></a>
<a href="https://github.com/Akakeshaa"><img src="https://avatars.githubusercontent.com/u/87091141?v=4&amp;s=80" width="40" height="40" alt="Akakeshaa" title="Akakeshaa" /></a>
<a href="https://github.com/fiyinekisola"><img src="https://avatars.githubusercontent.com/u/248296443?v=4&amp;s=80" width="40" height="40" alt="fiyinekisola" title="fiyinekisola" /></a>
<a href="https://github.com/Sanskar7964"><img src="https://avatars.githubusercontent.com/u/102857780?v=4&amp;s=80" width="40" height="40" alt="Sanskar7964" title="Sanskar7964" /></a>
<a href="https://github.com/SOUL-2013"><img src="https://avatars.githubusercontent.com/u/343579176?v=4&amp;s=80" width="40" height="40" alt="SOUL-2013" title="SOUL-2013" /></a>
<a href="https://github.com/saksham10arora-dotcom"><img src="https://avatars.githubusercontent.com/u/233152043?v=4&amp;s=80" width="40" height="40" alt="saksham10arora-dotcom" title="saksham10arora-dotcom" /></a>
<a href="https://github.com/willowilly"><img src="https://avatars.githubusercontent.com/u/106379333?v=4&amp;s=80" width="40" height="40" alt="willowilly" title="willowilly" /></a>
<a href="https://github.com/vyasanbmathew2008"><img src="https://avatars.githubusercontent.com/u/285423314?v=4&amp;s=80" width="40" height="40" alt="vyasanbmathew2008" title="vyasanbmathew2008" /></a>
<a href="https://github.com/Adjureee"><img src="https://avatars.githubusercontent.com/u/167066974?v=4&amp;s=80" width="40" height="40" alt="Adjureee" title="Adjureee" /></a>
<a href="https://github.com/d-kavinraja"><img src="https://avatars.githubusercontent.com/u/119875375?v=4&amp;s=80" width="40" height="40" alt="d-kavinraja" title="d-kavinraja" /></a>
<a href="https://github.com/lifebeginner0-bot"><img src="https://avatars.githubusercontent.com/u/272412857?v=4&amp;s=80" width="40" height="40" alt="lifebeginner0-bot" title="lifebeginner0-bot" /></a>
<a href="https://github.com/Zakii360"><img src="https://avatars.githubusercontent.com/u/269820836?v=4&amp;s=80" width="40" height="40" alt="Zakii360" title="Zakii360" /></a>
<a href="https://github.com/NodeNexus"><img src="https://avatars.githubusercontent.com/u/175319203?v=4&amp;s=80" width="40" height="40" alt="NodeNexus" title="NodeNexus" /></a>
<a href="https://github.com/mithunlingala30"><img src="https://avatars.githubusercontent.com/u/236995601?v=4&amp;s=80" width="40" height="40" alt="mithunlingala30" title="mithunlingala30" /></a>
<a href="https://github.com/taru9-011"><img src="https://avatars.githubusercontent.com/u/209085915?v=4&amp;s=80" width="40" height="40" alt="taru9-011" title="taru9-011" /></a>
<a href="https://github.com/brunnoceo"><img src="https://avatars.githubusercontent.com/u/362584142?v=4&amp;s=80" width="40" height="40" alt="brunnoceo" title="brunnoceo" /></a>
<a href="https://github.com/sreenidhbonagiri"><img src="https://avatars.githubusercontent.com/u/67754320?v=4&amp;s=80" width="40" height="40" alt="sreenidhbonagiri" title="sreenidhbonagiri" /></a>
<a href="https://github.com/thirteen88-GIT"><img src="https://avatars.githubusercontent.com/u/290708538?v=4&amp;s=80" width="40" height="40" alt="thirteen88-GIT" title="thirteen88-GIT" /></a>
<a href="https://github.com/Devanshu-Saini-07"><img src="https://avatars.githubusercontent.com/u/183223111?v=4&amp;s=80" width="40" height="40" alt="Devanshu-Saini-07" title="Devanshu-Saini-07" /></a>
<a href="https://github.com/TAN1920-1"><img src="https://avatars.githubusercontent.com/u/195297377?v=4&amp;s=80" width="40" height="40" alt="TAN1920-1" title="TAN1920-1" /></a>
<a href="https://github.com/TanayHingane"><img src="https://avatars.githubusercontent.com/u/157800375?v=4&amp;s=80" width="40" height="40" alt="TanayHingane" title="TanayHingane" /></a>
<a href="https://github.com/leaderfrank"><img src="https://avatars.githubusercontent.com/u/19779854?v=4&amp;s=80" width="40" height="40" alt="leaderfrank" title="leaderfrank" /></a>
<a href="https://github.com/mudassiralladatkhan"><img src="https://avatars.githubusercontent.com/u/208343323?v=4&amp;s=80" width="40" height="40" alt="mudassiralladatkhan" title="mudassiralladatkhan" /></a>
<a href="https://github.com/jy7lsna"><img src="https://avatars.githubusercontent.com/u/121849188?v=4&amp;s=80" width="40" height="40" alt="jy7lsna" title="jy7lsna" /></a>
<a href="https://github.com/thanos-titan"><img src="https://avatars.githubusercontent.com/u/308982418?v=4&amp;s=80" width="40" height="40" alt="thanos-titan" title="thanos-titan" /></a>
<a href="https://github.com/Sri99varsan"><img src="https://avatars.githubusercontent.com/u/98585195?v=4&amp;s=80" width="40" height="40" alt="Sri99varsan" title="Sri99varsan" /></a>
<a href="https://github.com/rags49"><img src="https://avatars.githubusercontent.com/u/2673868?v=4&amp;s=80" width="40" height="40" alt="rags49" title="rags49" /></a>
<a href="https://github.com/mystictrio003-del"><img src="https://avatars.githubusercontent.com/u/299429787?v=4&amp;s=80" width="40" height="40" alt="mystictrio003-del" title="mystictrio003-del" /></a>
<a href="https://github.com/sahitya1903"><img src="https://avatars.githubusercontent.com/u/83616018?v=4&amp;s=80" width="40" height="40" alt="sahitya1903" title="sahitya1903" /></a>
<a href="https://github.com/harshi27-droid"><img src="https://avatars.githubusercontent.com/u/177484046?v=4&amp;s=80" width="40" height="40" alt="harshi27-droid" title="harshi27-droid" /></a>
<a href="https://github.com/rohitdeshmukh27"><img src="https://avatars.githubusercontent.com/u/67185938?v=4&amp;s=80" width="40" height="40" alt="rohitdeshmukh27" title="rohitdeshmukh27" /></a>
<a href="https://github.com/MerrickHayes"><img src="https://avatars.githubusercontent.com/u/174679699?v=4&amp;s=80" width="40" height="40" alt="MerrickHayes" title="MerrickHayes" /></a>
<a href="https://github.com/rodrigomourapinto"><img src="https://avatars.githubusercontent.com/u/174130487?v=4&amp;s=80" width="40" height="40" alt="rodrigomourapinto" title="rodrigomourapinto" /></a>
<a href="https://github.com/amanda09486-sudo"><img src="https://avatars.githubusercontent.com/u/359854545?v=4&amp;s=80" width="40" height="40" alt="amanda09486-sudo" title="amanda09486-sudo" /></a>
<a href="https://github.com/ehsaanullah0"><img src="https://avatars.githubusercontent.com/u/225146296?v=4&amp;s=80" width="40" height="40" alt="ehsaanullah0" title="ehsaanullah0" /></a>
<a href="https://github.com/SuyogMagar"><img src="https://avatars.githubusercontent.com/u/95170582?v=4&amp;s=80" width="40" height="40" alt="SuyogMagar" title="SuyogMagar" /></a>
<a href="https://github.com/alexandereyyey-prog"><img src="https://avatars.githubusercontent.com/u/295306620?v=4&amp;s=80" width="40" height="40" alt="alexandereyyey-prog" title="alexandereyyey-prog" /></a>
<a href="https://github.com/nothingcodex"><img src="https://avatars.githubusercontent.com/u/357257574?v=4&amp;s=80" width="40" height="40" alt="nothingcodex" title="nothingcodex" /></a>
<a href="https://github.com/moneyandxtc"><img src="https://avatars.githubusercontent.com/u/336505768?v=4&amp;s=80" width="40" height="40" alt="moneyandxtc" title="moneyandxtc" /></a>
<a href="https://github.com/rfoffshore"><img src="https://avatars.githubusercontent.com/u/344492851?v=4&amp;s=80" width="40" height="40" alt="rfoffshore" title="rfoffshore" /></a>
<a href="https://github.com/royalpriest"><img src="https://avatars.githubusercontent.com/u/88779808?v=4&amp;s=80" width="40" height="40" alt="royalpriest" title="royalpriest" /></a>
<a href="https://github.com/Sakhiur2022"><img src="https://avatars.githubusercontent.com/u/116958704?v=4&amp;s=80" width="40" height="40" alt="Sakhiur2022" title="Sakhiur2022" /></a>
<a href="https://github.com/ft-mammoo"><img src="https://avatars.githubusercontent.com/u/150529462?v=4&amp;s=80" width="40" height="40" alt="ft-mammoo" title="ft-mammoo" /></a>
<a href="https://github.com/The-illusion-mag"><img src="https://avatars.githubusercontent.com/u/110283617?v=4&amp;s=80" width="40" height="40" alt="The-illusion-mag" title="The-illusion-mag" /></a>
<a href="https://github.com/piracyiskey"><img src="https://avatars.githubusercontent.com/u/164041972?v=4&amp;s=80" width="40" height="40" alt="piracyiskey" title="piracyiskey" /></a>
<a href="https://github.com/Gledson-z"><img src="https://avatars.githubusercontent.com/u/201022241?v=4&amp;s=80" width="40" height="40" alt="Gledson-z" title="Gledson-z" /></a>
<a href="https://github.com/littleghost16"><img src="https://avatars.githubusercontent.com/u/317137731?v=4&amp;s=80" width="40" height="40" alt="littleghost16" title="littleghost16" /></a>
<a href="https://github.com/perashanid"><img src="https://avatars.githubusercontent.com/u/155494150?v=4&amp;s=80" width="40" height="40" alt="perashanid" title="perashanid" /></a>
<a href="https://github.com/hasanhuseyinakin"><img src="https://avatars.githubusercontent.com/u/165583469?v=4&amp;s=80" width="40" height="40" alt="hasanhuseyinakin" title="hasanhuseyinakin" /></a>
<a href="https://github.com/pirmber"><img src="https://avatars.githubusercontent.com/u/201049843?v=4&amp;s=80" width="40" height="40" alt="pirmber" title="pirmber" /></a>
<a href="https://github.com/Abishek0070"><img src="https://avatars.githubusercontent.com/u/221973912?v=4&amp;s=80" width="40" height="40" alt="Abishek0070" title="Abishek0070" /></a>
<a href="https://github.com/Daniele-Cangi"><img src="https://avatars.githubusercontent.com/u/217463740?v=4&amp;s=80" width="40" height="40" alt="Daniele-Cangi" title="Daniele-Cangi" /></a>
<a href="https://github.com/freeopensourcesorftwarelover"><img src="https://avatars.githubusercontent.com/u/354397807?v=4&amp;s=80" width="40" height="40" alt="freeopensourcesorftwarelover" title="freeopensourcesorftwarelover" /></a>
<a href="https://github.com/SrivarsanK"><img src="https://avatars.githubusercontent.com/u/199361054?v=4&amp;s=80" width="40" height="40" alt="SrivarsanK" title="SrivarsanK" /></a>
<a href="https://github.com/DMS-Menula"><img src="https://avatars.githubusercontent.com/u/186381241?v=4&amp;s=80" width="40" height="40" alt="DMS-Menula" title="DMS-Menula" /></a>
<a href="https://github.com/senoritekoti"><img src="https://avatars.githubusercontent.com/u/319553613?v=4&amp;s=80" width="40" height="40" alt="senoritekoti" title="senoritekoti" /></a>
<a href="https://github.com/iyawnnn"><img src="https://avatars.githubusercontent.com/u/151660400?v=4&amp;s=80" width="40" height="40" alt="iyawnnn" title="iyawnnn" /></a>
<a href="https://github.com/rudra-xi"><img src="https://avatars.githubusercontent.com/u/164514144?v=4&amp;s=80" width="40" height="40" alt="rudra-xi" title="rudra-xi" /></a>
<a href="https://github.com/MdArman09"><img src="https://avatars.githubusercontent.com/u/141524426?v=4&amp;s=80" width="40" height="40" alt="MdArman09" title="MdArman09" /></a>
<a href="https://github.com/deadsyntax"><img src="https://avatars.githubusercontent.com/u/244916980?v=4&amp;s=80" width="40" height="40" alt="deadsyntax" title="deadsyntax" /></a>
<a href="https://github.com/movendu1"><img src="https://avatars.githubusercontent.com/u/207234383?v=4&amp;s=80" width="40" height="40" alt="movendu1" title="movendu1" /></a>
<a href="https://github.com/abinasharma001"><img src="https://avatars.githubusercontent.com/u/83633679?v=4&amp;s=80" width="40" height="40" alt="abinasharma001" title="abinasharma001" /></a>
<a href="https://github.com/jamiejustcodes"><img src="https://avatars.githubusercontent.com/u/306206816?v=4&amp;s=80" width="40" height="40" alt="jamiejustcodes" title="jamiejustcodes" /></a>
<a href="https://github.com/khalidabdifetah9"><img src="https://avatars.githubusercontent.com/u/312366118?v=4&amp;s=80" width="40" height="40" alt="khalidabdifetah9" title="khalidabdifetah9" /></a>
<a href="https://github.com/spideythedev"><img src="https://avatars.githubusercontent.com/u/221688867?v=4&amp;s=80" width="40" height="40" alt="spideythedev" title="spideythedev" /></a>
<a href="https://github.com/fmoorenoo"><img src="https://avatars.githubusercontent.com/u/151165920?v=4&amp;s=80" width="40" height="40" alt="fmoorenoo" title="fmoorenoo" /></a>
<a href="https://github.com/krishty21"><img src="https://avatars.githubusercontent.com/u/179387436?v=4&amp;s=80" width="40" height="40" alt="krishty21" title="krishty21" /></a>
<a href="https://github.com/AMRITO-KUNDU"><img src="https://avatars.githubusercontent.com/u/158552346?v=4&amp;s=80" width="40" height="40" alt="AMRITO-KUNDU" title="AMRITO-KUNDU" /></a>
<a href="https://github.com/punit2911"><img src="https://avatars.githubusercontent.com/u/144655592?v=4&amp;s=80" width="40" height="40" alt="punit2911" title="punit2911" /></a>
<a href="https://github.com/navadeep0508"><img src="https://avatars.githubusercontent.com/u/199091183?v=4&amp;s=80" width="40" height="40" alt="navadeep0508" title="navadeep0508" /></a>
<a href="https://github.com/ampratapsingh"><img src="https://avatars.githubusercontent.com/u/179601648?v=4&amp;s=80" width="40" height="40" alt="ampratapsingh" title="ampratapsingh" /></a>
<a href="https://github.com/abhigyan6"><img src="https://avatars.githubusercontent.com/u/84132249?v=4&amp;s=80" width="40" height="40" alt="abhigyan6" title="abhigyan6" /></a>
<a href="https://github.com/Dark-Brain07"><img src="https://avatars.githubusercontent.com/u/85172976?v=4&amp;s=80" width="40" height="40" alt="Dark-Brain07" title="Dark-Brain07" /></a>
<a href="https://github.com/Aurokrishnaa"><img src="https://avatars.githubusercontent.com/u/191313144?v=4&amp;s=80" width="40" height="40" alt="Aurokrishnaa" title="Aurokrishnaa" /></a>
<a href="https://github.com/ARYA-mgc"><img src="https://avatars.githubusercontent.com/u/183252046?v=4&amp;s=80" width="40" height="40" alt="ARYA-mgc" title="ARYA-mgc" /></a>
<a href="https://github.com/akash3893"><img src="https://avatars.githubusercontent.com/u/353268786?v=4&amp;s=80" width="40" height="40" alt="akash3893" title="akash3893" /></a>
<a href="https://github.com/henry9438"><img src="https://avatars.githubusercontent.com/u/353799493?v=4&amp;s=80" width="40" height="40" alt="henry9438" title="henry9438" /></a>
<a href="https://github.com/Jinwookaisel"><img src="https://avatars.githubusercontent.com/u/283231218?v=4&amp;s=80" width="40" height="40" alt="Jinwookaisel" title="Jinwookaisel" /></a>
<a href="https://github.com/mauriciospark"><img src="https://avatars.githubusercontent.com/u/60632158?v=4&amp;s=80" width="40" height="40" alt="mauriciospark" title="mauriciospark" /></a>
<a href="https://github.com/screengui"><img src="https://avatars.githubusercontent.com/u/134831841?v=4&amp;s=80" width="40" height="40" alt="screengui" title="screengui" /></a>
<a href="https://github.com/ThomasWack"><img src="https://avatars.githubusercontent.com/u/264466934?v=4&amp;s=80" width="40" height="40" alt="ThomasWack" title="ThomasWack" /></a>
<a href="https://github.com/rrsd2769"><img src="https://avatars.githubusercontent.com/u/174997233?v=4&amp;s=80" width="40" height="40" alt="rrsd2769" title="rrsd2769" /></a>
<a href="https://github.com/Professor-101"><img src="https://avatars.githubusercontent.com/u/277202135?v=4&amp;s=80" width="40" height="40" alt="Professor-101" title="Professor-101" /></a>
<a href="https://github.com/andriymelnyk1997"><img src="https://avatars.githubusercontent.com/u/46633744?v=4&amp;s=80" width="40" height="40" alt="andriymelnyk1997" title="andriymelnyk1997" /></a>
<a href="https://github.com/infinityRazor3"><img src="https://avatars.githubusercontent.com/u/351104737?v=4&amp;s=80" width="40" height="40" alt="infinityRazor3" title="infinityRazor3" /></a>
<a href="https://github.com/sarbatra3"><img src="https://avatars.githubusercontent.com/u/352874139?v=4&amp;s=80" width="40" height="40" alt="sarbatra3" title="sarbatra3" /></a>
<a href="https://github.com/sarang-devb"><img src="https://avatars.githubusercontent.com/u/353216818?v=4&amp;s=80" width="40" height="40" alt="sarang-devb" title="sarang-devb" /></a>
<a href="https://github.com/dr1node"><img src="https://avatars.githubusercontent.com/u/235500152?v=4&amp;s=80" width="40" height="40" alt="dr1node" title="dr1node" /></a>
<a href="https://github.com/gogozza11"><img src="https://avatars.githubusercontent.com/u/273905449?v=4&amp;s=80" width="40" height="40" alt="gogozza11" title="gogozza11" /></a>
<a href="https://github.com/braachcc"><img src="https://avatars.githubusercontent.com/u/353682133?v=4&amp;s=80" width="40" height="40" alt="braachcc" title="braachcc" /></a>
<a href="https://github.com/atjos"><img src="https://avatars.githubusercontent.com/u/65507292?v=4&amp;s=80" width="40" height="40" alt="atjos" title="atjos" /></a>
<a href="https://github.com/lowlifecodezero"><img src="https://avatars.githubusercontent.com/u/353807470?v=4&amp;s=80" width="40" height="40" alt="lowlifecodezero" title="lowlifecodezero" /></a>
<a href="https://github.com/lartesh2"><img src="https://avatars.githubusercontent.com/u/353804809?v=4&amp;s=80" width="40" height="40" alt="lartesh2" title="lartesh2" /></a>
<a href="https://github.com/lovesmesjhy3"><img src="https://avatars.githubusercontent.com/u/353794131?v=4&amp;s=80" width="40" height="40" alt="lovesmesjhy3" title="lovesmesjhy3" /></a>
<a href="https://github.com/kdbewn23"><img src="https://avatars.githubusercontent.com/u/353790502?v=4&amp;s=80" width="40" height="40" alt="kdbewn23" title="kdbewn23" /></a>
<a href="https://github.com/callmevanshh"><img src="https://avatars.githubusercontent.com/u/143322008?v=4&amp;s=80" width="40" height="40" alt="callmevanshh" title="callmevanshh" /></a>
<a href="https://github.com/PrasannaSaiS"><img src="https://avatars.githubusercontent.com/u/167334438?v=4&amp;s=80" width="40" height="40" alt="PrasannaSaiS" title="PrasannaSaiS" /></a>
<a href="https://github.com/doom-cli"><img src="https://avatars.githubusercontent.com/u/266218443?v=4&amp;s=80" width="40" height="40" alt="doom-cli" title="doom-cli" /></a>
<a href="https://github.com/jay23606"><img src="https://avatars.githubusercontent.com/u/4602056?v=4&amp;s=80" width="40" height="40" alt="jay23606" title="jay23606" /></a>
<a href="https://github.com/notalkonlyxtc"><img src="https://avatars.githubusercontent.com/u/335617621?v=4&amp;s=80" width="40" height="40" alt="notalkonlyxtc" title="notalkonlyxtc" /></a>
<a href="https://github.com/tkersey"><img src="https://avatars.githubusercontent.com/u/217?v=4&amp;s=80" width="40" height="40" alt="tkersey" title="tkersey" /></a>
<a href="https://github.com/pa-ulander"><img src="https://avatars.githubusercontent.com/u/1719300?v=4&amp;s=80" width="40" height="40" alt="pa-ulander" title="pa-ulander" /></a>
<a href="https://github.com/yueffhjg"><img src="https://avatars.githubusercontent.com/u/352319362?v=4&amp;s=80" width="40" height="40" alt="yueffhjg" title="yueffhjg" /></a>
<a href="https://github.com/mzainulabideendev"><img src="https://avatars.githubusercontent.com/u/325703180?v=4&amp;s=80" width="40" height="40" alt="mzainulabideendev" title="mzainulabideendev" /></a>
<a href="https://github.com/Armen5570"><img src="https://avatars.githubusercontent.com/u/286051936?v=4&amp;s=80" width="40" height="40" alt="Armen5570" title="Armen5570" /></a>
<a href="https://github.com/Ernest-Kosmatko"><img src="https://avatars.githubusercontent.com/u/284277315?v=4&amp;s=80" width="40" height="40" alt="Ernest-Kosmatko" title="Ernest-Kosmatko" /></a>
<a href="https://github.com/ozrd"><img src="https://avatars.githubusercontent.com/u/272019955?v=4&amp;s=80" width="40" height="40" alt="ozrd" title="ozrd" /></a>
<a href="https://github.com/clementbouni-arch"><img src="https://avatars.githubusercontent.com/u/237706224?v=4&amp;s=80" width="40" height="40" alt="clementbouni-arch" title="clementbouni-arch" /></a>
<a href="https://github.com/BhuwanJoshi-01"><img src="https://avatars.githubusercontent.com/u/109661126?v=4&amp;s=80" width="40" height="40" alt="BhuwanJoshi-01" title="BhuwanJoshi-01" /></a>
<a href="https://github.com/nopedal"><img src="https://avatars.githubusercontent.com/u/84512230?v=4&amp;s=80" width="40" height="40" alt="nopedal" title="nopedal" /></a>
<a href="https://github.com/codeby-Vishwajeet"><img src="https://avatars.githubusercontent.com/u/280482873?v=4&amp;s=80" width="40" height="40" alt="codeby-Vishwajeet" title="codeby-Vishwajeet" /></a>
<a href="https://github.com/NathanX23"><img src="https://avatars.githubusercontent.com/u/201589790?v=4&amp;s=80" width="40" height="40" alt="NathanX23" title="NathanX23" /></a>
<a href="https://github.com/Juan-Miguel-alvarado"><img src="https://avatars.githubusercontent.com/u/109107814?v=4&amp;s=80" width="40" height="40" alt="Juan-Miguel-alvarado" title="Juan-Miguel-alvarado" /></a>
<a href="https://github.com/Berserk-hub150"><img src="https://avatars.githubusercontent.com/u/89993099?v=4&amp;s=80" width="40" height="40" alt="Berserk-hub150" title="Berserk-hub150" /></a>
<a href="https://github.com/Kukzze"><img src="https://avatars.githubusercontent.com/u/91667682?v=4&amp;s=80" width="40" height="40" alt="Kukzze" title="Kukzze" /></a>
<a href="https://github.com/gotkunal15"><img src="https://avatars.githubusercontent.com/u/311084442?v=4&amp;s=80" width="40" height="40" alt="gotkunal15" title="gotkunal15" /></a>
<a href="https://github.com/samertall"><img src="https://avatars.githubusercontent.com/u/52387110?v=4&amp;s=80" width="40" height="40" alt="samertall" title="samertall" /></a>
<a href="https://github.com/ryugacodesgit"><img src="https://avatars.githubusercontent.com/u/349170142?v=4&amp;s=80" width="40" height="40" alt="ryugacodesgit" title="ryugacodesgit" /></a>
<a href="https://github.com/ineedfoundmyway"><img src="https://avatars.githubusercontent.com/u/329826984?v=4&amp;s=80" width="40" height="40" alt="ineedfoundmyway" title="ineedfoundmyway" /></a>
<a href="https://github.com/rust-spielberg"><img src="https://avatars.githubusercontent.com/u/288422319?v=4&amp;s=80" width="40" height="40" alt="rust-spielberg" title="rust-spielberg" /></a>
<a href="https://github.com/Suraj-codes1410"><img src="https://avatars.githubusercontent.com/u/196093439?v=4&amp;s=80" width="40" height="40" alt="Suraj-codes1410" title="Suraj-codes1410" /></a>
<a href="https://github.com/leduc121"><img src="https://avatars.githubusercontent.com/u/143080413?v=4&amp;s=80" width="40" height="40" alt="leduc121" title="leduc121" /></a>
<a href="https://github.com/pranishkoirala90394"><img src="https://avatars.githubusercontent.com/u/334437461?v=4&amp;s=80" width="40" height="40" alt="pranishkoirala90394" title="pranishkoirala90394" /></a>
<a href="https://github.com/marlone-prog"><img src="https://avatars.githubusercontent.com/u/345758342?v=4&amp;s=80" width="40" height="40" alt="marlone-prog" title="marlone-prog" /></a>
<a href="https://github.com/bishal-og"><img src="https://avatars.githubusercontent.com/u/336500620?v=4&amp;s=80" width="40" height="40" alt="bishal-og" title="bishal-og" /></a>
<a href="https://github.com/bat-verse"><img src="https://avatars.githubusercontent.com/u/310876741?v=4&amp;s=80" width="40" height="40" alt="bat-verse" title="bat-verse" /></a>
<a href="https://github.com/ChakraDev1999"><img src="https://avatars.githubusercontent.com/u/257418439?v=4&amp;s=80" width="40" height="40" alt="ChakraDev1999" title="ChakraDev1999" /></a>
<a href="https://github.com/AlexOesTech"><img src="https://avatars.githubusercontent.com/u/257420406?v=4&amp;s=80" width="40" height="40" alt="AlexOesTech" title="AlexOesTech" /></a>
<a href="https://github.com/nerfsaksham"><img src="https://avatars.githubusercontent.com/u/325280059?v=4&amp;s=80" width="40" height="40" alt="nerfsaksham" title="nerfsaksham" /></a>
<a href="https://github.com/data-probe-1"><img src="https://avatars.githubusercontent.com/u/292077293?v=4&amp;s=80" width="40" height="40" alt="data-probe-1" title="data-probe-1" /></a>
<a href="https://github.com/anshk1234"><img src="https://avatars.githubusercontent.com/u/160382375?v=4&amp;s=80" width="40" height="40" alt="anshk1234" title="anshk1234" /></a>
<a href="https://github.com/andrefetch"><img src="https://avatars.githubusercontent.com/u/244600452?v=4&amp;s=80" width="40" height="40" alt="andrefetch" title="andrefetch" /></a>
<a href="https://github.com/LegedsDaD"><img src="https://avatars.githubusercontent.com/u/234332968?v=4&amp;s=80" width="40" height="40" alt="LegedsDaD" title="LegedsDaD" /></a>
<a href="https://github.com/binitkafle"><img src="https://avatars.githubusercontent.com/u/257916351?v=4&amp;s=80" width="40" height="40" alt="binitkafle" title="binitkafle" /></a>
<a href="https://github.com/donaldraph"><img src="https://avatars.githubusercontent.com/u/62525712?v=4&amp;s=80" width="40" height="40" alt="donaldraph" title="donaldraph" /></a>
<a href="https://github.com/Rosy-Dev"><img src="https://avatars.githubusercontent.com/u/258010841?v=4&amp;s=80" width="40" height="40" alt="Rosy-Dev" title="Rosy-Dev" /></a>
<a href="https://github.com/shaaravraghu"><img src="https://avatars.githubusercontent.com/u/195157135?v=4&amp;s=80" width="40" height="40" alt="shaaravraghu" title="shaaravraghu" /></a>
<a href="https://github.com/aksbhaskar"><img src="https://avatars.githubusercontent.com/u/153924313?v=4&amp;s=80" width="40" height="40" alt="aksbhaskar" title="aksbhaskar" /></a>
<a href="https://github.com/miyuki-05"><img src="https://avatars.githubusercontent.com/u/171423406?v=4&amp;s=80" width="40" height="40" alt="miyuki-05" title="miyuki-05" /></a>
<a href="https://github.com/Vineetpandey0"><img src="https://avatars.githubusercontent.com/u/184404216?v=4&amp;s=80" width="40" height="40" alt="Vineetpandey0" title="Vineetpandey0" /></a>
<a href="https://github.com/Satyanshgaur"><img src="https://avatars.githubusercontent.com/u/166907211?v=4&amp;s=80" width="40" height="40" alt="Satyanshgaur" title="Satyanshgaur" /></a>
</p>
<!-- wall:stars:end -->

Using ECX for something? [Tell us](https://github.com/saksham10arora-dotcom/ecx/issues/new?title=Add%20me%20to%20the%20ECX%20wall) and you go on the wall at [saksham.digital/ecx](https://saksham.digital/ecx#wall).

## Star history

<a href="https://star-history.com/#saksham10arora-dotcom/ecx&Date">
  <img src="https://api.star-history.com/svg?repos=saksham10arora-dotcom/ecx&type=Date" alt="Star history" width="100%" />
</a>

## License

MIT. Take it, fork it, make it yours.
